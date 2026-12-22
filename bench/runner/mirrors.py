"""Bare-mirror + worktree lifecycle with a SHA input-drift guard.

Each golden PR is reviewed from a `git worktree` checked out of a cached bare
mirror of its repo. Before the worktree is created, the pinned head/base SHAs
(from `golden/shas.json`) are re-verified against the mirror's live pull ref so a
force-push or rebase upstream can never be scored silently — it is flagged as
input drift instead.

Stdlib-only. Every git call goes through ``subprocess.run`` with
an argument list — never ``shell=True``.
"""

import hashlib
import re
import shutil
import subprocess
from pathlib import Path

from bench.runner.contracts import is_pinned

__all__ = [
    "DriftError",
    "built_mirror",
    "checkout",
    "ensure_mirror",
    "ensure_pinned",
    "make_worktree",
    "remove_worktree",
]


class DriftError(Exception):
    """A mirror's live pull ref no longer matches the pinned head/base SHAs."""


def _git(args, check=True):
    """Run ``git <args>`` capturing output. Raises CalledProcessError if check."""
    result = subprocess.run(
        ["git", *args], capture_output=True, text=True, encoding="utf-8"
    )
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode, ["git", *args], result.stdout, result.stderr
        )
    return result


def _mirror_dirname(clone_url):
    """A deterministic, filesystem-safe directory name for a clone URL.

    A readable slug (the repo tail) plus a short hash of the full URL, so two
    URLs that share a tail never collide onto the same cached mirror.
    """
    normalized = clone_url.rstrip("/")
    if normalized.endswith(".git"):
        normalized = normalized[:-4]
    tail = normalized.rstrip("/").rsplit("/", 1)[-1]
    tail = re.sub(r"[^0-9A-Za-z._-]+", "-", tail).strip("-") or "repo"
    digest = hashlib.sha256(clone_url.encode("utf-8")).hexdigest()[:12]
    return f"{tail}-{digest}.git"


def _mirror_is_usable(mirror):
    """True when ``mirror`` is a bare repo that has at least one ref.

    An interrupted ``git clone --mirror`` (or a poisoned CI cache entry) can
    leave a directory that ``Path.exists()`` accepts but that cannot serve
    worktrees. Those must be torn down and re-cloned. We check ``show-ref``
    rather than ``rev-parse HEAD`` because a complete mirror can still have an
    unresolved symbolic HEAD (e.g. default-branch name mismatch).
    """
    mirror = Path(mirror)
    if not mirror.is_dir():
        return False
    bare = _git(["-C", str(mirror), "rev-parse", "--is-bare-repository"], check=False)
    if bare.returncode != 0 or bare.stdout.strip() != "true":
        return False
    refs = _git(["-C", str(mirror), "show-ref"], check=False)
    return refs.returncode == 0 and bool(refs.stdout.strip())


def ensure_mirror(clone_url, mirrors_dir, refresh=False):
    """Return the path to a cached bare mirror of ``clone_url``.

    Created with ``git clone --mirror`` on first use (this downloads the repo).
    If the mirror already exists and is usable the network is not touched unless
    ``refresh=True``, which runs ``git remote update`` to pull new refs.
    Incomplete or corrupt mirror directories are removed and re-cloned.
    """
    clone_url = str(clone_url)
    mirror = Path(mirrors_dir) / _mirror_dirname(clone_url)
    if mirror.exists():
        if not _mirror_is_usable(mirror):
            shutil.rmtree(mirror)
        else:
            if refresh:
                _git(["-C", str(mirror), "remote", "update"])
            return mirror
    Path(mirrors_dir).mkdir(parents=True, exist_ok=True)
    _git(["clone", "--mirror", clone_url, str(mirror)])
    return mirror


def ensure_pinned(clone_url, mirrors_dir, *commits):
    """Return a bare repository that holds ``commits`` and their history.

    For a pull request pinned to a commit its author has since pushed past, where the
    pull ref no longer names the reviewed code. File contents arrive as they are read,
    because the repositories behind these pull requests are too large to mirror whole.
    """
    clone_url = str(clone_url)
    mirror = Path(mirrors_dir) / f"pinned-{_mirror_dirname(clone_url)}"
    at = ["-C", str(mirror)]
    # Both are no-ops on a complete repository and repair one whose setup was cut short.
    mirror.mkdir(parents=True, exist_ok=True)
    _git([*at, "init", "--bare", "--quiet"])
    _git([*at, "config", "remote.origin.url", clone_url])
    missing = [
        sha
        for sha in commits
        if _git([*at, "show-ref", "--verify", f"refs/pinned/{sha}"], False).returncode
    ]
    if missing:
        refs = [f"{sha}:refs/pinned/{sha}" for sha in missing]
        _git(
            [
                *at,
                "fetch",
                "--quiet",
                "--no-tags",
                "--filter=blob:none",
                "origin",
                *refs,
            ]
        )
    return mirror


