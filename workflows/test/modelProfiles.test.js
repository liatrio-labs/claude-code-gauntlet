import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DIMENSIONS, MODEL_PROFILES } from '../src/registry.js';
import { runWith } from '../src/run.js';
import { makeCtx, makeFinding } from './helpers/pipelineMock.js';
import { validArgs, prIdentity } from './helpers/argsFixtures.js';
import { decodeMeasurement } from './helpers/decodeMeasurement.js';
import { withPreparedPlan } from './helpers/diskDiscovery.js';

const sonnet = 'claude-sonnet-5-5';
const opus = 'claude-opus-5-5';
const profile = (settings, id = sonnet) => ({ ...MODEL_PROFILES, [id]: { ...MODEL_PROFILES[id], ...settings } });
const confirmed = (consequence = 'present_failure') => ({ claim: 'confirmed', consequence,
  justification: 'Inspected the caller', ...(consequence === 'latent' ? { latent_condition: 'A new caller' } : {}) });
const groups = (...ids) => ({ groups: ids.map((finding_ids) => ({ finding_ids })) });

async function review({ args = validArgs(), profiles, findings, reply, validate, challenge, other, plan } = {}) {
  args = { ...args, delivery: { tier: 'all', prIdentity: prIdentity() } };
  let payload;
  const ctx = makeCtx(args, { findings, onPersist: (value) => { payload = value; } });
  if (profiles) ctx.modelProfiles = profiles;
  const agent = ctx.agent;
  ctx.agent = async (prompt, options) => {
    const result = await agent(prompt, options);
    if (options.label === 'group-findings' && reply !== undefined) return reply;
    if (options.label.startsWith('validate-') && validate) {
      const ids = [...prompt.matchAll(/^- (\S+) \[/gm)].map((m) => m[1]);
      return { validations: ids.flatMap((finding_id) => {
        const verdict = validate(finding_id);
        return verdict ? [{ finding_id, ...verdict }] : [];
      }) };
    }
    if (options.agentType === 'code-gauntlet:challenger' && challenge) return challenge(prompt);
    if (other?.agentType === options.agentType) return { findings: other.findings, complete: true, total_seen: other.findings.length };
    return result;
  };
  const out = await (plan ? withPreparedPlan(ctx, { ...args, discoveryPlan: plan }, runWith) : runWith(ctx, args));
  assert.equal(out.ok, true, JSON.stringify(out));
  return { out, payload, calls: ctx.calls };
}

const challengerCalls = (calls) => calls.filter((c) => c.agentType === 'code-gauntlet:challenger');
const grouperCalls = (calls) => calls.filter((c) => c.agentType === 'code-gauntlet:grouper');

async function replay(result, profiles) {
  const resumed = await review({ args: validArgs({ checkpoints: result.payload.checkpoints }), profiles });
  assert.equal(challengerCalls(resumed.calls).length, 0);
  assert.equal(grouperCalls(resumed.calls).length, 0);
  assert.deepEqual(resumed.payload.findings, result.payload.findings);
  assert.deepEqual(resumed.payload.postReview, result.payload.postReview);
}

test('shipped and omitted pipeline settings dispatch and persist the same review', async () => {
  const shipped = await review();
  const omitted = await review({ profiles: { [sonnet]: { effort: MODEL_PROFILES[sonnet].effort } } });
  assert.deepEqual(omitted, shipped);
  assert.equal(challengerCalls(shipped.calls).length, 2);
  assert.equal(grouperCalls(shipped.calls).length, 1);
  assert.ok(shipped.calls.indexOf(grouperCalls(shipped.calls)[0]) > shipped.calls.indexOf(challengerCalls(shipped.calls)[1]));
  assert.ok(shipped.payload.postReview.findings.every((f) => f.disposition === 'deliver'));
});

test('issue challenge groups before dispatch, spreads verdicts, and stores the grouping for replay', async () => {
  const profiles = profile({ challenge: 'issue' }, opus);
  const args = validArgs({ policy: { subagentModel: 'opus' }, limits: { challengeCap: 2 }, measurementTrace: true });
  const result = await review({ args, profiles, findings: ['A', 'B', 'C'].map((id) => makeFinding(id)),
    reply: groups(['A', 'B']), validate: () => confirmed('latent'), challenge: () => ({ verdict: confirmed() }) });
  const { calls, out, payload } = result;
  assert.equal(grouperCalls(calls).length, 1);
  assert.equal(challengerCalls(calls).length, 2);
  assert.ok(calls.indexOf(grouperCalls(calls)[0]) < calls.indexOf(challengerCalls(calls)[0]));
  assert.match(challengerCalls(calls)[0].prompt, /Claim: finding A/);
  assert.match(challengerCalls(calls)[1].prompt, /Claim: finding C/);
  assert.equal(out.stats.challenge.completed, 2);
  assert.equal(out.stats.challenge.challenge_survived, 3);
  const byId = Object.fromEntries(payload.findings.map((f) => [f.id, f]));
  assert.equal(byId.B.challenge_finding_id, 'A');
  assert.deepEqual(byId.B.challenge_verdict, byId.A.challenge_verdict);
  assert.equal(byId.B.verdict.consequence, 'present_failure');
  assert.equal(byId.B.delivery_group.lead_id, 'A');
  assert.deepEqual(payload.checkpoints.phases.challenge.grouping_reply, groups(['A', 'B']));
  const trace = decodeMeasurement(out.measurement);
  assert.ok(trace.versions.some((v) => v.finding.id === 'B' && v.finding.challenge_finding_id === 'A'));
  await replay(result, profiles);
});

test('a grouped finding the validator skipped gets its own challenger', async () => {
  const profiles = profile({ challenge: 'issue' });
  const { calls, payload } = await review({ profiles, findings: ['A', 'B', 'C'].map((id) => makeFinding(id)),
    reply: groups(['A', 'B', 'C']), validate: (id) => id === 'B' ? null : confirmed(),
    challenge: (prompt) => prompt.includes('finding B') ? null : ({ verdict: confirmed() }) });
  assert.equal(challengerCalls(calls).length, 2);
  assert.deepEqual(Object.fromEntries(payload.findings.map((f) => [f.id, [f.challenge, f.disposition]])),
    { A: ['survived', 'deliver'], B: ['failed', 'held_back'], C: ['survived', 'deliver'] });
});

test('issue challenge failures and cap withhold whole groups; invalid grouping dispatches per finding', async () => {
  const profiles = profile({ challenge: 'issue' });
  const findings = ['A', 'B', 'C', 'D'].map((id) => makeFinding(id));
  const failed = await review({ profiles, findings, args: validArgs({ limits: { challengeCap: 1 } }),
    reply: groups(['A', 'B'], ['C', 'D']), challenge: () => null });
  assert.equal(challengerCalls(failed.calls).length, 1);
  assert.equal(failed.out.stats.challenge.skipped, 4);
  assert.match(failed.payload.report, /finding A, B unchallenged/);
  assert.deepEqual(failed.payload.findings.map((f) => [f.id, f.challenge, f.disposition]),
    [['A', 'failed', 'held_back'], ['B', 'failed', 'held_back'], ['C', 'capped', 'held_back'], ['D', 'capped', 'held_back']]);
  const fallback = await review({ profiles, findings, reply: groups(['A', 'absent']) });
  assert.equal(challengerCalls(fallback.calls).length, 4);
  assert.equal(grouperCalls(fallback.calls).length, 1);
  assert.equal(fallback.out.stats.challenge.grouping, 'positional');
});

test('disabled challenge uses validator routes and retains complete, grouped verdicts across replay', async () => {
  const profiles = profile({ challenge: 'off' });
  // A provider alias has no profile row and therefore uses the pinned Sonnet row.
  const args = validArgs({ policy: { provider: 'bedrock' }, measurementTrace: true });
  const result = await review({ args, profiles, findings: ['A', 'B', 'C', 'D'].map((id) => makeFinding(id)),
    reply: groups(['A', 'B']), validate: (id) => id === 'C' ? null
      : confirmed(id === 'D' ? 'no_practical_effect' : 'present_failure') });
  const { calls, out, payload } = result;
  assert.equal(challengerCalls(calls).length, 0);
  assert.equal(grouperCalls(calls).length, 1);
  assert.equal(out.stats.challenge.challenge_survived, 0);
  assert.equal(out.stats.challenge.challenge_off, 4);
  assert.equal(out.stats.challenge.skipped, 0);
  const byId = Object.fromEntries(payload.findings.map((f) => [f.id, f]));
  for (const id of ['A', 'B', 'C', 'D']) {
    assert.equal(byId[id].challenge, 'off');
    assert.equal(byId[id].challenge_verdict, undefined);
  }
  assert.deepEqual(['A', 'B', 'C', 'D'].map((id) => byId[id].disposition), ['deliver', 'deliver', 'held_back', 'report_only']);
  assert.equal(byId.B.delivery_group.lead_id, 'A');
  assert.deepEqual(byId.C.disposition_reasons, ['validation_skipped', 'held_back']);
  assert.match(payload.report, /the validator returned no verdict on this finding and challenge was disabled/);
  assert.doesNotMatch(payload.report, /sent to blind challenge|not challenge-verified/);
  const trace = decodeMeasurement(out.measurement);
  assert.equal(trace.snapshots.find((s) => s.stage === 'challenge').decisions.filter((d) => d.reason_code === 'challenge_off').length, 3);
  assert.ok(!trace.snapshots.flatMap((s) => s.decisions).some((d) => d.reason_code === 'challenge_failed'));
  assert.ok(trace.snapshots.flatMap((s) => s.decisions).some((d) => d.reason_code === 'validation_skipped'));
  await replay(result, profiles);
});

test('the final issue inline bar applies alternative rows to every deliverable member', async () => {
  const profiles = profile({ inlineBar: [{ agents: 2 }, { consequences: ['present_failure'] }] });
  const result = await review({ profiles, args: validArgs({ measurementTrace: true }),
    findings: ['A', 'B', 'C', 'D'].map((id) => makeFinding(id)),
    other: { agentType: 'code-gauntlet:cross-file-impact', findings: [makeFinding('E', { dimension: 'cross_file_impact', affected_consumers: ['caller.js'] })] },
    reply: groups(['A', 'B'], ['C', 'E']),
    validate: (id) => confirmed(id === 'D' ? 'present_failure' : 'latent'),
    challenge: (prompt) => ({ verdict: confirmed(prompt.includes('finding D') ? 'present_failure' : 'latent') }),
  });
  const { payload, out } = result;
  const byId = Object.fromEntries(payload.postReview.findings.map((f) => [f.id, f]));
  assert.deepEqual(['A', 'B', 'C', 'D', 'E'].map((id) => byId[id].disposition), ['body', 'body', 'deliver', 'deliver', 'deliver']);
  assert.deepEqual(byId.A.disposition_reasons, ['below_inline_bar']);
  assert.deepEqual(byId.B.disposition_reasons, ['below_inline_bar']);
  assert.equal(payload.postReview.review_summary.omitted, 0);
  assert.ok(!payload.postReview.review_summary.index.some((item) => item.lead_id === 'A'));
  const trace = decodeMeasurement(out.measurement);
  assert.equal(trace.snapshots.find((s) => s.stage === 'dispose').decisions.filter((d) => d.reason_code === 'below_inline_bar').length, 2);
  await replay(result, profiles);
});

test('the model reviewer roster excludes undispatched agents from degradation', async () => {
  const profiles = profile({ reviewers: ['code-gauntlet:bug-detector'] });
  const result = await review({ profiles,
    args: validArgs({ policy: { subagentModel: 'custom-deployment' }, contextLines: 10, contextReadPlanVersion: 1, contextReadChunks: [10] }),
    plan: { version: 2, status: 'available', fact_packets: [],
      regions: [{ id: 'unread', file: 'a.js', line_start: 1, line_end: 2, reads: [{ offset: 3, limit: 2, bytes: 100 }] }] },
  });
  const { calls, out, payload } = result;
  assert.deepEqual(calls.filter((c) => c.label.startsWith('code-gauntlet:')).map((c) => c.label), ['code-gauntlet:bug-detector']);
  assert.deepEqual(out.stats.degraded, []);
  assert.match(payload.report, /\| Test Coverage \| test-analyzer \| — \| Skipped — not dispatched in this run \|/);
  assert.match(payload.report, /\| Gap Hunter \| gap-hunter \| — \| Skipped — not dispatched in this run \|/);
  await replay(result, profiles);
});

test('a profile can hand the whole review to the general reviewer, whose lanes route like the specialists', async () => {
  const profiles = profile({ reviewers: ['code-gauntlet:general-reviewer'] });
  const lane = (dimension, extra) => ({ ...makeFinding(dimension, { dimension, ...extra }), id: undefined });
  const result = await review({ profiles, args: validArgs({ measurementTrace: true }),
    other: { agentType: 'code-gauntlet:general-reviewer', findings: [
      lane('bug', { test_kind: 'production_defect' }),
      lane('security', { attack_vector: 'A crafted request' }),
      lane('security'),
      lane('test_coverage', { test_kind: 'additional_case', criticality: 2, failure_scenario: 'An odd input' }),
    ] } });
  const { calls, out, payload } = result;
  const reviewers = calls.filter((c) => c.label.startsWith('code-gauntlet:'));
  assert.deepEqual(reviewers.map((c) => [c.agentType, c.model]), [['code-gauntlet:general-reviewer', opus]]);
  assert.deepEqual(out.stats.degraded, []);
  assert.deepEqual(payload.findings.map((f) => [f.id, f.dimension, f.disposition]).sort(), [
    ['general-reviewer-1', 'bug', 'deliver'], ['general-reviewer-2', 'security', 'deliver'],
    ['general-reviewer-4', 'test_coverage', 'report_only']]);
  assert.equal(payload.findings.find((f) => f.dimension === 'bug').test_kind, undefined);
  assert.match(payload.report, /\| General Review \| general-reviewer \| 3 \| /);
  assert.match(payload.report, /\| Correctness & Error Handling \| bug-detector \| — \| Skipped/);
  assert.match(payload.report, /general-reviewer=claude-opus-5-5/);
  const trace = decodeMeasurement(out.measurement);
  assert.deepEqual([...new Set(trace.versions.map((v) => v.discovery_agent))], ['general-reviewer']);
  await replay(result, profiles);
});

test('the general reviewer schema closes its lanes and requires what each lane needs', async () => {
  const { calls } = await review({ profiles: profile({ reviewers: ['code-gauntlet:general-reviewer'] }) });
  const item = calls.find((c) => c.agentType === 'code-gauntlet:general-reviewer').schema.properties.findings.items;
  assert.deepEqual(item.properties.dimension.enum, DIMENSIONS.map((row) => row.dimension));
  for (const row of DIMENSIONS) {
    const required = item.allOf.filter((rule) => rule.if.required.length === 1 && rule.if.properties.dimension.const === row.dimension)
      .flatMap((rule) => rule.then.required);
    assert.deepEqual(required, [...row.requiredExtra, ...row.requiredWhenDimension].sort(), row.dimension);
  }
});

test('a review without a reviewer list neither runs nor reports the general reviewer', async () => {
  const { calls, payload } = await review();
  assert.ok(!calls.some((c) => c.agentType === 'code-gauntlet:general-reviewer'));
  assert.doesNotMatch(payload.report, /general-reviewer/);
});

test('losing the general reviewer fails the review', async () => {
  const args = validArgs();
  const ctx = makeCtx(args);
  ctx.modelProfiles = profile({ reviewers: ['code-gauntlet:general-reviewer'] });
  const agent = ctx.agent;
  ctx.agent = (prompt, options) => options.agentType === 'code-gauntlet:general-reviewer' ? null : agent(prompt, options);
  const out = await runWith(ctx, args);
  assert.equal(out.ok, false, JSON.stringify(out));
});
