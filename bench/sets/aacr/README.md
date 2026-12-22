# The second bug set

184 pull requests from 49 open-source repositories in ten languages, with 518 known bugs.
26 of the pull requests have no known bugs, so every comment on them counts as unmatched.

The answer key is the `defects` table of
[quickreview-bench](https://huggingface.co/datasets/QuickchatAI/quickreview-bench), written
for the pull requests that [AACR-Bench](https://github.com/alibaba/aacr-bench) selected. Both
are Apache-2.0; see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). Rebuild the folder with
[`build_aacr.py`](../build_aacr.py), which pins the source revision and file hashes.

The set shares its judges, scorer and profiles with the first one, but its results are always
reported separately. The two hold different bugs, so a pooled number would describe neither.

## Split

The split was fixed before any run, by hash and not by hand. No repository is on both sides.
Tune on `--tier tuning` and read a final result on `--tier held-out`.

| Language | Tuning PRs | Tuning bugs | Held-out PRs | Held-out bugs |
| --- | --- | --- | --- | --- |
| C | 7 | 17 | 12 | 40 |
| C++ | 11 | 28 | 20 | 49 |
| C# | 3 | 2 | 7 | 4 |
| Go | 7 | 30 | 15 | 50 |
| Java | 8 | 25 | 17 | 37 |
| JavaScript | 3 | 10 | 7 | 23 |
| PHP | 4 | 4 | 7 | 6 |
| Python | 7 | 21 | 12 | 44 |
| Rust | 2 | 5 | 6 | 9 |
| TypeScript | 9 | 37 | 20 | 77 |
| Total | 61 | 179 | 123 | 339 |

Each side is ordered so that `--limit N` keeps about the same mix of languages.

## What a run can detect

The smallest difference in known bugs found that two designs, each run once over the same
pull requests, would show at 95% confidence four times in five. The bug counts leave out
style, which the core profile does not score.

| Pull requests | Known bugs | Typical pair | Hardest pair |
| --- | --- | --- | --- |
| held-out, first 40 | 84 | 16 points | 26 points |
| held-out, first 80 | 193 | 11 points | 19 points |
| held-out, all 123 | 289 | 9 points | 15 points |
| tuning, all 61 | 158 | 12 points | 17 points |

[`detectable.py`](../detectable.py) computes this from how much 18 published reviewers
varied on the same pull requests. Two designs that share most of their code should vary less
than two unrelated reviewers do, so the first comparison run on this set should replace this
estimate with its own.

## Limits

- The bugs were found by reviewers and confirmed by models. A reviewer can find a real bug
  that is missing here, which is why comments are also graded on their own.
- The pull requests are public and older than current models, which may have seen their fixes.
- On 2026-12-22, 172 of the 184 pull requests had moved past the reviewed commit. The harness checks
  out the pinned commit and gives the reviewer a `gh` that answers only for that commit, with
  the title and description as they stood an hour after the commit or the opening, whichever was later.
  Only `gh` is replaced. A reviewer that fetches from GitHub another way can still see later
  commits and comments.
