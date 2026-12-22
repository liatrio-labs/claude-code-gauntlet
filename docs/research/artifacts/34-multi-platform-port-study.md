# 34 — Multi-platform port study: Claude apps, Cursor, and Codex

**Date:** 2026-12-22
**Issue:** liatrio-labs/claude-code-gauntlet#601
**Status:** Study and proposal (no live non-Claude probes run yet)

This study compares what Code Gauntlet needs at runtime against the plugin formats and execution capabilities of Claude's non-CLI surfaces, Cursor, and OpenAI Codex. It ends with a phased port proposal, a provider-agnostic model configuration design, and the Phase 0 probes required before writing adapters.

## 1. What Code Gauntlet depends on today

Everything in the shipped plugin (built onto `plugin-release` by [`.github/plugin_package.py`](../../../.github/plugin_package.py)) falls into four runtime layers:

| Layer | Repository location | Runtime requirement | Portability |
|-------|---------------------|---------------------|-------------|
| Entry skill & preflight | [`skills/code-gauntlet/SKILL.md`](../../../skills/code-gauntlet/SKILL.md) | Checks for `Workflow` and `Bash`; calls `Workflow(name: "code-gauntlet:code-gauntlet-pipeline", args)`; uses `AskUserQuestion` and `TaskCreate` interactively | Claude Code-specific (`SKILL.md` body is portable prose; tool calls are not) |
| Deterministic pipeline | `workflows/pipeline.js` (bundled from `workflows/src/*.js`) | Host-injected `agent`, `parallel`, `pipeline`, schema-enforced `StructuredOutput`, no filesystem/env/module imports ([artifact #29](29-workflow-platform-smoke-tests.md)) | Claude Code-only today |
| 14 named subagents | `agents/*.md` (frontmatter `name`, `description`, `tools`, `effort`, `model`, `color`) | 7 specialist discovery reviewers (`bug-detector`, `security-reviewer`, `cross-file-impact`, `test-analyzer`, `conventions-and-intent`, `type-design-analyzer`, `code-simplifier`), `gap-hunter`, `change-summarizer`, `validator`, `challenger`, `grouper`, `executor` (`Bash, Read`), `artifact-writer` (`Write, Read`) | Prompt bodies are portable; frontmatter enforcement and tool names are host-specific |
| Support scripts | `scripts/*.py`, `scripts/gauntlet/` | Stdlib-only Python 3.10+, `git`, and authenticated `gh` or `glab` for PR/MR reviews | Fully portable wherever shell + Python run |

Three existing constraints shape any port:

1. **Deterministic stage enforcement matters.** Code Gauntlet moved from prompt-driven orchestration to a bundled JS workflow because LLM orchestrators skip mandatory verification and challenge steps ([artifact #17](17-enforcing-mandatory-pipeline-steps.md)) and lose JSON format compliance under load ([artifact #24](24-structured-output-compliance-under-cognitive-load.md)).
2. **Hard-coded model wiring is Claude Code-specific.**
   - `agents/*.md` pins `model: sonnet` on 13 agents and `model: opus` on `security-reviewer.md`, alongside `effort: low|medium|high`.
   - [`workflows/src/registry.js`](../../../workflows/src/registry.js) hard-codes `MODEL_IDS` (`sonnet`, `opus`, `haiku`), `STAGE_DEFAULTS`, `DIMENSIONS[].modelOverride` (`'opus'` for `security-reviewer`), and `DISCOVERY_REVIEWERS[].modelOverride` (`'sonnet'` for `gap-hunter`).
   - [`scripts/gauntlet/policy_env.py`](../../../scripts/gauntlet/policy_env.py) reads only `CLAUDE_CODE_SUBAGENT_MODEL`, `CLAUDE_CODE_USE_{BEDROCK,VERTEX,FOUNDRY}`, `ANTHROPIC_BASE_URL`, and `ANTHROPIC_DEFAULT_{SONNET,OPUS,HAIKU}_MODEL`.
   - `CODE_GAUNTLET_MODEL_TIER` currently accepts only `['optimized']` (`KNOB_VOCAB.modelTiers` in `registry.js`), and `REVIEW.md` settings are retired (its prose is read as project rules only).
3. **Directory packaging limits already exist.** `.github/plugin_package.py` caps the `plugin-release` tree at 512 files and 256 KiB per file (exempting `workflows/pipeline.js`), forbids development paths such as `tests/`, `bench/`, `.github/`, and `docs/research/`, and checks Claude agent frontmatter keys.

## 2. Target comparison

Entries marked **Verify** come from partial or shifting docs and must be confirmed by Phase 0 probes before implementation.

| Target | Plugin manifest & layout | Skills (`SKILL.md`) | Subagents | Hooks & MCP | Scripts / Shell | Deterministic JS `Workflow` tool | Model override mechanism |
|--------|--------------------------|---------------------|-----------|-------------|-----------------|----------------------------------|--------------------------|
| **Claude Code** (CLI, Desktop Code tab, IDE extensions, `claude -p`, Agent SDK) | `.claude-plugin/plugin.json` (`<name>@synced` when installed from claude.ai directory; tested 2026-11-16 per #601) | Loads | Loads `agents/*.md`; `tools`, `effort`, `model` enforced ([artifact #20](20-named-subagent-definitions.md), [#29](29-workflow-platform-smoke-tests.md)) | Loads (plugin hooks do not propagate to subagents, [artifact #27](27-plugin-hook-subagent-propagation.md)) | `Bash` + Python 3.10+ | Documented across these surfaces (**Verify** Desktop Code tab, IDE, Agent SDK live) | `CLAUDE_CODE_SUBAGENT_MODEL`, `ANTHROPIC_DEFAULT_<ALIAS>_MODEL`, provider flags (`model-policy.md`) |
| **Claude Cowork** (desktop app) | Same `.claude-plugin/plugin.json` bundle via claude.ai directory | Loads | Documented to load `agents/*.md` (**Verify** frontmatter enforcement) | Documented to load `hooks/hooks.json` + MCP connectors | **Verify** whether local Python/`Bash` and `gh`/`glab` run in task sandbox | Not documented | Inherits Claude plugin/session settings (**Verify**) |
| **Claude Chat** (web, desktop chat, mobile) | Same `.claude-plugin/plugin.json` bundle | Loads (`commands/*.md` also load as skills) | Ignored (except unified Claude experience) | `hooks/hooks.json` ignored; remote MCP connectors supported | No local `Bash` / repo checkout | Not documented | Session model only |
| **Cursor** (editor, CLI, marketplace) | `.cursor-plugin/plugin.json` (also supports portable root `plugin.json` via Agent Plugins spec); bundles `agents/`, `skills/`, `rules/` (`.mdc`), `hooks/hooks.json`, `commands/`, `.mcp.json`, scripts | Loads `skills/*/SKILL.md` | Loads `agents/*.md` (and local `.cursor/agents/*.md`); parallel/async & nested spawning; note plugin loader expects `permissionMode: readonly` where local agents use `readonly: true` (**Verify**) | Loads lifecycle hooks and MCP servers | Shell execution + bundled scripts (subject to permission mode) | None documented; orchestration runs via skill prompts + subagents | Subagent frontmatter `model:` (supports model ID or `inherit` plus options; **Verify** plugin override path) |
| **OpenAI Codex** (CLI, desktop) | Portable root `plugin.json` with `extensions.com.openai` namespace (`.codex-plugin/plugin.json` kept as compatibility fallback); `skills/`, `.mcp.json`, hooks | Loads `skills/*/SKILL.md` | Subagents enabled via `[agents]` in `config.toml` and role TOML files in `~/.codex/agents/*.toml` or `.codex/agents/*.toml` (**Verify** whether plugin-bundled `agents/` auto-loads) | Hooks (`hooks.json` / `config.toml`) and `.mcp.json` (support varies across CLI vs desktop — **Verify**) | Shell execution + Python + `gh`/`glab` (sandbox permitting) | None documented; orchestration runs via skill prompts + subagents or external CLI | `config.toml` `[agents]` defaults (`default_subagent_model`, `default_subagent_reasoning_effort`) and per-agent `*.toml` (`model`, `model_reasoning_effort`) |
| **Agent Plugins open spec** (indexed by `awesome-ai-plugins`) | Root `plugin.json` (`$schema`), `skills/`, `mcp.json`, vendor `extensions/` namespaces | Core standard | Not in core spec (vendor extension territory) | `mcp.json` core; hooks via vendor extensions | Scripts bundled inside skill/plugin folders | Not in core spec | Not in core spec |

### Key capability gaps

- **No non-Claude target exposes Claude Code's `Workflow` tool.** Neither Cursor nor Codex provides an equivalent sandboxed JS runtime with `ctx.agent`, `ctx.parallel`, and host-enforced `StructuredOutput` retry semantics. Any non-Claude port must either replace `workflows/pipeline.js` with an external deterministic runner or enforce stage gates with local scripts around subagent calls.
- **Tool sandboxing is weaker or spelled differently outside Claude Code.** Code Gauntlet relies on `tools:` frontmatter to guarantee discovery agents, `validator`, and `challenger` cannot invoke `Bash` or write files ([artifact #29 #16](29-workflow-platform-smoke-tests.md)). Cursor's plugin subagent loader differs from `.cursor/agents/*.md` (`permissionMode: readonly` vs `readonly: true`) and has no `grouper`-style `tools: []` contract documented. Codex role TOMLs configure model and instructions, so read-only enforcement needs a probe against Codex's sandbox policy.
- **Interactive UX tools differ.** `AskUserQuestion` and `TaskCreate` are Claude Code tools; non-Claude hosts need plain-chat confirmation before posting to PRs/MRs and markdown/file output for fix tasks.
- **Model vocabularies do not match.** `sonnet` / `opus` / `haiku` and `claude-sonnet-5-5` / `claude-opus-5-5` are meaningless on Codex and overly rigid on Cursor (where users mix providers or choose `inherit`).

## 3. Proposed architecture

Keep `main` as the single source of truth and avoid hand-maintained prompt copies across hosts.

### 3.1 Three-layer split

1. **Shared core (host-agnostic)**
   - `scripts/*.py` and `scripts/gauntlet/` (unchanged stdlib Python 3.10+ verification, diffing, grouping helpers, patching, posting, and report rendering).
   - Shared agent prompt bodies (the review methodology, complete-read contract, and output contract) without host-specific frontmatter keys or hard-coded model IDs.
   - Shared stage graph, finding schemas, and role-tier metadata (`workflows/src/registry.js` remains the single schema source).
2. **Host adapters (generated at build/release time)**
   - Extend the pattern in [`.github/plugin_package.py`](../../../.github/plugin_package.py) so each target emits a self-contained runtime package from `main` without polluting the Anthropic directory branch (`plugin-release`):
     - `claude-code`: existing `.claude-plugin/plugin.json` + `agents/*.md` + `workflows/pipeline.js` + `skills/` + `scripts/`.
     - `cursor`: `.cursor-plugin/plugin.json` + generated `agents/*.md` (mapped read-only/model frontmatter) + adapted `SKILL.md` + `scripts/` + stage-gate helper.
     - `codex`: root `plugin.json` (with `extensions.com.openai`) + optional `.codex-plugin/plugin.json` fallback + adapted `SKILL.md` + `scripts/` + generated `agents/*.toml` role templates (or bundled `agents/` if Phase 0 probe P4 confirms auto-load) + stage-gate helper.
   - Do not commit hand-edited duplicates of `agents/*.md` across `.cursor-plugin/` and `.codex-plugin/`.
3. **Orchestration strategy for hosts without `Workflow`**

Three options were considered:

| Option | Mechanism | Mandatory-step guarantee | Recommendation |
|--------|-----------|--------------------------|----------------|
| **A. Prompt-only `SKILL.md`** | Ask the host agent to spawn reviewers, verify, validate, challenge, and render in prose | Weak — reproduces the acknowledge-then-skip and truncation failures documented in [artifacts #17](17-enforcing-mandatory-pipeline-steps.md) and [#24](24-structured-output-compliance-under-cognitive-load.md) | **Reject** as a parity port |
| **B. Disk-gated subagent skill + Python state machine** | Host skill dispatches subagents per phase and writes NDJSON/JSON artifacts to `outputDir`; a stdlib Python driver validates schemas, computes uncovered regions, runs `verify_findings.py` and `check_refutations.py`, checks stage receipts, and refuses to render/post if a mandatory phase is missing or malformed | Medium-strong — deterministic data transforms, verification, and missing-stage refusal live in code; subagent dispatch still passes through the host orchestrator | **Recommended first non-Claude target** (zero extra runtime deps, works inside Cursor and Codex subscriptions without API keys) |
| **C. Headless external runner / CLI orchestrator** | A local Python/Node runner owns the full loop and invokes each host's headless CLI (`claude -p`, Codex CLI, Cursor CLI) or API directly | Strong — matches `workflows/pipeline.js` control flow | **Follow-up option** for CI and benchmark parity (requires API keys or verified headless flags per host) |

Option B preserves Code Gauntlet's core contract ("never silently skip verify/validate/challenge") with a clear honesty boundary: reports produced through Option B should record the host runtime and orchestration mode in `## Review Methodology` so readers know whether the run used deterministic `Workflow` dispatch or disk-gated subagent dispatch.

### 3.2 Per-target recommendation

- **Claude Code (CLI, Desktop Code tab, IDE extensions, `claude -p`, Agent SDK):** Keep the current plugin as Tier 1. Run probe P1 to confirm Desktop Code tab, IDE extensions, and Agent SDK match the CLI behavior recorded in [artifacts #29](29-workflow-platform-smoke-tests.md) and [#33](33-harness-headless-probes.md), especially `<name>@synced` resolution and `Bash`/Python path handling on Windows.
- **Claude Cowork:** Hold at "unverified" until probe P2 confirms whether `agents/*.md` can run local Python scripts (`git`, `gh`/`glab`) and whether `Workflow` exists. If Cowork lacks `Workflow` but supports `Bash` + subagents, it becomes a candidate for Option B.
- **Claude Chat (web, desktop chat, mobile):** Declare **unsupported** for Code Gauntlet. Chat ignores `agents/*.md` and `hooks/hooks.json` and has no local `Bash` or `Workflow`, so it cannot run specialist agents, deterministic verification, or git/PR scripts. Do not ship a single-pass chat prompt under the Code Gauntlet name, since that would break precision and verification expectations.
- **Cursor:** Target Option B using `.cursor-plugin/plugin.json`, generated `agents/*.md` (`permissionMode: readonly` once P3 confirms enforcement), `skills/code-gauntlet/SKILL.md`, and the shared Python scripts + stage-gate CLI. Emit `model:` from user config or `inherit` (never hard-coded Anthropic IDs).
- **OpenAI Codex:** Target Option B using portable root `plugin.json` (`extensions.com.openai`) plus `.codex-plugin/plugin.json` compatibility fallback if needed, `skills/code-gauntlet/SKILL.md`, shared Python scripts + stage-gate CLI, and generated role TOML files (`model` and `model_reasoning_effort` configurable). Because plugin-level `agents/` loading is less uniform than `.codex/agents/*.toml`, P4 decides whether roles ship inside the plugin or install through a thin setup command.

## 4. Provider-agnostic model configuration proposal

Replace hard-coded model names in shared prompts and stage logic with **role tiers** mapped per host at runtime or build time:

| Role tier | Agents | Current Claude default | Purpose |
|-----------|--------|------------------------|---------|
| `security` | `security-reviewer` | `opus` (`claude-opus-5-5`), `effort: high` | Highest-reasoning trust-boundary review ([artifact #12](12-model-routing-for-code-review.md)) |
| `default` | `bug-detector`, `cross-file-impact`, `test-analyzer`, `conventions-and-intent`, `type-design-analyzer`, `code-simplifier`, `gap-hunter`, `change-summarizer`, `validator`, `challenger` | `sonnet` (`claude-sonnet-5-5`), `effort: medium\|high` | General discovery, summary, validation, and blind challenge |
| `fast` | `grouper`, `executor`, `artifact-writer` | `sonnet` (`claude-sonnet-5-5`), `effort: low` | Mechanical grouping, command echo, and artifact writing |

### Precedence (highest to lowest)

1. Per-agent override (e.g., `security-reviewer` -> user-chosen model ID)
2. Role-tier override (`security`, `default`, `fast`)
3. Global subagent override (keeps `CLAUDE_CODE_SUBAGENT_MODEL` working unchanged on Claude Code)
4. Host adapter default profile (Claude Code retains `MODEL_IDS` + provider/mapped-alias rules from [`model-policy.md`](../../../skills/code-gauntlet/references/model-policy.md); Cursor defaults to `inherit`; Codex leaves `model` unset or defers to `[agents].default_subagent_model` in `config.toml`)

Keep `conditionalSchemaActive` (`workflows/src/registry.js`) defaulting to `false` for non-first-party and non-Claude backends until tested, since conditional JSON schemas can fail across gateways and other model providers.

For configuration storage, do **not** revive `REVIEW.md` settings (already retired). Use one of:

- Environment variables matching existing `CODE_GAUNTLET_*` conventions (works identically in CI and headless runs), or
- A dedicated host-local config file (owner decision below) read during preflight/build — never inside `workflows/pipeline.js`, which cannot read env or disk.

## 5. Phase 0 verification probes

Run these before writing adapter code, following the CONFIRMED/REFUTED/INCONCLUSIVE style of [artifact #29](29-workflow-platform-smoke-tests.md):

| # | Target | Probe question | Exit criteria |
|---|--------|----------------|---------------|
| P1 | Claude Desktop Code tab, IDE extensions, Agent SDK | Does `<name>@synced` resolve `code-gauntlet:code-gauntlet-pipeline`, run `Workflow`, execute Python via `Bash`, and honor `model-policy.md`? | Matrix row per surface recorded |
| P2 | Claude Cowork | Are `agents/*.md` dispatched, is `Workflow` absent or present, and can agents/skills run local `python3`/`git`/`gh`? | Go/no-go for Option B on Cowork |
| P3 | Cursor | Does `.cursor-plugin/plugin.json` load `agents/*.md` and `skills/`; does `permissionMode: readonly` (vs `readonly: true`) block shell/writes; does `model:` accept `inherit` and user overrides; can parallel subagents write JSON files cleanly? | Working minimal 2-agent fixture + enforcement result |
| P4 | OpenAI Codex | Does portable root `plugin.json` / `.codex-plugin/plugin.json` auto-load bundled agents or require `.codex/agents/*.toml`; how do `[agents]` and role TOML `model` / `model_reasoning_effort` interact; does the default sandbox allow stdlib Python + `gh`/`glab`? | Working minimal 2-agent fixture + packaging decision |
| P5 | Existing packaging | Do generated non-Claude manifests stay off `plugin-release` (or pass `.github/plugin_package.py check` within 512 files / `AGENT_KEYS` / `FORBIDDEN_PREFIXES`)? | Green `plugin_package.py check` |

## 6. Phased rollout and open owner decisions

### Rollout order

1. **Phase 0 (probes):** Run P1–P5 and record outcomes in a follow-up probe artifact alongside [#29](29-workflow-platform-smoke-tests.md).
2. **Phase 1 (model config decoupling):** Introduce abstract role tiers (`security`, `default`, `fast`) and user-configurable model overrides in `registry.js` / `policy_env.py` with zero behavior change for default Claude Code runs.
3. **Phase 2 (stage-gate CLI + first non-Claude adapter):** Add a small stdlib Python stage-gate helper validating per-phase JSON artifacts for Option B, then build the generator target for whichever of Cursor or Codex passes P3/P4 more cleanly.
4. **Phase 3 (second adapter & docs):** Add the second target, record exact support tiers (Tier 1 deterministic `Workflow` vs Tier 2 disk-gated subagents vs unsupported Chat) in `README.md`, and optionally list the portable `plugin.json` entry in `awesome-ai-plugins`.

### Decisions needed from the owner

1. **Distribution layout:** Publish per-host release branches (mirroring `plugin-release`), generated subdirectories, or separate adapter repos?
2. **Orchestration bar for Cursor/Codex:** Accept Option B (disk-gated subagents + Python stage-gate CLI) as a clearly labeled Tier 2 port, or require Option C (external headless runner) before shipping?
3. **Claude Chat stance:** Confirm marking Chat explicitly unsupported rather than offering a degraded single-pass review prompt under the same plugin name.
4. **Model config surface:** Prefer `CODE_GAUNTLET_*` env vars (consistent with existing knobs), a dedicated config file, or host-native files only (Cursor agent frontmatter / Codex `config.toml`)?
