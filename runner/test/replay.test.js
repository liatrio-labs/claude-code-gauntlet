import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadPipeline, recordReview } from '../../workflows/host/pipelineHost.js';
import { validArgs } from '../../workflows/test/helpers/argsFixtures.js';
import { makeCtx } from '../../workflows/test/helpers/pipelineMock.js';

const CLI = fileURLToPath(new URL('../cli.js', import.meta.url));
const folder = () => mkdtempSync(join(tmpdir(), 'runner-'));

async function record(options = {}, over = {}) {
  const args = validArgs({ persist: { returnPrimaries: true }, ...over });
  return recordReview(loadPipeline(), args, makeCtx(args, options));
}

function replay(value) {
  const dir = folder();
  const path = join(dir, 'record.json');
  writeFileSync(path, JSON.stringify(value));
  return new Promise((resolve) => {
    execFile(process.execPath, [CLI, 'replay', path, '--output-dir', join(dir, 'out')],
      (error, stdout) => resolve({ code: error?.code ?? 0, result: JSON.parse(stdout) }));
  });
}

test('a recorded review replays to the same files in a new folder', async () => {
  const recorded = await record();
  const { code, result } = await replay(recorded);
  assert.deepEqual([code, result.failures, result.saved], [0, [], true]);
  const { artifactPaths, persistReturn } = recorded.envelope;
  const saved = (path) => readFileSync(join(result.outputDir, path.split('/').at(-1)), 'utf8');
  for (const path of [artifactPaths.findings, artifactPaths.report]) {
    assert.equal(saved(path), persistReturn.entries.find((entry) => entry.path === path).text);
  }
  assert.equal(JSON.parse(saved(artifactPaths.postReview)).length, JSON.parse(saved(artifactPaths.findings)).length);
});

test('a recorded output folder may end in a slash', async () => {
  const { code, result } = await replay(await record({}, { outputDir: '/repo/.code-gauntlet/' }));
  assert.deepEqual([code, result.failures, result.saved], [0, [], true]);
});

test('a recorded failure replays as the same failure', async () => {
  const recorded = await record({ agentThrowLabel: 'code-gauntlet:security-reviewer' });
  assert.ok(recorded.calls.some((call) => call.error));
  assert.deepEqual((await replay(recorded)).result.failures, []);
});

test('a changed request, a missing call, an extra call and a changed result each fail the replay', async () => {
  const recorded = await record();
  const summary = recorded.calls.findIndex((call) => call.label === 'summarize');
  const cases = [
    [(r) => { r.calls[summary].prompt += '!'; }, 'call summarize#0: prompt'],
    [(r) => { r.calls.splice(summary, 1); }, 'call summarize#0: unrecorded'],
    [(r) => { r.calls.push({ ...r.calls[summary], label: 'extra' }); }, 'call extra#0: unused'],
    [(r) => { r.envelope.stats.discovered += 1; }, 'the result differs from the record at $.stats.discovered'],
  ];
  for (const [change, expected] of cases) {
    const changed = structuredClone(recorded);
    change(changed);
    const { code, result } = await replay(changed);
    assert.deepEqual([code, result.saved], [1, false]);
    assert.ok(result.failures.includes(expected), `${expected}: ${result.failures}`);
  }
});

test('a record with an incomplete request is refused', async () => {
  const recorded = await record();
  delete recorded.calls[0].schema;
  assert.match((await replay(recorded)).result.failures[0], /does not hold its whole request/);
});

test('bad usage exits 2', async () => {
  const usage = await new Promise((resolve) => { execFile(process.execPath, [CLI, 'review'], (error) => resolve(error.code)); });
  assert.equal(usage, 2);
});
