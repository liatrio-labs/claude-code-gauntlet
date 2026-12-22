<!--
PR Title Format: <type>(<optional scope>): <description>

Valid types: feat, fix, docs, style, refactor, perf, test, build, ci, chore, revert

Examples:
  feat(security): add SSRF detection patterns
  fix: resolve race condition in agent dispatch
  docs: update installation instructions

The PR title will be validated automatically.
-->

## Why?

<!-- Summarize the motivation for this change. Reference issues as needed. -->

## What Changed?

<!-- Call out the key updates in this PR. -->

## Additional Notes

<!-- Optional: document follow-ups, rollout concerns, or reviewer guidance. -->

- [ ] Pipeline tests pass: `python -m pytest tests/ -q`
- [ ] Bench self-tests pass: `python -m pytest bench/tests/ -q`
- [ ] Workflow tests pass: `node --test workflows/test/*.test.js` (Node 24; the glob is required)
- [ ] Runner tests pass: `node --test runner/test/*.test.js`
- [ ] JS lint passes: `python3 workflows/test/tools/biome_check.py` (downloads the pinned Biome once)
- [ ] Bundle rebuilt and byte-exact: `node workflows/build.js` then `git diff --exit-code workflows/pipeline.js`
- [ ] Plugin manifests valid: `claude plugin validate .` (needs the Claude Code CLI; CI runs it regardless)
- [ ] Transform goldens updated with `UPDATE_GOLDENS=1 node --test workflows/test/goldens.test.js` in a reviewed diff; verify-wire fixtures updated with `workflows/test/tools/record_parity.py`
- [ ] Linters/hooks pass: `pre-commit run --all-files`
- [ ] Docs, skill references, and agent contracts updated if behavior changed
