# The code review test framework

This folder answers one question: **does this reviewer find real bugs, and what does it cost?**
It runs an AI code reviewer on real pull requests whose bugs are already known, then counts which bugs the comments found.

We built it to develop Code Gauntlet, and in December 2026 it told us to [stop](../docs/findings.md).
The plugin is finished, and nobody maintains this framework either. The code, the bug sets and the recorded scores all still work.

## See a result now

The final test's data is in this folder. This prints its tables with no key, no install and no model call:

```bash
python3 bench/final_test.py
```

Add `--pr` and one of the test's pull requests to read its known bugs next to every comment each reviewer posted:

```bash
python3 bench/final_test.py --pr https://github.com/cline/cline/pull/5955
```

## How a test works

1. **Pick a bug set.** Each entry is a real change to an open-source project with a list of its known bugs.
2. **Run the reviewer.** It gets the code as it stood at the reviewed commit. What it would have posted is saved, and nothing is posted.
3. **Judge the comments.** An AI judge compares each comment with each known bug and says whether they describe the same problem.
4. **Look at the rest.** A comment that matches no known bug may still be right, so a separate step sorts those into valid extras and noise.
5. **Compare.** Reviewers are compared on the same pull requests, under the same judge.

Two judges are pinned. `gpt-6.2-sol` from OpenAI gives the main score, and `claude-opus-5-5` from Anthropic scores the same comments as a check.
Our reviewers ran on Anthropic models, so the main judge comes from another company.
Every score records its judge, and a comparison refuses scores from different judges.

The results to read are:

- **Known bugs found**, the share of the known bugs that at least one comment described.
- **Comments that match a known bug**, which is a low estimate of how many comments are right.
- **Comments per pull request**, because a reviewer can find more bugs by posting more.
- **Price and time per review**, from Claude Code's own record of each run.

## The bug sets

