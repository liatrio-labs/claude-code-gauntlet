import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { runReview } from '../review.js';
import { AgentFailure } from '../dispatch.js';
import { validArgs } from '../../workflows/test/helpers/argsFixtures.js';
import { asDispatched, makeCtx, makeFinding } from '../../workflows/test/helpers/pipelineMock.js';

function setup() {
  const args = validArgs({ outputDir: join(mkdtempSync(join(tmpdir(), 'runner-')), 'review'), persist: {} });
  const mock = makeCtx(args, { findings: [makeFinding('F1', { evidence: 'a.js line 1' })] });
  const adapter = { name: 'stand-in', run: async ({ prompt, signal: _, ...call }) => ({ value: asDispatched(await mock.agent(prompt, call), call.schema) }) };
  return { args, mock, adapter };
}

const read = (args, name) => readFileSync(join(args.outputDir, name), 'utf8');

test('a review runs from its input to verified files on disk', async () => {
  const { args, mock, adapter } = setup();
  const result = await runReview({ args, adapter });
  assert.equal(result.error, null);
  assert.equal(result.ok, true);
  assert.deepEqual(mock.violations, []);
  assert.deepEqual(result.calls.filter((call) => call.error), []);
  assert.ok(result.calls.some((call) => call.label.startsWith('challenge-')));
  assert.match(read(args, `code-gauntlet-report-${args.headShaShort}.md`), /pipeline_version=/);
  for (const name of ['findings', 'post-review', 'checkpoint-all']) {
    assert.doesNotThrow(() => JSON.parse(read(args, `code-gauntlet-${name}-${args.headShaShort}.json`)));
  }
  const manifest = JSON.parse(read(args, 'runner-manifest.json'));
  assert.deepEqual([manifest.host, manifest.headShaShort], ['stand-in', args.headShaShort]);
});

test('an output folder holds one review', async () => {
  const { args, adapter } = setup();
  await runReview({ args, adapter });
  await assert.rejects(runReview({ args, adapter }), /already holds a review/);

  const claude = setup();
  mkdirSync(claude.args.outputDir);
  writeFileSync(join(claude.args.outputDir, 'code-gauntlet-report-abc1234.md'), 'made by Claude Code');
  await assert.rejects(runReview(claude), /already holds a review/);
});

test('a link planted in the output folder is not written through', async () => {
  const { args, adapter } = setup();
  const target = join(args.outputDir, '..', 'precious');
  writeFileSync(target, 'keep');
  mkdirSync(args.outputDir);
  symlinkSync(target, join(args.outputDir, 'runner-envelope.json'));
  await assert.rejects(runReview({ args, adapter }), { code: 'EEXIST' });
  assert.equal(readFileSync(target, 'utf8'), 'keep');
});

test('a stop during saving still leaves a whole review', async (t) => {
  const { args, adapter } = setup();
  const stopper = new AbortController();
  const watch = setInterval(() => { if (existsSync(join(args.outputDir, 'runner-envelope.json'))) stopper.abort(new Error('stopped')); }, 1);
  t.after(() => clearInterval(watch));
  const result = await runReview({ args, adapter, signal: stopper.signal });
  assert.equal(stopper.signal.aborted, true);
  assert.equal(result.ok, true);
  assert.match(read(args, `code-gauntlet-report-${args.headShaShort}.md`), /pipeline_version=/);
});

test('a stopped review is not saved, even though the pipeline tolerates failed agents', async () => {
  const { args, adapter } = setup();
  const run = async (call) => {
    if (call.label.startsWith('validate-batch-')) throw new AgentFailure('unknown model', { permanent: true });
    return adapter.run(call);
  };
  const result = await runReview({ args, adapter: { ...adapter, run } });
  assert.deepEqual([result.envelope.ok, result.ok, result.error], [true, false, 'unknown model']);
  assert.deepEqual(readdirSync(args.outputDir), ['runner-manifest.json']);
});

test('a review past its deadline stops', async () => {
  const { args, adapter } = setup();
  const run = ({ signal }) => new Promise((_, reject) => {
    const timer = setTimeout(() => {}, 10_000);
    signal.addEventListener('abort', () => { clearTimeout(timer); reject(signal.reason); });
  });
  const result = await runReview({ args, adapter: { ...adapter, run }, limits: { reviewTimeoutMs: 100 } });
  assert.deepEqual([result.ok, result.error], [false, 'the review took longer than 100 ms']);
});
