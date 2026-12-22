# Vendored upstream assets

The MIT-licensed benchmark comes from
[withmartian/code-review-benchmark](https://github.com/withmartian/code-review-benchmark).
Copyright (c) 2025 Martian (withmartian.com).

The active epoch is `268e69c-v1`, upstream commit
`268e69c49ab14792671b6606ad403f98e6447b73`.
The five files in `bench/golden/golden_comments/` are upstream raw comments.
`GoldenEpoch` derives scorer inputs, stable bug ids, denominators and a content digest.
Core is primary, with 158 full and 66 gate bugs.
All has 173 full and 73 gate bugs; strict has 139 full and 58 gate bugs.
The upstream dashboard derived-label refresh is not applicable to this harness.

The manifest pins scorer tree `0956fe548d842fb04bc1af2e2b45ff90cefb6929`.
Each scoring execution materializes that tree with read-only `git archive` into
a temporary directory and places it on `PYTHONPATH`. The harness never imports
vendor modules. The existing vendor environment runs with `uv run --project
<absolute vendor path> --no-sync`. No dependency installation is part of scoring.
Missing trees require fetching the containing history, including unshallowing a
shallow clone. The judge is `gpt-6.2-sol`, and `claude-opus-5-5` scores the same reviews
as a cross-check. Each also classifies the comments it left unmatched. No request sends
`temperature`, which both models refuse.

Only dedup, judging, their tests, license and environment metadata are vendored.
Online extraction, dashboards and label generation are excluded.
The vendor environment requires Python >=3.11 with openai/tqdm; harness code is
Python 3.10 stdlib-only. Opt-in attribution scores only eliminated discovery versions as pseudo-tools
in a separate scorer pass. Delivered dimension credit uses trace provenance.
A local recording proxy captures only response model and token counts, with no
vendored scorer changes. Every matched dedup sibling leaves adjudication.

The old epochs `dfc6cb4-v1` and `e616e84-v1` are available only in git history. Their
recorded ledger rows and baseline scores retain their epoch and are never compared with
active scores. `e616e84-v1` has the same known bugs and a different judge. `bench/golden/historical_baselines.json` preserves the recorded baseline
scores for historical reporting. Calibration and paid rescoring remain
pending; no new paid measurement is claimed here.
