"""The borrowed bug sets: their splits, their checkouts and what a run over one can detect."""

import subprocess
from collections import Counter

import pytest

from bench import run
from bench.runner import mirrors, pinned_gh
from bench.runner.epochs import (
    SETS_ROOT,
    epoch_roots,
    included_bugs,
    load_epoch,
    read_json,
)
from bench.sets import (
    build_aacr,
    build_secprbench,
    build_web_security,
    builder,
    detectable,
)

SET = load_epoch("aacr-v1")
SPLITS = {name: list(urls) for name, urls in SET.subsets.items()}
SECURITY = "secprbench-v1"
# Each machine builds these, so their shas.json can be missing.
BUILT = {SECURITY, build_web_security.SEED}


def test_every_set_is_scored_by_the_same_judges_and_scorer():
    default = load_epoch()
    for epoch_id, root in epoch_roots().items():
        if epoch_id in BUILT and not (root / "shas.json").is_file():
            continue
        epoch = load_epoch(epoch_id)
        assert epoch.epoch_id == epoch_id
        for field in ("scorer_tree", "evaluator_pins", "primary_profile"):
            assert getattr(epoch, field) == getattr(default, field)
    assert not set(SET.scorer_input) & set(default.scorer_input)


def test_the_split_covers_the_set_and_separates_repositories():
    assert {name: len(urls) for name, urls in SPLITS.items()} == {
        "tuning": 61,
        "held-out": 123,
    }
    assert sorted(SPLITS["tuning"] + SPLITS["held-out"]) == sorted(SET.shas)
    repos = [
        {(SET.shas[url]["owner"], SET.shas[url]["repo"]) for url in urls}
        for urls in SPLITS.values()
    ]
    assert not repos[0] & repos[1]


@pytest.mark.parametrize("split", SPLITS)
def test_any_leading_part_of_a_split_keeps_its_language_mix(split):
    urls = SPLITS[split]
    whole = Counter(SET.project_by_pr[url] for url in urls)
    assert len(whole) == 10
    for size in range(1, len(urls) + 1):
        part = Counter(SET.project_by_pr[url] for url in urls[:size])
        for language, count in whole.items():
            assert abs(part[language] - size * count / len(urls)) < 1.5


def test_the_recorded_split_is_the_one_the_builder_makes():
    items = [
        builder.Item(
            url,
            "{owner}/{repo}".format(**SET.shas[url]),
            SET.project_by_pr[url],
            len(SET.scorer_input[url]["golden_comments"]),
        )
        for url in reversed(list(SET.shas))
    ]
    assert builder.split(items, build_aacr.SEED) == SPLITS


def test_the_detectable_difference_matches_a_hand_calculation():
    # Paired differences of 2, 0, 1 and 1 bugs over four pull requests of two bugs each: the
    # ratio is 1/2, the residuals 1, -1, 0 and 0, and the error sqrt(4/3 * 2) / 8.
    spread = {
        str(i): {"bugs": 2, "found": found}
        for i, found in enumerate([[2, 0], [1, 1], [2, 1], [1, 0]])
    }
    (points,) = detectable.detectable(spread, list(spread))
    assert points == pytest.approx(100 * 2.8016 * (8 / 3) ** 0.5 / 8, rel=1e-3)


def test_false_alarms_are_measured_only_on_changes_without_a_known_bug():
    spread = {
        "bug-1": {"bugs": 1, "found": [1, 0]},
        "bug-2": {"bugs": 1, "found": [0, 0]},
        # Differences of 3 and 1 comments: a standard error of 1 on their mean.
        "clean-1": {"bugs": 0, "found": [0, 0], "comments": [3, 0]},
        "clean-2": {"bugs": 0, "found": [0, 0], "comments": [1, 0]},
    }
    rows = list(
        detectable.table({"tuning": list(spread), "held-out": list(spread)}, spread)
    )
    assert rows[-1].endswith("| 2 | 2.8 |") and rows[-1].startswith(
        "| tuning, all 4 | 2 |"
    )


def test_the_readme_states_the_detectable_difference_and_the_known_bugs():
    spread = read_json(SETS_ROOT / "aacr/reviewer_spread.json")
    bugs = included_bugs(SET, "core", frozenset(SET.shas))
    assert sum(row["bugs"] for row in spread.values()) == len(bugs)
    readme = (SETS_ROOT / "aacr/README.md").read_text(encoding="utf-8")
    assert "\n".join(detectable.table(SPLITS, spread)) in readme


def test_the_security_split_separates_projects_and_mixes_in_repaired_changes():
    subsets = read_json(SETS_ROOT / "secprbench/subsets.json")
    assert {name: len(urls) for name, urls in subsets.items()} == {
        "tuning": 114,
        "held-out": 227,
    }
    projects = [{url.split("/")[4] for url in urls} for urls in subsets.values()]
    assert len(projects[0]) + len(projects[1]) == 9 and not projects[0] & projects[1]

    items = [
        builder.Item(f"{repo}/{n}", repo, language, bugs=int(n % 4 > 0))
        for repo, language in (("a", "c"), ("b", "c"), ("d", "c"), ("w", "rust"))
        for n in range(40)
    ]
    sides = builder.split(items, "seed", by_known_bugs=True)
    # A language with one project cannot be tuned on, so its results stay unseen.
    assert {url[0] for url in sides["held-out"]} > {"w"}
    for urls in sides.values():
        for size in range(1, len(urls) + 1):
            repaired = sum(int(url.split("/")[1]) % 4 == 0 for url in urls[:size])
            assert abs(repaired - size / 4) < 1.5


