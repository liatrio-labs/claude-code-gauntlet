import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { loadPipeline, parallel, pipelineFromSource, plainCopy, recordReview, replayHost, runScript } from '../host/pipelineHost.js';
import { validArgs } from './helpers/argsFixtures.js';
import { hostContract, scriptContract } from './helpers/hostContract.js';
import { makeCtx, makeFinding } from './helpers/pipelineMock.js';
import { replayStoredReview } from './tools/stored_review.mjs';

test('a stop ends a script that is running', async () => {
  const stopper = new AbortController();
  const running = runScript({ argv: [process.execPath, '-e', 'setTimeout(() => {}, 20000)'], cwd: tmpdir(), outputPath: null }, { signal: stopper.signal });
  stopper.abort();
  await assert.rejects(running, { name: 'AbortError' });
});

hostContract('in-process host', (answer) => ({ parallel, agent: async (prompt, options) => plainCopy(await answer(prompt, options)) }));

scriptContract('in-process host', runScript);

const source = (body) => `export const meta = {};\nconst PIPELINE_VERSION = '9.9.9';\n${body}`;
const run = (body, args = {}, host = {}) => pipelineFromSource(source(body)).run(args, host);

for (const global of ['Date', 'console', 'process', 'Buffer', 'setTimeout', 'structuredClone', 'TextEncoder', 'URL']) {
  test(`a loaded pipeline cannot reach ${global}`, async () => {
    assert.equal(await run(`return typeof ${global};`), 'undefined');
  });
}

test('a loaded pipeline cannot draw a random number', async () => {
  assert.equal(await run('return typeof Math.random;'), 'undefined');
});

test('args and answers belong to the pipeline, and a failure keeps its message', async () => {
  const own = 'const own = (v) => Object.getPrototypeOf(v) === Object.prototype;';
  assert.deepEqual(await run(`${own} const [b] = await parallel([() => agent('p', {})]);
    return [own(args), own(await agent('p', {})), own(b)];`, {}, { parallel, agent: async () => ({}) }), [true, true, true]);
  assert.deepEqual(await run(`try { await agent('p', {}); } catch (e) { return [e instanceof Error, e.message]; }`,
    {}, { agent: async () => { throw new Error('denied'); } }), [true, 'denied']);
  assert.equal(await run(`try { await agent('p', {}); } catch (e) { return e.permanent; }`,
    {}, { agent: async () => { throw Object.assign(new Error('denied'), { permanent: true }); } }), true);
  await assert.rejects(run(`throw new Error('refused');`), (error) => error instanceof Error && error.message === 'refused');
  assert.throws(() => pipelineFromSource('return 1;'), /not a built Code Gauntlet pipeline/);
});

async function recorded(over = {}) {
  const args = validArgs(over);
  const mock = makeCtx(args, { findings: [makeFinding('F1')], nullAgentLabels: ['challenge-0'] });
  return recordReview(loadPipeline(), args, mock);
}

test('a recorded review replays to the same result, failures included', async () => {
  const record = await recorded();
  assert.ok(record.calls.some((call) => call.error));
  const host = replayHost(record);
  const again = await recordReview(loadPipeline(), record.args, host);
  assert.deepEqual(host.differences(), []);
  assert.deepEqual(again, record);
});

test('a replay runs scripts only where the recorded host did, and keeps a permanent failure', async () => {
  const both = pipelineFromSource(source(`const got = [await runScript({ label: 's', argv: ['x'], cwd: '/r', outputPath: null })];
    try { await agent('p', { label: 'a' }); } catch (e) { got.push(e.permanent); } return got;`));
  const host = { runScript: async () => ({ exitCode: 0 }), agent: async () => { throw Object.assign(new Error('no'), { permanent: true }); } };
  const record = await recordReview(both, {}, host);
  assert.deepEqual(record.envelope, [{ exitCode: 0 }, true]);
  assert.deepEqual(await recordReview(both, {}, replayHost(record)), record);
  record.calls[0].argv = ['y'];
  const changed = replayHost(record);
  await both.run({}, changed);
  assert.deepEqual(changed.differences(), [{ label: 's', attempt: 0, kind: 'argv', recorded: ['y'], sent: ['x'] }]);
  assert.equal(replayHost(await recorded()).runScript, undefined);
});

