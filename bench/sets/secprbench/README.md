# The security bug set

341 changes to nine open-source projects. 254 of them introduced 265 known security bugs. The
other 87 are repaired versions of such changes and have no known bug, so they show false alarms.

The cases come from [SecPRBench](https://github.com/secprbench/secprbench)
([paper](https://arxiv.org/abs/2610.33509)). It traced each vulnerability to the commit that
introduced it. Its authors confirmed 215 of the 265 by running an exploit, 2 with a regression
test and 48 by hand. In 254 of the 265, the code the answer key quotes includes a line the change
added.

**SecPRBench grants no license for its data, so none of it is stored here.** This folder holds
only the split and a digest of the answer key. Build the rest on each machine that runs or
scores the set, in about a minute:

```bash
python3 bench/sets/build_secprbench.py
python3 bench/run.py --golden-epoch secprbench-v1 --tier tuning --limit N
```

[`build_secprbench.py`](../build_secprbench.py) pins the source revision and file hashes, and
fails if the answer key or the split differs from the one recorded here. Git ignores everything
it adds to this folder. Do not commit or publish it. `case_key` in the
downloaded `secprbench.jsonl` names each case's public advisory or bug report.

## What a reviewer sees

- A vulnerable change is the real commit on its real parent.
- A repaired change is the same change on the same parent without the flaw, as a commit the
  builder makes. It has the same title, description, author and date as the original, so only
  the code tells them apart.
- Each project's changes sit in a mirror that holds them and their parents, with no refs and no
  later history, so listing the history does not show the fix.
- The pull request numbers start at 900001 and do not exist on GitHub.

Nine commits introduced more than one of the bugs. Each is one change with all of its bugs, and
has no repaired version, because each published one fixes only one bug.

## Split

The split was fixed before any run, by hash and not by hand. No project is on both sides.
Tune on `--tier tuning` and read a final result on `--tier held-out`.

| Project | Language | Side | Vulnerable changes | Known bugs | Repaired changes |
| --- | --- | --- | --- | --- | --- |
| Firefox | C++ | tuning | 26 | 27 | 9 |
| FreeType | C | tuning | 14 | 15 | 5 |
| OpenSSL | C | tuning | 29 | 29 | 10 |
| Redis | C | tuning | 16 | 16 | 5 |
| curl | C | held-out | 26 | 26 | 9 |
| FFmpeg | C | held-out | 56 | 61 | 19 |
| SQLite | C | held-out | 32 | 33 | 11 |
| V8 | C++ | held-out | 41 | 44 | 14 |
| Wasmtime | Rust | held-out | 14 | 14 | 5 |

Each side is ordered so that `--limit N` keeps about the same mix of languages and of
vulnerable and repaired changes. There is one repaired change for every three vulnerable ones,
to spend most reviews on finding bugs.

The bugs are integer overflows, reads and writes out of bounds, use after free, null
dereferences, data races, type confusion, failed assertions, certificate and signature checks,
leaked or reused credentials, resource exhaustion and other logic errors.

## What a run can detect

The smallest difference that two designs, each run once over the same changes, would show at
95% confidence four times in five. It is computed from the published results of seven other
reviewers on these changes, in every pairing. The last column is the difference in the mean
number of comments on a repaired change.

| Pull requests | Known bugs | Typical pair | Hardest pair | Changes without a known bug | Typical pair, comments on each |
| --- | --- | --- | --- | --- | --- |
| held-out, first 40 | 34 | 22 points | 26 points | 11 | 2.3 |
| held-out, first 80 | 64 | 16 points | 19 points | 21 | 1.5 |
| held-out, first 160 | 126 | 12 points | 13 points | 41 | 0.9 |
| held-out, all 227 | 178 | 10 points | 11 points | 58 | 0.7 |
| tuning, all 114 | 87 | 14 points | 17 points | 29 | 0.9 |

The builder prints this table. The last column counts those reviewers' security findings. A
general reviewer comments more, so its false alarms vary more.

## Limits

- The isolation stops a reviewer from meeting the answer, not from hunting for it. One that fetches
  from GitHub, or searches the mirror's unnamed objects, can still find the fix.
- The languages are C, C++ and Rust. The set says nothing about web applications: it has almost
  no injection, cross-site scripting or missing authorization. The other two bug sets have 24
  security bugs between them, 20 of them in other languages, which is too few to tune on.
- The fixes are public and date from January 2025 to June 2026, so a current model may have seen
  them. Compare designs on the same model, and do not read a score as performance on new code.
- A repaired change can have another real bug that nobody recorded. Read or grade the comments
  on it before calling them wrong.
- A Firefox checkout is about 4 GB and took 3 to 5 minutes on a laptop. The other projects took
  under 15 seconds.
- `git blame` and `git log` show nothing before the parent commit.
- Published results used SecPRBench's own judge and prompt. Do not compare them with scores here.

## Sources not used

- [VeilPRBench](https://github.com/XinhaoS0101/VeliPRBench) (MIT) has 192 small planted flaws in C,
  Python and JavaScript. They cover 29 issues with many near-copies: its 135 harmless changes hold
  108 distinct diffs. It has no written answer key, only a weakness number. Its descriptions often
  announce the planted code ("keep empty-password compatibility for ACL users that already have
  passwords") or say the change is a harmless sample.
- [SEVRA-Bench](https://huggingface.co/datasets/RedAI4Code/SEVRA) (MIT) undoes old security fixes
  behind misleading descriptions. Its 148 vulnerabilities cover web languages, but 59 of the 60
  with a CVE number date from 2021 or earlier, and a removed check is easier to see than one that was never written.
- VICBench has 100 Python, Java and C++ cases. Its download page did not exist on 2026-12-22.
