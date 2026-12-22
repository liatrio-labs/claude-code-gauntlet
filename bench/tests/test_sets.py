"""The second bug set: its split, its checkout pins and what a run over it can detect."""

from collections import Counter

import pytest

from bench import run
from bench.runner.epochs import (
    SETS_ROOT,
    epoch_roots,
    included_bugs,
    load_epoch,
    read_json,
)
from bench.sets import build_aacr, detectable

SET = load_epoch("aacr-v1")
SPLITS = {name: list(urls) for name, urls in SET.subsets.items()}


def test_every_set_is_scored_by_the_same_judges_and_scorer():
    default = load_epoch()
    for epoch_id in epoch_roots():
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
        build_aacr.Item(
            url,
            "{owner}/{repo}".format(**SET.shas[url]),
            SET.project_by_pr[url],
            len(SET.scorer_input[url]["golden_comments"]),
        )
        for url in reversed(list(SET.shas))
    ]
    assert build_aacr.split(items) == SPLITS


def test_the_detectable_difference_matches_a_hand_calculation():
    # Paired differences of 2, 0, 1 and 1 bugs over four pull requests of two bugs each: the
    # ratio is 1/2, the residuals 1, -1, 0 and 0, and the error sqrt(4/3 * 2) / 8.
    spread = {
        str(i): {"bugs": 2, "found": found}
        for i, found in enumerate([[2, 0], [1, 1], [2, 1], [1, 0]])
    }
    (points,) = detectable.detectable(spread, list(spread))
    assert points == pytest.approx(100 * 2.8016 * (8 / 3) ** 0.5 / 8, rel=1e-3)


def test_the_readme_states_the_detectable_difference_and_the_known_bugs():
    spread = read_json(SETS_ROOT / "aacr/reviewer_spread.json")
    bugs = included_bugs(SET, "core", frozenset(SET.shas))
    assert sum(row["bugs"] for row in spread.values()) == len(bugs)
    readme = (SETS_ROOT / "aacr/README.md").read_text(encoding="utf-8")
    assert "\n".join(detectable.table(SETS_ROOT / "aacr")) in readme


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
