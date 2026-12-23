import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, existsSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { delimiter, join } from 'node:path';
import { codexAdapter } from '../codex/adapter.js';
import { reviewedRepo } from './helpers/reviewedRepo.js';

const CLI = new URL('../cli.js', import.meta.url).pathname;
const schema = { type: 'object', required: ['n'], additionalProperties: false, properties: { n: { type: 'integer' }, note: { type: 'string' } } };
const message = (value) => ({ type: 'item.completed', item: { type: 'agent_message', text: typeof value === 'string' ? value : JSON.stringify(value) } });
const failed = (text) => ({ type: 'turn.failed', error: { message: text } });
const done = { type: 'turn.completed', usage: { input_tokens: 9, output_tokens: 2 } };

// A stand-in `codex` that records how it was called and prints the given events.
function fakeCodex(events, { code = 0, stderr = '' } = {}) {
  const folder = mkdtempSync(join(tmpdir(), 'fake-codex-'));
  const program = join(folder, 'codex');
  const seen = join(folder, 'seen.json');
  writeFileSync(program, `#!${process.execPath}
const { readFileSync, writeFileSync } = require('node:fs');
const argv = process.argv.slice(2);
writeFileSync(${JSON.stringify(seen)}, JSON.stringify({ argv, stdin: readFileSync(0, 'utf8'), cwd: process.cwd(),
  schema: JSON.parse(readFileSync(argv[argv.indexOf('--output-schema') + 1], 'utf8')) }));
process.stderr.write(${JSON.stringify(stderr)});
process.stdout.write(${JSON.stringify(events.map((event) => `${JSON.stringify(event)}\n`).join(''))});
process.exitCode = ${code};
`);
  chmodSync(program, 0o755);
  return { folder, program, seen: () => JSON.parse(readFileSync(seen, 'utf8')) };
}

const repoRoot = mkdtempSync(join(tmpdir(), 'reviewed-'));
const history = { env: { GIT_DIR: '/history' }, readable: ['/history', join(repoRoot, '.git', 'objects')], hidden: [join(repoRoot, '.git')] };
const call = (fake, over = {}) => codexAdapter({ model: 'some-model', repoRoot, history, readable: ['/out "put"'], program: fake.program })
  .run({ prompt: 'Find the bug.', label: 'x', agentType: 'code-gauntlet:bug-detector', schema, signal: new AbortController().signal, ...over });

test('a call sends the agent, the task and a strict schema, and returns the answer with its tokens', async () => {
  const fake = fakeCodex([{ type: 'item.completed', item: { type: 'error', message: 'a warning' } }, message('thinking'), message({ n: 1, note: null }), done]);
  assert.deepEqual(await call(fake), { value: { n: 1 }, usage: done.usage });
  const { argv, stdin, schema: sent } = fake.seen();
  const settings = argv.flatMap((value, index) => (argv[index - 1] === '--config' ? [value] : []));
  assert.equal(argv[argv.indexOf('--model') + 1], 'some-model');
  assert.ok(settings.includes('model_reasoning_effort="high"'));
  assert.deepEqual(sent.required, ['n', 'note']);
  assert.match(stdin, /Find the bug\./);
  assert.ok(stdin.startsWith('Review correctness and error handling in changed code'));
  assert.match(stdin, /`rg`/);
  assert.ok(!argv.includes('shell_tool'));
  assert.doesNotMatch(stdin, /^---|must also satisfy this schema/);
  assert.equal(existsSync(argv[argv.indexOf('--output-schema') + 1]), false);
});

