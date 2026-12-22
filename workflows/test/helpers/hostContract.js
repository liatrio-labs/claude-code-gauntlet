// The guarantees in host/pipelineHost.js as a test suite. Any host registers it with a factory:
//
//   hostContract('codex', (answer) => makeCodexHost({ run: answer }));
//
// `answer(prompt, options)` stands in for the model. The factory must pass it through the host's
// real request and answer handling, or the suite proves nothing about that host.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { loadPipeline, parallel, plainCopy } from '../../host/pipelineHost.js';
import { validArgs } from './argsFixtures.js';
import { asDispatched, makeCtx, makeFinding } from './pipelineMock.js';
import { challengeOutput } from './persistFixtures.js';

const NULLABLE = { type: 'object', required: ['path', 'inDiff'], additionalProperties: false,
  properties: { path: { type: ['string', 'null'] }, inDiff: { type: ['boolean', 'null'] }, note: { type: 'string' } } };
const REQUEST = { label: 'probe', agentType: 'code-gauntlet:executor', model: 'sonnet', schema: NULLABLE };

// The first reviewer asked reports every finding, so the same answers drive a full set of
// reviewers and a design with one.
function reviewAnswers(args, findings) {
  const { agent } = makeCtx(args, { findings });
  let reported = false;
  return async (prompt, options) => {
    if (!options.schema.properties.findings) return asDispatched(await agent(prompt, options), options.schema);
    const mine = reported ? [] : findings;
    reported = true;
    return asDispatched({ findings: mine, complete: true, total_seen: mine.length,
      ...(options.schema.properties.removed_test_audit ? { removed_test_audit: [] } : {}) }, options.schema);
  };
}

async function review(pipeline, makeHost, { over, findings, change = (answer) => answer }) {
  const args = validArgs({ persist: { returnPrimaries: true }, ...over });
  const labels = [];
  const answer = change(reviewAnswers(args, findings));
  const host = makeHost(async (prompt, options) => {
    labels.push(options.label);
    return answer(prompt, options);
  });
  return { labels, envelope: await pipeline.run(args, host) };
}

const failing = (match, outcome) => (answer) => async (prompt, options) =>
  (match(options) ? outcome() : answer(prompt, options));
const isReviewer = ({ schema }) => Boolean(schema.properties.findings);
const labelled = (prefix) => ({ label }) => label.startsWith(prefix);
const lost = () => { throw new Error('connection lost'); };

export function hostContract(name, makeHost, { pipeline = loadPipeline() } = {}) {
  const findings = ['F1', 'F2', 'F3'].map((id) => makeFinding(id, { evidence: 'The caller passes null.' }));

  test(`${name}: agent delivers the request and returns a plain answer`, async () => {
    let seen;
    const answer = { path: null, inDiff: null };
    const host = makeHost(async (prompt, options) => { seen = { prompt, ...options }; return answer; });
    const prompt = '\n  line one\n  line "two" \\ \u2028 \u{1F600}\n ';
    const got = await host.agent(prompt, REQUEST);
    for (const [field, value] of Object.entries({ prompt, ...REQUEST })) assert.deepEqual(seen[field], value, field);
    // A null that the schema allows is an answer; dropping it would change what the pipeline reads.
    assert.deepEqual(got, answer);
    assert.notEqual(got, answer);
  });

  test(`${name}: agent accepts a request without a model`, async () => {
    const host = makeHost(async () => ({ path: 'a.js', inDiff: true }));
    assert.deepEqual(await host.agent('p', { ...REQUEST, model: undefined }), { path: 'a.js', inDiff: true });
  });

  test(`${name}: agent gives null for no answer and rejects with the reason for a failure`, async () => {
    assert.equal(await makeHost(async () => null).agent('p', REQUEST), null);
    await assert.rejects(makeHost(lost).agent('p', REQUEST), /connection lost/);
  });

  test(`${name}: parallel keeps input order and isolates each failed member`, async () => {
    const host = makeHost(async () => null);
    const later = (value) => new Promise((resolve) => { setImmediate(() => resolve(value)); });
    assert.deepEqual(await host.parallel([
      () => later('slow'), () => 'fast', () => { throw new Error('thrown'); }, async () => lost(),
      () => undefined, () => ({ ids: new Set(['F1']) }),
    ]), ['slow', 'fast', null, null, null, { ids: {} }]);
    assert.deepEqual(await host.parallel([]), []);
  });

  // Counts worked out by hand from the limits, so a host that drops or repeats a call is caught
  // even where the reference host would do the same.
  test(`${name}: a review makes the calls its limits allow`, async () => {
    const { labels, envelope } = await review(pipeline, makeHost, { findings,
      over: { limits: { verifySliceSize: 2, validateBatch: 2, challengeCap: 2 } } });
    assert.equal(envelope.ok, true, envelope.error);
    const count = (prefix) => labels.filter((label) => label.startsWith(prefix)).length;
    assert.equal(count('verify-slice-'), 2);
    assert.equal(count('validate-batch-'), 2);
    assert.equal(count('challenge-'), 2);
    assert.equal(count('artifact-writer'), 0);
  });

  test(`${name}: a resumed review repeats no finished phase`, async () => {
    const { labels, envelope } = await review(pipeline, makeHost, { findings,
      over: { checkpoints: { challenge: challengeOutput({ findings }) } } });
    assert.equal(envelope.ok, true, envelope.error);
    assert.deepEqual(labels.filter((label) => label.startsWith('challenge-')), []);
  });

  const reference = (answer) => ({ parallel, agent: async (prompt, options) => plainCopy(await answer(prompt, options)) });
  for (const [scenario, change] of [
    ['ordinary answers', undefined],
    ['no answer from a reviewer', failing(isReviewer, () => null)],
    ['a failed reviewer', failing(isReviewer, lost)],
    ['a failed validator', failing(labelled('validate-batch-'), lost)],
    ['no answer from a challenger', failing(labelled('challenge-'), () => null)],
    ['a failed verification', failing(labelled('verify-slice-'), lost)],
  ]) {
    test(`${name}: same review as the reference host after ${scenario}`, async () => {
      const options = { findings, change };
      const [expected, actual] = [await review(pipeline, reference, options), await review(pipeline, makeHost, options)];
      assert.deepEqual(actual.envelope, expected.envelope);
      assert.deepEqual(actual.labels.sort(), expected.labels.sort());
    });
  }
}
