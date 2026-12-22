#!/usr/bin/env python3
# /// script
# dependencies = ["pyarrow"]
# ///
"""Build the second bug set, bench/sets/aacr, from its published source.

    uv run bench/sets/build_aacr.py TABLES_DIR

TABLES_DIR holds prs, defects and defect_verdicts.parquet from the revision and hashes
below. The split is a pure function of the pull requests, so nobody picks which side a
pull request lands on. Changing SEED makes a new set with a new id.
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from bench.sets.builder import (  # noqa: E402
    Item,
    rank,
    split,
    write_golden,
    write_json,
)

OUT = Path(__file__).resolve().parent / "aacr"
REVISION = "7c4a0c49fdcdfff02f59ab8f472684e2b76bb120"
SHA256 = {
    "prs": "2fc685900d66e0f8492103e8f44f50fb69149f9e969abd43517fc2e59bdf3899",
    "defects": "04afd2ebdd30a0ba5b5fb29b92ae406c895c269071d7ba50cdd95574cf7cbc5c",
    "defect_verdicts": "630909232b7e3d5059d27123af713ffe9db0b3f52ab2ed01a070bf14b6b4fc2f",
}
SEED = "aacr-v1"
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
    reviewers = sorted(
        (r for r in judged if judged[r] == set(defects)), key=lambda r: rank(SEED, r)
    )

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
    golden_sha256 = write_golden(OUT, golden)
    write_json(OUT / "shas.json", shas)
    write_json(OUT / "reviewer_spread.json", counts)
    items = (
        Item(p["pr_url"], p["repo"], p["language"], len(defects[p["instance_id"]]))
        for p in prs
    )
    write_json(OUT / "subsets.json", split(items, SEED))
    write_json(
        OUT / "epoch.json",
        {"epoch_id": SEED, "upstream_sha": REVISION, "golden_sha256": golden_sha256},
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
