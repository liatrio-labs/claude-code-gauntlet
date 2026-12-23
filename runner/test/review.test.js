import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync, symlinkSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { runReview } from '../review.js';
import { AgentFailure } from '../dispatch.js';
import { prepareReview } from '../prepare.js';
import { reviewedRepo, standIn } from './helpers/reviewedRepo.js';

async function setup() {
  const { repoRoot, outputDir, target } = reviewedRepo();
  const rateRisk = async () => ({ riskTable: [{ path: 'a.js', risk: 'high' }], summary: 'One file.' });
  const { args } = await prepareReview({ target, repoRoot, outputDir, rateRisk });
  return { args, adapter: standIn() };
}

const read = (args, name) => readFileSync(join(args.outputDir, name), 'utf8');

test('a review records what it ran and ends with verified files', async () => {
  const { args, adapter } = await setup();
  const result = await runReview({ args, adapter });
  assert.deepEqual([result.ok, result.error], [true, null]);
  assert.deepEqual(adapter.violations, []);
  for (const name of ['findings', 'post-review', 'checkpoint-all']) {
    assert.doesNotThrow(() => JSON.parse(read(args, `code-gauntlet-${name}-${args.headShaShort}.json`)));
  }
  const manifest = JSON.parse(read(args, 'runner-manifest.json'));
  assert.deepEqual([manifest.host, manifest.headShaShort], ['stand-in', args.headShaShort]);
});

test('an output folder holds one review', async () => {
  const { args, adapter } = await setup();
  await runReview({ args, adapter });
  await assert.rejects(runReview({ args, adapter }), /already holds a review/);

  const claude = await setup();
  writeFileSync(join(claude.args.outputDir, `code-gauntlet-report-${claude.args.headShaShort}.md`), 'made by Claude Code');
  await assert.rejects(runReview(claude), /already holds a review/);
});

test('a link planted in the output folder is not written through', async () => {
  const { args, adapter } = await setup();
  const target = join(args.outputDir, '..', 'precious');
  writeFileSync(target, 'keep');
  symlinkSync(target, join(args.outputDir, 'runner-envelope.json'));
  await assert.rejects(runReview({ args, adapter }), /already holds a review/);
  assert.equal(readFileSync(target, 'utf8'), 'keep');
});

test('a stop during saving still leaves a whole review', async (t) => {
  const { args, adapter } = await setup();
  const stopper = new AbortController();
  const watch = setInterval(() => { if (existsSync(join(args.outputDir, 'runner-envelope.json'))) stopper.abort(new Error('stopped')); }, 1);
  t.after(() => clearInterval(watch));
  const result = await runReview({ args, adapter, signal: stopper.signal });
  assert.equal(stopper.signal.aborted, true);
  assert.equal(result.ok, true);
  assert.match(read(args, `code-gauntlet-report-${args.headShaShort}.md`), /pipeline_version=/);
});

test('a stopped review is not saved', async () => {
  const { args, adapter } = await setup();
  const run = async (call) => {
    if (call.label.startsWith('validate-batch-')) throw new AgentFailure('unknown model', { permanent: true });
    return adapter.run(call);
  };
  const result = await runReview({ args, adapter: { ...adapter, run } });
  assert.deepEqual([result.ok, result.error], [false, 'unknown model']);
  assert.deepEqual(readdirSync(args.outputDir).filter((name) => /envelope|report/.test(name)), []);
});

test('a review past its deadline stops', async () => {
  const { args, adapter } = await setup();
  const run = ({ signal }) => new Promise((_, reject) => {
    const timer = setTimeout(() => {}, 10_000);
    signal.addEventListener('abort', () => { clearTimeout(timer); reject(signal.reason); });
  });
  const result = await runReview({ args, adapter: { ...adapter, run }, limits: { reviewTimeoutMs: 100 } });
  assert.deepEqual([result.ok, result.error], [false, 'the review took longer than 100 ms']);
});
