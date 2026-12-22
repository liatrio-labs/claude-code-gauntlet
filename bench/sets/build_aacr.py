#!/usr/bin/env python3
# /// script
# dependencies = ["pyarrow"]
# ///
"""Build the second bug set, bench/sets/aacr, from its published source.

    uv run bench/sets/build_aacr.py TABLES_DIR

TABLES_DIR holds prs, defects and defect_verdicts.parquet from the revision and hashes
below. The split is a pure function of the pull requests, so nobody picks which side a
pull request lands on. Changing SEED or TUNING_SHARE makes a new set with a new id.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from bench.runner.epochs import digest  # noqa: E402

OUT = Path(__file__).resolve().parent / "aacr"
REVISION = "7c4a0c49fdcdfff02f59ab8f472684e2b76bb120"
SHA256 = {
    "prs": "2fc685900d66e0f8492103e8f44f50fb69149f9e969abd43517fc2e59bdf3899",
    "defects": "04afd2ebdd30a0ba5b5fb29b92ae406c895c269071d7ba50cdd95574cf7cbc5c",
    "defect_verdicts": "630909232b7e3d5059d27123af713ffe9db0b3f52ab2ed01a070bf14b6b4fc2f",
}
SEED = "aacr-v1"
TUNING_SHARE = 1 / 3
# GitHub no longer serves this pull request.
UNAVAILABLE = {"https://github.com/unionlabs/union/pull/3414"}
JUDGE = "gpt-6-sol-high"
CATEGORY = {
    "bug": "bug",
    "incomplete-fix": "bug",
    "behavior-regression": "bug",
    "logic": "bug",
    "build": "bug",
    "resource": "bug",
    "concurrency": "concurrency",
    "data": "data",
    "security": "security",
    "performance": "perf",
    "contract": "api",
    "compat": "api",
    "maintainability": "style",
}


@dataclass(frozen=True, slots=True)
class Item:
    url: str
    repo: str
    language: str
    bugs: int


def _rank(value: str) -> str:
    return hashlib.sha256(f"{SEED}:{value}".encode()).hexdigest()


def _tuning_repos(items: list[Item]) -> set[str]:
    """The repositories whose pull requests and bugs come closest to TUNING_SHARE."""
    repos = sorted({i.repo for i in items}, key=_rank)
    total = len(items), sum(i.bugs for i in items)

    def miss(chosen: Iterable[str]) -> float:
        picked = set(chosen)
        inside = [i for i in items if i.repo in picked]
        share = len(inside) / total[0], sum(i.bugs for i in inside) / total[1]
        return sum(abs(s - TUNING_SHARE) for s in share)

    options = [c for n in range(1, len(repos)) for c in combinations(repos, n)]
    return set(min(options, key=miss))


def _interleave(items: list[Item]) -> list[str]:
    """Order pull requests so that any first N hold each language in proportion."""
    groups: dict[str, list[Item]] = defaultdict(list)
    for item in sorted(items, key=lambda i: _rank(i.url)):
        groups[item.language].append(item)
    placed = [
        ((index + 0.5) / len(group), _rank(item.url), item.url)
        for group in groups.values()
        for index, item in enumerate(group)
    ]
    return [url for _, _, url in sorted(placed)]


def split(items: Iterable[Item]) -> dict[str, list[str]]:
    """Split by repository within each language, so no repository is on both sides."""
    items = list(items)
    tuning: set[str] = set()
    for language in {i.language for i in items}:
        tuning |= _tuning_repos([i for i in items if i.language == language])
    return {
        "tuning": _interleave([i for i in items if i.repo in tuning]),
        "held-out": _interleave([i for i in items if i.repo not in tuning]),
    }


def golden_text(defect: dict) -> str:
    return "\n\n".join(
        part.strip()
        for part in (defect["title"], defect["statement"], defect["counts_if"] or "")
        if part.strip()
    )


def _base_ref(owner: str, repo: str, number: int) -> str:
    return subprocess.run(
        ["gh", "api", f"repos/{owner}/{repo}/pulls/{number}", "--jq", ".base.ref"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout.strip()


def _write(name: str, value: object) -> None:
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, indent=1, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")


def _table(tables: Path, name: str) -> list[dict]:
    import pyarrow.parquet  # type: ignore[import-not-found]

    path = tables / f"{name}.parquet"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256[name]:
        raise ValueError(f"{path} is not the table of revision {REVISION}")
    rows: list[dict] = pyarrow.parquet.read_table(path).to_pylist()
    return rows


def main(tables: Path) -> None:
    prs = [p for p in _table(tables, "prs") if p["pr_url"] not in UNAVAILABLE]
    prs.sort(key=lambda p: p["pr_url"])
    defects = defaultdict(list)
    for defect in _table(tables, "defects"):
        defects[defect["instance_id"]].append(defect)
    found, judged = defaultdict(set), defaultdict(set)
    for row in _table(tables, "defect_verdicts"):
        if row["judge"] == JUDGE:
            judged[row["arm_id"]].add(row["instance_id"])
            if row["verdict"] == "found":
                found[row["arm_id"], row["instance_id"]].add(row["defect_id"])
    # Every published reviewer that covered the whole set. They stay unnamed because
    # these counts size the split; they are not a comparison of tools.
    reviewers = sorted((r for r in judged if judged[r] == set(defects)), key=_rank)

    golden, shas, counts = defaultdict(list), {}, {}
    for pr in prs:
        url, own = pr["pr_url"], defects[pr["instance_id"]]
        owner, repo = pr["repo"].split("/")
        slug = pr["language"].lower().replace("+", "p").replace("#", "sharp")
        comments = [
            {
                "comment": golden_text(d),
                "severity": d["severity"].capitalize(),
                "category": CATEGORY[d["kind"]],
            }
            for d in own
        ]
        golden[slug].append({"pr_title": pr["title"], "url": url, "comments": comments})
        shas[url] = {
            "owner": owner,
            "repo": repo,
            "pr_number": pr["pr_number"],
            "head_sha": pr["head_commit"],
            "base_sha": pr["merge_base"],
            "base_ref": _base_ref(owner, repo, pr["pr_number"]),
            "checkout": "commit",
        }
        core = {d["defect_id"] for d in own if CATEGORY[d["kind"]] != "style"}
        counts[url] = {
            "bugs": len(core),
            "found": [len(core & found[r, pr["instance_id"]]) for r in reviewers],
        }
    for slug, rows in golden.items():
        _write(f"golden_comments/{slug}.json", rows)
    _write("shas.json", shas)
    _write("reviewer_spread.json", counts)
    _write(
        "subsets.json",
        split(
            Item(p["pr_url"], p["repo"], p["language"], len(defects[p["instance_id"]]))
            for p in prs
        ),
    )
    data = {
        row["url"]: {
            "pr_title": row["pr_title"],
            "original_url": None,
            "source_repo": row["url"].split("/")[4],
            "golden_comments": row["comments"],
            "reviews": [],
        }
        for rows in golden.values()
        for row in rows
    }
    projects = {row["url"]: slug for slug, rows in golden.items() for row in rows}
    _write(
        "epoch.json",
        {
            "epoch_id": SEED,
            "upstream_sha": REVISION,
            "golden_sha256": digest([data, projects]),
        },
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
