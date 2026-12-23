# Preparation Reference

## Contents

- [Choose the target](#choose-the-target)
- [Collect the inputs](#collect-the-inputs)
- [Handle the receipt](#handle-the-receipt)
- [Rate the files and build the args](#rate-the-files-and-build-the-args)
- [Announce the review](#announce-the-review)

`scripts/prepare_review.py` prepares the review: settings, eligibility, checkout, prior-review
detection, diff, changed files, project rules, shared context and the args object. Its receipts
carry everything the later phases need. Do not repeat, check or replace any of that work.
It also collects REVIEW.md, in the [supported prose format](review-md-spec.md), with the other
project rule files.

## Choose the target

| The user gave | `{target_args}` |
| --- | --- |
| A PR or MR number, or its URL | `--target pr --pr -` on GitHub, `--target mr --pr -` on GitLab |
| Nothing, or "review" | The current branch's PR or MR, from `gh pr view --json number` or `glab mr view --output json`, as in the row above. When there is none, `--target local`. |
| A branch | `--target branch` |
| Local, staged or uncommitted changes | `--target local` |

A bare number is always a PR or MR number. Never take one from a branch name, which may hold the
number of a different upstream PR. Tell GitHub from GitLab by the URL, or by
`git remote get-url origin`; ask the user if neither settles it.

## Collect the inputs

```bash
PYTHON=()
for candidate in python3 python py; do
  argv=("$candidate")
  if [ "$candidate" = py ]; then argv+=(-3); fi
  if "${argv[@]}" -c 'import sys; raise SystemExit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
    PYTHON=("${argv[@]}")
    break
  fi
done
if [ "${#PYTHON[@]}" -eq 0 ]; then
  echo "Install Python 3.10+ reachable as python3, python, or py -3."
  exit 1
fi
printf 'python=%s\n' "${PYTHON[*]}"
"${PYTHON[@]}" "{plugin_root}/scripts/prepare_review.py" collect --python "${PYTHON[*]}" {target_args}
```

Store `python` from the first line as one of `python3`, `python`, or `py -3`.
Substitute `{python}` with those fixed argv words in every later command; quote each word separately.
Pass `--python "{python}"` to the awaiter.

Names and URLs go on stdin, where the shell cannot read them as code. For a PR or MR, end the block
with this in place of its last line, never inside `$( )`:

```bash
"${PYTHON[@]}" "{plugin_root}/scripts/prepare_review.py" collect --python "${PYTHON[*]}" {target_args} <<'CODE_GAUNTLET~PR'
<number or URL exactly as given>
CODE_GAUNTLET~PR
```

For a branch, end it with this instead. The base is the repository's default branch unless the user
chose one:

```bash
"${PYTHON[@]}" "{plugin_root}/scripts/prepare_review.py" collect --python "${PYTHON[*]}" --target branch <<'CODE_GAUNTLET~BRANCH'
<branch name exactly as the user gave it>
<base name exactly as chosen>
CODE_GAUNTLET~BRANCH
```

## Handle the receipt

Each call prints one JSON receipt on stdout, and the first prints the `Resolved config:` or
`Headless config:` block on stderr. Later phases read the receipt's `config` as `configResult`.

| `status` | Action |
| --- | --- |
| `ready` | Continue. |
| `ask` | Ask the user, then repeat the same call, with the same stdin, and add the chosen option's `argument`. Keep every argument added earlier. A `null` argument ends the run. |
| `stop` | Print `reason` and end the run. |
| `failed` | Print `error` and end the run. There is no fallback: a wrong working tree gives a wrong review. |

Copy an `ask` into the question unchanged. It never appears when `config.mode` is `headless`.

```
AskUserQuestion(
  questions: [{
    question: <ask.question>,
    header: <ask.header>,
    multiSelect: false,
    options: [ ...{ label, description } for each of ask.options... ]
  }]
)
```

If the user answers with another PR number, start again with that number.

## Rate the files and build the args

Answer the receipt's `risk_question`: follow its `prompt`, read the diff at `diff_path`, and return
an object that fits `answer_schema`. Then send the answer on stdin as one line of JSON, with
`{state_path}` from the same receipt:

```bash
{python} "{plugin_root}/scripts/prepare_review.py" finish --state "{state_path}" <<'CODE_GAUNTLET_RISKS'
{the answer as one line of JSON}
CODE_GAUNTLET_RISKS
```

Its receipt has the same statuses. On `ready`, `args` is the complete args object. Pass it to
`Workflow` exactly as printed: add, drop and change nothing. The same object is saved at `args_path`
for a resume. Later commands take `{output_dir}`, `{head_sha_short}` and `{nonce}` from its
`outputDir`, `headShaShort` and `nonce`.

## Announce the review

Before dispatch, tell the user:

- the title, and the number of files at each risk level;
- any files the risk answer calls AI-generated;
- the scope: `Full`, or `Incremental since {since} ({commits} commits)` from `review_scope`;
- the dimensions: `bugs, security (light review mode)` when `args.scopeAnswer` is `light`, otherwise
  all nine and the optional gap hunter;
- every line of `disclosures` from both receipts;
- for 1,000 or more `changed_lines`, `This PR is [N] lines; consider splitting it into smaller PRs.`