test('a replay reports calls that changed, were never recorded, or were never made', async () => {
  const record = await recorded();
  const [first] = record.calls;
  first.prompt += ' changed';
  const dropped = record.calls.splice(1, 1)[0];
  record.calls.push({ label: 'extra', attempt: 0, result: null });
  const host = replayHost(record);
  await loadPipeline().run(record.args, host);
  const kinds = host.differences().map(({ label, kind }) => `${label} ${kind}`);
  assert.ok(kinds.includes(`${first.label} prompt`), kinds.join('; '));
  assert.ok(kinds.includes(`${dropped.label} unrecorded`), kinds.join('; '));
  assert.ok(kinds.includes('extra unused'), kinds.join('; '));
});

test('a replay reports a request field that disappears or appears, and refuses another record version', async () => {
  const asking = (options) => pipelineFromSource(source(`return agent('p', ${JSON.stringify({ label: 'w', ...options })});`));
  const host = { agent: async () => 1 };
  for (const [first, second] of [[{ agentType: 'a' }, {}], [{}, { agentType: 'a' }]]) {
    const again = replayHost(await recordReview(asking(first), {}, host));
    await asking(second).run({}, again);
    assert.deepEqual(again.differences().map(({ kind }) => kind), ['agentType']);
  }
  assert.throws(() => replayHost({ version: 0, calls: [] }), /record version 0/);
});

test('recording keeps a host whose calls are class methods', async () => {
  class Host {
    answer = 7;
    async agent() { return this.answer; }
    async parallel(thunks) { return Promise.all([...thunks.map((thunk) => thunk()), this.answer]); }
  }
  const record = await recordReview(pipelineFromSource(source(`return parallel([() => agent('p', { label: 'w' })]);`)), {}, new Host());
  assert.deepEqual(record.envelope, [7, 7]);
});

test('a value in place of a parallel member is an error', async () => {
  await assert.rejects(parallel([() => 1, 2]), /zero-argument functions/);
});

test('a repeated label is a later attempt', async () => {
  const twice = pipelineFromSource(source(`return [await agent('one', { label: 'w' }), await agent('two', { label: 'w' })];`));
  let n = 0;
  const record = await recordReview(twice, {}, { agent: async () => (n += 1) });
  assert.deepEqual(record.calls.map(({ attempt, prompt, result }) => [attempt, prompt, result]), [[0, 'one', 1], [1, 'two', 2]]);
  assert.deepEqual(await twice.run({}, replayHost(record)), [1, 2]);
});

test('a review stored by Claude Code becomes a record', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'stored-review-'));
  try {
    const session = join(dir, 'subagents/workflows/wf_1');
    mkdirSync(session, { recursive: true });
    mkdirSync(join(dir, 'workflows'));
    const script = source(`const a = await agent('one\\n  two', { label: 'w' }); let b;
      b = await agent('three\\u2028four', { label: 'w' }); return { a, b };`);
    const path = join(dir, 'workflows/wf_1.json');
    writeFileSync(path, JSON.stringify({ script, args: '{"x":1}', result: { a: 'A', b: null } }));
    writeFileSync(join(session, 'journal.jsonl'), [{ type: 'started', agentId: '1', label: 'w' },
      { type: 'result', agentId: '1', result: 'A' }, { type: 'started', agentId: '2', label: 'w' }].map((row) => JSON.stringify(row)).join('\n'));
    const prompt = (text) => JSON.stringify({ message: { content: `[frame] The computed task text follows:\n${text}` } });
    writeFileSync(join(session, 'agent-1.jsonl'), prompt('  one\n    two'));
    writeFileSync(join(session, 'agent-2.jsonl'), prompt('  three\n  four'));
    const { record, differences, sameEnvelope } = await replayStoredReview(path);
    assert.deepEqual([differences, sameEnvelope, record.args], [[], true, { x: 1 }]);
    assert.equal(record.calls[0].prompt, 'one\n  two');
    assert.equal(record.calls[1].prompt, 'three\u2028four');
  } finally { rmSync(dir, { recursive: true, force: true }); }
});