| Set | Changes | Known bugs | What it covers | Source and license |
| --- | --- | --- | --- | --- |
| [`268e69c-v1`](golden) | 50 | 173 | Five large projects in five languages. The set we tuned v4.0 on, and the one other products publish results for. | [Martian](https://github.com/withmartian/code-review-benchmark), MIT |
| [`aacr-v1`](sets/aacr/README.md) | 184 | 518 | 49 projects in ten languages. Its held-out part is the final test. | [quickreview-bench](https://huggingface.co/datasets/QuickchatAI/quickreview-bench) and [AACR-Bench](https://github.com/alibaba/aacr-bench), Apache 2.0 |
| [`secprbench-v1`](sets/secprbench/README.md) | 341 | 265 | Security bugs in C, C++ and Rust, with 87 repaired changes to show false alarms. | [SecPRBench](https://github.com/secprbench/secprbench), which grants no license, so you download it yourself |
| [`web-security-v1`](sets/web-security/README.md) | 110 | 95 | Security bugs in web applications, APIs and agent tools, with 28 harmless changes. | [Vibe Security Radar](https://vibesecradar.com/), MIT |

Results from different sets are never added together, because each set holds different kinds of bugs.
Each set's own page says how its bugs were chosen, how small a difference it can show, and where it is weak.
The final test did not use the two security sets.

The final test counts 289 of the 339 bugs in the held-out part. The other 50 are style problems, which we do not score.

## Keeping the test fair

A reviewer that has seen the answers scores well and tells you nothing. The framework guards against that in four ways.

- **A tuning part and a held-out part.** You may tune on the first. The second gives the final answer, and no project is in both.
- **The change as it was.** The reviewer gets the pinned commit and a `gh` command that hides later commits and comments.
- **A closed run.** On macOS each review runs in a sandbox that cannot read the answer keys, other runs or your home folder.
- **Saved evidence.** Every comment, judge decision and price is kept in a packet that cannot change, so a score can be checked later.

It is not perfect. The pull requests are public, so a model may have seen their fixes in training.

## Run a review through it

You need the `claude` and `gh` commands signed in, [`uv`](https://docs.astral.sh/uv/), and about 10 GB of free disk for copies of the projects.
Reviews and judging both cost money. Start with a few pull requests.

```bash
cp bench/.env.example bench/.env   # then add your keys
```

Put `ANTHROPIC_API_KEY` in that file for the reviews. Judging also needs `OPENAI_API_KEY` for the main judge.
A Vercel `AI_GATEWAY_API_KEY` reaches both judges and can take its place.

This runs Claude Code's built-in review on three pull requests from the tuning part:

```bash
python3 bench/run.py --tier tuning --limit 3 --anchor code-review --child-model claude-opus-5-6 --child-effort high
```

It prints a run ID. Score that run with the main judge, then print the table:

```bash
python3 bench/run.py --score-only RUN_ID
python3 bench/results.py RUN_ID
```

Give `results.py` two or more run IDs to compare them.
Leave out the three `--anchor`, `--child-model` and `--child-effort` options to run Code Gauntlet itself.

## Check or rerun the final test

You can check our numbers without running anything. [`final-test/`](final-test) holds:

- [`results.json`](final-test/results.json): for each of the 123 pull requests, its known bugs, and what each reviewer found, posted, cost and took.
- [`comments.jsonl`](final-test/comments.jsonl): all 2,672 comments, with the bugs each judge matched them to and whether each claim held up.
- Three `.patch` files: the exact code of the Code Gauntlet versions we tested, two of which were never released.

To run the test again, use Claude Code 2.1.354 if you can, because that is the version we used.
The built-in review needs no patch:

```bash
python3 bench/run.py --tier held-out --anchor code-review --child-model claude-opus-5-6 --child-effort high
```

Each Code Gauntlet version is a patch on the same commit. This sets up the rebuilt pipeline in a folder of its own:

```bash
git worktree add -b final-rebuilt ../gauntlet-rebuilt 749545c98caa07f2e1c282f50c9fd983b0dcb144
cp bench/.env ../gauntlet-rebuilt/bench/.env
git -C ../gauntlet-rebuilt apply --index "$PWD/bench/final-test/rebuilt.patch"
git -C ../gauntlet-rebuilt commit -m "test: rebuilt pipeline"
cd ../gauntlet-rebuilt
python3 bench/run.py --tier held-out --child-model claude-sonnet-5-6 --child-effort low
```

The last two options set the session that starts the review. The reviewing agents' own models and effort are fixed in the code.

| Reviewer | Patch | `--child-model` | List price, 123 reviews | Hours, one at a time |
| --- | --- | --- | --- | --- |
| Built-in review | none | `claude-opus-5-6` | about $70 | about 3 |
| Gauntlet, rebuilt | [`rebuilt.patch`](final-test/rebuilt.patch) | `claude-sonnet-5-6` | about $590 | about 16 |
| Gauntlet, one reviewer | [`one-reviewer.patch`](final-test/one-reviewer.patch) | `claude-sonnet-5-6` | about $300 | about 11 |
| Gauntlet v4.0 | [`v4.0.patch`](final-test/v4.0.patch) | `claude-sonnet-5-5` | about $430 | about 14 |

Then score each run with both judges, from the folder that ran it:

```bash
python3 bench/run.py --score-only RUN_ID
python3 bench/run.py --score-only RUN_ID --judge claude-opus-5-5
```

Then print each run's table with `python3 bench/results.py RUN_ID`, in the folder that ran it, and compare the counts with ours.
In our own scoring, judging came to roughly $0.10 a review for the main judge and $0.30 for the second.
`--limit 10` keeps any of these runs to the first 10 pull requests, and `--shard 1/4` runs a quarter of them so that four runs can go side by side.
Each shard gets its own table, so add up the bugs found and divide by 289.

A rerun will not match ours exactly. Models answer differently each time, and the names we use for the models and judges do not pin a fixed version.
Expect the shape to hold: a few points either way in bugs found, and a large gap in price.

**Use a spare machine or a virtual machine for the patched versions.** The rebuilt pipeline and v4.0 have no sandbox of their own.
Their agents run without permission prompts on other projects' code, and could read your files, your keys and the answer keys.
We ran them inside a separate sandbox on our own machine, which later became the one built into this folder.
The [limits](../docs/findings.md#limits) list the few reviews that ran before it was ready.

## Test a reviewer of your own

The built-in review is one of two comparison reviewers, which the code calls anchors.
To add yours, give it an entry in `ANCHORS` in [`runner/contracts.py`](runner/contracts.py) and one in `_STEPS` in [`runner/anchors.py`](runner/anchors.py).
The second entry holds two small functions: one builds the `claude -p` arguments, and one turns the answer into comments with a file, a line and a text.
Judging, prices, tables and comparisons then work without changes.

A reviewer that does not run through `claude -p` needs its own call in `runner/anchors.py`. We never built that.

## What is in this folder

| Path | What it is |
| --- | --- |
| [`final_test.py`](final_test.py), [`final-test/`](final-test) | The final test's tables, comments, judge decisions and tested code |
| [`run.py`](run.py) | Runs reviews and scores them |
| [`results.py`](results.py) | Compares scored runs |
| [`grade.py`](grade.py) | Grades every comment against the code, whether or not it matches a known bug |
| [`golden/`](golden), [`sets/`](sets) | The bug sets and the scripts that build them |
| [`runner/`](runner) | The code behind the commands |
| [`experiments.jsonl`](experiments.jsonl), [`report.html`](report.html) | Every recorded score, and a page that shows them |
| [`vendor/`](vendor/VENDORED.md) | Martian's scorer, which matches comments to bugs |
| [`profile_run.py`](PROFILING.md), [`runner/validate_replay.py`](VALIDATE_REPLAY.md) | Tools for studying Code Gauntlet's own pipeline |

Two longer documents were written for the people working on the plugin.
The [reference](REFERENCE.md) has every option, the login modes, the file formats and the run history.
The [measurement policy](MEASUREMENT.md) has the rules for when a result counts.
