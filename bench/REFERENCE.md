# Benchmark reference

The detail behind the [framework guide](README.md), written for the people who worked on the plugin.
Start with the guide. The project is finished, so any plan or pending measurement below was never carried out.

`bench/` drives the code-gauntlet skill headlessly against a curated set of
golden PRs from [withmartian/code-review-benchmark](https://github.com/withmartian/code-review-benchmark)
(MIT — see [`vendor/VENDORED.md`](vendor/VENDORED.md)), then scores the
results in three buckets against a pinned LLM judge. Owner-triggered runs measure
recall and noise; deterministic suites gate development.

**Measurement policy:** paired bench runs are *not* the default gate for every
change. See the canonical runbook [`MEASUREMENT.md`](MEASUREMENT.md) for the
measurement tiers (always-on suites → functional smoke → owner-triggered
gate and sealed holdout), populations and registered rule requirements.

**Profiling a recorded workflow run:** see [`PROFILING.md`](PROFILING.md) for
`profile_run.py`, which turns a recorded `code-gauntlet` workflow run (record JSON +
subagent transcripts + orchestrator session) into a stage/critical-path/cost profile.

## Golden epochs and immutable scores

The active epoch is `268e69c-v1`: 173 bugs over the fixed 50 PRs, with core
primary (158 full / 66 gate). All (173 / 73) and strict (139 / 58) are also
reported. `dfc6cb4-v1` and `e616e84-v1` survive in git history; their recorded scores
retain their original epoch and are never compared with active scores.
New baseline, variability and diagnostic noise measurements are pending.
Recorded measurement status is in [MEASUREMENT.md](MEASUREMENT.md).

```bash
python3 bench/run.py --score-only RUN_ID --golden-epoch 268e69c-v1
python3 bench/run.py --score-only RUN_ID --judge claude-opus-5-5  # the cross-check
python3 bench/release_scores.py                                  # pool a release
```

Scoring writes a fresh UUID packet at `scores/<epoch-id>/<score-id>/`, retaining
raw candidates, dedup groups, evaluations, exact adjudication contexts, per-bug
observations and provenance. Profile summaries and ledger projections are derived
when read. A complete marker protects the evaluated artifact bytes. Failed transactions remain under `.pending-*` and cannot be read as scores.
Existing packets and legacy `scores.json` are preserved. New scores use packet paths. `latest-score.json` is a convenience pointer to the latest
headline-judge score, never an official comparison selector. Explicit `(run_id, epoch_id, score_id)` identities survive
rescoring. `bench.runner.ledger.replay_packet` recovers a completed packet after
a failed ledger append without judging again.

Historical captured reviews are descriptive rescoring inputs with unresolved
provenance. Scoring cannot make those runs valid measurement records. New reviews
preserve immutable attempts, validate window identity when supplied, and collect
stage traces on the run path.
See [vendoring](vendor/VENDORED.md) for active inputs and historical scores.

## Bug sets

| Set | Pull requests | Known bugs | Languages | Tiers |
| --- | --- | --- | --- | --- |
| `268e69c-v1` in [`golden/`](golden) | 50 | 173 | 5 | `smoke`, `mini`, `subset`, `holdout`, `full` |
| `aacr-v1` in [`sets/aacr/`](sets/aacr/README.md) | 184 | 518 | 10 | `tuning`, `held-out` |
| `secprbench-v1` in [`sets/secprbench/`](sets/secprbench/README.md) | 341 | 265, all security | 3 | `tuning`, `held-out` |
| `web-security-v1` in [`sets/web-security/`](sets/web-security/README.md) | 110 | 95, all security | 7 | `tuning`, `held-out` |

The sets use the same judges, scorer and profiles. Their results are never pooled. Build
each security set on each machine first, as its README says.
`--tier tuning` and `--tier held-out` mean `aacr-v1` unless `--golden-epoch` names a
security set. For `--prs`, `--golden-epoch` names the set. `--limit N` takes the first N pull requests of either
tier. Named pull requests cannot come from a held-out part.

Compare scored runs, one table for each set and group of pull requests:

```bash
python3 bench/results.py RUN_ID RUN_ID
```

The table also gives the comments per pull request that has no known bug, which are mostly false
alarms. Each row shows the known bugs found by all of a run's comments, then by its first 4, 5 and
8 per pull request. A reviewer's most severe comments come first by its own labels, then the
order it posted them in. A bug counts for the comment the judge matched best and that
comment's duplicates. That compares reviewers that post different amounts as if each had
been held to the same length.

## Grading comments

Matching a known bug says nothing about the other comments, so a separate grader reads the
code and grades every comment: `correct_valuable`, `correct_minor`, `partly_correct`,
`incorrect` or `unverifiable`. It is never given the known bugs or told which reviewer wrote
the comment. A specific comment whose claim fails is `incorrect`, whatever it would be worth.

```bash
python3 bench/grade.py run RUN_ID --max-usd N   # the score results.py reports
python3 bench/grade.py check TEST_JSONL --sample N --max-usd N
```

Each grade is saved as it arrives, so a stopped run continues where it left off. `--max-usd`
stops new requests once the replies have cost that much. Requests already in flight can pass
it slightly. `check` grades comments from
[CRJudgeBench](https://huggingface.co/datasets/dcloud347/CRJudgeBenchmark) that are already
labelled right or wrong and prints how often the grader agrees. That dataset has no license,
so download it yourself and keep it out of the repository. Each comment is graded on the
commit it was written about, since its author often went on to make the change it asks for.

Do not quote a grade as the share of comments that are right. On 2026-12-22, `--sample 125`
gave these results:

| Grader | Agrees with the label | Right comments called right | Wrong comments called wrong | Kappa |
| --- | --- | --- | --- | --- |
| `gpt-6.2-sol` | 75 of 125 | 46 of 84 | 29 of 41 | 0.28 |
| `claude-opus-5-5` | 76 of 125 | 58 of 84 | 18 of 41 | 0.22 |

Of the 113 comments both graders decided, they agree on 83 (kappa 0.47). Both disagree with
the label on 33 of the 125. Many of those labels call a question or a matter of taste right,
and 15 of the 41 wrong comments are true ones moved to the wrong place, so part of the gap is
the labels. The graders also differ with each other too often to trust a small difference
between two reviewers.

## Quickstart

```bash
git clone https://github.com/liatrio-labs/claude-code-gauntlet.git
cd claude-code-gauntlet
cp bench/.env.example bench/.env
# edit bench/.env and set ANTHROPIC_API_KEY=sk-ant-...
# scoring also needs AI_GATEWAY_API_KEY=..., or OPENAI_API_KEY=sk-... for the headline judge
python3 bench/run.py --tier smoke
```

That runs the skill against 3 small golden PRs end-to-end (zero prompts —
the skill runs in headless mode) and checkpoints the outcome under
`bench/workspace/runs/`. See [How scoring works](#how-scoring-works) below
for turning a run into metrics.

## Before your first run

The first `run.py` invocation for any repo it hasn't seen creates a **bare
mirror** (`git clone --mirror`) of that repo under
`bench/workspace/mirrors/` — this is a full clone of the golden PR's
upstream repo (keycloak, grafana, sentry, cal.com, discourse fork, etc.),
**several GB per repo**. Mirrors are cached and reused across runs and
tiers, so this cost is paid once per repo, not once per run. `--tier full`
touches every repo in the golden set; `--tier smoke`/`--tier subset` touch a
subset. `bench/workspace/` is gitignored — nothing here is committed.

It also spends real API credit. Measured on the smoke tier (3 PRs): a
full-skill code-gauntlet pass costs roughly **$8/PR**, a `--anchor naive`
bare single-pass review costs roughly **$0.50/PR**, and scoring one run
(dedup + judge + adjudicator) costs roughly **$2**. `--tier subset` (15
PRs) and `--tier full` (50 PRs) scale up from there — budget accordingly
before a multi-run baseline pass. `--child-auth subscription` runs the review
children on an existing Pro/Max plan instead, at no marginal cost — see
[Child auth modes](#child-auth-modes).

## Prerequisites

`run.py` checks these first, before touching any PR; each failure prints one
actionable line and the whole list is shown at once (exit code 2):

- `claude` CLI on `PATH`, with a parseable `--version`
- `gh` CLI on `PATH`, with a credential that can read the first target PR
- the review children's credential, which depends on `--child-auth`:
  - `api` (default) — `bench/.env` present with a non-empty `ANTHROPIC_API_KEY`
  - `subscription` — a non-empty `CLAUDE_CODE_OAUTH_TOKEN` (in `bench/.env` or
    the environment) and no `apiKeyHelper` in the isolated config; see
    [Child auth modes](#child-auth-modes)
- `uv` on `PATH` (runs the vendored scorer in its own isolated environment)
- at least 10 GB free on the partition holding `bench/workspace/` (bare
  mirrors are large — see above)

For new runs, resumes, and retries, GitHub authentication is resolved once per
`run.py` invocation, before any review child starts: nonempty `GH_TOKEN`, then
`GITHUB_TOKEN`, then the operator's `gh auth token --hostname github.com`. The
selected credential is held in memory and forwarded as `GH_TOKEN` across the
isolated HOME boundary. A bounded
`gh api repos/OWNER/REPO/pulls/N` read of the first target PR probes that exact
credential under the child environment.
An explicit credential that is rejected fails preflight (exit 2); it never falls
back to another account. Probe diagnostics and token values are never logged or
written to run manifests or checkpoints.

`--score-only` and `--check` skip GitHub authentication. `--score-only` re-scores
an already-completed run's captured candidates and needs no `claude`/`gh`/disk
headroom.

## CLI reference

```
python3 bench/run.py --tier smoke|mini|subset|holdout|full|tuning|held-out
                      [--limit N] [--shard I/K] [--runs N] [--fidelity dry-run|live]
                      [--resume RUN_ID] [--retry-failed RUN_ID]
                      [--timeout-mins 45] [--anchor naive|code-review]
                      [--score-only RUN_ID]
                      [--check RUN_ID] [--prs URL[,URL...]|mini|dev-slice|dev-pool]
                      [--contamination PATH] [--rule PATH] [--unseal-holdout RECEIPT]
                      [--child-auth api|subscription]
                      [--golden-epoch EPOCH_ID] [--judge MODEL] [--attribution] [--surface-views]
                      [--tool deep-review-v2|deep-review-v3] [--child-model MODEL_ID] [--child-effort LEVEL]
                      [--measurement-window PATH --arm ARM --run-index N]
                      [--reset-confirmed-at ISO_TIMESTAMP]
                      [--baseline-equivalence-receipt PATH]
```

| Flag | Values | Default | What it does |
|---|---|---|---|
| `--tier` | `smoke` \| `mini` \| `subset` \| `holdout` \| `full` \| `tuning` \| `held-out` | — (required for a new run unless `--prs`) | Which PR set to run. `smoke` = 3 PRs (functional smoke). `mini` = 6-PR paired cut. `subset` = 15-PR gate. `holdout` = 10 sealed PRs. `full` includes sealed PRs. Both require `--unseal-holdout RECEIPT.json` at that close. `tuning` and `held-out` are the two parts of `aacr-v1`, or of the set `--golden-epoch` names. |
| `--limit` | int | all | Review only the first N PRs of `--tier tuning` or `held-out`. |
| `--shard` | `I/K` | all | Review every Kth PR of `--tier tuning` or `held-out`, from the Ith and after `--limit`, so K runs can review one tier side by side. |
| `--prs` | URL list, `mini`, `dev-slice`, `dev-pool` | - | Explicit or named PR list; labels the run `custom`. Dev aliases require `--contamination PATH` and resolve through the named populations. |
| `--contamination` | JSON path | off | Resolve dev aliases and bind a candidate to frozen contamination dispositions. Required for a registered candidate run. |
| `--rule` | JSON path | off | Frozen promotion rule whose digest and initial run count must match a rule-bound window. |
| `--unseal-holdout` | receipt path | off | Authorize holdout PRs for the approved final treatment and reserve one run identity after preflight. |
| `--runs` | int | `1` | Number of sequential runs, each getting its own run directory under `bench/workspace/runs/`. |
| `--fidelity` | `dry-run` \| `live` | `dry-run` | Recorded in the run manifest. |
| `--tool` | `deep-review-v2` \| `deep-review-v3` | `deep-review-v3` | Pipeline to invoke and record. |
| `--child-model` | model ID | `inherit` | Child orchestrator model. A measurement window requires resolved service IDs matching its declared treatment. |
| `--child-effort` | `low`, `medium`, `high`, `xhigh`, `max` | child default | Child orchestrator reasoning effort, recorded as `child_effort` in `run.json`; resume/retry preserve it and refuse a conflicting flag. Also accepted when creating a measurement window. |
| `--measurement-window` | JSON path | off | Validate shared controls, arm treatment, time bounds and requested PRs before mirror work. Resume and retry require the original path and unchanged bytes. |
| `--arm` | declared arm name | - | Arm in the window. Required for a new windowed run. |
| `--run-index` | nonnegative integer | - | Planned run index in the window. Required for a new windowed run; `--runs` advances it for each sequential run. |
| `--reset-confirmed-at` | timezone-aware timestamp | - | Operator-recorded subscription reset after failure and no later than retry start, required only for usage-limit failures or failures whose class cannot be determined. |
| `--baseline-equivalence-receipt` | JSON path | - | Copy the supplied JSON into the new run manifest. This runner does not validate its contents. |
| `--resume` | `RUN_ID` | — | Re-run only the PRs of `RUN_ID` still `pending` (skips `ok`/`invalid`/`drifted` and also `timeout`/`failed` — use `--retry-failed` for those). |
| `--retry-failed` | `RUN_ID` | — | Re-run attempts whose validity marks them retryable, including `invalid` and `drifted` outcomes. Legacy checkpoints without validity use `timeout`/`failed`. Confirmed operational failures are terminal. |
| `--timeout-mins` | int | `45` | Per-PR watchdog: a PR whose invocation exceeds this is killed (whole process group) and marked `timeout`. Attempt validity separately records whether it is retryable or a confirmed operational failure. No auto-retry — use `--retry-failed`. Default calibrated from the smoke shakedown, where full-skill per-PR reviews ran 16–22 minutes. |
| `--anchor` | `naive` \| `code-review` | — | Run another reviewer through the same scoring, for comparison. `code-review` is Claude Code's built-in `/code-review`, posting nothing; it requires `--child-model` and `--child-effort`, both recorded. `naive` is a bare single-pass same-model review (no plugin, pinned turn budget) through the same adapter, for comparison. The naive prompt requires the model to end its reply with a fenced ```` ```json ```` block containing a `comments` list; a reply where that block can't be parsed is marked `failed` with reason `naive_output_unparseable` (retryable via `--retry-failed`). |
| `--child-auth` | `api` \| `subscription` | `api` | Which credential the **review children** spend: the metered `bench/.env` key or subscription capacity via `CLAUDE_CODE_OAUTH_TOKEN`. Recorded in `run.json` and as the ledger row's `auth_mode`. A `--resume`/`--retry-failed` run keeps the mode it started with; passing a flag that contradicts it is refused (exit 2) rather than mixing credentials within one run. Scoring is unaffected and stays API-keyed. See [Child auth modes](#child-auth-modes). |
| `--score-only` | `RUN_ID` | - | Score captured payloads on the active epoch without invoking review children. Each execution writes a fresh immutable packet and appends its ledger projection. A review the latest score recorded as failed stays failed. |
| `--judge` | `MODEL` | headline judge | With `--score-only`, the epoch judge that scores. The other one is the cross-check. |
| `--golden-epoch` | `EPOCH_ID` | active epoch | The bug set for a new run with `--prs`. Resuming uses the set the run recorded, and so does `--score-only` unless this names another. |
| `--attribution` | flag | off | With `--score-only`, also judge eliminated discovery claims and record stage losses. Missing traces leave attribution unavailable. |
| `--surface-views` | flag | off | With `--score-only`, opt into a full paid re-score of inline and body issue candidates, including dedup, judging and adjudication. |
| `--check` | `RUN_ID` | — | Mechanical functional-smoke checker for a completed **skill** run (not `--anchor`). Checks payload/schema, findings persistence, no silent degrade, plugin identity (Headless config `pipeline_version`/`plugin_root` echo receipts primary; the record's `script` bytes and `workflowName` identify the repo bundle when present; `scriptPath` resolving to the repo bundle remains accepted for older records), artifact completeness (findings, report, post-review, checkpoint present exactly once), and ≥1 comment. Prints the non-gating citation absence-preamble watch line. Exit 0 = pass; never invokes the judge. See [`MEASUREMENT.md`](MEASUREMENT.md). |

At most one of `--resume` / `--retry-failed` / `--score-only` / `--check` may
be given per invocation. `--check` also rejects `--tier` / `--prs` / `--anchor`
/ `--runs` (those flags would otherwise be silently ignored). A killed pass
loses at most the one PR that was mid-flight; resuming picks up where it left
off. For a new run or `--resume` / `--retry-failed`, `run.py` exits `0` only if
every targeted PR in the run ended status `ok`, and `1` if any PR ended
`timeout`/`failed`/`drifted`/`invalid` — useful for gating a CI step on a clean
pass.

> **Note:** `--fidelity` is currently accepted and recorded in the run
> manifest, but the harness always captures the skill's **dry-run** payload
> internally (`CODE_GAUNTLET_POST_MODE` is pinned to `dry-run` for every bench
> invocation) — `--fidelity live` does not currently change runner
> behavior.

## How scoring works

Each PR's dry-run payload — the comment set the skill would have posted —
is adapted into one scorer "candidate" per comment. Candidates are run
through the vendored MIT scorer's dedup and LLM-judge stages against that
PR's golden comments, then every candidate the judge did **not** match to a
golden comment is classified by a frozen adjudicator prompt. Every candidate
lands in exactly one of three buckets:

1. **golden-matched** — the judge matched this candidate to a real golden
   comment (a true positive).
2. **valid_extra** — not golden-matched, but the adjudicator judged it
   grounded, concrete, and checkable against the diff it cites.
3. **noise** — not golden-matched and failed the adjudicator's checks
   (ungrounded, vague, or incoherent).

`precision_strict = tp / (tp + fp)` and `golden_recall = tp / (tp + fn)`,
both from the judge's aggregate counts (not a per-review average). The
judge and adjudicator are the same pinned model
(see [Keys and the judge](#keys-and-the-judge)), applied identically to
every run, including the anchors — scoring is blind to which tool
produced a candidate.

Canonical observations, precision, ledger rows and promotion inputs remain inline.
With `--score-only RUN_ID --surface-views`, when original review body, captured SHA,
selected findings, diff and trace permit exact reconstruction, `surface-views.json`
references a separately scored
all-surface view inside the packet. It includes actual issue fragments from GitHub
review bodies or GitLab summaries, after inline payload order. Summary prose,
inline indexes, counts, footers and whole groups omitted by the body budget do
not become candidates. Missing historical evidence leaves this view unknown.

The all-surface view uses the same pinned scorer, adjudicator and context policy
in a full opt-in paid re-score, including dedup, judging and adjudication.
Explicit issue identities deduplicate repeated delivery across surfaces, preferring
inline; golden hits are unioned by bug ID.
Empty successful reviews and confirmed operational failures retain their existing
denominators. The packet completion hash protects the sidecar and its candidates,
dedup groups, evaluations, adjudications and contexts; reload checks their joins.
`surface_views` appears beside canonical metrics, with the second pass's full charges
recorded separately from canonical costs. Legacy packets remain readable with an
unknown all-surface view. Comparisons require fresh scores for every arm under the
same final scoring tree, epoch and pins; rescoring adds no independent review.
If this pass fails, its diagnostic evidence and unavailable reason remain in the
packet while the canonical score is still published.

The plugin was formerly named deep-review; ledger labels retain that name for measurement continuity.
Each scored run's ledger row is labeled by `tool`: `deep-review-v3` for a
normal skill run, `naive-anchor` for `--anchor naive` and `claude-code-review` for `--anchor code-review`. All flow
through the identical candidate/adapter/scoring pipeline, differing only in
how the candidates were produced and how the row is labeled.

**Where results land:**

- `bench/workspace/runs/{run_id}/scores/{epoch-id}/{score-id}/` - immutable
  evidence packet with `scores.json`, raw scorer outputs, adjudications and contexts.
- `bench/workspace/runs/{run_id}/latest-score.json` - pointer to the latest completed score by the headline judge.
- `bench/experiments.jsonl` - the append-only ledger; one row per score execution
  (`golden_recall`, `valid_extra_rate`, `noise_rate`, `precision_strict`,
  `f1_strict`, `cost_usd`, `tokens_total`, `judge_pin`, `scorer_sha`, …).

## Keys and the judge

- `bench/.env` needs `ANTHROPIC_API_KEY` at minimum — the runner refuses to
  start without it (unless `--child-auth subscription` is in play; see
  [Child auth modes](#child-auth-modes)).
- Scoring needs a key that reaches the judge. `AI_GATEWAY_API_KEY`, a Vercel AI Gateway
  key, reaches both judges and is used first. Otherwise `gpt-6.2-sol` uses
  `OPENAI_API_KEY`, and `claude-opus-5-5` uses `BENCH_JUDGE_API_KEY` or `ANTHROPIC_API_KEY`.
- Through the gateway, only the model's own maker may answer, and each request names the
  reasoning effort `medium`, the default in both makers' documentation. The gateway's own
  cost for a test call to each judge matched the prices in `bench/runner/judges.py`.
- `bench/golden/epoch.json` pins both judges. `judge_pin` is the headline judge,
  **`gpt-6.2-sol`**, whose scores are the published ones. `cross_check_pin` is
  **`claude-opus-5-5`**, which scores the same reviews when `--judge` names it.
  The bugs only one of them matched are listed by
  `python3 bench/release_scores.py --disagreements`.
- Every score records its judge, and a comparison refuses scores from different judges.
  Scoring also refuses a `MARTIAN_MODEL` env var that disagrees with the selected judge.
- Both pins are undated model names, so a pin does not freeze the model.
  Each score's usage receipts record the model id the provider answered with.
- `bench/runner/judges.py` holds each judge's endpoints, key names and prices. A pin
  without an entry there is refused before anything is sent.
- The vendored scorer talks to the judge's OpenAI-compatible endpoint and
  runs under `uv run` from `bench/vendor/code-review-benchmark/`; it is
  never imported by the stdlib runner.

## Child auth modes

`--child-auth` selects the credential the **review children** spend. Nothing
else changes: the isolation envelope, the pinned knobs, the watchdog, and the
whole scoring path are identical in both modes. Final ship comparisons accept
either mode; each window block keeps its runs on one auth mode.

```bash
claude setup-token                 # one-time; prints a long-lived OAuth token
# put it in bench/.env as CLAUDE_CODE_OAUTH_TOKEN=..., or export it
python3 bench/run.py --tier smoke --child-auth subscription
python3 bench/run.py --check <RUN_ID>
```

| | `api` (default) | `subscription` |
|---|---|---|
| Credential | `ANTHROPIC_API_KEY` from `bench/.env`, force-injected | `CLAUDE_CODE_OAUTH_TOKEN` from `bench/.env`, else the ambient env |
| Marginal cost | metered API spend | absorbed by an existing Pro/Max plan |
| Ledger `auth_mode` | `api` | `subscription` |
| `cost_usd` | billable spend | recorded consumption, not API spend |

A run can use one Claude login of its own instead of a token. Sign in once with
`CLAUDE_CONFIG_DIR=<folder> claude`, make a home folder whose `config` is a link to
`<folder>`, and start the run with `BENCH_CLAUDE_HOME=<home>`. The children get no token.
`run.json` records the folder's name as `claude_login`, and a resume on another login is refused.

### What a review can reach

Every review runs with claude.ai connectors off, every MCP tool denied and, on macOS, inside a
`sandbox-exec` profile (`bench/runner/isolation.py`). It can use its own run folder, the git
mirrors, the plugin, its login and installed language runtimes. The rest of the home folder, other
runs and this repository's `bench/` folder, with the answer keys and `bench/.env`, are closed to
it. Elsewhere a run refuses to start unless `BENCH_ALLOW_OPEN_DISK=1` is set, which suits a
disposable machine that holds nothing private. `run.json` records the choice as `isolation`.

A review cannot connect to a Unix-domain socket, such as an SSH agent, Docker or tmux, except for
name lookup. Services listening on localhost and macOS system services stay reachable. The login's
settings, skills and plugins are read-only while it runs, and it writes only scratch and cache
folders in its home. A run that signs in through the macOS keychain opens the login keychain file,
because Claude Code keeps its login there.

Reviews that share a login also share its home: the session records, temp files and tool caches of
the others stay readable, and a later review can load what an earlier one cached. Give runs separate `BENCH_CLAUDE_HOME` folders where that matters.

### Why subscription mode strips env vars

Claude Code resolves credentials in a fixed order — cloud providers
(`CLAUDE_CODE_USE_BEDROCK` / `CLAUDE_CODE_USE_VERTEX` / `CLAUDE_CODE_USE_FOUNDRY`) → `ANTHROPIC_AUTH_TOKEN`
→ `ANTHROPIC_API_KEY` → `apiKeyHelper` → `CLAUDE_CODE_OAUTH_TOKEN` → the
interactive `/login` session. The child inherits your full environment, so any
one of those higher-ranked sources surviving would silently defeat the mode and
bill the API anyway. Subscription mode therefore **removes** these five env vars.

`apiKeyHelper` lives in a settings file, not the environment, so it cannot be
stripped. For subscription mode, the prereq check refuses the run and names the offending file
(`settings.json` / `settings.local.json` under the isolated claude home, both in
its `config/` dir — the `CLAUDE_CONFIG_DIR` the child gets — and in a
HOME-relative `.claude/`; `BENCH_CLAUDE_HOME` can relocate that home).

**Limitations of that guard.** It covers the isolated home and nothing else, so
subscription honesty also assumes no higher-precedence credential in a settings
scope the harness does not own: a golden worktree's own committed
`.claude/settings.json` (project scope, and the worktree only exists mid-run,
after preflight), or enterprise **managed settings**. Neither is plausible for
this golden set, but if the mode ever appears to run free while your API key is
still being billed, those are the scopes to check. Any such credential would
have to be present before the run to matter — the check is a one-shot preflight,
not re-verified per PR.

The mode is **token-only by design**. It never relies on the macOS Keychain or
on `~/.claude/.credentials.json` surviving the `HOME`/`CLAUDE_CONFIG_DIR`
isolation: Keychain credentials happen to survive on macOS while
`.credentials.json` is stranded on Linux, so implicit auth would be a
portability trap. No token, no run — the prereq check fails loud before any PR
is touched.

### Scoring stays API-keyed

Subscription capacity covers only the child review sessions. The judge and
adjudicator run through the vendored scorer against the judge's API and need
[that judge's key](#keys-and-the-judge). Subscription mode drops the
`ANTHROPIC_API_KEY` **prereq** (the run genuinely does not need it), so a
key-less machine can run a review pass and the mechanical
[`--check`](#cli-reference) gate, which never invokes the judge; `--score-only`
on such a run fails loud at score time with a missing-judge-key error. Because
that failure lands hours after the spend, the runner prints a one-line `NOTE:` at
startup when a run in either mode can see no key for the headline judge, a warning
and not a prerequisite.

### Cost honesty

Anthropic documents a subscription-served run's `total_cost_usd` as not relevant
for billing purposes, and its representation is unspecified. So the harness
records the envelope's figure unchanged — token counts are real either way — and
qualifies it with `auth_mode` on the ledger row:

- `bench/report.py` keeps the figure in the run-ledger table behind a `‡`
  marker, and **excludes** it from the run-cost tile and from every derived
  per-golden cost figure.
- Any cost figure quoted in this README or in [`MEASUREMENT.md`](MEASUREMENT.md)
  is `auth_mode=api` spend only, except the labelled v4.0 estimate under
  [Measurement history](#measurement-history).

### Usage limits

The first live subscription smoke (`smoke-20260812-030333-0f3f550`,
2026-08-12, main @ 0f3f550 / v3.8.0) observed **no usage-limit hit** across 3
sequential PRs (~38 min of child time). Official docs describe a 5-hour
rolling window plus weekly and Opus-specific caps, and say that on a limit hit
further `-p` requests are blocked until the window resets. No machine-readable
error shape is documented, so the predicted symptom in bench terms — the
per-PR watchdog firing (status `timeout`, reason `watchdog_timeout`) rather
than a clean error — remains unexercised; this run didn't trip the window.
A subscription retry requires `--retry-failed RUN_ID` with
`--reset-confirmed-at ISO_TIMESTAMP` after the recorded failure completed.

### Pipeline failure envelopes

The pipeline's Workflow return envelope can classify a child as `failed` with
reason `all_degraded` when every active discovery dimension degrades, or
`pipeline_failed` for another `ok: false` return. Attempt validity separately
controls retry eligibility.
A first non-ok attempt is invalid and retryable, including a checkpoint status of
`invalid`; a confirmed second failure is terminal. An `all_degraded` child is
self-describing and often transient, so retrying it after the underlying service
recovers is appropriate.

A child that stops before any Workflow record exists is `failed` with reason
`pre_workflow_stop` when its own session transcript contains a Bash tool result
with the full pinned config and matching plugin root and pipeline version.
This outcome is unscored and eligible for `--retry-failed`. Prompt text, model
prose, and receipts from other sessions cannot establish it. Missing or mismatched
receipts remain `invalid`.

### Recommended usage, and scope

Functional smokes and dev iteration are the intended home for subscription mode
— they are mechanical pass/fail, and under the ratcheted measurement policy the
smoke is the recurring per-sub-release cost. **Of-record paired legs stay on
`--child-auth api`**: clean cost accounting, and no throttle-induced timeouts
mid-measurement. [`MEASUREMENT.md`](MEASUREMENT.md) states which tiers may run
on subscription.

This mode exists to spend **your own** subscription capacity — ordinary,
individual usage, via the `setup-token` mechanism Anthropic explicitly provides
for CI pipelines and scripts. It is not a credential-routing surface for third
parties, and routing other people's review traffic through Free/Pro/Max
credentials is prohibited by the usage policy.

## Measurement history

The [release table](../docs/plugin.md#benchmark-results) reports the current release.
The [committed ledger](experiments.jsonl) records every run below.

### Current release

<!-- bench:release:begin -->
The v4.0 result covers the Full test set: 15 PRs with 66 bugs, reviewed three times.
Session: Sonnet at low effort; judge: `gpt-6.2-sol`; second judge: `claude-opus-5-5`; Claude Code 2.1.323.
Each lane pools the four PRs from its custom run at 3911db9e with the other eleven PRs from its subset run at 3bab948e.

- Lane 1: `subset-20261115-230910-3bab948e` + `custom-20261116-034129-3911db9e`
- Lane 2: `subset-20261115-231648-3bab948e` + `custom-20261116-034135-3911db9e`
- Lane 3: `subset-20261115-231656-3bab948e` + `custom-20261116-034141-3911db9e`

| Measure | Lane 1 | Lane 2 | Lane 3 | Pooled | Second judge |
| --- | --- | --- | --- | --- | --- |
| Known bugs caught, all 15 PRs (66 bugs) | 77.3% | 74.2% | 75.8% | 75.8% (150/198) | 79.3% |
| Known bugs caught, 13 PRs with no overlap with our prompts (50 bugs) | 78.0% | 78.0% | 80.0% | 78.7% (118/150) | 80.7% |
| Known bugs caught, PRs outside our six-PR tuning set (21 bugs) | 71.4% | 71.4% | 71.4% | 71.4% (45/63) | 73.0% |
| Comments that match a known bug (strict precision), all 15 PRs | 39.5% | 37.1% | 36.5% | 37.7% | 39.5% |
| Inline comments per PR | 9.3 | 9.1 | 9.5 | 9.3 | 9.3 |

Time and cost cover the 45 pooled reviews.
Wall time, from each attempt's recorded start and end, had a median of 11.8 minutes and ranged from 3.5 to 22.4.
Cost is Claude Code's own `total_cost_usd` for each review: median $4.97, 10th percentile $2.49, 90th percentile $8.55.
33 of the 45 reviews ran on a subscription, so for those the cost figure is Claude Code's estimate at API prices, not billed spend.
The other 12 are `auth_mode=api` spend.

Pooled noise is not reported.
The two judges disagree on 7 of the 198 known-bug checks, and in each one only `claude-opus-5-5` counted a match.
A check of those 7 against the code supported the match in 2, both on one migration's unquoted SQL.
It rejected 4, where the comment names a different defect in the same code, and left 1 open to either reading.
The table keeps each judge's own verdicts.
Three fixes separate 3bab948e from 3911db9e.
A review whose returned payload passed about 1,000,000 characters now keeps its artifacts.
The default 40-finding challenge cap is gone.
The trace budget is now separate from the artifacts, which affects benchmark instrumentation only.
The first two touch only large reviews: the four rerun PRs had 60 to 67 findings, and no other PR reached the cap.
The release adds one later change, a clearer error when the session sends malformed arguments.
<!-- bench:release:end -->

### Paired minis

These minis use the same six PRs as the v3.1 baseline.

| Release | Date | Run identifiers | Recall | Noise |
| --- | --- | --- | --- | --- |
| v3.1 baseline | 2026-07-23 | `custom-20260723-102149-381e9ff` | 0.633 | 0.223 |
| v3.12 | 2026-08-18 | `mini-20260818-120540-b423885` + `custom-20260818-142206-b423885` | 0.667 | 0.106 |
| v3.24 | 2026-09-01 | `mini-20260901-170531-2cb9104` | 0.633 | 0.179 |
| v3.26 | 2026-09-03 | `mini-20260903-204424-e8b3af7` | 0.667 | 0.138 |
| v3.42.49 baseline | 2026-10-20 | `mini-20261020-030509-839b1886` | 0.633 | 0.065 |

The v3.12 row combines a five-PR mini and its one-PR completion leg.
The v3.26 mini met the pre-registered 0.24 noise ceiling.
For the six-PR minis, one reference finding moves recall by 3.3 percentage points.
Treat the gain over v3.1 as a consistency check.
Noise in the v3.24 and v3.26 minis is below the v3.1 baseline.
That matches what we would expect from v3.24's wider injection filtering.
That change only adds eliminations.
These mini runs do not establish causation.

`report.py` renders release summaries, run-level recall and noise, tokens and cost from the ledger and baselines.
Its first `RELEASES` entry is the current release: `python3 bench/publish_results.py` writes it into this file and `docs/plugin.md`, and a bench test fails when either drifts.
Active scores and the read-only historical release dashboard appear in separate epoch sections.
The header identifies the latest ledger entry, so committed inputs reproduce the committed page.

## Replay delivery rules

`python bench/replay_comments.py RUN[,RUN...] ...` replays stored, already judged
inline comments without calling a model. Each argument is one lane. Within a lane,
a later run replaces the PRs it reviewed again. A PR missing delivery artifacts
must be supplied by a later run.

The report gives the posted order and labels, this checkout's ranking and labels,
and the replay after applying the requested rules. Each view reports known bugs
caught and total, comment counts and comments per PR, noise, valid extra comments,
and known bugs kept by the first 4, 5, 8 and all comments, with a severity table.
Any recorded match to a known bug counts, including a deduplicated sibling.
Results are given for each lane and pooled.

Rules can be combined. Filter the members of each stored issue, then apply the
bar and rank the surviving issues before cutting to the requested limit.

```bash
python bench/replay_comments.py RUN --reviewers bug-detector,security-reviewer \
  --bar '[{"agents":2},{"consequences":["present_failure"]}]' --top 8
```

- `--bar JSON` uses the checkout's `earnsInline` function. Each row is an alternative,
  with an optional minimum agent count and list of allowed consequences. A bar the
  pipeline would refuse is refused here.
- `--reviewers a,b,c` restricts issue members to these agents, including their agreement.
  A reviewer with no finding in the runs is refused.
  A kept comment whose original lead was removed counts as approximate because its
  text was judged with the original lead.
- `--top N` keeps the first N traced comments by this checkout's ranking.
- `--ignore-challenge` uses validator verdicts for eligibility and ranking.
  Findings removed by a challenge verdict that the validator would have admitted
  are reported as unjudged restorations for the selected reviewers. They have no
  scored comment or established issue grouping, so they are excluded from recall,
  inline counts, and the bar and rank cut.
- `--judge PIN` picks whose scores to read, by default the main judge's.
- `--json` emits the per-lane and pooled reports as JSON.

The replay uses stored trace links where available and otherwise matches the
posted finding's title or verdict comment title to the scored comment, using
the path to resolve ties. Untraced comments retain their posted labels and are
always kept by delivery filters. Their count is reported in every view.

## What gets written where

Gitignored (`bench/workspace/`, `bench/.env`):

- `bench/workspace/mirrors/` — cached bare git clones, reused across runs
- `bench/workspace/runs/{run_id}/` — per-run state: per-PR worktrees
  (removed after use), `diff.patch`, raw invocation output (`raw.json` for
  skill and `code-review` runs, `raw-naive.json` for `--anchor naive` runs),
  `post-review-payload.json`, the delivered report, `run.json` manifest,
  `state/` checkpoint files, `scores/{epoch-id}/{score-id}/` packets and
  `latest-score.json`
- `bench/workspace/claude-home/` — isolated `HOME`/`CLAUDE_CONFIG_DIR` so
  operator config never leaks into a run. Reviews also skip instruction files
  above the reviewed repository, and saved memory is off
- `bench/.env` — your API key(s), and the optional
  `CLAUDE_CODE_OAUTH_TOKEN` for `--child-auth subscription`

Committed:

- `bench/golden/` — raw upstream golden PR data (50 PRs, 173 golden comments),
  `subsets.json` (tier membership), `shas.json` (pinned head/base SHAs),
  `review_md_fixture.md`
- `bench/sets/aacr/` — the second bug set, its split, license and what it can detect
- `bench/sets/secprbench/` — the first security set's split and answer-key digest; the rest is built
- `bench/sets/web-security/` — the web security set's answer key, split and license; the rest is built
- `bench/vendor/` — pinned MIT-licensed scorer subset plus
  [`VENDORED.md`](vendor/VENDORED.md) (upstream commit, citation, file list)
- `bench/baselines.json` - pending active-epoch measurement and calibration status.
  Both scoring pins live in `golden/epoch.json`.
- `bench/golden/historical_baselines.json` - historical anchor table, judge noise SD
  and `delta_noise` (read-only to any optimizing loop, historical epoch only).
- `bench/experiments.jsonl` — the append-only scoring ledger

Stage attribution is opt-in and evaluates only discovery versions eliminated before delivery:

```bash
python3 bench/run.py --score-only RUN_ID --golden-epoch 268e69c-v1 --attribution
```

Workflow traces are separate artifacts with attempt-bound byte hashes.
Delivered candidates retain their actual posted text and credit discovery dimensions
through trace provenance without additional judging. Snapshots identify losses between
discovery and delivery. Missing or unreadable traces leave attribution unavailable
and preserve delivered recall. Collection status and its reason remain in the score packet.
Scoring records dedup, judge and adjudicator costs from response usage with pinned prices.
Attribution cost is separate; unknown costs remain null. See [MEASUREMENT.md](MEASUREMENT.md).

## Measurement windows and immutable attempts

Ordinary smoke and development runs can omit a window; their provenance is
recorded as `non_record`. Windowed runs use a reviewed JSON declaration decoded
by `bench.runner.validity.load_window`. A window declares its time bounds,
shared controls, PR URLs, planned run indices, sequential execution
(`max_parallel_prs: 1`) and two arm treatments. Shared controls pin the CLI real
path, binary hash and version, judge and adjudicator, golden epoch and scorer,
auth mode and disabled auto-update. Each arm pins its plugin tree, resolved
model roster, allowed auxiliary model IDs, agent efforts and bench policy hash.

`planned_order` declares alternating `[arm, run_index]` pairs. `wave_id` and
`rule_sha256` bind a window to its preregistered promotion rule. `candidate_arm`
identifies the candidate entry (default `candidate`); its preflight requires rule
registration and a frozen contamination manifest. Create a window with both local
sources (SHA sources are materialized temporarily without switching the checkout):

```sh
python3 -m bench.runner.windows --population mini \
  --arm baseline=sha:HEAD --arm candidate=worktree:/path/to/plugin \
  --run-indices 0,1,2 --auth-mode api --duration-hours 24 \
  --child-model claude-opus-4-8 --out window.json
```

For gate windows add `--wave WAVE --rule RULE.json`; registration remains separate.
`--cli`, `--timeout-mins`, `--opens-at`, `--contamination`, and `--unseal` are optional.
Creation captures both fingerprints with the epoch's judge pins and disabled updater.
New windows use schema 2, with sequential PRs; schema-1 declarations remain readable.

Start a declared run with the arm's resolved orchestrator model ID:

```bash
python3 bench/run.py --tier subset --measurement-window window.json \
  --child-model MODEL_ID --arm baseline --run-index 0
```

A new windowed run must pass the same `--child-effort` used to create its window, omitting it when unset; resume takes effort from the run manifest.
The child env never carries `CLAUDE_CODE_EFFORT_LEVEL`, `CLAUDE_CODE_SUBAGENT_EFFORT` or `MAX_THINKING_TOKENS`, so effort comes only from the flag and the agents' own files.
The requested tier or explicit PR list must match the window's PR set. Ambient
model, effort and provider overrides are refused before mirror work. Each PR
rechecks window identity and treatment before mirror work; the pinned CLI is
rechecked immediately before dispatch and after collection. The child gets
`DISABLE_AUTOUPDATER=1`. Installed CLI update and effective effort behavior still
require live verification. Resume and retry require the original window path,
unchanged window bytes and matching provenance.

Tracked plugin inputs must be clean at entry and before each windowed PR.
Treatment identity hashes index entries (names, modes and blob IDs) under
`.claude-plugin`, `agents`, `skills`, `workflows` and `scripts`, including the
shipped bundle and gauntlet helpers. The manifest's `treatment_git_sha` and
`agent_read_sha256` carry this digest, independent of HEAD. Bench evidence and
ledgers lie outside these plugin inputs.

Each outcome is preserved under `attempts/<pr-key>/<attempt-id>/` with an
`attempt.json` and hashed artifact copies: raw output, payloads, workflow records,
traces, model provenance and consumption receipts when available. Checkpoints
select the latest scheduling outcome; retries preserve prior attempt bytes.
The run path collects optional traces and records collection status and reason.
Windowed skill attempts require a terminal measurement status of `available` or
`unavailable`; a missing status is invalid. A declared unavailable trace remains
unknown for attribution. Stage execution failures invalidate the attempt even
when no optional trace was captured.

A first non-ok attempt is invalid and retryable. A second non-ok attempt for the
same PR, window and observed fingerprint becomes a terminal operational failure
with all golden bugs missed. The diagnostic text need not match. API retries
require no reset declaration. Subscription retries require a recorded reset time
after the first attempt completed and no later than retry start:

```bash
python3 bench/run.py --retry-failed RUN_ID --measurement-window window.json \
  --reset-confirmed-at ISO_TIMESTAMP
```

Selected attempts and review provenance remain immutable. Scoring uses the
checkpoint-selected attempt artifacts and retains prior-attempt consumption;
rescoring does not create an independent review run.

## Dispositions, audit, comparisons and planning

The operating inputs use explicit immutable score references. Commands compute reports
and never select a latest score. A descriptive comparison names `dev-slice`,
`dev-pool`, or `mini` (the historical A/A), uses `profile: "core"`, and omits rule
paths. It may declare windows or retain pathless historical evidence. Holdout comparisons additionally require `unseal`, the final-SHA
receipt path, and the approved candidate treatment. Operational comparisons name a
gate population and require a full gate matrix.

Comparisons can name `"window_paths": ["windows/api.json", "windows/subscription.json"]`;
`window_path` remains the singleton alias. See the
[blocked-comparison protocol](MEASUREMENT.md#validity-and-statistics) for balancing,
pooling, lanes, extensions and look accounting.

Import the leakage lens's reviewed v2 dispositions:

```sh
python3 -m bench.runner.populations --spec leak-manifest-v2.json --out proposal.json
```

The population freeze spec has `manifest` (the imported proposal object),
`baseline_treatment_sha` (the wave's baseline plugin input tree digest), and `frozen_at`
(an ISO timestamp). The baseline tree digest must match the scanned clean checkout.
The freeze runs the leak scan itself, refuses failing evidence, and binds its digest.
Every candidate captures the frozen contamination digest before dispatch. Comparison
requires that binding and a freeze time strictly before every candidate run.

```sh
python3 -m bench.runner.populations --spec freeze-spec.json --out contamination.json
```

A sample spec has `seed`, `contamination_path`, `population` (default
`gate-uncontaminated`) and `arms`, a mapping from arm names to score references.
Each reference has `run_id`, `epoch_id`, and `score_id`. Wave 0b planning uses one
baseline arm, capped at 30 findings, accepted by simulation. Wave comparisons require
two equal-size samples capped at 30 and the smaller uncontaminated census. Excluded
PRs never enter the sampler or groundedness guard. Receipts bind that population.

```sh
python3 -m bench.runner.audit --spec sample-spec.json --out audit/
```

Keep `audit/private/sample.json` private. Give only `audit/public/packets.json` to the
Sol and Opus auditor seats, run by the orchestrator with repository access. Each label
file has `auditor` (`Sol` or `Opus`), `packet_sha256` (the exact packet file hash),
and `labels`: rows with `sample_id`, Boolean `correct`, and nonempty `evidence_refs`.
A merge spec has `sample_path`, `packet_path`, and `label_paths` in Sol, Opus order.
An optional third file uses the `owner` seat and labels only disputes. The resulting
`owner_queue` must be resolved before an operational wave or ship verdict or simulation.

```sh
python3 -m bench.runner.audit --spec merge-spec.json --out audit/receipt.json
```

A ComparisonSpec has `comparison_id`, `purpose` (`descriptive`, `wave`, or `final`),
`population`, `profile`, `epoch_id`, `contamination_path`, and `baseline`/`candidate`.
Each arm has `name`, `scores`, `treatment_git_sha`, and `agent_read_sha256`.
Operational specs add `window_path`, `rule_path`, and `audit_path`. All
relative paths resolve beside the comparison spec. A permitted extension adds
`initial_spec_path` and `initial_report_path` and preserves the initial score prefix.
The ledger's first-look report hash binds the saved rule, audit and verdict.

```sh
python3 -m bench.runner.compare --spec comparison.json --out comparison-report.json
```

Rules use `kind: "wave"` or `"ship"`, `profile: "core"`, `margin_pp`,
`nonmini_margin_pp`, `initial_runs`, `extension_runs`, `stability_min_runs`,
`stable_loss_min`, `stage_alpha`, `bootstrap` (`draws`, `seed`, `alpha`), and `frozen`.
The checked-in wave rule is frozen. `stable_loss_min` sets the number of stable losses
that fails a comparison. `stage_alpha` controls the primary recall bound at both wave
looks. A wave passes at the first look only when the primary and every harm check
pass. Inconclusive checks permit the planned extension. At the final look the primary
must pass; harm checks fail only on evidence of harm and record inconclusive results.
Ship rules use 3 runs per arm and zero extension runs. Both primary
and non-mini recall lower bounds must exceed their negative margins. The harm checks
apply separately. Ship also requires a resolved blinded audit. Register the frozen
rule before the first candidate run:

```sh
python3 -m bench.runner.looks --wave WAVE --rule frozen-rule.json --baseline-treatment-sha BASELINE_DIGEST --contamination contamination.json
```

The append-only `golden/looks.jsonl` is the authoritative look count. The compare
command appends operational verdicts. A fail is final. Only a permitted extension
allows a second look with the saved initial report and unchanged score prefix. A third
look is refused. Before the one holdout review at issue #101 close, mint its receipt
with the approved final SHA:

```sh
python3 -m bench.runner.looks --approved-final-sha FINAL_SHA --out unseal.json
```

Pass it to run's `--unseal-holdout`, comparison's `unseal`, and the audit sample's
`unseal` with `final_sha`. Review authorization is reserved after preflight for one
immutable run id. That run may resume or retry with its recorded receipt; another run
is refused. Audit and comparison each use the receipt once. Receipt loading and
label merge revalidate its authorization. Another treatment or unseal is refused.

A simulation spec has `baseline_scores`, `epoch_id`, `contamination_path`,
`rule_paths`, `audit_path`, `baseline_arm`, `trials`, `seed`, `power_target`, and
`mde_grid_pp`. Every source retains its own auth-specific measurement window.

```sh
python3 -m bench.runner.simulation --spec simulation.json --out simulation-report.json
python3 bench/report.py
```

Comparison reports include core, all and strict automatically. Audited dimension
groundedness is reported when its sampled provenance is available. Comparison reports
and the active-epoch dashboard keep review, scoring, and attribution costs separate.
The dashboard reads the ledger and labels scores descriptive; it does not render
comparison verdicts. Unknown costs remain null. Protocol, caveats, measured status and
the gate-look ledger live in [MEASUREMENT.md](MEASUREMENT.md).

`delivery_diagnostics` groups rows by arm, then explicit score reference and PR.
Every selected review has a row, including empty reviews and operational failures;
use the full row count as the review denominator when pooling burden. Operational
reports recount the full gate scope. Surface precision and recall use core bug IDs.
Each `surfaces.inline`, `surfaces.body` and `surfaces.all` metric carries availability,
an unavailable reason and packet evidence hashes. Body and all-surface metrics are
unknown without a successful opt-in `--surface-views` receipt.

Burden includes delivery records, unique explicit issues, source records per issue,
characters, UTF-8 bytes, test-path issues and producer-dimension memberships. The
test-path lens reuses `paths.is_test_path` unchanged. Producer leakage counts
unique test-path issues with complete provenance containing any producer other than
`test_coverage`; mixed memberships remain visible. Unknown identities, paths and
producers have separate counts; unavailable totals are null, with known producer
membership counts retained separately. `observed_sole_match_bug_ids` selects surface
or sole producer only when every supported match agrees. These are observed scorer
winners, not exhaustive pairwise match evidence; absent evidence establishes no
exclusivity.

`record_coalescence` counts unique coalesced source occurrences over discovery
occurrences in a complete trace, retaining the numerator, denominator and connected
groups. Repeated stage decisions count once. Empty denominators have a null rate.
This measures record coalescence; `byte_budget_text_folds` stays null because packets
do not carry a structured text-fold receipt. These diagnostics never enter promotion
inputs, thresholds or look accounting.