def test_the_web_split_is_the_one_the_builder_makes_and_shares_no_project():
    root = SETS_ROOT / "web-security"
    cases = build_web_security.numbered(read_json(root / "cases.json"))
    items = [
        builder.Item(url, c["repo"], c["language"], len(c["bugs"]))
        for url, c in cases.items()
    ]
    subsets = read_json(root / "subsets.json")
    sides = builder.split(items, build_web_security.SEED, by_known_bugs=True)
    assert sides == subsets
    assert {name: len(urls) for name, urls in subsets.items()} == {
        "tuning": 36,
        "held-out": 74,
    }
    tuning, held_out = (
        {cases[url]["repo"].lower() for url in urls} for urls in subsets.values()
    )
    others = {
        "{owner}/{repo}".format(**pin).lower()
        for epoch in (load_epoch(), SET)
        for pin in epoch.shas.values()
    } | {
        "/".join(url.split("/")[3:5]).lower()
        for urls in read_json(SETS_ROOT / "secprbench/subsets.json").values()
        for url in urls
    }
    assert not tuning & held_out and not (tuning | held_out) & others


def test_a_web_change_is_its_own_commit_and_message(git_repo, tmp_path):
    root, git = git_repo
    git("commit", "-q", "--allow-empty", "-m", "start")
    git("commit", "-q", "--allow-empty", "-m", "Add export", "-m", "Closes #1")
    head, base = git("rev-parse", "HEAD"), git("rev-parse", "HEAD^1")
    url = "https://github.com/acme/shop/pull/900007"
    assert build_web_security.pins(str(root), {url: head}, tmp_path / "mirrors") == {
        url: {
            "owner": "acme",
            "repo": "shop",
            "pr_number": 900007,
            "head_sha": head,
            "base_sha": base,
            "base_ref": "main",
            "checkout": "built",
            "description": {"title": "Add export", "body": "Closes #1"},
        }
    }


def test_a_run_on_a_set_that_is_not_built_says_how_to_build_it(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(run, "epoch_roots", lambda: {SECURITY: tmp_path})
    with pytest.raises(SystemExit):
        run.parse_args(["--tier", "tuning", "--golden-epoch", SECURITY])
    assert f"build bug set {SECURITY} first: see {tmp_path}" in capsys.readouterr().err


def case(key, commit, kind="buggy", **fields):
    finding = {"title": f"{key} title", "message": "why", "severity": "high"}
    return {
        "project": "curl",
        "repo_url": "https://github.com/octo/widget.git",
        "case_key": key,
        "commit_sha": commit,
        "task_type": kind,
        "ground_truth": {"findings": [finding]},
        **fields,
    }


def test_a_commit_with_two_bugs_is_one_change_and_has_no_repaired_version():
    keys = {f"{commit}-{n}": commit for commit in "abcde" for n in (1, 2)} | {
        "f-1": "f"
    }
    rows = [case(key, commit) for key, commit in keys.items()]
    rows += [case(key, f"fix-{key}", "benign") for key in keys]
    found = build_secprbench.changes(rows)
    bugs = {
        c.commit: len(build_secprbench._comments(c)) for c in found if not c.repaired
    }
    assert bugs == dict.fromkeys("abcde", 2) | {"f": 1}
    (repaired,) = [c for c in found if c.repaired]
    assert repaired.commit == "f" and build_secprbench._comments(repaired) == []
    again = build_secprbench.changes(rows[::-1])
    assert [c.key for c in found] == [c.key for c in again]


def test_only_the_code_tells_a_repaired_change_from_the_original(
    git_repo, pinned, tmp_path
):
    root, git = git_repo
    head, base = pinned["head_sha"], pinned["base_sha"]
    (root / "a.py").write_text("one\nsafe\n", encoding="utf-8")
    diff = git("diff", base, "--", "a.py") + "\n"
    git("commit", "-qam", "the later fix")
    fix = git("rev-parse", "HEAD")
    row = case("k", head)
    original = build_secprbench.Change("curl", head, (row,))
    repaired = build_secprbench.Change(
        "curl", head, (row,), case("k", fix, "benign", full_diff=diff)
    )
    pins = build_secprbench.mirror_changes(
        row["repo_url"], [original, repaired], tmp_path
    )
    assert pins[0] == (head, base)
    seen = []
    for pin in pins:
        commits = dict(zip(("head_sha", "base_sha"), pin, strict=True))
        meta = {**pinned, **commits, "checkout": "built", "description": {"title": "t"}}
        assert pinned_gh.description(meta) == {"title": "t"}
        tree = tmp_path / "tree"
        mirror = mirrors.checkout(meta, tmp_path, tree)

        def show(*args, cwd=tree):
            return subprocess.run(
                ["git", *args],
                cwd=cwd,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )

        seen.append(show("log", "--all", "--format=%an %ae %aI %cn %cI %P %B").stdout)
        assert (
            (tree / "a.py")
            .read_text(encoding="utf-8")
            .endswith("two\n" if pin is pins[0] else "safe\n")
        )
        # The fix and the other version are not in reach of a reviewer who lists history.
        assert not show("for-each-ref").stdout
        held = ("--no-lazy-fetch", "cat-file", "-e")
        assert show(*held, fix).returncode and not show(*held, pin[0]).returncode
        mirrors.remove_worktree(mirror, tree)
    assert seen[0] == seen[1]


def test_shards_split_the_limited_tier_once_each():
    epoch = load_epoch(epoch_id="aacr-v1")
    first = run._target_urls("held-out", epoch=epoch, limit=40)
    shards = [
        run._target_urls("held-out", epoch=epoch, limit=40, shard=(i, 6))
        for i in range(1, 7)
    ]
    assert sorted(url for shard in shards for url in shard) == sorted(first)
    with pytest.raises(SystemExit):
        run.main(["--tier", "held-out", "--shard", "7/6"])
