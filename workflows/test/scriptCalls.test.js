import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, realpathSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parallel, runScript } from '../host/pipelineHost.js';
import { defineScriptCall } from '../src/agentCalls.js';
import { runWith } from '../src/run.js';
import { verifyStage } from '../src/verifyStage.js';
import { shellCommand } from '../src/wire.js';
import { validArgs } from './helpers/argsFixtures.js';
import { makeCtx, makeFinding } from './helpers/pipelineMock.js';

const probe = defineScriptCall('probe', () => ({ type: 'object', properties: { n: { type: 'number' } }, required: ['n'] }), 'Run:\n');
const call = (ctx, script = {}) => probe({ repoRoot: '/repo', agentRequests: [], ...ctx }, { argv: ['py', "a b's", null], ...script }, { label: 'probe-0', model: 'sonnet' });
const ran = (over) => ({ runScript: async () => ({ exitCode: 0, stdout: '', stderr: '', output: null, ...over }) });

test('a script goes to the host when it can run one, else to the executor', async () => {
  const seen = [];
  const agent = async (prompt, options) => { seen.push([prompt, options.agentType, options.model, options.label]); return { n: 1 }; };
  assert.deepEqual(await call({ agent }), { n: 1 });
  assert.deepEqual(seen, [["Run:\npy 'a b'\\''s' ", 'code-gauntlet:executor', 'sonnet', 'probe-0']]);
  let request;
  const host = async (value) => { request = value; return { exitCode: 0, stdout: '{"n":2}', stderr: '', output: null }; };
  assert.deepEqual(await call({ agent, runScript: host }), { n: 2 });
  assert.deepEqual(request, { label: 'probe-0', argv: ['py', "a b's", ''], cwd: '/repo', outputPath: null });
  assert.equal(seen.length, 1);
});

test('the answer comes from the file, or from stdout when the script failed', async () => {
  const script = { outputPath: 'out.json' };
  assert.deepEqual(await call(ran({ output: '{"n":1}', stdout: '{"n":2}' }), script), { n: 1 });
  assert.deepEqual(await call(ran({ exitCode: 1, output: '{"n":1}', stdout: '{"n":2}' }), script), { n: 2 });
});

test('an unusable script answer rejects with its reason', async () => {
  await assert.rejects(call(ran({ exitCode: 2, stderr: 'Traceback: boom' })), /exited 2 without a JSON answer: Traceback: boom/);
  await assert.rejects(call(ran({ stdout: '' }), { outputPath: 'out.json' }), /exited 0 without a JSON answer: no stderr/);
  await assert.rejects(call(ran({ stdout: '{"n":"1"}' })), /does not match its schema/);
});

test('a review comes out the same whichever way its scripts run', async () => {
  const args = validArgs({ persist: { returnPrimaries: true } });
  const review = async (direct) => {
    const mock = makeCtx(args, { findings: [makeFinding('F1'), makeFinding('F2')] });
    const labels = [];
    const agent = async (prompt, options) => {
      labels.push(options.label);
      assert.ok(!direct || options.agentType !== 'code-gauntlet:executor', options.label);
      return mock.agent(prompt, options);
    };
    const script = async ({ label, argv }) => {
      labels.push(label);
      const text = JSON.stringify(await mock.agent(`Run:\n${shellCommand(argv)}`,
        { label, agentType: 'code-gauntlet:executor', schema: { type: 'object', properties: {} } }));
      return { exitCode: 0, stdout: text, stderr: '', output: text };
    };
    const envelope = await runWith({ ...mock, agent, ...(direct ? { runScript: script } : {}) }, args);
    assert.equal(envelope.ok, true, envelope.error);
    const [findings, report] = ['findings', 'report'].map((name) => envelope.persistReturn.entries.find((entry) => entry.path.includes(name)).text);
    return { labels: labels.sort(), findings, report, stats: envelope.stats, gaps: envelope.gaps };
  };
  const [executor, direct] = [await review(false), await review(true)];
  const { report, ...same } = direct;
  assert.deepEqual(same, { labels: executor.labels, findings: executor.findings, stats: executor.stats, gaps: executor.gaps });
  const line = /^.*the host ran the pipeline scripts directly.*\n/m;
  assert.match(report, line);
  assert.equal(report.replace(line, ''), executor.report);
});

test('a report claims no direct script when none answered', async () => {
  const args = validArgs({ persist: { returnPrimaries: true } });
  const out = await runWith({ ...makeCtx(args), runScript: async () => { throw new Error('not started'); } }, args);
  assert.equal(out.ok, true, out.error);
  assert.doesNotMatch(out.persistReturn.entries.map(({ text }) => text).join(), /Script execution/);
});

test('verification accepts a script the host ran and refuses one that could not read the diff', async () => {
  const repo = realpathSync(mkdtempSync(join(tmpdir(), "it's a repo "))).replaceAll('\\', '/');
  try {
    const git = (...args) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@example.com', '-c', 'commit.gpgsign=false', ...args], { cwd: repo, encoding: 'utf8' });
    const commit = (text) => { writeFileSync(join(repo, 'a.js'), text); git('add', 'a.js'); git('commit', '-qm', 'change'); };
    git('init', '-q', '-b', 'main');
    commit('const a = 1;\n');
    git('checkout', '-qb', 'topic');
    commit('const a = 1;\nreturn process(value);\n');
    const diffPath = `${repo}/change.patch`;
    writeFileSync(diffPath, git('diff', 'main', 'HEAD'));
    const ctx = { parallel, runScript, repoRoot: repo, agentRequests: [] };
    const input = (over) => ({ findings: [makeFinding('F1', { file: 'a.js', line_start: 2, line_end: 2, title: `t|%7C "it's"` })],
      limits: {}, policy: {}, nonce: 'n', headShaShort: git('rev-parse', '--short=8', 'HEAD').trim(), python: 'python3',
      repoRoot: repo, outputDir: repo, pluginRoot: fileURLToPath(new URL('../..', import.meta.url)).replace(/[\\/]$/, ''),
      verify: { baseBranch: 'main', diffPath, targetKind: 'local', inputPathBase: `${repo}/in`, outputPathBase: `${repo}/out`, ...over } });
    const good = await verifyStage(ctx, input());
    assert.deepEqual([good.verified, good.gaps, good.inputProof.proven], [true, [], 1]);
    assert.equal(good.findings[0].location_status, 'confirmed');
    const bad = await verifyStage(ctx, input({ diffPath: `${repo}/missing.patch` }));
    assert.equal(bad.verified, false);
    assert.match(bad.gaps.join(), /diff_source mismatch or unreadable/);
  } finally { rmSync(repo, { recursive: true, force: true }); }
});

test('a permanent failure while writing the artifacts ends the review', async () => {
  const args = validArgs();
  const mock = makeCtx(args);
  const agent = async (prompt, options) => {
    if (options.label === 'artifact-writer') throw Object.assign(new Error('login expired'), { permanent: true });
    return mock.agent(prompt, options);
  };
  const out = await runWith({ ...mock, agent }, args);
  assert.deepEqual([out.ok, out.error, out.artifactPaths], [false, 'permanent-failure: artifact-writer: login expired', {}]);
});
