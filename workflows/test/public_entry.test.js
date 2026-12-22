// Exercises the generated bundle's public entry, not only the importable source seam.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { loadPipeline } from '../host/pipelineHost.js';
import { validArgs } from './helpers/argsFixtures.js';
import { makeCtx, makeFinding } from './helpers/pipelineMock.js';
import { challengeOutput } from './helpers/persistFixtures.js';
import { runWith } from '../src/run.js';

const pipeline = loadPipeline();

for (const variant of ['signed', 'stale', 'missing']) test(`public checkpoint proof: ${variant}`, async () => {
  const description = 'Full diagnosis with backslashes C:\\tmp\\out and line breaks\r\n'.repeat(40);
  const args = validArgs({ checkpoints: { challenge: challengeOutput({ findings: [makeFinding('LONG', { description })] }) } });
  if (variant === 'stale') args.checkpoints.phases.challenge.findings[0].description = 'short';
  if (variant === 'missing') delete args.checkpoints.checksum;
  let payload;
  const ctx = makeCtx(args, { onPersist: (value) => { payload = value; } });
  const out = await pipeline.run(args, ctx);
  assert.equal(out.ok, variant === 'signed');
  if (variant === 'signed') {
    assert.equal(payload.findings[0].description, description);
    assert.equal(ctx.calls.some((call) => call.label.startsWith('challenge-')), false);
  } else {
    assert.match(out.error, /^checkpoint-checksum:/);
    assert.equal(out.failingPhase, 'checkpoints');
    assert.deepEqual(ctx.calls, []);
  }
});

test('public built entry injects the source pipeline version into persisted report.md', async () => {
  const args = validArgs();
  let persisted = null;
  const ctx = makeCtx(args, { onPersist: (payload) => { persisted = payload; } });
  const out = await pipeline.run(args, ctx);
  assert.equal(out.ok, true);
  const source = readFileSync(new URL('../src/pipeline_entry.js', import.meta.url), 'utf8');
  const version = source.match(/const PIPELINE_VERSION = ['"]([^'"]+)['"]/)[1];
  assert.ok(persisted.report.includes(`pipeline_version=${version} (bundle)`));
});

test('source runWith default context pins unknown pipeline version as the receipt fallback', async () => {
  const args = validArgs();
  let persisted = null;
  const ctx = makeCtx(args, { onPersist: (payload) => { persisted = payload; } });
  const saved = { agent: globalThis.agent, parallel: globalThis.parallel, pipeline: globalThis.pipeline };
  globalThis.agent = ctx.agent;
  globalThis.parallel = ctx.parallel;
  delete globalThis.pipeline;
  try {
    const out = await runWith(undefined, args);
    assert.equal(out.ok, true);
  } finally {
    for (const [key, value] of Object.entries(saved)) {
      if (value === undefined) delete globalThis[key];
      else globalThis[key] = value;
    }
  }
  assert.ok(persisted.report.includes('pipeline_version=unknown (bundle)'));
});
