import { defineAgentCall } from './agentCalls.js';
// Summary and discovery stages, finding schemas, and scope flags.
import { AGENT_TYPE_TEST_ANALYZER, DIMENSIONS, DISCOVERY_REVIEWERS, dimensionRow, discoveryReviewer, DISPATCH_RESULTS, profileFor, modelFor, DISCOVERY_FINDING_PROP_TYPES, FINDING_REQUIRED, conditionalSchemaActive } from './registry.js';
import { computeLightEligible } from './knobs.js';
import { LIMIT_DEFAULTS } from './registry.js';
import { effectiveBucketSize } from './capacity.js';
import { deepClone, untrustedJson } from './wire.js';
import { checkRemovedTestAudit } from './removedTests.js';
import { stampDiscovery, recordStage, measurementDecisions, traceDecision } from './measurementTrace.js';
import { coverageReferences, coverageAnchors } from './coverageLedger.js';
import { planOnDisk, unavailableCoverage } from './discoveryDisk.js';
import { validateFindings } from './mergeFindings.js';

// StructuredOutput requires an object wrapper around summary prose.
const SUMMARIZE_SCHEMA = { type: 'object', properties: { summary: { type: 'string' } }, required: ['summary'] };

const callSummary = defineAgentCall('summarize', () => SUMMARIZE_SCHEMA);
const callDiscovery = defineAgentCall('discover', findingSchema, () => agentSpecs().flatMap((spec) => [[spec, {}], [spec, { gateway: true }]]));

export async function summarize(ctx, input) {
  const inp = typeof input === 'string' ? JSON.parse(input) : (input || {});
  const changedFiles = inp.changedFiles || [];
  const changedLines = inp.changedLines || 0;
  const limits = inp.limits || {};
  const policy = inp.policy || {};
  const bucketSize = effectiveBucketSize(limits);
  const model = modelFor('code-gauntlet:change-summarizer', policy);

  const bucketed = changedLines > 500 && changedFiles.length > bucketSize;
  // Single agent calls throw on schema retry exhaustion, so summary failures need a local catch to preserve downstream review work.
  try {
    if (bucketed) {
      const buckets = [];
      for (let i = 0; i < changedFiles.length; i += bucketSize) buckets.push(changedFiles.slice(i, i + bucketSize));
      const thunks = buckets.map((files, idx) => () => callSummary(ctx, summarizePrompt(inp, files), {
        label: `summarize-bucket-${idx}`,
        agentType: 'code-gauntlet:change-summarizer',
        model,
      }));
      const partials = (await ctx.parallel(thunks)).filter(Boolean);
      if (partials.length === 0) return { summary: '', gaps: ['summarize failed'] };
      const mergeResult = await callSummary(ctx, summarizeMergePrompt(inp, partials), {
        label: 'summarize-merge',
        agentType: 'code-gauntlet:change-summarizer',
        model,
      });
      if (!mergeResult) return { summary: '', gaps: ['summarize failed'] };
      return { summary: mergeResult.summary || '', gaps: [] };
    }
    const result = await callSummary(ctx, summarizePrompt(inp, changedFiles), {
      label: 'summarize',
      agentType: 'code-gauntlet:change-summarizer',
      model,
    });
    if (!result) return { summary: '', gaps: ['summarize failed'] };
    return { summary: result.summary || '', gaps: [] };
  } catch {
    return { summary: '', gaps: ['summarize failed'] };
  }
}

function summaryCountLine(inp) {
  return typeof inp.changedLines === 'number' && inp.changedLines > 0
    ? ` If mentioning change size, use the authoritative count: ${inp.changedLines} changed lines.`
    : '';
}

function summarizePrompt(inp, files) {
  // The prebuilt context instruction gives summarizers the same read coverage as discovery agents.
  const ctxLine = inp.contextLine || '';
  // The supplied changedLines count is authoritative; deriving it from the diff can make summary and report totals disagree.
  const countLine = summaryCountLine(inp);
  return `${ctxLine}${countLine}\n${untrustedJson({ changed_files: files }, 'changed-files')}`;
}

// The merge prompt needs the same count pin because it can otherwise reintroduce drift after bucket summaries.
function summarizeMergePrompt(inp, partials) {
  const joined = partials.map((p) => p.summary || '').filter(Boolean).join('\n---\n');
  const countLine = summaryCountLine(inp);
  return `Merge the supplied partial summaries.${countLine}\n${untrustedJson({ summaries: joined }, 'partial-summaries')}`;
}

