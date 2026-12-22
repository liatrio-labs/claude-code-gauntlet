import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DIMENSIONS, MODEL_PROFILES, modelProfile } from '../src/registry.js';
import { WEB_ORIGIN_RE, profileFor, resolvePolicy, modelFor } from '../src/registry.js';

const POLICY_ROWS = [
  { name: 'third-party alias override', agent: 'code-gauntlet:bug-detector',
    input: { provider: 'bedrock', subagentModelEnv: 'sonnet' }, expected: { model: 'sonnet' } },
  { name: 'vertex stage default', agent: 'code-gauntlet:executor', input: { provider: 'vertex' },
    expected: { model: 'sonnet' } },
  { name: 'copied dimension', agent: 'code-gauntlet:bug-detector', input: {},
    table: DIMENSIONS.map((row) => ({ ...row, modelOverride: row.dimension === 'bug' ? 'haiku' : row.modelOverride })),
    expected: { model: 'claude-haiku-4-5-20251001' } },
];
for (const { name, agent, input, table, expected } of POLICY_ROWS) {
  test(`policy: ${name}`, () => {
    assert.deepEqual(resolvePolicy(agent, input, table), expected);
    assert.equal(modelFor(agent, { ...input, subagentModel: input?.subagentModelEnv }, table), expected.model);
  });
}

const PATTERN_ROWS = [
  { name: 'origin port bound', pattern: WEB_ORIGIN_RE, input: 'https://git.example:65535', expected: true },
  { name: 'origin port overflow', pattern: WEB_ORIGIN_RE, input: 'https://git.example:65536', expected: false },
];
for (const { name, pattern, input, expected } of PATTERN_ROWS) {
  test(`pattern: ${name}`, () => assert.equal(pattern.test(input), expected));
}

test('supplemental reviewer dispatch and row shape are closed', async () => {
  const { discoveryReviewer, DISCOVERY_REVIEWERS } = await import('../src/registry.js');
  const row = DISCOVERY_REVIEWERS[0];
  for (const invalid of [{ ...row, dispatch: 'later' }, { ...row, unknown: true }, { ...row, tools: undefined },
    { ...row, dimensions: ['unknown'] }, { ...row, dimensions: [] }, { ...row, optIn: undefined }, { ...row, guidance: undefined }]) {
    assert.throws(() => discoveryReviewer(invalid), /Invalid discovery reviewer/);
  }
});

test('model profile rows are deep-frozen and reject invalid settings', () => {
  const row = MODEL_PROFILES['claude-sonnet-5-5'];
  assert.ok(Object.isFrozen(MODEL_PROFILES) && Object.isFrozen(row) && Object.isFrozen(row.effort));
  for (const overrides of [
    { extra: true }, { effort: { validator: 'extreme' } },
    { challenge: 'sometimes' }, { inlineBar: [{ agents: 0 }] },
    { inlineBar: [{ consequences: ['unknown'] }] }, { reviewers: ['bug-detector'] }, { reviewers: [] }, { inlineBar: [] },
  ]) assert.throws(() => modelProfile({ ...row, ...overrides }), /Invalid model profile/);
});

test('pipeline settings follow the resolved model, including a bare alias on another provider', () => {
  const profiles = { ...MODEL_PROFILES, 'claude-opus-5-5': { ...MODEL_PROFILES['claude-opus-5-5'], challenge: 'off' } };
  const challengeFor = (policy) => profileFor(policy, profiles).challenge;
  assert.equal(challengeFor({ subagentModel: 'opus' }), 'off');
  assert.equal(challengeFor({ provider: 'bedrock', subagentModel: 'opus' }), 'off');
  assert.equal(challengeFor({ provider: 'bedrock' }), 'finding');
  assert.equal(challengeFor({ subagentModel: 'custom-deployment' }), 'finding');
});