def built_mirror(clone_url, mirrors_dir):
    """The bare repository a bug set's builder keeps its changes in."""
    return Path(mirrors_dir) / f"built-{_mirror_dirname(str(clone_url))}"


def make_worktree(mirror, head_sha, base_sha, base_ref, dest, pr_number):
    """Add a detached worktree at ``head_sha``, guarding against input drift.

    Verifies ``refs/pull/{pr_number}/head == head_sha`` and
    ``merge-base(head_sha, base_ref) == base_sha`` against the mirror; either
    mismatch raises :class:`DriftError` naming the PR and no worktree is created.
    ``pr_number`` is None for a pinned commit, which has no pull ref to compare.
    """
    mirror = Path(mirror)
    dest = Path(dest)
    if pr_number is not None:
        pull_ref = f"refs/pull/{pr_number}/head"
        actual_head = _git(["-C", str(mirror), "rev-parse", pull_ref]).stdout.strip()
        if actual_head != head_sha:
            raise DriftError(
                f"PR #{pr_number}: {pull_ref} is now {actual_head}, expected pinned "
                f"head {head_sha} -- input drift, refusing to score."
            )

    actual_base = _git(
        ["-C", str(mirror), "merge-base", head_sha, base_ref]
    ).stdout.strip()
    if actual_base != base_sha:
        raise DriftError(
            f"PR #{pr_number}: merge-base({head_sha}, {base_ref}) is now "
            f"{actual_base}, expected pinned base {base_sha} -- input drift, "
            f"refusing to score."
        )

    if dest.exists():
        # Leftover from an unclean stop (SIGKILL/OOM before the removal ran):
        # `git worktree add` would fail on the existing path, turning every
        # --resume/--retry-failed into a mirror_error. Self-heal: force-remove a
        # registered worktree, rmtree an unregistered leftover, prune stale admin.
        _git(
            ["-C", str(mirror), "worktree", "remove", "--force", str(dest)],
            check=False,
        )
        if dest.exists():
            shutil.rmtree(dest)
        _git(["-C", str(mirror), "worktree", "prune"], check=False)

    _git(["-C", str(mirror), "worktree", "add", "--detach", str(dest), head_sha])
    return dest


def checkout(meta, mirrors_dir, dest, mirror=None):
    """Check out the reviewed commit of one ``shas.json`` entry; return its mirror."""
    clone_url = "https://github.com/{owner}/{repo}.git".format(**meta)
    head, base = meta["head_sha"], meta["base_sha"]
    if is_pinned(meta):
        if meta["checkout"] == "built":
            mirror = built_mirror(clone_url, mirrors_dir)
            if not mirror.is_dir():
                raise FileNotFoundError(f"{mirror} is missing: build the bug set again")
        else:
            mirror = ensure_pinned(clone_url, mirrors_dir, head, base)
        make_worktree(mirror, head, base, base, dest, pr_number=None)
    else:
        mirror = mirror or ensure_mirror(clone_url, mirrors_dir)
        make_worktree(
            mirror, head, base, meta["base_ref"], dest, pr_number=meta["pr_number"]
        )
    return mirror


def remove_worktree(mirror, dest):
    """Remove a worktree with ``--force``; tolerant of an already-absent one."""
    mirror = Path(mirror)
    dest = Path(dest)
    result = _git(
        ["-C", str(mirror), "worktree", "remove", "--force", str(dest)], check=False
    )
    if result.returncode == 0:
        return
    # Already gone (e.g. a second remove, or a manually deleted dir): prune the
    # stale admin entry and swallow the error only when the path is truly absent.
    _git(["-C", str(mirror), "worktree", "prune"], check=False)
    if dest.exists():
        raise subprocess.CalledProcessError(
            result.returncode,
            ["git", "-C", str(mirror), "worktree", "remove", "--force", str(dest)],
            result.stdout,
            result.stderr,
        )