// Only fields required by every sibling dimension can safely constrain a shared dispatch.
// The intersection remains safe if registry parity checks are bypassed.
export function intersectRequiredExtra(rows) {
  if (!rows || rows.length === 0) return [];
  let acc = new Set(rows[0].requiredExtra || []);
  for (const row of rows.slice(1)) {
    const next = new Set(row.requiredExtra || []);
    acc = new Set([...acc].filter((f) => next.has(f)));
  }
  return [...acc].sort();
}

// Derive agent order from the supplied dimensions so alternate registries cannot produce missing specs.
export function agentSpecs(dims = DIMENSIONS, reviewers = dims === DIMENSIONS ? DISCOVERY_REVIEWERS : []) {
  const byAgent = new Map();
  for (const d of dims) {
    if (!byAgent.has(d.agentType)) byAgent.set(d.agentType, { agentType: d.agentType, dimensions: [], schemaExtra: {}, conditionalFlags: [], promptExtra: null, rows: [] });
    const spec = byAgent.get(d.agentType);
    spec.dimensions.push(d.dimension);
    Object.assign(spec.schemaExtra, d.schemaExtra || {});
    spec.conditionalFlags.push(d.conditionalFlag);
    spec.rows.push(d);
    // Prompt extras apply to the whole agent dispatch, so sibling dimensions must agree on them.
    if (d.promptExtra) spec.promptExtra = d.promptExtra;
  }
  const order = [...new Set(dims.map((d) => d.agentType))];
  const primary = order.map((a) => {
    const spec = byAgent.get(a);
    spec.requiredExtra = intersectRequiredExtra(spec.rows);
    // Fields one lane requires become conditional when sibling lanes in the dispatch do not share them.
    // Sort conditional requirements so schema derivation does not depend on registry row order.
    spec.conditionalRequired = spec.rows
      .map((r) => ({ dimension: r.dimension, required: [...(r.requiredWhenDimension || []),
        ...(r.requiredExtra || []).filter((field) => !spec.requiredExtra.includes(field))].sort() }))
      .filter((r) => r.required.length)
      .sort((a1, b1) => a1.dimension.localeCompare(b1.dimension));
    spec.admissionRequired = spec.rows.flatMap((row) => row.admission ? Object.entries(row.admission.kinds)
      .filter(([, kind]) => kind.required.length || kind.anyOf?.length)
      .map(([kind, rule]) => ({ dimension: row.dimension, field: row.admission.field, kind, ...rule })) : []);
    delete spec.rows;
    spec.dispatch = 'parallel';
    return spec;
  });
  return [...primary, ...reviewers.map((raw) => {
    const row = discoveryReviewer(raw);
    const lanes = dims.filter((d) => row.dimensions.includes(d.dimension));
    if (lanes.length !== row.dimensions.length) throw new Error(`Unknown discovery lane in: ${row.dimensions.join(', ')}`);
    const [lane] = agentSpecs(lanes.map((d) => ({ ...d, agentType: row.agentType })), []);
    return { ...deepClone(lane), ...row, conditionalFlags: [row.conditionalFlag] };
  })];
}

// Missing flags enable dimensions so incomplete flag maps cannot silently narrow review scope.
export function agentActive(spec, agentFlags) {
  const flags = agentFlags || {};
  return spec.conditionalFlags.some((flag) => flag === null || flag === undefined || flags[flag] !== false);
}

// Sharing computeLightEligible with validation prevents dispatch scope from disagreeing with the validated inputs.
export function deriveAgentFlags(riskTable, changedLines, scopeAnswer) {
  const lightEligible = computeLightEligible(riskTable, changedLines);
  return (lightEligible && scopeAnswer === 'light') ? { deep: false } : {};
}

// Degradation is relative to dispatched dimensions so light reviews also fail when all active coverage is lost.
// Unresolvable replay scope fails closed when degradation is reported; the caller preserves checkpoints carrying findings.
export function allActiveDimensionsDegraded(dispatched, degraded) {
  const dispatchedSet = new Set(dispatched || []);
  const degradedSet = new Set(degraded || []);
  const activeDims = agentSpecs()
    .filter((spec) => dispatchedSet.has(spec.agentType))
    .flatMap((spec) => spec.dimensions);
  if (activeDims.length === 0) return degradedSet.size > 0;
  return activeDims.every((d) => degradedSet.has(d));
}

