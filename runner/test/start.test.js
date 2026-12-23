import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, readdirSync, readFileSync, symlinkSync } from 'node:fs';
import { join } from 'node:path';
import { AgentFailure } from '../dispatch.js';
import { startReview } from '../start.js';
import { reviewedRepo, standIn } from './helpers/reviewedRepo.js';

function start(change = (adapter) => adapter, over = {}) {
  const repo = reviewedRepo();
  const adapter = standIn();
  const contexts = [];
  const makeAdapter = (context) => { contexts.push(context); return { ...adapter, ...change(adapter, repo) }; };
  return { repo, adapter, contexts, result: startReview({ ...repo, makeAdapter, ...over }) };
}

const report = (repo) => {
  const name = readdirSync(repo.outputDir).find((file) => file.startsWith('code-gauntlet-report-'));
  return name && readFileSync(join(repo.outputDir, name), 'utf8');
};

test('a review runs from a branch to saved files, with only the model stood in for', async () => {
  const { repo, contexts, result } = start();
  const { ok, error, reviewed, calls } = await result;
  assert.deepEqual([ok, error, reviewed], [true, null, true]);
  assert.deepEqual(calls.filter((call) => call.error), []);
  assert.equal(calls[0].label, 'rate-risk');
  assert.ok(calls.some((call) => call.label.startsWith('challenge-')));
  // The runner runs the scripts itself, so no agent is asked to.
  assert.ok(calls.every((call) => call.agentType !== 'code-gauntlet:executor'));
  assert.match(report(repo), /finding F1/);
  assert.match(report(repo), /the host ran the pipeline scripts directly/);
  assert.equal(contexts[0].repoRoot, repo.repoRoot);
  assert.deepEqual(contexts[0].readable, [repo.outputDir]);
  assert.equal(existsSync(contexts[0].history.env.GIT_DIR), false);
});

test('a change with nothing to review ends well and asks no model', async () => {
  const repo = reviewedRepo();
  const result = await startReview({ ...repo, target: { kind: 'local' }, makeAdapter: () => assert.fail('asked a model') });
  assert.equal(result.ok, true);
  assert.equal(result.reviewed, false);
  assert.match(result.reason, /no change|nothing/i);
});

test('a second review into the same folder is refused and leaves the first whole', async () => {
  const { repo, adapter, result } = start();
  await result;
  const first = report(repo);
  await assert.rejects(startReview({ ...repo, makeAdapter: () => adapter }), /already holds a review/);
  assert.ok(first.length > 0);
  assert.equal(report(repo), first);
});

test('an output folder that is a link planted in the repository is refused', async () => {
  const repo = reviewedRepo();
  const elsewhere = join(repo.outputDir, '..', 'elsewhere');
  mkdirSync(elsewhere);
  const outputDir = join(repo.repoRoot, 'out');
  symlinkSync(elsewhere, outputDir);
  await assert.rejects(startReview({ ...repo, outputDir, makeAdapter: () => standIn() }), /link/);
  assert.deepEqual(readdirSync(elsewhere), []);
});

test('an input that cannot be prepared is reported', async () => {
  await assert.rejects(start(undefined, { target: { kind: 'branch', branch: 'gone', base: 'main' } }).result, /does not resolve to a commit/);
});

test('a permanent failure ends the review with its reason and no report', async () => {
  for (const label of ['rate-risk', 'validate-batch-']) {
    const { repo, result } = start((adapter) => ({ run: async (call) => {
      if (call.label.startsWith(label)) throw new AgentFailure('unknown model', { permanent: true });
      return adapter.run(call);
    } }));
    const outcome = await result.catch((error) => ({ ok: false, error: error.message }));
    assert.deepEqual([outcome.ok, outcome.error], [false, 'unknown model'], label);
    assert.equal(report(repo), undefined);
  }
});
