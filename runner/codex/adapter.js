// Runs one agent call as one `codex exec` process.
import { existsSync } from 'node:fs';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { readAgent } from '../agentFile.js';
import { AgentFailure } from '../dispatch.js';
import { runProcess } from '../process.js';
import { fromStrict, toStrict } from './strictSchema.js';

// Where command-line tools live beyond the system paths Codex's own `:minimal` set covers. Homebrew's
// `etc` and `var` are left out, since services keep their settings and data there.
const TOOL_ROOTS = [...['/opt/homebrew', '/usr/local'].flatMap((root) => ['bin', 'lib', 'libexec', 'opt', 'share', 'Cellar'].map((name) => `${root}/${name}`)),
  '/Library/Developer', '/Applications/Xcode.app'];
// Room for the largest read the pipeline's read plans ask for.
const TOOL_OUTPUT_TOKENS = 30_000;

const RATE_LIMITED = /\b429\b|rate.?limit|too many requests|overloaded|at capacity/i;
const PERMANENT = /usage limit|quota|not logged in|\b401\b|unauthorized|model is not supported|model .*(does not exist|not found)|invalid_json_schema/i;

function failure(message) {
  // An exhausted plan also mentions limits, so the permanent test comes first.
  const permanent = PERMANENT.test(message);
  return new AgentFailure(message, { permanent, rateLimited: !permanent && RATE_LIMITED.test(message) });
}

// JSON strings are TOML basic strings, apart from DEL, which TOML wants escaped.
const toml = (value) => JSON.stringify(value).replaceAll('\x7f', '\\u007f');
const table = (values) => `{${Object.entries(values).map(([key, value]) => `${toml(key)}=${toml(value)}`).join(',')}}`;

// Codex names no tools, and agent files name Claude Code's. Only the names are translated here.
function toolNote(tools) {
  if (!tools.length) return 'Answer from the task text alone. Run no commands.';
  return ['You have a read-only shell with no network. The instructions name other tools; use the shell for them.',
    'Every file the task names is readable, inside the repository or not. Run the command before you say one is not.',
    '- Read(file, offset, limit): `sed -n` with the same first line and number of lines, or `cat` for a whole file.',
    ...(tools.includes('Grep') ? ['- Grep and Glob: `rg` and `rg --files`, or `grep` and `find`.'] : ['- Do not search the repository; read only the files the task names.']),
    ...(tools.includes('LSP') ? ['- LSP: not available. Search for the symbol instead.'] : [])].join('\n');
}

export function buildPrompt(agent, prompt, schema, lossy) {
  return [...(agent.instructions ? [agent.instructions] : []), `## Tools\n\n${toolNote(agent.tools)}`, `## Task\n\n${prompt}`,
    '## Answer\n\nAnswer with one JSON object. Send null for an optional field that does not apply.',
    ...(lossy ? [`The object, without those nulls, must also satisfy this schema:\n\n${JSON.stringify(schema)}`] : [])].join('\n\n');
}

export function buildCommand({ program, model, effort, shell, schemaPath, repoRoot, readable, history }) {
  // A listed path is all a child can read: Codex's login, SSH keys and other projects are not on it.
  // The closest listed parent decides, so hiding a git folder leaves its listed objects readable.
  const access = Object.fromEntries([...[':minimal', repoRoot, ...readable, ...TOOL_ROOTS.filter((path) => existsSync(path))].map((path) => [path, 'read']),
    ...history.hidden.map((path) => [path, 'none']), ...history.readable.map((path) => [path, 'read'])]);
  const settings = {
    default_permissions: toml('gauntlet'),
    'permissions.gauntlet.filesystem': table(access),
    'permissions.gauntlet.network.enabled': 'false',
    approval_policy: toml('never'),
    model_reasoning_effort: toml(effort),
    tool_output_token_limit: String(TOOL_OUTPUT_TOKENS),
    // The pipeline supplies the project's rules itself; a pull request must not add its own rules or skills.
    project_doc_max_bytes: '0',
    'skills.include_instructions': 'false',
    'shell_environment_policy.inherit': toml('core'),
    'shell_environment_policy.set': table(history.env),
  };
  return [program, 'exec', '--json', '--ephemeral', '--ignore-user-config', '--ignore-rules', '--skip-git-repo-check', '--no-subagents',
    '--disable', 'apps', '--disable', 'plugins', '--disable', 'hooks',
    ...(shell ? [] : ['--disable', 'shell_tool', '--disable', 'unified_exec']),
    '--model', model, '--output-schema', schemaPath, '--cd', repoRoot,
    ...Object.entries(settings).flatMap(([key, value]) => ['--config', `${key}=${value}`]), '-'];
}

export function readEvents(stdout) {
  let answer = null;
  let usage = null;
  let error = null;
  for (const line of stdout.split('\n')) {
    if (!line.startsWith('{')) continue;
    const event = JSON.parse(line);
    if (event.type === 'item.completed' && event.item.type === 'agent_message') answer = event.item.text;
    if (event.type === 'turn.completed') usage = event.usage;
    if (event.type === 'turn.failed') error = event.error.message;
  }
  return { answer, usage, error };
}

// A call without an agent carries all its instructions in the prompt.
const NO_AGENT = { effort: 'medium', tools: ['Read'], instructions: '' };

// `model` is used for every call, whatever model the pipeline named, since it names Claude's.
// `readable` lists folders outside the repository that agents must read, such as the output folder.
// `history` comes from shareHistory.
export function codexAdapter({ model, repoRoot, history, readable = [], program = 'codex' }) {
  return {
    name: 'codex',
    async run({ prompt, agentType, schema, signal }) {
      const agent = agentType ? await readAgent(agentType) : NO_AGENT;
      // Helper agents exist only to run commands and write files for a host that cannot.
      if (agent.tools.some((tool) => tool === 'Bash' || tool === 'Write')) {
        throw new AgentFailure(`${agentType} runs commands, which this host does itself`, { permanent: true });
      }
      const strict = toStrict(schema);
      const folder = await mkdtemp(join(tmpdir(), 'code-gauntlet-codex-'));
      try {
        const schemaPath = join(folder, 'schema.json');
        await writeFile(schemaPath, JSON.stringify(strict.schema));
        const { exitCode, stdout, stderr } = await runProcess({
          argv: buildCommand({ program, model, effort: agent.effort, shell: agent.tools.length > 0, schemaPath, repoRoot, readable, history }),
          cwd: repoRoot, stdin: buildPrompt(agent, prompt, schema, strict.lossy), signal,
        });
        const { answer, usage, error } = readEvents(stdout);
        if (error || exitCode !== 0) throw failure(error ?? (stderr.trim() || `codex exited ${exitCode}`));
        if (answer === null) throw new AgentFailure('codex finished without an answer');
        let value;
        try { value = JSON.parse(answer); } catch { throw new AgentFailure('the answer is not JSON', { invalidAnswer: true }); }
        return { value: fromStrict(value, schema), usage };
      } finally {
        await rm(folder, { recursive: true, force: true });
      }
    },
  };
}