// Empty property schemas permit lost finding fields; complete declarations keep StructuredOutput constrained.
// Undeclared properties must fail dispatch rather than survive unpredictably.
function findingItemSchema(schemaExtra, requiredExtra, conditionalRequired, schemaActive) {
  const props = {};
  // Dimension extras may narrow canonical fields, so they take precedence.
  for (const [k, t] of Object.entries({ ...DISCOVERY_FINDING_PROP_TYPES, ...(schemaExtra || {}) })) {
    // The host may normalize schema fragments in place; copies keep registry data immutable.
    props[k] = typeof t === 'string' ? { type: t } : deepClone(t);
  }
  // Only discovery dispatch requires a quote; pipeline-authored and replayed findings can remain unconfirmed.
  props.anchor.minLength = 1;
  const required = [...FINDING_REQUIRED, 'anchor', 'evidence', ...(requiredExtra || [])];
  const itemSchema = { type: 'object', properties: props, required, additionalProperties: false };
  if (schemaActive && conditionalRequired && conditionalRequired.length) {
    itemSchema.allOf = [];
    // The platform accepts conditional requirements nested in finding items rather than top-level schema composition.
    // A dimension enum would reject tolerated aliases and degrade every sibling dimension in the shared dispatch.
    itemSchema.allOf.push(...conditionalRequired.map(({ dimension, required: dimRequired }) => ({
      if: { properties: { dimension: { const: dimension } }, required: ['dimension'] },
      then: { required: [...dimRequired] },
    })));
  }
  return itemSchema;
}

// The platform requires full JSON Schema and rejects shorthand schemas.
// Supported providers receive conditional rules nested in finding items.
export function findingSchema(spec, policy) {
  const conditionalRequired = conditionalSchemaActive(policy) ? (spec.conditionalRequired || []) : [];
  const resultFields = DISPATCH_RESULTS[spec.agentType] || {};
  const item = findingItemSchema(spec.schemaExtra, spec.requiredExtra, conditionalRequired, conditionalSchemaActive(policy));
  if (conditionalSchemaActive(policy) && spec.admissionRequired?.length) {
    item.allOf = [...(item.allOf || []), ...spec.admissionRequired.map((rule) => ({
      if: { properties: { dimension: { const: rule.dimension }, [rule.field]: { const: rule.kind } }, required: ['dimension', rule.field] },
      then: { required: [...rule.required], ...(rule.anyOf ? { anyOf: rule.anyOf.map((field) => ({ required: [field] })) } : {}) },
    }))];
  }
  // Dispatch owns identity; multi-lane agents still choose which lane a claim belongs to.
  delete item.properties.id;
  item.required = item.required.filter((key) => key !== 'id');
  if (spec.dimensions.length === 1) {
    delete item.properties.dimension;
    item.required = item.required.filter((key) => key !== 'dimension');
    for (const rule of item.allOf || []) {
      delete rule.if.properties.dimension;
      rule.if.required = rule.if.required.filter((key) => key !== 'dimension');
      if (rule.if.required.length === 0) item.required.push(...rule.then.required);
    }
    if (item.allOf) item.allOf = item.allOf.filter((rule) => rule.if.required.length > 0);
    if (item.allOf?.length === 0) delete item.allOf;
  } else {
    item.properties.dimension.description = `Review lane: ${spec.dimensions.join(', ')}.`;
    // Policy resolves an unknown lane through the reviewer's own dimension rows; without any, the lane is a closed choice.
    if (!DIMENSIONS.some((row) => row.agentType === spec.agentType)) item.properties.dimension.enum = [...spec.dimensions];
  }
  return {
    type: 'object',
    properties: {
      findings: {
        type: 'array',
        items: item,
      },
      complete: { type: 'boolean', description: 'Whether investigation is finished.' },
      total_seen: { type: 'number', description: 'Number of candidates examined, including unreported ones.' },
      ...deepClone(resultFields),
    },
    required: ['findings', 'complete', 'total_seen', ...Object.keys(resultFields)],
  };
}

const effectiveMaxLineSpan = (L) => Math.max(1, L.maxLineSpan || LIMIT_DEFAULTS.maxLineSpan);

function dropSuggestedFixCode(f) {
  if (!('suggested_fix_code' in f)) return false;
  delete f.suggested_fix_code;
  return true;
}

