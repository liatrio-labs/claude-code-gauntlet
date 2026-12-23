#!/usr/bin/env python3
"""Run sequential, checkpointed benchmark reviews and preserve immutable attempts.

Mechanical checks and historical scoring are separate entry modes. Measurement runs
pin their window before mirror work and recheck identity before every review child.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import traceback
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import get_args

# invoke.py imports as ``bench.runner.costs`` -> the repo root must be importable.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from bench.runner import (  # noqa: E402
    anchors,
    checkpoint,
    invoke,
    isolation,
    ledger,
    mirrors,
    pinned_gh,
    validity,
)
from bench.runner.contracts import ANCHORS, is_pinned  # noqa: E402
from bench.runner.epochs import epoch_roots, load_epoch, recorded_epoch_id  # noqa: E402
from bench.runner.judges import key_names  # noqa: E402

# Workspace layout (all under bench/workspace/, gitignored). Referenced as module
# globals so tests can repoint them at a tempdir.
WORKSPACE = REPO_ROOT / "bench" / "workspace"
RUNS_ROOT = WORKSPACE / "runs"
MIRRORS_DIR = WORKSPACE / "mirrors"

GOLDEN_DIR = REPO_ROOT / "bench" / "golden"
ENV_PATH = REPO_ROOT / "bench" / ".env"
FIXTURE_PATH = GOLDEN_DIR / "review_md_fixture.md"

MIN_FREE_GB = 10

# `--tier subset` maps to the 15-PR gate subset; `full` is every shas.json key.
# `--tier mini` is the 6-PR pre-registered paired-measurement cut (subset of gate).
_TIER_SUBSET_KEY = {
    "smoke": "smoke",
    "subset": "gate",
    "holdout": "holdout",
    "mini": "mini",
    "tuning": "tuning",
    "held-out": "held-out",
}


# --------------------------------------------------------------------------- helpers


def _load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _git_short_sha():
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode != 0:
        return "nogit"
    return result.stdout.strip() or "nogit"


def _utc_stamp():
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def _utc_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _make_run_dir(tier):
    """Create and return ``(run_id, run_dir)``, guaranteeing a distinct directory.

    run_id is ``{tier}-{UTC yyyymmdd-hhmmss}-{git short sha}``; a numeric suffix is
    appended on collision so ``--runs N`` fired within the same second still yields N
    distinct run dirs.
    """
    base = f"{tier}-{_utc_stamp()}-{_git_short_sha()}"
    run_id = base
    suffix = 2
    while (RUNS_ROOT / run_id).exists():
        run_id = f"{base}-{suffix}"
        suffix += 1
    run_dir = RUNS_ROOT / run_id
    run_dir.mkdir(parents=True)
    return run_id, run_dir


def _resolve_tier(tier, subsets, shas):
    """Return the ordered list of golden URLs for ``tier``.

    Counts: smoke=3, mini=6, subset=15, holdout=10, full=all shas.json keys. The second
    set has tuning and held-out instead, and no tier that joins them.
    """
    if tier == "full":
        return list(shas.keys())
    return list(subsets[_TIER_SUBSET_KEY[tier]])


def _clear_dir(directory):
    """Empty ``directory`` (creating it if absent) -- the shared output dir per PR."""
    directory = Path(directory)
    if not directory.exists():
        directory.mkdir(parents=True, exist_ok=True)
        return
    for child in directory.iterdir():
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()


def _tier_epoch_id(args):
    """The first bug set that has the requested tier, or None for the default set."""
    key = _TIER_SUBSET_KEY.get(getattr(args, "tier", None))
    return next(
        (
            epoch_id
            for epoch_id, root in epoch_roots().items()
            if key in _load_json(root / "subsets.json")
        ),
        None,
    )


def _run_epoch(args):
    if getattr(args, "_epoch", None) is None:
        run_id = getattr(args, "resume", None) or getattr(args, "retry_failed", None)
        recorded = recorded_epoch_id(_read_run_manifest(run_id)) if run_id else None
        chosen = getattr(args, "golden_epoch", None)
        if recorded and chosen and chosen != recorded:
            raise ValueError(f"run {run_id} is on bug set {recorded}, not {chosen}")
        epoch_id = chosen or recorded or _tier_epoch_id(args)
        root = epoch_roots().get(epoch_id)
        if root and not (root / "shas.json").is_file():
            raise ValueError(f"build bug set {epoch_id} first: see {root}/README.md")
        args._epoch = load_epoch(epoch_id=epoch_id)
    return args._epoch


def _target_urls(tier, explicit=None, *, epoch=None, limit=None, shard=None):
    if explicit:
        return list(explicit)
    epoch = epoch if epoch is not None else load_epoch()
    urls = _resolve_tier(tier, epoch.subsets, epoch.shas)[:limit]
    return urls[shard[0] - 1 :: shard[1]] if shard else urls


def _parse_shard(value):
    try:
        index, count = (int(part) for part in value.split("/"))
    except ValueError:
        index = count = 0
    if not 1 <= index <= count:
        raise argparse.ArgumentTypeError("expected I/K with 1 <= I <= K")
    return index, count


def _read_run_manifest(run_id):
    try:
        manifest = _load_json(RUNS_ROOT / run_id / "run.json")
    except (ValueError, OSError):
        return None
    return manifest if isinstance(manifest, dict) else None


def _first_target_pr(args):
    run_id = args.resume or args.retry_failed
    if run_id:
        run_dir = RUNS_ROOT / run_id
        if not run_dir.exists():
            return None
        manifest = _read_run_manifest(run_id) or {}
        urls = _target_urls(
            manifest.get("tier") or run_id.split("-", 1)[0],
            manifest.get("pr_urls"),
            epoch=_run_epoch(args),
        )
    elif args.prs or args.tier:
        urls = _target_urls(
            args.tier,
            args.prs,
            epoch=_run_epoch(args),
            limit=args.limit,
            shard=args.shard,
        )
    else:
        return None
    return {"url": urls[0]} if urls else None


@contextmanager
def _gh_token_scope(env):
    previous = os.environ.get("GH_TOKEN")
    token = env.get("GH_TOKEN")
    if token:
        os.environ["GH_TOKEN"] = token
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("GH_TOKEN", None)
        else:
            os.environ["GH_TOKEN"] = previous


def _collect_artifacts(output_dir, pr_dir):
    """Move every produced artifact from the shared output dir into ``pr_dir``.

    build_env points CODE_GAUNTLET_OUTPUT_DIR at ``{run_dir}/output`` which is SHARED across
    PRs; moving the artifacts out (payload, findings, report) leaves it empty for the next
    PR. Returns the moved names.
    """
    output_dir = Path(output_dir)
    pr_dir = Path(pr_dir)
    moved = []
    if not output_dir.exists():
        return moved
    for child in sorted(output_dir.iterdir()):
        dest = pr_dir / child.name
        if dest.exists():
            if dest.is_dir() and not dest.is_symlink():
                shutil.rmtree(dest)
            else:
                dest.unlink()
        shutil.move(str(child), str(dest))
        moved.append(child.name)
    return moved


def _relocate_payload(payload_path, pr_dir):
    """Point a recorded payload path at its post-collection home under ``pr_dir``.

    ``invoke`` returns ``payload_path`` in the shared output dir, but ``_collect_artifacts``
    then moves the payload into ``pr_dir``, leaving the recorded path stale. When that path's
    basename now exists under ``pr_dir``, return the pr-dir location so the checkpoint detail
    records where the payload actually landed; otherwise return the path unchanged. A falsey
    path (no payload produced) passes through as-is; a naive payload already under ``pr_dir``
    resolves to itself.
    """
    if not payload_path:
        return payload_path
    relocated = Path(pr_dir) / Path(payload_path).name
    return str(relocated) if relocated.exists() else payload_path


def _compute_diff(worktree, base_sha, head_sha):
    """Return ``git diff base...head`` run inside the worktree (empty string on failure)."""
    result = subprocess.run(
        ["git", "diff", f"{base_sha}...{head_sha}"],
        cwd=str(worktree),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",  # A reviewed file can hold bytes that are not UTF-8.
    )
    return result.stdout


# --------------------------------------------------------------------------- prereqs


def _read_env_key(env_path, key):
    return invoke._load_dotenv_key(env_path, key)


def _free_gb(path):
    """Free GB on the partition holding ``path`` (walks up to the first existing parent)."""
    probe = Path(path)
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    return shutil.disk_usage(str(probe)).free / (1024**3)


def check_prereqs(
    env_path=None,
    workspace_dir=None,
    min_free_gb=MIN_FREE_GB,
    child_auth=ledger.API_AUTH_MODE,
    env=None,
    gh_pr=None,
):
    """Return actionable prerequisite failures; put a validated GH_TOKEN into ``env``.

    ``gh_pr`` selects the access probe; omit it for checks without a review target.

    ``child_auth`` swaps the credential prerequisite and nothing else. ``subscription``
    drops the metered-key requirement outright -- that key is deliberately not in play --
    and demands instead a ``CLAUDE_CODE_OAUTH_TOKEN`` plus an isolated config carrying no
    ``apiKeyHelper``: the helper outranks the token and, living in a settings file rather
    than the env, is the one over-ranking source ``build_env`` cannot strip (see
    ``invoke.api_key_helper_files``). It deliberately imposes no judge-key requirement:
    scoring is a separate step that resolves its own key and fails loud on its own, and
    the mode's primary use is a ``--check`` functional smoke, which never runs the judge.
    ``env`` defaults to ``os.environ`` (the same late binding ``score._judge_route``
    uses, so a caller can supply a fixed mapping without a mutable default).
    """
    env_path = Path(env_path if env_path is not None else ENV_PATH)
    workspace_dir = Path(workspace_dir if workspace_dir is not None else WORKSPACE)
    env = os.environ if env is None else env
    failures = []
    try:
        isolation.isolation_mode(env)
    except isolation.IsolationError as exc:
        failures.append(str(exc))

    claude_bin = shutil.which("claude")
    if not claude_bin:
        failures.append(
            "claude CLI not found on PATH -- install Claude Code so `claude` is runnable."
        )
    else:
        result = subprocess.run(
            [claude_bin, "--version"], capture_output=True, text=True, encoding="utf-8"
        )
        blob = (result.stdout or "") + (result.stderr or "")
        if result.returncode != 0 or not re.search(r"\d+\.\d+", blob):
            failures.append(
                "`claude --version` did not return a parseable version -- check the Claude Code install."
            )

    if not shutil.which("gh"):
        failures.append(
            "gh CLI not found on PATH -- install GitHub CLI and run `gh auth login`."
        )

    login = invoke.claude_login(invoke.resolve_claude_home(workspace_dir, env))
    if child_auth == ledger.SUBSCRIPTION_AUTH_MODE and login:
        if not login.is_dir():
            failures.append(f"the Claude login folder {login} does not exist.")
    elif child_auth == ledger.SUBSCRIPTION_AUTH_MODE:
        # bench/.env before ambient, the precedence _claude_auth_env applies.
        #
        # Both messages spell the var name out instead of interpolating the invoke
        # constant: a credential-named identifier reaching a print is reported as
        # clear-text logging even when only the NAME travels. Tests hold each literal
        # against the constant its lookup uses, so the two cannot drift.
        if not (
            _read_env_key(env_path, invoke.OAUTH_TOKEN_VAR)
            or env.get(invoke.OAUTH_TOKEN_VAR)
        ):
            failures.append(
                f"CLAUDE_CODE_OAUTH_TOKEN missing or empty in {env_path} and in the "
                "environment -- run `claude setup-token` and add the token to bench/.env."
            )
    elif not _read_env_key(env_path, "ANTHROPIC_API_KEY"):
        failures.append(
            f"ANTHROPIC_API_KEY missing or empty in {env_path} -- "
            "copy bench/.env.example to bench/.env and add the metered key."
        )

    if child_auth == ledger.SUBSCRIPTION_AUTH_MODE:
        helper_files = invoke.api_key_helper_files(
            invoke.resolve_claude_home(workspace_dir, env)
        )
        if helper_files:
            failures.append(
                "apiKeyHelper set in {files} -- it outranks CLAUDE_CODE_OAUTH_TOKEN; "
                "remove it or run --child-auth api.".format(
                    files=", ".join(helper_files)
                )
            )
    if not shutil.which("uv"):
        failures.append(
            "uv not found on PATH -- install uv (https://docs.astral.sh/uv/) for the vendored scorer."
        )

    try:
        free = _free_gb(workspace_dir)
        if free < min_free_gb:
            failures.append(
                f"Only {free:.1f} GB free on the workspace partition -- "
                f"need >= {min_free_gb} GB for repo mirrors."
            )
    except OSError as exc:
        failures.append(f"Could not check free disk space for {workspace_dir}: {exc}")

    if not failures and gh_pr is not None:
        token = invoke.preflight_gh(gh_pr, workspace_dir, env, child_auth)
        if token is None:
            failures.append(
                "GitHub PR access preflight failed -- set GH_TOKEN or run `gh auth login` "
                "with access to the first target PR."
            )
        else:
            env["GH_TOKEN"] = token

    return failures


def _judge_key_note(env_path, pin, env=None):
    """A non-fatal note when a run has no key the headline judge could later use.

    The review children never need the judge's key, and the mechanical ``--check`` gate
    never invokes the judge. But scoring does, hours later and in a separate invocation, so
    saying nothing here lets an operator finish a long leg and only then discover it is
    unscoreable. A note rather than a failure: a run without the key is still useful.

    Mirrors ``score._judge_route``'s resolution (ambient first, then ``bench/.env``) as
    an existence question only -- no credential value is read into this process.
    """
    env = os.environ if env is None else env
    names = key_names(pin)
    if any(env.get(name) or _read_env_key(env_path, name) for name in names):
        return None
    return (
        f"NOTE: no {' or '.join(names)} found. This run will complete and can be gated "
        f"with --check, but scoring it (--score-only) needs an API key for {pin}."
    )


# ------------------------------------------------------------------------- per-PR flow


def _checkpoint_attempt(
    run_dir,
    pr_dir,
    cp,
    url,
    result,
    started_at,
    manifest,
    *,
    payload_path=None,
    checkpoint_status=None,
    extra=None,
):
    result = replace(result, payload_path=payload_path or result.payload_path)
    prior_ref = cp.detail(url).get("attempt_ref")
    reset_path = Path(run_dir) / "reset-time.json"
    attempt = validity.collect_attempt(
        run_dir,
        pr_dir,
        url=url,
        result=result,
        started_at=started_at,
        manifest=manifest,
        prior=validity.load_attempt(validity.confined(run_dir, prior_ref))
        if prior_ref
        else None,
        reset_at=_load_json(reset_path)["confirmed_at"]
        if reset_path.is_file()
        else None,
    )
    attempt_path = validity.selected_attempt_path(run_dir, attempt.attempt_id)
    cp.mark(
        url,
        checkpoint_status or attempt.checkpoint_status,
        detail={
            "status": result.status,
            "cost_usd": result.cost_usd,
            "duration_s": max(
                0,
                (
                    validity.timestamp(attempt.completed_at)
                    - validity.timestamp(started_at)
                ).total_seconds(),
            ),
            "reason": result.reason or ",".join(attempt.validity.reasons) or None,
            "payload_path": result.payload_path,
            "attempt_id": attempt.attempt_id,
            "attempt_ref": str(attempt_path.relative_to(run_dir)),
            "validity": attempt.validity.wire(),
            **(extra or {}),
        },
    )
    return attempt


def _run_prs(
    run_dir,
    urls,
    cp,
    shas,
    fixture_urls,
    timeout_s,
    anchor,
    bench_data,
    tool="deep-review-v3",
    child_model="inherit",
    child_auth=ledger.API_AUTH_MODE,
    epoch=None,
    fixture_mirror=None,
    child_effort=None,
):
    """Execute only scheduled URLs; preserve failed setup and review attempts alike."""
    run_dir = Path(run_dir)
    output_dir = run_dir / "output"
    fixture_text = (
        FIXTURE_PATH.read_text(encoding="utf-8")
        if fixture_urls and FIXTURE_PATH.exists()
        else ""
    )
    counts = defaultdict(int)
    drifted = []
    manifest_path = run_dir / "run.json"
    manifest = (
        _load_json(manifest_path)
        if manifest_path.is_file()
        else {"run_id": run_dir.name}
    )

    decision_hook("reserve", manifest=manifest, epoch=epoch)

    # A scorable entry has each key present, truthy, and not the fetch_shas "missing"
    # sentinel (owner/repo are needed to build the clone URL; the SHAs/ref to check out).
    required = ("owner", "repo", "head_sha", "base_sha", "base_ref", "pr_number")

    for url in urls:
        if manifest.get("measurement_window"):
            try:
                validity.require_clean_treatment()
                validity.measurement_context(manifest)
                observed = validity.run_provenance(
                    child_model=child_model,
                    child_effort=child_effort,
                    child_auth=child_auth,
                    timeout_s=timeout_s,
                    epoch_id=manifest["epoch_id"],
                    window=validity.load_window(Path(manifest["measurement_window"])),
                    arm=manifest["arm"],
                    epoch=epoch,
                )
                if (
                    not validity.same_provenance(observed, manifest["provenance"])
                    or manifest.get("treatment_git_sha") != validity.treatment_sha()
                    or manifest.get("agent_read_sha256") != validity.agent_read_hash()
                ):
                    raise ValueError("input_drift: immutable run context changed")
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                print(str(exc), file=sys.stderr)
                raise ValueError(
                    "measurement preflight refused before mirror/child"
                ) from exc
        meta = shas.get(url)
        if not meta or not all(
            meta.get(k) and meta.get(k) != "missing" for k in required
        ):
            _checkpoint_attempt(
                run_dir,
                run_dir / invoke.pr_dir_name({"url": url}),
                cp,
                url,
                invoke.InvokeResult("failed", reason="incomplete_sha_entry"),
                validity.utc_now(),
                manifest,
            )
            counts["failed"] += 1
            continue

        pr = {"url": url, **meta}
        # pr-{owner}-{repo}-{n}: golden URLs reuse pull numbers across repos, so a bare
        # pr-{n} would collide on --tier full. run.py, invoke.py, and score.py share
        # invoke.pr_dir_name so the worktree placement, raw/payload writes, and scoring
        # resolution all key on the same dir name.
        pr_dir = run_dir / invoke.pr_dir_name(pr)
        pr_dir.mkdir(parents=True, exist_ok=True)
        worktree = pr_dir / "worktree"
        started_at = validity.utc_now()

        # Mirror clone/fetch is per-PR: a single bad repo must fail only its own PR,
        # never abort the tier. Input drift (make_worktree) is a distinct outcome.
        try:
            mirror = mirrors.checkout(meta, MIRRORS_DIR, worktree, fixture_mirror)
        except mirrors.DriftError as exc:
            _checkpoint_attempt(
                run_dir,
                pr_dir,
                cp,
                url,
                invoke.InvokeResult("invalid", reason="input_drift:" + str(exc)),
                started_at,
                manifest,
                checkpoint_status="drifted",
            )
            drifted.append((url, str(exc)))
            counts["drifted"] += 1
            continue
        except (subprocess.CalledProcessError, OSError) as exc:
            # OSError covers e.g. shutil.rmtree failing during stale-worktree
            # cleanup -- same containment as a clone/fetch failure.
            _checkpoint_attempt(
                run_dir,
                pr_dir,
                cp,
                url,
                invoke.InvokeResult("failed", reason="mirror_error"),
                started_at,
                manifest,
                extra={"error": f"{type(exc).__name__}: {str(exc)[:200]}"},
            )
            counts["failed"] += 1
            continue

        result = None
        try:
            if url in fixture_urls:
                (worktree / "REVIEW.md").write_text(fixture_text, encoding="utf-8")

            diff_text = _compute_diff(worktree, meta["base_sha"], meta["head_sha"])
            (pr_dir / "diff.patch").write_text(diff_text, encoding="utf-8")

            if is_pinned(meta):
                about = pinned_gh.description(meta)
                pinned_gh.install(
                    pr_dir / "gh", {**pr, **about, "worktree": str(worktree.resolve())}
                )

            _clear_dir(output_dir)
            # Snapshot per-child Workflow records before invoke so we can copy only
            # this PR's new/changed wf_*.json into pr_dir/workflows/ (G3 plugin-identity
            # gate). raw.json is the result envelope and never carries scriptPath.
            claude_home = invoke._claude_home(run_dir, os.environ)
            wf_baseline = (
                {} if anchor else invoke.snapshot_workflow_records(claude_home)
            )
            if anchor:
                result = anchors.invoke_anchor(
                    anchor,
                    worktree,
                    pr,
                    run_dir,
                    diff_text,
                    bench_data.get(url, {}),
                    timeout_s,
                    child_auth=child_auth,
                    child_effort=child_effort,
                )
            else:
                result = invoke.invoke_review(
                    worktree,
                    pr,
                    run_dir,
                    timeout_s=timeout_s,
                    tool=tool,
                    child_model=child_model,
                    child_effort=child_effort,
                    child_auth=child_auth,
                )
            _collect_artifacts(output_dir, pr_dir)
            if not anchor:
                invoke.collect_workflow_records(
                    claude_home, pr_dir, wf_baseline, worktree
                )
                from bench.runner.stages import collect_trace

                collect_trace(pr_dir)
        except Exception as exc:  # noqa: BLE001 - fail only this PR and continue
            # PR-granular progress: an unexpected error (bad JSON, an OSError during
            # collection, a plain bug) must fail only this PR and let the tier continue --
            # distinct from the mirror block's DriftError->drifted and
            # CalledProcessError->mirror_error above. KeyboardInterrupt/SystemExit derive
            # from BaseException (not Exception), so they are never swallowed here and stop
            # the run as intended. The finally below still removes the worktree.
            reason = f"unexpected_error:{type(exc).__name__}: {str(exc)[:200]}"
            print(
                f"!! {url} failed unexpectedly ({reason}) -- continuing to next PR",
                file=sys.stderr,
            )
            _checkpoint_attempt(
                run_dir,
                pr_dir,
                cp,
                url,
                replace(result, status="failed", reason=reason)
                if result is not None
                else invoke.InvokeResult("failed", reason=reason),
                started_at,
                manifest,
                extra={"traceback": traceback.format_exc()},
            )
            counts["failed"] += 1
            continue
        finally:
            # Cleanup failure must never abort the tier (a stale worktree is
            # self-healed by the next make_worktree anyway); warn and move on.
            try:
                mirrors.remove_worktree(mirror, worktree)
            except Exception as cleanup_exc:  # noqa: BLE001 - best-effort cleanup
                print(
                    f"!! worktree cleanup failed for {url} ({cleanup_exc}) -- continuing",
                    file=sys.stderr,
                )

        payload_path = _relocate_payload(result.payload_path, pr_dir)
        _checkpoint_attempt(
            run_dir,
            pr_dir,
            cp,
            url,
            result,
            started_at,
            manifest,
            payload_path=payload_path,
        )
        counts[cp.status(url)] += 1

    return {"counts": dict(counts), "drifted": drifted}


def _resolve_child_model(tool, child_model):
    """Use an explicit child-session model, otherwise inherit the CLI default."""
    if child_model is not None:
        return child_model
    return "inherit"


def _child_effort_for(args, run_id=None):
    """Resolve and validate one effort for preflight, provenance, and dispatch."""
    run_id = run_id or args.resume or args.retry_failed
    manifest = _read_run_manifest(run_id) if run_id else None
    if manifest is None:
        return args.child_effort
    # Missing effort in a legacy manifest means the child default, just like null.
    recorded = manifest.get("child_effort")
    if recorded is not None and recorded not in get_args(validity.ChildEffort):
        raise ValueError(f"run {run_id} recorded unknown child_effort {recorded!r}")
    if args.child_effort is not None and args.child_effort != recorded:
        description = f"effort {recorded}" if recorded is not None else "no effort"
        raise ValueError(
            f"--child-effort {args.child_effort} contradicts run {run_id}, which recorded "
            f"{description}; resume without the flag, or start a new run."
        )
    return recorded


def _resolve_child_auth(child_auth):
    """Effective child-auth mode for a NEW run: an explicit flag wins, else the API key.

    ``api`` is the default because every run of record was produced that way and its cost
    figures are only comparable against another API-keyed run, while ``subscription``
    spends the operator's own capacity -- that has to be asked for, never inferred. A None
    ``child_auth`` means the flag was not passed, the same sentinel ``_resolve_child_model``
    uses. Resuming an existing run goes through ``_child_auth_for`` instead.
    """
    return child_auth if child_auth is not None else ledger.DEFAULT_AUTH_MODE


def _recorded_child_auth(run_id):
    """The mode ``run_id``'s manifest committed to, or None when there is none to honour.

    The manifest chain itself is ``ledger.manifest_auth_mode`` -- the same read the scorer
    labels the row with, so the credential a run is resumed on cannot diverge from the
    ``auth_mode`` its costs are recorded under. What this adds is the distinction that
    chain cannot make: whether there was a manifest to consult at all.

    None means "nothing recorded to honour", for two states that both leave the choice to
    the flag: no manifest (``_make_run_dir`` created the dir but the process died before
    ``_write_manifest``, which runs before the first PR, so no credential was spent), and
    an unreadable one (nothing can be claimed about what it recorded; ``_resume`` reports
    that on its own terms). A manifest that merely lacks the field is different: it
    predates the flag and so really did spend the metered key.
    """
    manifest = _read_run_manifest(run_id)
    return ledger.manifest_auth_mode(manifest) if manifest is not None else None


def _child_auth_for(args, run_id=None):
    """The credential mode this invocation will actually spend.

    The one place the resume precedence lives, because three callers must agree on it or
    the run breaks: ``_resume`` (which spends the credential), ``main``'s preflight (which
    validates it), and ``main``'s conflict guard. Preflighting the flag's default while
    resuming a subscription run would demand a metered key the run does not use and skip
    the token/apiKeyHelper checks it does; preflighting subscription for a run that then
    spends the metered key is the same bug mirrored. So the resolution is read from disk
    once here rather than from whatever the caller happens to hold -- ``_resume`` passes
    only the id, never its own already-loaded manifest, so the two cannot drift apart.

    A resumed run's own recorded mode always wins. ``main`` refuses an explicit flag that
    contradicts it rather than ignoring it, because unlike the ``tool``/``child_model``
    labels this decides which credential is charged: honouring the flag would let
    ``--retry-failed X --child-auth subscription`` bill the remaining PRs the other way
    while the single ledger row can only carry one ``auth_mode``.
    """
    run_id = run_id or args.resume or args.retry_failed
    recorded = _recorded_child_auth(run_id) if run_id else None
    return recorded or _resolve_child_auth(args.child_auth)


def _claude_login_name():
    login = invoke.claude_login(
        invoke.resolve_claude_home(RUNS_ROOT.parent, os.environ)
    )
    return login.name if login else None


def _write_manifest(run_dir, run_id, tier, urls, timeout_s, args):
    """Write run provenance, including the shell scrub observed at manifest time.

    A resume in a different shell does not rewrite this manifest.
    """
    epoch = _run_epoch(args)
    env_fingerprint = dict(invoke.BENCH_ENV)  # the registry CODE_GAUNTLET_* values
    env_fingerprint["timeout_s"] = timeout_s
    child_auth = _resolve_child_auth(getattr(args, "child_auth", None))
    env_fingerprint["child_auth"] = child_auth
    _, ambient_scrubbed = invoke.scrub_ambient(os.environ)
    env_fingerprint["config_echo"] = invoke.EXPECTED_ECHO_RECEIPT
    env_fingerprint["ambient_scrubbed"] = ambient_scrubbed
    invocation = (
        ANCHORS[args.anchor].invocation if args.anchor else "headless:/code-gauntlet"
    )
    manifest = {
        "run_id": run_id,
        "tier": tier,
        "git_sha": _git_short_sha(),
        "started": _utc_iso(),
        "anchor": args.anchor,
        # An explicit tool outranks the anchor's own label, so an anchor records none.
        "tool": None if args.anchor else args.tool,
        "child_model": _resolve_child_model(args.tool, args.child_model),
        "child_effort": args.child_effort,
        # Every child authenticates, so scoring needs the credential mode for every run.
        "child_auth": child_auth,
        "claude_login": _claude_login_name(),
        "isolation": isolation.isolation_mode(os.environ),
        "fidelity": args.fidelity,
        "invocation": invocation,
        "env_fingerprint": env_fingerprint,
        "pr_urls": list(urls),
        # The explicit --prs override list (None for a tier-resolved run). When set, tier
        # is "custom" and pr_urls carries the same URLs, so resume works from the manifest.
        "prs": list(args.prs) if getattr(args, "prs", None) else None,
    }
    provenance = getattr(args, "_provenance", None) or validity.run_provenance(
        child_model=_resolve_child_model(args.tool, args.child_model),
        child_effort=args.child_effort,
        child_auth=child_auth,
        timeout_s=timeout_s,
        epoch_id=getattr(args, "golden_epoch", None),
        epoch=epoch,
    )
    manifest.update(
        provenance=provenance,
        unseal_holdout=getattr(args, "unseal_holdout", None),
        rule=getattr(args, "rule", None),
        contamination=getattr(args, "contamination", None),
        contamination_sha256=validity.digest(_load_json(args.contamination))
        if getattr(args, "contamination", None)
        else None,
        epoch_id=provenance.get("controls", provenance)["golden_epoch_id"],
        golden_sha256=provenance.get("controls", provenance)["golden_sha256"],
        measurement_window=getattr(args, "measurement_window", None),
        window_id=args._window.window_id if getattr(args, "_window", None) else None,
        window_sha256=validity.file_hash(Path(args.measurement_window))
        if getattr(args, "measurement_window", None)
        else None,
        run_index=getattr(args, "run_index", None),
        arm=getattr(args, "arm", None),
        instrumentation_version="stage-trace-v1",
        agent_read_sha256=validity.agent_read_hash(),
        pr_identities={u: epoch.shas[u] for u in urls},
    )
    manifest["treatment_git_sha"] = validity.treatment_sha()
    manifest["requested_models"] = {
        "orchestrator": _resolve_child_model(args.tool, args.child_model)
    }
    if getattr(args, "baseline_equivalence_receipt", None):
        manifest["baseline_equivalence_receipt"] = _load_json(
            args.baseline_equivalence_receipt
        )
    if getattr(args, "measurement_window", None):
        # Registration order needs subsecond resolution.
        manifest["started"] = validity.utc_now()
        manifest["child_model"] = _resolve_child_model(args.tool, args.child_model)
    validity.exclusive_json(Path(run_dir) / "run.json", manifest)


def _write_child_auth_stub(manifest_path, run_id, child_auth, child_effort=None):
    """Create a minimal ``run.json`` recording the credential and effort a resume spends.

    For a run dir that never got a manifest, so the auth provenance survives to scoring and
    to any later resume. Deliberately not a full manifest: everything else about the
    original run is unknowable here, and the fields left out already default the same way
    they do for a missing manifest (``score._tool_label``, ``_infer_tier``), so this adds
    provenance without inventing history.
    """
    manifest_path.write_text(
        json.dumps(
            {"run_id": run_id, "child_auth": child_auth, "child_effort": child_effort},
            indent=2,
        ),
        encoding="utf-8",
    )


def _print_summary(run_id, run_dir, urls, cp, summary):
    final = defaultdict(int)
    reasons = defaultdict(int)
    for url in urls:
        status = cp.status(url)
        final[status] += 1
        if status != "ok":
            reason = cp.detail(url).get("reason") or "unknown"
            reasons[str(reason)] += 1
    print(f"\nRun {run_id} -> {run_dir}")
    print("  status: " + ", ".join(f"{k}={v}" for k, v in sorted(final.items())))
    if reasons:
        print("  reasons: " + ", ".join(f"{k}={v}" for k, v in sorted(reasons.items())))
    if summary["drifted"]:
        print("  !! DRIFTED (input drift -- never scored):")
        for url, reason in summary["drifted"]:
            print(f"     - {url}: {reason}")
    return final


def _exit_code(final, urls):
    """Return 0 only when every targeted PR ended status ``ok``; 1 otherwise."""
    return 0 if final.get("ok", 0) == len(urls) else 1


# ------------------------------------------------------------------------------- modes


def _new_run(args):
    epoch = _run_epoch(args)
    subsets, shas, bench_data = epoch.subsets, epoch.shas, epoch.scorer_input
    # An explicit --prs list overrides --tier's subset resolution and labels the run
    # "custom"; the URLs were validated against shas.json at parse time.
    if args.prs:
        tier, urls = "custom", _target_urls(args.tier, args.prs, epoch=epoch)
    else:
        tier = args.tier
        urls = _target_urls(tier, epoch=epoch, limit=args.limit, shard=args.shard)
    if getattr(args, "_window", None):
        urls = list(args._window.pr_urls)
    fixture_urls = set(subsets.get("review_md_fixtures", []))
    timeout_s = args.timeout_mins * 60

    run_id, run_dir = _make_run_dir(tier)
    _write_manifest(run_dir, run_id, tier, urls, timeout_s, args)
    cp = checkpoint.Checkpoint(run_dir)
    todo = cp.pending(urls)  # a fresh run -> all pending
    summary = _run_prs(
        run_dir,
        todo,
        cp,
        shas,
        fixture_urls,
        timeout_s,
        args.anchor,
        bench_data,
        tool=args.tool,
        child_model=_resolve_child_model(args.tool, args.child_model),
        child_effort=args.child_effort,
        child_auth=_resolve_child_auth(args.child_auth),
        epoch=epoch,
    )
    final = _print_summary(run_id, run_dir, urls, cp, summary)
    return _exit_code(final, urls)


def _resume(run_id, args, retry):
    run_dir = RUNS_ROOT / run_id
    verb = "retry" if retry else "resume"
    if not run_dir.exists():
        print(f"No run dir at {run_dir} -- nothing to {verb}.", file=sys.stderr)
        return 2

    manifest_path = run_dir / "run.json"
    manifest = _load_json(manifest_path) if manifest_path.exists() else {}
    tier = manifest.get("tier") or run_id.split("-", 1)[0]
    epoch = _run_epoch(args)
    subsets, shas, bench_data = epoch.subsets, epoch.shas, epoch.scorer_input
    urls = _target_urls(tier, manifest.get("pr_urls"), epoch=epoch)
    fixture_urls = set(subsets.get("review_md_fixtures", []))
    fingerprint = manifest.get("env_fingerprint") or {}
    timeout_s = fingerprint.get("timeout_s") or args.timeout_mins * 60
    anchor = (
        manifest.get("anchor") if manifest.get("anchor") is not None else args.anchor
    )
    # Prefer the manifest's recorded pipeline so a resume re-runs the same tool it began
    # with; fall back to the CLI default for pre-tool run.json files (or an anchor, whose
    # None tool is unused because it skips the skill).
    tool = manifest.get("tool") or args.tool
    # Same precedence for the child-model pin: the manifest value wins so a resume re-runs
    # the same model it began with; fall back to the per-tool default for run.json files
    # that predate the field.
    child_model = (
        (manifest.get("requested_models") or {}).get("orchestrator")
        or manifest.get("child_model")
        or _resolve_child_model(args.tool, args.child_model)
    )
    child_effort = _child_effort_for(args, run_id)
    # And again for the credential mode, where the stakes are higher than a label: letting
    # a flag override the recorded mode would bill half a run's PRs one way and half the
    # other, under a single ledger row that can only carry one auth_mode. Resolved from
    # the run id, not the manifest loaded above, so this answer and the one main()
    # preflighted come from the same read (main refuses a contradicting flag outright).
    child_auth = _child_auth_for(args, run_id)
    # A run dir with no run.json at all (killed between _make_run_dir and _write_manifest)
    # has no mode to honour, so the flag above chose one -- and nothing would remember it:
    # score would read no manifest, default auth_mode to api, and let subscription spend
    # into billable figures, while a second resume could pick the other credential for the
    # remaining PRs. Record what this resume is about to spend. Only ever creates the file:
    # a manifest that merely lacks child_auth is not missing its provenance (predating the
    # flag IS its provenance), and writing into it would mutate a historical record.
    if not manifest_path.exists():
        _write_child_auth_stub(manifest_path, run_id, child_auth, child_effort)

    cp = checkpoint.Checkpoint(run_dir)
    todo = cp.failed(urls) if retry else cp.pending(urls)
    if retry:
        for url in todo:
            detail = cp.detail(url)
            if detail.get("attempt_ref"):
                original = validity.load_attempt(run_dir / detail["attempt_ref"])
                validity.check_retry(
                    original,
                    now=validity.utc_now(),
                    reset_confirmed_at=args.reset_confirmed_at,
                )
            elif child_auth == "subscription":
                raise ValueError(
                    "reset_not_confirmed: legacy subscription failure has no immutable attempt evidence"
                )
        if args.reset_confirmed_at:
            validity.atomic_json(
                run_dir / "reset-time.json", {"confirmed_at": args.reset_confirmed_at}
            )
    # Archive every todo PR's prior wf records and deliverables before re-invoke so
    # the checker gates the current attempt only, for every deliverable, not just wf
    # records (#85, #165). Meaning is "superseded", not "retry succeeded" — a second
    # failure still leaves only the latest record. Passed PRs are not in todo and keep
    # their records untouched.
    for url in todo:
        meta = shas.get(url) or {}
        pr = {"url": url, **meta}
        pr_dir = run_dir / invoke.pr_dir_name(pr)
        invoke.supersede_workflow_records(pr_dir)
        invoke.supersede_attempt_artifacts(pr_dir)
    summary = _run_prs(
        run_dir,
        todo,
        cp,
        shas,
        fixture_urls,
        timeout_s,
        anchor,
        bench_data,
        tool=tool,
        child_model=child_model,
        child_effort=child_effort,
        child_auth=child_auth,
        epoch=epoch,
    )
    final = _print_summary(run_id, run_dir, urls, cp, summary)
    return _exit_code(final, urls)


def _score_only(
    run_id, *, epoch_id=None, attribution=False, surface_views=False, judge=None
):
    run_dir = RUNS_ROOT / run_id
    try:
        from bench.runner import score
    except ImportError:
        print(
            "--score-only needs bench/runner/score.py, which lands in Task 13 and is not "
            f"present yet -- cannot re-score {run_id}.",
            file=sys.stderr,
        )
        return 2
    if not run_dir.exists():
        print(f"No run dir at {run_dir} to score.", file=sys.stderr)
        return 2
    try:
        options = {
            "epoch_id": epoch_id or recorded_epoch_id(_read_run_manifest(run_id)),
            "attempt_selection": validity.scoring_selection(run_dir),
        }
        if attribution:
            options["attribution"] = True
        if surface_views:
            options["surface_views"] = True
        if judge:
            options["judge"] = judge
        result = score.score_run(str(run_dir), **options)
    except (ValueError, RuntimeError) as exc:
        print(f"--score-only failed for {run_id}: {exc}", file=sys.stderr)
        return 2
    print("Scored {}: {}".format(run_id, result["score_ref"]))
    return 0


def _check_only(run_id):
    """Run the mechanical functional-smoke checker against ``RUNS_ROOT/run_id``."""
    run_dir = RUNS_ROOT / run_id
    if not run_dir.is_dir():
        print(f"--check: run directory not found: {run_dir}", file=sys.stderr)
        return 2
    from bench.runner import check as check_mod

    result = check_mod.check_run(run_dir, repo_root=REPO_ROOT)
    stats = result.get("stats") or {}
    print(
        "Check {}: ok={} pr_dirs={} comments={} findings_files={} "
        "deliverable_artifacts={} workflow_records={} script_paths={} unknown_origin={}".format(
            run_id,
            result.get("ok"),
            stats.get("pr_dirs"),
            stats.get("delivered_comments"),
            stats.get("findings_files"),
            stats.get("deliverable_artifacts"),
            stats.get("workflow_records"),
            stats.get("script_paths"),
            stats.get("unknown_origin"),
        )
    )
    citation = stats.get("citation_boilerplate") or {}
    findings = citation.get("findings") or {}
    convention = findings.get("by_dimension", {}).get(
        "convention", {"populated": 0, "absence_preamble": 0}
    )
    populated = findings.get("populated", 0)
    preamble = findings.get("absence_preamble", 0)
    rate = "n/a" if not populated else f"{preamble / populated:.3f}"
    print(
        "  citation_boilerplate: preamble={}/{} (rate {}), convention={}/{}".format(
            preamble,
            populated,
            rate,
            convention["absence_preamble"],
            convention["populated"],
        )
    )
    for failure in result.get("failures") or []:
        print(f"  FAIL: {failure}", file=sys.stderr)
    # Refusing an anchor run is a usage error (exit 2), not a smoke-gate failure.
    if result.get("refused"):
        return 2
    return 0 if result.get("ok") else 1


# -------------------------------------------------------------------------------- CLI


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="bench/run.py",
        description="Drive the code-gauntlet skill over a tier's golden PRs and checkpoint outcomes. Tool labels and scorer keys keep their pre-rename deep-review-* names for measurement continuity.",
    )
    parser.add_argument("--synthetic-fixture", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument(
        "--tier",
        choices=[*_TIER_SUBSET_KEY, "full"],
        help="which PR set to run (smoke=3, mini=6 paired cut, subset=15 gate, "
        "holdout=10, full=50; the other sets have tuning and held-out)",
    )
    parser.add_argument(
        "--shard",
        type=_parse_shard,
        metavar="I/K",
        help="only every Kth PR from the Ith, so K runs can review one tier side by side",
    )
    parser.add_argument(
        "--limit",
        type=int,
        metavar="N",
        help="only the first N PRs of the tuning or held-out tier, whose order keeps "
        "every language in proportion",
    )
    parser.add_argument(
        "--runs", type=int, default=1, help="number of sequential runs (own dir each)"
    )
    parser.add_argument("--fidelity", choices=["dry-run", "live"], default="dry-run")
    parser.add_argument(
        "--resume", metavar="RUN_ID", help="re-run only pending PRs of RUN_ID"
    )
    parser.add_argument(
        "--retry-failed",
        metavar="RUN_ID",
        dest="retry_failed",
        help="re-run the timeout+failed PRs of RUN_ID",
    )
    parser.add_argument(
        "--attribution",
        action="store_true",
        help="score eliminated discovery claims for stage attribution",
    )
    parser.add_argument("--timeout-mins", type=int, default=45, dest="timeout_mins")
    parser.add_argument(
        "--anchor",
        choices=list(ANCHORS),
        help="review with a comparison reviewer instead of the plugin: one bare prompt, "
        "or Claude Code's built-in /code-review, which runs at --child-effort",
    )
    parser.add_argument(
        "--tool",
        choices=["deep-review-v2", "deep-review-v3"],
        default="deep-review-v3",
        help="which deep-review pipeline to invoke/label (default: deep-review-v3)",
    )
    # Default is `inherit` for every tool (see _resolve_child_model); the flag remains
    # for experiments. None is the "not specified" sentinel so an explicit flag can be
    # told apart from the default and the manifest value can win on resume.
    parser.add_argument(
        "--child-model",
        default=None,
        dest="child_model",
        help="model for the child orchestrator session "
        "(default: inherit for every tool)",
    )
    parser.add_argument(
        "--child-effort",
        choices=get_args(validity.ChildEffort),
        default=None,
        help="reasoning effort for the child orchestrator session (default: child default)",
    )
    # Which credential the review children spend. None is the "not specified" sentinel
    # (as for --child-model) so the manifest's mode wins on resume. subscription has its
    # own prerequisites -- an OAuth token and no apiKeyHelper, see check_prereqs -- and
    # its runs are not cost-comparable with API-keyed ones; bench/REFERENCE.md has the detail.
    parser.add_argument(
        "--child-auth",
        choices=list(ledger.AUTH_MODES),
        default=None,
        dest="child_auth",
        help="credential for the review children: the metered bench/.env key (default) "
        "or the operator's Claude subscription via CLAUDE_CODE_OAUTH_TOKEN",
    )
    parser.add_argument("--score-only", metavar="RUN_ID", dest="score_only")
    parser.add_argument(
        "--surface-views",
        action="store_true",
        help="with --score-only, opt into a full paid all-surface re-score",
    )
    parser.add_argument(
        "--judge",
        metavar="MODEL",
        help="with --score-only, the epoch judge that scores (default: the headline "
        "judge; the other one is the cross-check)",
    )
    parser.add_argument(
        "--golden-epoch",
        metavar="EPOCH_ID",
        help="which bug set to run or score (default: the first set, or the set the run "
        "recorded)",
    )
    parser.add_argument("--unseal-holdout", help="one-time final-SHA unseal receipt")
    parser.add_argument(
        "--check",
        metavar="RUN_ID",
        dest="check",
        help="run the mechanical functional-smoke checker against an existing run "
        "(never invokes the judge; exit 0 = pass)",
    )
    parser.add_argument(
        "--prs",
        metavar="URL[,URL...]|mini",
        help="explicit comma-separated golden PR list; overrides --tier's subset "
        "resolution and labels the run 'custom'. Every URL must exist in shas.json. "
        "The alias 'mini' expands to the pre-registered 6-PR mini subset.",
    )
    parser.add_argument("--rule", metavar="PATH")
    parser.add_argument("--contamination", metavar="PATH")
    parser.add_argument("--measurement-window", metavar="PATH")
    parser.add_argument("--run-index", type=int)
    parser.add_argument("--arm")
    parser.add_argument("--reset-confirmed-at")
    parser.add_argument("--baseline-equivalence-receipt")
    args = parser.parse_args(argv)
    # Validate --prs against the golden set at parse time so an unknown URL is a hard
    # argparse error (exit 2), never a mid-run surprise; normalize the string to a list.
    # The documented alias ``mini`` expands to subsets.json["mini"] (still labels custom).
    if args.prs is not None:
        urls = [u.strip() for u in args.prs.split(",") if u.strip()]
        if not urls:
            parser.error("--prs was given but parsed no URLs")
        if urls == ["mini"]:
            subsets = _run_epoch(args).subsets
            urls = list(subsets["mini"])
        if urls in (["dev-slice"], ["dev-pool"]):
            try:
                urls = decision_hook("population", args=args, epoch=_run_epoch(args))
            except (ValueError, OSError) as exc:
                parser.error(str(exc))
        shas = _run_epoch(args).shas
        unknown = [u for u in urls if u not in shas]
        if unknown:
            parser.error(
                "--prs contains URL(s) not in shas.json: {}".format(", ".join(unknown))
            )
        sealed = set(urls) & set(_run_epoch(args).subsets.get("held-out", ()))
        if sealed:
            parser.error(
                "--prs cannot pick from the held-out split, which is for final "
                "comparisons: use --tier held-out, or PRs from the tuning split"
            )
        args.prs = urls
    if args.golden_epoch and not args.score_only:
        try:
            _run_epoch(args)
        except ValueError as exc:
            parser.error(str(exc))
    if args.tier:
        subsets = _run_epoch(args).subsets
        tiers = [t for t, key in _TIER_SUBSET_KEY.items() if key in subsets]
        if "held-out" not in subsets:
            tiers.append("full")
        if args.tier not in tiers:
            parser.error(
                f"--tier {args.tier} is not in this bug set, which has: {', '.join(tiers)}"
            )
    if args.shard and (args.prs or args.tier not in ("tuning", "held-out")):
        parser.error("--shard needs --tier tuning or held-out")
    if args.limit is not None and (
        args.limit < 1 or args.prs or args.tier not in ("tuning", "held-out")
    ):
        parser.error("--limit needs a positive number and --tier tuning or held-out")
    if (
        args.anchor
        and ANCHORS[args.anchor].needs_model_and_effort
        and (args.child_model in (None, "inherit") or args.child_effort is None)
    ):
        parser.error(
            f"--anchor {args.anchor} requires --child-model and --child-effort"
        )
    return args


_decision_hook = None


def decision_hook(event, **context):
    global _decision_hook
    if _decision_hook is None:
        import importlib

        importlib.import_module("bench.runner.populations").register_run_hook(globals())
    return _decision_hook(event, **context)


def main(argv=None):
    args = parse_args(argv)

    if args.synthetic_fixture:
        if not args.output_dir or args.child_auth != "subscription":
            raise ValueError(
                "synthetic fixtures require --output-dir and --child-auth subscription"
            )
        from bench.runner.description_eval import run

        return run(args)

    modes = [
        bool(args.resume),
        bool(args.retry_failed),
        bool(args.score_only),
        bool(args.check),
    ]
    if sum(modes) > 1:
        print(
            "Choose at most one of --resume / --retry-failed / --score-only / --check.",
            file=sys.stderr,
        )
        return 2

    # --score-only / --check have different prerequisites (no claude/gh invocation) and
    # are handled before the run prereq checks.
    if args.score_only:
        options = {}
        if args.golden_epoch is not None:
            options["epoch_id"] = args.golden_epoch
        if args.attribution:
            options["attribution"] = True
        if args.surface_views:
            options["surface_views"] = True
        if args.judge:
            options["judge"] = args.judge
        return _score_only(args.score_only, **options)
    if args.judge:
        print("--judge requires --score-only", file=sys.stderr)
        return 2
    if args.surface_views:
        print("--surface-views requires --score-only", file=sys.stderr)
        return 2
    if args.check:
        # --check inspects an existing run; combining it with new-run flags is always a
        # mistake (the flags would be silently ignored). Fail loud.
        #
        # The per-run knobs -- tool, child model/effort/auth -- are absent from
        # this list on purpose. They describe how a run was produced, so --check and
        # --score-only read them from the run's own manifest and never from the flags;
        # passing one is redundant rather than contradictory, and neither mode invokes
        # claude, so nothing is spent on the wrong credential. Adding them here would also
        # break `--check` for anyone who keeps the flags in a shell alias.
        if args.tier or args.prs or args.anchor or args.runs != 1 or args.attribution:
            print(
                "--check does not accept --tier / --prs / --anchor / --runs "
                "(pass only --check RUN_ID).",
                file=sys.stderr,
            )
            return 2
        return _check_only(args.check)

    if args.attribution:
        print("--attribution requires --score-only", file=sys.stderr)
        return 2

    child_auth = _child_auth_for(args)
    # Only reachable on a resume, where the run's own recorded mode wins: for a new run
    # the resolved mode IS the flag. Refusing beats silently ignoring the flag -- the
    # operator asked to charge a different credential, and one run dir can only honour
    # one (its per-PR envelope costs are summed into a single auth_mode-labelled row).
    if args.child_auth is not None and args.child_auth != child_auth:
        print(
            f"--child-auth {args.child_auth} contradicts the mode run {args.resume or args.retry_failed} recorded ({child_auth}) -- a run dir is "
            "one credential. Resume without the flag, or start a new run.",
            file=sys.stderr,
        )
        return 2

    resumed = _read_run_manifest(args.resume or args.retry_failed or "") or {}
    if resumed and resumed.get("claude_login") != _claude_login_name():
        print(
            f"this run started on Claude login {resumed.get('claude_login')}, not "
            f"{_claude_login_name()}. Resume it with the same BENCH_CLAUDE_HOME.",
            file=sys.stderr,
        )
        return 2

    try:
        prior_manifest = (
            _read_run_manifest(args.resume or args.retry_failed)
            if (args.resume or args.retry_failed)
            else None
        )
        _child_effort_for(args)
        for key in ("unseal_holdout", "contamination", "rule"):
            value = getattr(args, key) or (prior_manifest or {}).get(key)
            setattr(args, key, str(Path(value).resolve()) if value else None)
        urls = (prior_manifest or {}).get("pr_urls") or (
            _target_urls(
                args.tier,
                args.prs,
                epoch=_run_epoch(args),
                limit=args.limit,
                shard=args.shard,
            )
            if args.tier or args.prs
            else ()
        )
        decision_hook("preflight", args=args, urls=urls, epoch=_run_epoch(args))
        if args.measurement_window:
            validity.refuse_ambient_model_overrides(os.environ)
            validity.require_clean_treatment()
            args.measurement_window = str(Path(args.measurement_window).resolve())
        recorded_window = (prior_manifest or {}).get("measurement_window")
        if recorded_window and args.measurement_window != recorded_window:
            raise ValueError(
                "resume/retry requires the original --measurement-window path"
            )
        if args.measurement_window:
            window = validity.load_window(Path(args.measurement_window))
            args._window = window
            prior = prior_manifest or {}
            arm = prior.get("arm") or args.arm
            run_index = prior.get("run_index") if prior_manifest else args.run_index
            run_count = 1 if prior_manifest else max(1, args.runs)
            if (
                arm not in window.arms
                or run_index is None
                or any(
                    index not in window.planned_run_indices
                    for index in range(run_index, run_index + run_count)
                )
            ):
                raise ValueError(
                    "measurement requires a planned --run-index and explicit --arm"
                )
            model = prior.get("child_model") or _resolve_child_model(
                args.tool, args.child_model
            )
            timeout_s = prior.get("env_fingerprint", {}).get(
                "timeout_s", args.timeout_mins * 60
            )
            args._provenance = validity.run_provenance(
                child_model=model,
                child_effort=_child_effort_for(args),
                child_auth=child_auth,
                timeout_s=timeout_s,
                epoch_id=args.golden_epoch,
                window=window,
                arm=arm,
                epoch=_run_epoch(args),
            )
            urls = prior.get("pr_urls") or _target_urls(
                args.tier,
                args.prs,
                epoch=_run_epoch(args),
                limit=args.limit,
                shard=args.shard,
            )
            if not validity.same_pr_set(urls, window.pr_urls):
                raise ValueError("window requested PR matrix mismatch")
            if prior_manifest and (
                not validity.same_provenance(
                    prior_manifest.get("provenance"), args._provenance
                )
                or prior_manifest.get("window_sha256")
                != validity.file_hash(Path(args.measurement_window))
            ):
                raise ValueError("immutable run/window provenance mismatch")
            decision_hook(
                "window", args=args, window=window, prior=prior, epoch=_run_epoch(args)
            )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        subprocess.SubprocessError,
    ) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    runtime_env = dict(os.environ)
    failures = check_prereqs(
        child_auth=child_auth, env=runtime_env, gh_pr=_first_target_pr(args)
    )
    if failures:
        print(
            "bench/run.py: prerequisite checks failed (fix each and re-run):",
            file=sys.stderr,
        )
        for failure in failures:
            print("  - " + failure, file=sys.stderr)
        return 2

    with _gh_token_scope(runtime_env):
        note = _judge_key_note(ENV_PATH, _run_epoch(args).judge_pin)
        if note:
            print(note, file=sys.stderr)

        if args.resume or args.retry_failed:
            try:
                return _resume(
                    args.resume or args.retry_failed,
                    args,
                    retry=bool(args.retry_failed),
                )
            except (ValueError, OSError) as exc:
                print(str(exc), file=sys.stderr)
                return 2

        if not args.tier and not args.prs:
            print(
                "--tier or --prs is required for a new run "
                "(smoke|mini|subset|holdout|full, or an explicit --prs list / --prs mini).",
                file=sys.stderr,
            )
            return 2

        rc = 0
        for _ in range(max(1, args.runs)):
            try:
                rc = _new_run(args) or rc
            except (ValueError, OSError) as exc:
                print(str(exc), file=sys.stderr)
                return 2
            if args.run_index is not None:
                args.run_index += 1
        return rc


if __name__ == "__main__":
    sys.exit(main())
