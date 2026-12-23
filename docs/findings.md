# What we found

December 2026. We rebuilt Code Gauntlet for the Claude 5.6 models, and it got better.
Claude Code's built-in review got just as good, in about a seventh of the time and for about a ninth of the price.
That ended the project.

![Two routes from a pull request to comments. Code Gauntlet: seven specialists, then verify, validate, group and challenge, 88% of bugs for $4.82. Built-in review: one model in one pass, 91% of bugs for $0.56.](assets/two-routes.png)

## The final test

We ran four reviewers on 123 public pull requests with 289 known bugs.
No version of Code Gauntlet had been tuned on them. Each reviewer read each pull request once.

- **Built-in review** is Claude Code's `/code-review` at high effort on Opus 5.6.
- **Gauntlet, rebuilt** is the full pipeline changed for the 5.6 models. It was never released.
- **Gauntlet, one reviewer** is a slimmer variant with one general reviewer in place of the specialists. It was never released.
- **Gauntlet v4.0** is the version released in November 2026, on the 5.5 models. The run used patch release 4.1.5.

| Reviewer | Known bugs found | 95% range | Found, second judge | List price per review | Median minutes | Comments per PR | False claims |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Built-in review | 91.0% (263) | 86.6 to 95.3 | 264 | $0.56 | 1.1 | 6.5 | 9 of 803 |
| Gauntlet, rebuilt | 88.2% (255) | 84.7 to 91.6 | 260 | $4.82 | 7.5 | 6.5 | 2 of 803 |
| Gauntlet, one reviewer | 82.0% (237) | 75.3 to 87.9 | 239 | $2.47 | 5.0 | 4.8 | 2 of 594 |
| Gauntlet v4.0 | 78.5% (227) | 73.6 to 82.9 | 228 | $3.53 | 6.1 | 3.8 | 8 of 472 |

The main judge, `gpt-6.2-sol`, decided which bugs were found. The second judge, `claude-opus-5-5`, scored the same comments as a check.
Prices are what the models would cost at list price.
A false claim is a comment that both judges, reading the full repository, found untrue in whole or in part.
Times depend on how busy the service was, so read them as approximate.

![Known bugs found, list price and time per review, as in the table above.](assets/final-result.png)

### What is a tie and what is not

| Comparison | Difference | 95% range |
| --- | --- | --- |
| Built-in review minus Gauntlet, rebuilt | +2.8 | -2.1 to +8.2 |
| Built-in review minus Gauntlet, one reviewer | +9.0 | +3.7 to +14.6 |
| Built-in review minus Gauntlet v4.0 | +12.5 | +5.9 to +19.1 |
| Gauntlet, rebuilt minus Gauntlet, one reviewer | +6.2 | +0.4 to +12.2 |
| Gauntlet, rebuilt minus Gauntlet v4.0 | +9.7 | +4.6 to +14.9 |
| Gauntlet, one reviewer minus Gauntlet v4.0 | +3.5 | -4.5 to +10.5 |

A range that includes zero means the difference could be luck.
The built-in review and the rebuilt pipeline are therefore tied.
Both beat v4.0, and those gains are larger than chance explains.

### False claims

| Reviewer | Comments | Matched no known bug | Flagged by the main judge | Also flagged by the second |
| --- | --- | --- | --- | --- |
| Built-in review | 803 | 540 | 121 | 9 |
| Gauntlet, rebuilt | 803 | 534 | 46 | 2 |
| Gauntlet, one reviewer | 594 | 361 | 21 | 2 |
| Gauntlet v4.0 | 472 | 248 | 55 | 8 |

The main judge read every comment that matched no known bug, with the full repository open.
The second judge then read the ones it flagged. We count a comment as a false claim only when both agree.

By that count the rebuilt pipeline made fewer false claims than the built-in review, 2 against 9, which is too few to be sure of.
The main judge alone flagged many more, and there the gap is wider: 46 against 121, from the same number of comments.
Most were comments it called partly wrong, and the second judge usually disagreed.
So the rebuilt pipeline looks more careful about details, but the judges do not agree on how much.

### Which bugs were found

| Group | Known bugs | Built-in review | Gauntlet, rebuilt | Gauntlet, one reviewer | Gauntlet v4.0 |
| --- | --- | --- | --- | --- | --- |
| High severity | 50 | 50 | 50 | 47 | 49 |
| Medium severity | 98 | 96 | 90 | 83 | 77 |
| Low severity | 141 | 117 | 115 | 107 | 101 |
| Also found without a reviewer | 203 | 192 | 186 | 172 | 169 |

