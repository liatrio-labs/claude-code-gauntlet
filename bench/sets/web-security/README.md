# The web security bug set

110 changes to 49 open-source projects, most of them web applications, APIs and agent tools. 82
of them introduced 95 known security bugs. The other 28 are security fixes with no known bug, so
they show false alarms. It covers the languages the
[first security set](../secprbench/README.md) lacks.

The cases come from [Vibe Security Radar](https://vibesecradar.com/), a Georgia Tech catalog of
published advisories traced to the AI-assisted commit that introduced each one. Its repository is
under the [MIT license](LICENSE). `cases.json` holds the whole answer key: each change's
repository and commit, and each bug's advisory number, severity and description. The descriptions
are the catalog's own words: its account of the cause, then what each file added. Seven use its
summary of the advisory, because the account was research notes. The severity is GitHub's.

`cases.json` holds no project code. Fetch that on each machine that runs or scores the set, in a
few seconds:

```bash
python3 bench/sets/build_web_security.py
python3 bench/run.py --golden-epoch web-security-v1 --tier tuning --limit N
```

## How the cases were chosen

The catalog lists 310 findings at the revision in `epoch.json`. These rules were applied before
any review was run on the set:

1. The catalog says the commit introduced the flaw. Cases where it changed an older flaw,
   widened one or fixed one incompletely are out.
2. One commit introduced it, and it still downloads from the project with its fix.
3. The change has a parent and at most 5,000 changed lines, and touches the files the
   catalog names.
4. The flaw is in TypeScript, JavaScript, Python, Go, PHP, Ruby, Java or C#.
5. The project is in no other bug set here.
6. A model from another family than this pipeline's reviewers read the change, its parent and
   its fix, and agreed that the change introduced the flaw and that a reviewer could see it.

125 bugs reached the last check and 96 passed. It rejected 12 because the parent already had the
flaw, 5 because the code was not a flaw as described, 2 because the change did not hold it, and
10 because the files at hand could not settle it. One more was dropped because the flaw is in C.

In 69 of the 95, the fix removes a line the change added. That is a check on the code alone.

## What a reviewer sees

- Every change is a real commit on its real parent, with its own commit message as the pull
  request's title and description.
- Each project's changes sit in one mirror with no refs, so `git log` from a change, or of
  every branch, shows neither the fix nor another change.
- The pull request numbers start at 900001 and are not the projects' own.

A fix is used as a change without a known bug only when the catalog does not name it as the
source of another flaw. There is one for every three vulnerable changes in each language.

## Split

The split was fixed before any run, by hash and not by hand. No project is on both sides.
Tune on `--tier tuning` and read a final result on `--tier held-out`.

| Side | Changes | Vulnerable | Known bugs | Projects | Languages |
| --- | --- | --- | --- | --- | --- |
| tuning | 36 | 28 | 30 | 12 | TypeScript 16, Python 13, JavaScript 3, Go 2, C# 1, PHP 1 |
| held-out | 74 | 54 | 65 | 37 | TypeScript 31, Python 26, JavaScript 5, PHP 4, Go 3, Ruby 3, C# 2 |

The bugs are missing or bypassed authentication and authorization, command, code, template and
SQL injection, cross-site scripting, server-side request forgery, path traversal, open redirects,
exposed secrets, weak validation and resource exhaustion.

## What a run can detect

About 18 points of known bugs found on the held-out side, and about 25 on the tuning side, for a
typical pair of designs run once each. The hardest pair needs 22 and 31. This is the smallest
difference that would show at 95% confidence four times in five.

**These are estimates.** Nobody has published reviews of these changes. They assume that two
designs differ here as the reviewers of the first security set do: each figure is the average
over 200 random draws of as many vulnerable changes from that set, 54 and 28, put through
[`detectable.py`](../detectable.py). Replace them once two designs have run here.

The tuning side alone is too small to accept or reject a change. Read it together with the first
set's tuning side, one table for each.

## Limits

- The catalog ties every vulnerable change to an AI coding tool. Bugs people write alone may differ.
- OpenClaw holds 13 of the 36 tuning changes, and openssl_encrypt 13 of the 74 held-out ones.
- Java has no case, and Go, PHP, Ruby and C# have too few to read alone.
- The fixes often say in their title that they fix a vulnerability. Ordinary changes may draw
  more or fewer false alarms.
- A change without a known bug can have a real one that nobody recorded. Read or grade the
  comments on it before calling them wrong.
- The advisories are public and date from May 2025 to September 2026, so a current model may
  have seen them. Compare designs on the same model.
- The isolation stops a reviewer from meeting the answer, not from hunting for it. One that
  fetches from GitHub can still find the fix. For the 28 vulnerable changes whose fix is also in
  the set, one that lists every object in the mirror can too.
- `git blame` and `git log` show nothing before the parent commit.
- Graphify has two files whose names differ only in case, so on a Mac its checkout shows one test
  fixture as modified.

## Sources not used

- [Konvu's vuln-to-pr](https://github.com/KonvuInc/ci-security-review-bench) (MIT) fits well, with
  107 vulnerable pull requests and 214 audited harmless ones in web projects. Only 5 and 20 of
  them are public.
- [sast-benchmark](https://github.com/anshumanbh/openclaw-advisory-benchmark) (MIT) traces 61
  advisories to their commits, but 32 are in OpenClaw, which this set already has, and 20 in
  blockchain code. Its 9 Ghost cases could be added later.
- [VCC-Eval](https://github.com/tuhh-softsec/VCC-Eval-A-Manually-Curated-Dataset-of-Vulnerability-Introducing-Commits-in-Java)
  covers Java only and older vulnerabilities, and its repository names no license.
- [Vulnerability Localization Benchmark](https://github.com/cisco-foundation-ai/vulnerability-localization-benchmark),
  MoreFixes and CVEfixes record the fix, not the change that introduced the flaw. Deriving one
  from the other by `git blame` is unreliable: a
  [2026 study](https://doi.org/10.4230/LIPIcs.ESEM.2026.46) found 79% of 168 such labels wrong.
- PRWeaver spreads each planted attack over several pull requests.
- The first set's README covers VeilPRBench and SEVRA-Bench.