function discoveryCandidate(raw, spec, occurrence) {
  const candidate = deepClone(raw);
  if (candidate && typeof candidate === 'object' && !Array.isArray(candidate)) {
    const name = spec.agentType.split(':').pop();
    if (candidate.id === undefined) candidate.id = `${name}-${occurrence + 1}`;
    if (spec.dimensions.length === 1 && candidate.dimension === undefined) candidate.dimension = spec.dimensions[0];
    // Another lane's admission field would reroute a finding away from the lane its reviewer chose.
    if (spec.dimensions.length > 1) {
      const own = dimensionRow(candidate.dimension)?.admission?.field;
      for (const { admission } of DIMENSIONS) if (admission && admission.field !== own) delete candidate[admission.field];
    }
    for (const key of ['removed_test', 'location_status', 'claimed_line_start', 'claimed_line_end', 'line', 'end_line', 'reference_diagnostics', 'change_origin', 'change_relevance']) delete candidate[key];
    candidate.agent = name;
  }
  return candidate;
}

// The roster distinguishes agents returning no findings from agents never dispatched.
// A terminal failure loses every dimension owned by that agent, while incomplete output still contributes findings.
export async function discover(ctx, input) {
  const inp = typeof input === 'string' ? JSON.parse(input) : (input || {});
  const agentFlags = inp.agentFlags || {};
  const limits = inp.limits || {};
  const policy = inp.policy || {};
  const discoveryCap = limits.discoveryCap;
  const hasPlan = inp.discoveryPlanRef !== undefined || inp.discoveryPlan !== undefined;

  const reviewers = profileFor(policy, ctx.modelProfiles).reviewers;
  const roster = agentSpecs();
  const listed = (spec) => reviewers === null ? !spec.optIn : reviewers.includes(spec.agentType);
  const profileSkipped = roster.filter((spec) => !spec.optIn && !listed(spec)).map((spec) => spec.agentType);
  const activeSpecs = roster.filter((spec) => listed(spec) && agentActive(spec, agentFlags));
  const specs = activeSpecs.filter((spec) => spec.dispatch === 'parallel');
  const inventory = inp.removedTests || { status: 'unavailable', items: [], omitted: 0, reason: 'inventory not supplied' };
  const auditDispatched = specs.some((spec) => spec.agentType === AGENT_TYPE_TEST_ANALYZER);
  const auditExcluded = profileSkipped.includes(AGENT_TYPE_TEST_ANALYZER);
  let removedTestAudit = auditExcluded ? { status: 'skipped_profile' } : inventory.status === 'unavailable'
    ? { status: 'unavailable', reason: inventory.reason }
    : !auditDispatched && inventory.items.length > 0
      ? { status: 'skipped_light_scope' }
      : auditDispatched ? { status: 'gap', reason: 'audit dispatch did not complete' }
        : inventory.omitted > 0 ? { status: 'overflow', omitted: inventory.omitted } : { status: 'ran-clean' };
  // The platform accepts zero-argument thunks calling agent with a prompt string and options.
  // Labels preserve agent identity for gap attribution.
  const thunks = specs.map((spec) => {
    const model = modelFor(spec.agentType, policy);
    return () => callDiscovery(ctx, discoverPrompt(inp, spec), {
      label: spec.agentType,
      agentType: spec.agentType,
      model,
    }, spec, policy);
  });

  const results = await ctx.parallel(thunks);

  const hunters = activeSpecs.filter((spec) => spec.dispatch === 'uncovered');
  const primaryUsable = results.some((res, i) => Array.isArray(res?.findings) && (res.findings.length === 0
    || res.findings.some((raw, n) => {
      const candidate = discoveryCandidate(raw, specs[i], n);
      return validateFindings([candidate]).valid.length > 0;
    })));
  const coverageExpected = hasPlan || hunters.length > 0;
  const planRequest = {refs:coverageReferences(specs,results,inp.repoRoot),
    risks:inp.riskTable || [],enabled:hunters.length > 0 && primaryUsable,disabled_reason:primaryUsable ? 'scope' : 'primary_failure'};
  let planned = hasPlan ? await planOnDisk(ctx,inp,'select',planRequest) : null;
  let ledger = planned?.summary || unavailableCoverage();
  if (planned?.assigned_count && inp.contextPath) {
    const hunterResults = await ctx.parallel(hunters.map((spec) => () => callDiscovery(ctx,
      planned.assignment_prompt, {
        label:spec.agentType,agentType:spec.agentType,model:modelFor(spec.agentType,policy),
      },spec,policy)));
    hunters.forEach((spec, i) => {
      specs.push(spec);
      results.push(hunterResults[i]);

    });
  }

  const finalResults = results.map((result, i) => specs[i].dispatch === 'uncovered' ? { findings: [] } : result);
  const ledgerGaps = [];
  if (coverageExpected && !planned) ledgerGaps.push('discovery coverage unavailable: invalid or unavailable region plan');
  const gaps = [];
  const hunterGaps = [];
  const findings = [];
  const intake = [];
  const rejected = [];
  const decisions = [];
  const trace = inp.measurementTrace;
  const degradedDims = [];

  const schemaActive = conditionalSchemaActive(policy);

  // Failed parallel members become null in place, preserving positional attribution to the dispatched specs.
  results.forEach((res, i) => {
    const spec = specs[i];
    const channelGaps = spec.dispatch === 'uncovered' ? hunterGaps : gaps;
    let auditLosses = [];
    if (spec.agentType === AGENT_TYPE_TEST_ANALYZER && inventory.status === 'available' && res) {
      const checked = checkRemovedTestAudit(inventory, res.removed_test_audit, inp.repoRoot);
      removedTestAudit = checked.audit;
      auditLosses = checked.findings;
      if (trace) auditLosses = auditLosses.map((f, n) => stampDiscovery(trace, f, spec, i, `synthetic-${n}`));
      if (trace) intake.push(...auditLosses);
      findings.push(...auditLosses);
    }
    if (res === null || res === undefined) {
      // Conditional schema failures need distinct diagnostics so operators can identify the construct that may have exhausted retries.
      const conditionalNote = schemaActive && (spec.conditionalRequired || []).length
        ? ' (dispatch carried the conditional per-dimension schema)'
        : '';
      channelGaps.push(spec.dispatch === 'uncovered' ? `${spec.agentType}: assigned gap investigation failed`
        : `${spec.agentType}: agent returned null (dispatch failed) — dimensions ${spec.dimensions.join('/')} not covered${conditionalNote}`);
      if (spec.dispatch === 'parallel') degradedDims.push(...spec.dimensions);
      return;
    }
    const list = Array.isArray(res.findings) ? res.findings : null;
    if (list === null) {
      // A malformed result provides no usable coverage and must degrade like a null result.
      channelGaps.push(spec.dispatch === 'uncovered' ? `${spec.agentType}: assigned gap investigation failed (malformed result)` : `${spec.agentType}: malformed result (no findings array)`);
      if (spec.dispatch === 'parallel') degradedDims.push(...spec.dimensions);
      return;
    }
    for (const [occurrence, raw] of list.entries()) {
      const candidate = discoveryCandidate(raw, spec, occurrence);
      const f = trace ? stampDiscovery(trace, candidate, spec, i, occurrence) : candidate;
      if (trace) intake.push(f);
      const checked = validateFindings([f], decisions);
      if (checked.rejected.length) channelGaps.push(...checked.warnings.map((warning) => `${spec.agentType}: ${warning}`));
      rejected.push(...checked.rejected);
      if (!checked.valid.length) continue;
      if (spec.dispatch === 'uncovered') {
        finalResults[i].findings.push(f);

      }
      findings.push(...checked.valid);
    }
    const nearCap = discoveryCap != null && (res.total_seen >= discoveryCap || list.length >= discoveryCap);
    if (res.complete === false || nearCap) {
      channelGaps.push(spec.dispatch === 'uncovered' ? `${spec.agentType}: assigned gap investigation incomplete`
        : `${spec.agentType}: possibly incomplete (complete=${res.complete === false ? 'false' : 'true'}, total_seen=${res.total_seen}) — dimensions ${spec.dimensions.join('/')}`);
    }
  });

  const completedHunters = specs.flatMap((spec,i) => spec.dispatch === 'uncovered' ? [{agent:spec.agentType,
    status:Array.isArray(results[i]?.findings) ? (results[i].complete === false ? 'incomplete' : 'complete') : 'failed',
    anchors:coverageAnchors(finalResults[i].findings,inp.repoRoot),
    refs:coverageReferences([spec],[finalResults[i]],inp.repoRoot)}] : []);
  if (planned && completedHunters.length) {
    planned = await planOnDisk(ctx,inp,'finalize',{state_checksum:planned.state_checksum,hunters:completedHunters});
    ledger = planned?.summary || unavailableCoverage();
    if (!planned) ledgerGaps.push('discovery coverage unavailable: final ledger receipt missing or invalid');
  }
  if (!primaryUsable) degradedDims.push(...specs.filter((s) => s.dispatch === 'parallel').flatMap((s) => s.dimensions));
  if (trace && coverageExpected) {
    trace.coverage_ledger = ledger;
    delete trace.coverage_ledger_artifact;
    if (planned) trace.coverage_ledger_artifact = planned.artifact;
  }
  if (trace) recordStage(trace, 'discover', intake, {
    decisions, coverage: gaps.length ? 'partial' : 'complete', cap: discoveryCap, cap_hit: gaps.some((gap) => gap.includes('possibly incomplete')) });
  gaps.push(...ledgerGaps, ...hunterGaps);

  if (inventory.omitted > 0) removedTestAudit.omitted = inventory.omitted;
  if (!auditExcluded && removedTestAudit.status !== 'ran-clean') {
    degradedDims.push('test_coverage');
    gaps.push(`removed-test audit: ${removedTestAudit.status}${removedTestAudit.reason ? ` (${removedTestAudit.reason})` : ''}${removedTestAudit.omitted ? ` (${removedTestAudit.omitted} omitted)` : ''}`);
  }

  // Dropping an implausible end line preserves the valid anchor without fabricating a replacement range.
  // The configurable span limit permits legitimate large findings.
  const maxLineSpan = effectiveMaxLineSpan(limits);
  let droppedLineSpans = 0;
  let droppedNoLineEnd = 0;
  let droppedFixForImplausibleSpan = 0;
  for (const f of findings) {
    const lineEnd = f.line_end;
    if (lineEnd === undefined || lineEnd === null) {
      // Without an end line, suggested code has no stated replacement range and cannot be delivered safely.
      if (dropSuggestedFixCode(f)) droppedNoLineEnd += 1;
      continue;
    }
    const span = lineEnd - f.line_start;
    if (!Number.isInteger(lineEnd) || span < 0 || span > maxLineSpan) {
      delete f.line_end;
      // Removing the end line invalidates the suggested patch range, so the patch must also be removed.
      // Disclose this loss just as for a missing range.
      if (dropSuggestedFixCode(f)) droppedFixForImplausibleSpan += 1;
      droppedLineSpans += 1;
    }
  }
  if (droppedLineSpans > 0) {
    const fixClause = droppedFixForImplausibleSpan > 0
      ? ` — ${droppedFixForImplausibleSpan} of those also carried suggested_fix_code: patch field(s) dropped along with the range`
      : '';
    gaps.push(`discover: ${droppedLineSpans} finding(s) had an implausible line_end (non-integer, before line_start, or spanning more than maxLineSpan=${maxLineSpan} lines) — line_end dropped, finding kept anchored at line_start${fixClause}`);
  }
  if (droppedNoLineEnd > 0) {
    gaps.push(`discover: ${droppedNoLineEnd} finding(s) emitted suggested_fix_code without line_end — field dropped (a patch must state its range)`);
  }

  return measurementDecisions({
    findings,
    ...(rejected.length ? { rejected } : {}),
    gaps,
    degraded: [...new Set(degradedDims)],
    dispatched: specs.map((spec) => spec.agentType),
    ...(profileSkipped.length ? { profile_skipped: profileSkipped } : {}),
    removedTestAudit,
    ...(coverageExpected ? {coverageLedger:ledger,...(planned ? {coverageLedgerArtifact:planned.artifact} : {})} : {}),
  }, decisions);
}

// Dispatch carries per-review inputs; the named agent owns investigation guidance.
function discoverPrompt(inp, spec) {
  const ctxLine = inp.contextLine || '';
  const base = `${ctxLine}Repository: ${inp.repoRoot || '.'}.`;
  const audit = spec.agentType === AGENT_TYPE_TEST_ANALYZER
    ? `\n${untrustedJson(inp.removedTests || { status: 'unavailable', items: [] }, 'removed-test-inventory')}` : '';
  return `${base}${spec.promptExtra ? ` ${spec.promptExtra}` : ''}${audit}`;
}