Both leaders found all 50 high-severity bugs. Most of the difference between reviewers is in medium and low.
The built-in review and the rebuilt pipeline both found 239 of the bugs.
The built-in review alone found 24, the rebuilt pipeline alone found 16, and both missed 10.

Some of the known bugs were first raised by AI reviewers, including an earlier Claude Code review.
The last row counts only the 203 that were also found another way, and the order is the same.

You can [check these tables or rerun the test](../bench/README.md#check-or-rerun-the-final-test) from the data and code in this repository.

## Changing the model names was not enough

Our first try kept the released design and pointed it at the 5.6 models.
On 15 pull requests with 66 known bugs, the price more than doubled and the bug count barely moved.

| Measure | On the 5.5 models | On the 5.6 models |
| --- | --- | --- |
| List price per review | $5.61 | $12.08 |
| Comments per PR | 9.3 | 14.1 |
| Known bugs found, of 66 | 50 | 52 |

The bug counts come from the same judge as the final test, averaged over three rounds on the 5.5 models and one on 5.6.
An older judge, used when the [change was first tried](https://github.com/liatrio-labs/claude-code-gauntlet/pull/616), counted 52 and 50 instead.
Either way, one round is too few to tell the two apart.

The likely cause is our own prompt.
It told every reviewer to report everything it found and let the later checks sort it out.
The 5.5 models held back anyway. The 5.6 models did what they were told, and each extra finding then went through every check.

The rebuilt pipeline groups duplicates before the challenge round and sets the effort for each agent.
That version is the one that found 88%.

## Why the extra stages stopped paying off

This part is our reading, and the data does not prove it.

We built the pipeline for older models. They needed rounds of validation and challenge to keep bad findings off a pull request.
A newer model may get there by looking once, with fewer tokens.

The checks did have less to do.
We checked samples of the findings they held back and estimated the totals from those.
On v4.0 they had caught about 40 false claims in 51 reviews, and on the rebuilt pipeline about 6 in 63.
They were still about 41% of the rebuilt pipeline's price.
They also held back real bugs. On 45 pull requests, known bugs were lost that way 5 times on v4.0 and 10 times on the rebuilt pipeline.
Those samples are not in this repository.

We did not separate the model from the design.
The built-in review ran on Opus 5.6, while most of the rebuilt pipeline's agents ran on Sonnet 5.6.

## Nine months of Code Gauntlet

It started in March 2026 as deep-review.
Each step below was measured on its own set of pull requests, and the steps before December used an older judge.
So compare the numbers inside a step and not one step with another.

| When | What changed | Before | After |
| --- | --- | --- | --- |
| July | 3.0 moved the pipeline from prompts to one program on Claude Code's workflow runtime | 49.2% of 59 bugs | 69.5% of 59 bugs |
| September to October | The agents moved to the 5.5 models | $8.50 a review | $3.24 a review |
| November | 4.0 rewrote the prompts and replaced confidence scores with evidence checks | 58% of 66 bugs | 75% of 66 bugs |
| December | The pipeline was rebuilt for the 5.6 models | 79% of 289 bugs | 88% of 289 bugs |

**March to July.** Seven reviewers and a blind challenge round were run by Markdown instructions in the main session.
The first score we can compare with other tools is from July, when we built the test framework.
That design found 49.2% of the known bugs, and CodeRabbit found 62.7%.

**July.** Version 3.0 passed CodeRabbit and had the best score of the 15 tools compared.
Tokens per review halved, from 2.7M to 1.4M. The list price still went up, from $12.71 to $15.32.
We wrote about that [rewrite](https://www.liatrio.ai/resources/blog/code-gauntlet-rewrite-to-claude-workflows) at the time.

**September to October.** On Opus 5.5 and Sonnet 5.5, a review found 19 of 30 known bugs, against 20 before.
Other fixes shipped in between, so the models do not get all the credit for the lower price.

**November.** Version 4.0 cut the agent instructions from about 19,900 words to 3,700.
It found far more on the same models, with the same number of comments.

**December.** The rebuilt pipeline was the best Code Gauntlet we measured, and one model in one pass matched it.

## Against other products

This is a separate and smaller test on [Martian's public benchmark](https://github.com/withmartian/code-review-benchmark), with 15 pull requests and 66 known bugs.
No reviewer listed here ran on the 5.6 models. The unreleased model swap described above was scored on the same 15 pull requests and is left out.
Code Gauntlet v4.0 and the built-in review on Opus 5.5 tied for the top score.
Luxor, Qodo, GitHub Copilot, CodeRabbit and Cubic are too close to them to call.

![Known bugs found on Martian's benchmark, top 15 of 28 products. The table below has the same numbers.](assets/benchmark-market.png)

| Product, best version | Known bugs found | Comments that match a known bug | Comments per PR | Last run |
| --- | --- | --- | --- | --- |
| Code Gauntlet v4.0 | 76% | 38% | 9.3 | Nov 2026 |
| Claude Code built-in, Opus 5.5 | 76% | 37% | 9.6 | by Dec 2026 |
| Luxor | 73% | 31% | 10.7 | Dec 2026 |
| Qodo | 73% | 62% | 5.6 | Mar 2026 |
| GitHub Copilot | 68% | 40% | 8.0 | Jun 2026 |
| CodeRabbit | 65% | 23% | 13.1 | Jan 2026 |
| Augment | 62% | 64% | 4.3 | Jan 2026 |
| Gitar | 62% | 39% | 7.4 | Aug 2026 |
| Cubic | 61% | 28% | 10.4 | Mar 2026 |
| Propel | 58% | 58% | 4.5 | Mar 2026 |
| MergeMonkey | 56% | 61% | 4.2 | Apr 2026 |
| Greptile | 53% | 41% | 6.1 | Mar 2026 |
| Revix | 52% | 62% | 3.7 | Dec 2026 |
| Sourcery | 50% | 39% | 5.9 | Mar 2026 |
| Cursor Bugbot | 48% | 67% | 3.3 | Jan 2026 |
| CodeAnt | 47% | 12% | 17.8 | Mar 2026 |
| Kodus | 46% | 25% | 8.5 | Mar 2026 |
| Gemini | 42% | 39% | 5.4 | Apr 2026 |
| Devin | 42% | 85% | 2.3 | Mar 2026 |
| Mesa | 41% | 20% | 9.3 | Mar 2026 |
| Baz | 41% | 44% | 4.2 | Nov 2026 |
| GitLab Duo | 41% | 49% | 4.1 | Apr 2026 |
| Macroscope | 39% | 45% | 4.0 | Mar 2026 |
| Entelligence | 20% | 43% | 2.3 | Mar 2026 |
| KG | 18% | 80% | 1.2 | Feb 2026 |
| Graphite | 8% | 100% | 0.3 | Jan 2026 |
| LinearB | 2% | 25% | 0.3 | Mar 2026 |
| Bito | 0% | none posted | 0.0 | Mar 2026 |

**Check the dates.** CodeRabbit and Cursor Bugbot were last run in January, so today's versions may do better.
The other products' scores are Martian's published results under the same judge, `gpt-6.2-sol`. We did not run those products ourselves.
Martian has a model split each review into separate comments, while ours are the comments as posted.

Six of the 15 pull requests were used to tune Code Gauntlet, which favors it.
On the other nine, it and the built-in review each found 19 of 26 bugs.
A comment that matches no known bug can still be right.
Percentages here cannot be compared with the 123 pull request test.

Qodo found nearly as many bugs with far fewer comments. It posted under six per pull request, and 62% of them matched a known bug.

## Limits

- AI judges scored everything. Nobody checked the 289 bugs by hand.
- The final test counts one round per reviewer.
- All the code is public. Private code could give different results.
- A current model may have seen these pull requests and their fixes in training.
- Prices are list prices for the models. We did not compare other vendors' prices.
- The final test says nothing about security bugs on their own. We built two [security sets](../bench/README.md#the-bug-sets) and did not use them for this result.
- The script that checked for false claims was a one-off and is not in this repository. Its verdict on each comment is in the [data](../bench/final-test/comments.jsonl).
- Some early reviews in the final test ran before the framework kept each review to its own folders: 40 of the built-in review's and 21 of v4.0's. We checked their records and found no web request, and no outside file that shaped a finding.

## Sources

- [The test framework](../bench/README.md) and its [run history](../bench/REFERENCE.md#measurement-history)
- [The final test's data](../bench/final-test/results.json)
- [The model swap to 5.6](https://github.com/liatrio-labs/claude-code-gauntlet/pull/616) and [the rebuild](https://github.com/liatrio-labs/claude-code-gauntlet/issues/629)
- [The bug set behind the final test](../bench/sets/aacr/README.md)
- [The 4.0 measurement](https://github.com/liatrio-labs/claude-code-gauntlet/pull/585)
- [quickreview-bench](https://huggingface.co/datasets/QuickchatAI/quickreview-bench), the source of the built-in review's results on Opus 5.5
