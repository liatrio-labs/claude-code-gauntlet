# Code Gauntlet

[![CI](https://github.com/liatrio-labs/claude-code-gauntlet/actions/workflows/ci.yml/badge.svg)](https://github.com/liatrio-labs/claude-code-gauntlet/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

![Code Gauntlet: adversarial code review for Claude Code. Seven specialist reviewers; verify, validate, challenge; findings that hold up.](docs/assets/code-gauntlet-banner.jpg)

**This project is finished.** Code Gauntlet was a Claude Code plugin that reviewed pull requests with a team of specialist agents.
In December 2026 we tested it against the review that is built into Claude Code.
The built-in review found as many known bugs, in about a seventh of the time and for about a ninth of the price.
So we stopped, and we now use the built-in review.

The repository stays up for two reasons: [what we learned](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/docs/findings.md), and the [test framework](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md) that told us to stop.

![Known bugs found, list price and time per review. Built-in review on Opus 5.6: 91%, $0.56, 1.1 minutes. Code Gauntlet rebuilt for the 5.6 models: 88%, $4.82, 7.5 minutes. Code Gauntlet v4.0: 79%, $3.53, about 6 minutes.](docs/assets/final-result.png)

## What to use instead

Use Claude Code's own `/code-review`. This is the setup we tested, on Opus 5.6 at high effort:

```bash
claude --model claude-opus-5-6 "/code-review high 42"
```

The `42` is a pull request number. Leave it out to review your current changes.
Inside a session, pick the model with `/model` first, because the review runs on your session's model.
Add `--comment` to post the findings on the pull request.

It differs from Code Gauntlet in a few ways.
It reports up to 10 findings by default, saves no report file, and posts one note on GitLab instead of separate comments.

## What we learned

We ran four reviewers on 123 public pull requests with 289 known bugs.
None of our versions had been tuned on those pull requests.

- The built-in review and our rebuilt pipeline are tied. The gap is 2.8 points, and its 95% range runs from 2.1 behind to 8.2 ahead.
- Both found all 50 high-severity bugs.
- Rebuilding the pipeline for the 5.6 models did help. It found 9.7 points more than our released version.
- Changing only the model names did not. On a smaller test the price more than doubled, and the bug count went from 50 to 52 of 66.
- In samples we checked, our later stages caught far fewer false claims on the 5.6 models. They were still about 41% of the price.

We have not shown why one model in one pass did as well.
The built-in review ran on Opus 5.6 and most of our agents ran on Sonnet 5.6, so the model and the design are mixed together.
AI judges scored everything, and nobody checked the 289 bugs by hand.

The [findings](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/docs/findings.md) have the full tables, the history, a comparison with 28 products, and the limits.

## The test framework

Most of the lasting work here is in [`bench/`](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md).
It runs a reviewer on real pull requests with known bugs, then has a fixed AI judge decide which bugs the comments found.
You can use it on a reviewer of your own.

| Part | What it gives you |
| --- | --- |
| [Four bug sets](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md#the-bug-sets) | 685 changes with 1,051 known bugs, including two security sets |
| [Two judges](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md#how-a-test-works) | One from OpenAI and one from Anthropic, scored separately so neither maker grades its own work alone |
| [A sealed run](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md#keeping-the-test-fair) | Each review sees the code as it was, without the fix, later comments or your own settings |
| [Tuning and held-out parts](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md#keeping-the-test-fair) | Pull requests you may tune on, kept apart from the ones that decide |
| [The final test's data](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md#check-or-rerun-the-final-test) | Every comment, judge decision, price and time behind the chart above, and the code of the two unreleased versions |

This prints the final test's tables from the committed data, with no key and no install:

```bash
python3 bench/final_test.py
```

The [framework guide](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md) explains how it works, how to run a review through it, and how to rerun the final test.

## How the plugin worked

Seven specialist agents read the change in parallel, and an eighth read the code none of them had pointed at.
Every finding then had to pass a source check, a skeptical validator and a blind challenger before it could be posted.

![Code Gauntlet pipeline overview: seven specialist reviewers and a gap hunter feed merge, verify, validate, filter, admission, blind challenge and grouping, then the report and delivery](docs/assets/pipeline-overview-light.svg)

The plugin still installs and runs, but it is no longer maintained.
The [plugin guide](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/docs/plugin.md) covers installing it, what it runs and sends, and its own benchmark results.
To remove it, run `claude plugin uninstall code-gauntlet@code-gauntlet`.

## Where things are

- [docs/findings.md](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/docs/findings.md) has the results, the history and the limits.
- [bench/](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md) is the test framework, with its bug sets and recorded scores.
- [docs/plugin.md](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/docs/plugin.md) is the user guide for the plugin.
- [docs/how-it-works.md](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/docs/how-it-works.md) walks through the pipeline stage by stage.
- [docs/research](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/docs/research/README.md) holds the research behind the design, mostly from before the first tests.
- [CONTRIBUTING.md](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/CONTRIBUTING.md) explains how to build and test the code if you fork it.

You are welcome to fork it and reuse any of it under the license. Nobody is working on new issues or pull requests.

## License

[Apache 2.0](LICENSE). The bug sets keep their own licenses, which are listed in the [framework guide](https://github.com/liatrio-labs/claude-code-gauntlet/blob/v4.5.2/bench/README.md#the-bug-sets).