test('a child can read only listed folders and loads nothing of the user', async () => {
  const fake = fakeCodex([message({ n: 1 }), done]);
  await call(fake);
  const { argv } = fake.seen();
  const files = argv.find((value) => value.startsWith('permissions.gauntlet.filesystem='));
  assert.ok(files.includes(`${JSON.stringify(repoRoot)}="read"`));
  assert.ok(files.includes('"/out \\"put\\""="read"'));
  assert.ok(files.includes(`${JSON.stringify(join(repoRoot, '.git'))}="none"`));
  assert.ok(files.includes(`${JSON.stringify(join(repoRoot, '.git', 'objects'))}="read"`));
  assert.doesNotMatch(files, /"write"|":root"|\/(etc|var)"/);
  for (const value of ['--ignore-user-config', '--ignore-rules', '--no-subagents', 'default_permissions="gauntlet"',
    'permissions.gauntlet.network.enabled=false', 'approval_policy="never"', 'project_doc_max_bytes=0', 'skills.include_instructions=false', 'shell_environment_policy.set={"GIT_DIR"="/history"}', 'shell_environment_policy.inherit="core"']) {
    assert.ok(argv.includes(value), value);
  }
  // A sandbox mode would override the permission profile.
  assert.ok(!argv.includes('--sandbox') && !argv.includes('-s'));
});

test('an agent without tools gets no shell', async () => {
  const fake = fakeCodex([message({ n: 1 }), done]);
  await call(fake, { agentType: 'code-gauntlet:grouper' });
  const { argv, stdin } = fake.seen();
  for (const name of ['shell_tool', 'unified_exec']) assert.equal(argv[argv.indexOf(name) - 1], '--disable', name);
  assert.match(stdin, /Run no commands/);
});

test('a rule the strict schema cannot say goes into the prompt', async () => {
  const fake = fakeCodex([message({ n: 1, note: 'why' }), done]);
  await call(fake, { schema: { ...schema, allOf: [{ required: ['note'] }] } });
  assert.match(fake.seen().stdin, /must also satisfy this schema:\n\n.*"allOf"/);
});

test('each kind of failure says whether another try can help', async () => {
  const cases = [
    [[failed('Rate limit reached, try again in 2s')], {}, { rateLimited: true, permanent: false }],
    [[failed("You've hit your usage limit. Rate limit resets Saturday.")], {}, { permanent: true, rateLimited: false }],
    [[failed("The 'x' model is not supported when using Codex with a ChatGPT account.")], {}, { permanent: true }],
    [[], { code: 1, stderr: 'Not logged in. Run `codex login`.' }, { permanent: true }],
    [[failed('stream disconnected')], { code: 1 }, { permanent: false, rateLimited: false, message: 'stream disconnected' }],
    [[done], {}, { permanent: false, message: 'codex finished without an answer' }],
    [[message('Here is the answer'), done], {}, { invalidAnswer: true }],
  ];
  for (const [events, exit, expected] of cases) await assert.rejects(call(fakeCodex(events, exit)), expected);
});

test('an agent that runs commands or writes files is refused', async () => {
  for (const name of ['executor', 'artifact-writer']) {
    await assert.rejects(call(fakeCodex([]), { agentType: `code-gauntlet:${name}` }), { permanent: true, message: /runs commands/ });
  }
  await assert.rejects(call(fakeCodex([]), { agentType: 'code-gauntlet:../README' }), /unknown agent/);
});

test('the review command prepares the change, asks Codex and reports why it stopped', () => {
  const { repoRoot: checkout, outputDir } = reviewedRepo();
  const fake = fakeCodex([failed('Not logged in')]);
  // The reviewed repository may hold programs with trusted names, and PATH may point at the working folder.
  for (const name of ['python3', 'git', 'codex']) writeFileSync(join(checkout, name), '#!/bin/sh\ntouch "$(dirname "$0")/ran"\n', { mode: 0o755 });
  const run = (...argv) => spawnSync(process.execPath, [CLI, 'review', '--repo-root', checkout, '--output-dir', outputDir, ...argv],
    { encoding: 'utf8', cwd: checkout, env: { ...process.env, PATH: ['', '.', fake.folder, process.env.PATH].join(delimiter) } });
  const branch = ['--branch', 'topic', '--base', 'main'];
  const codex = ['--host', 'codex', '--model', 'some-model'];
  const { status, stdout } = run(...codex, ...branch);
  assert.deepEqual([status, JSON.parse(stdout)], [1, { ok: false, failures: ['Not logged in'] }]);
  assert.match(fake.seen().stdin, /^## Tools[^]*Rate the risk[^]*a\.js/);
  assert.equal(existsSync(join(checkout, 'ran')), false);
  for (const bad of [[...branch, '--host', 'codex'], [...branch, '--host', 'other', '--model', 'm'], codex, [...codex, ...branch, '--local'],
    [...codex, '--branch', 'topic']]) assert.equal(run(...bad).status, 2, bad.join(' '));
});
