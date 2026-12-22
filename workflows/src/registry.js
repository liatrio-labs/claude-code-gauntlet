// Shared contract rows belong here; knob descriptors, injection patterns, and stage orchestration belong in their modules.
import { deepFreeze, isPlainObject } from './wire.js';
// Scope gating is opt-out so absent flags preserve full review; null flags keep core agents ungateable.
const DEEP = 'deep';

// The writer and workflow must accept the same bounded receipt size.
export const READ_PLAN_MAX_CHUNKS = 2000;
export const DISCOVERY_TRANSPORT_LIMITS = deepFreeze({requestChars:1000,receiptChars:2048,maxParts:4});
export const CONTEXT_RECEIPT_FIELDS = deepFreeze(['contextLines', 'contextChars', 'contextMaxLineChars', 'contextReadPlanVersion', 'contextReadChunks', 'removedTests', 'discoveryPlanRef']);

export const AGENT_TYPE_TEST_ANALYZER = 'code-gauntlet:test-analyzer';

// Share ordered identity checks with validation, rendering, and generated references so their contracts cannot drift.
export const SHA_FULL_RE = /^[0-9a-f]{40}$/;
export const WEB_ORIGIN_RE = new RegExp(
  "^https?:\\/\\/((?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)(?:\\.(?:" +
  "[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?))*|\\[[0-9A-Fa-f:.]{2,45}" +
  "\\])(?::(?:[1-9][0-9]{0,3}|[1-5][0-9]{4}|6[0-4][0-9]{3}|65[0-4][0-9]{2}" +
  "|655[0-2][0-9]|6553[0-5]))?$"
);

export const PERMALINK_TEMPLATES = deepFreeze({
  github: {
    blob: '{origin}/{owner}/{repo}/blob/{sha}/{path}',
    line: '#L{start}',
    range: '#L{start}-L{end}',
    ref: '#{number}',
    refUrl: '{origin}/{owner}/{repo}/pull/{number}',
  },
  gitlab: {
    blob: '{origin}/{owner}/{repo}/-/blob/{sha}/{path}',
    line: '#L{start}',
    range: '#L{start}-{end}',
    ref: '!{number}',
    refUrl: '{origin}/{owner}/{repo}/-/merge_requests/{number}',
  },
});

const validWebOrigin = (value) => {
  if (typeof value !== 'string') return false;
  const match = WEB_ORIGIN_RE.exec(value);
  if (!match) return false;
  return match[1].startsWith('[') || match[1].length <= 253;
};

// The sandbox has no URL global; validate the authority before dropping URL suffixes.
export function normalizeWebOrigin(value) {
  if (typeof value !== 'string' || CONTROL_RE.test(value)) return null;
  const match = /^(https?:\/\/[^/?#]+)(?:[/?#].*)?$/i.exec(value);
  const origin = match?.[1].toLowerCase();
  return validWebOrigin(origin) ? origin : null;
}

export const PR_IDENTITY_FIELDS = deepFreeze([
  { name: 'owner', required: true, check: (value) => typeof value === 'string' && value.length > 0, describe: 'a non-empty string' },
  { name: 'repo', required: true, check: (value) => typeof value === 'string' && value.length > 0, describe: 'a non-empty string',
    extraChecks: [{ check: (value) => !value.includes('/'), message: 'must not contain "/"' }] },
  { name: 'pr_number', required: true, check: (value) => Number.isSafeInteger(value) && value > 0, describe: 'a positive safe integer' },
  { name: 'sha_full', required: true, check: (value) => typeof value === 'string' && SHA_FULL_RE.test(value),
    describe: 'a 40-character lowercase hex commit id' },
  { name: 'platform', required: true, check: (value) => Object.hasOwn(PERMALINK_TEMPLATES, value), describe: 'one of github, gitlab' },
  { name: 'web_origin', required: true, check: validWebOrigin, normalize: normalizeWebOrigin, describe: 'an http(s) URL without userinfo (normalized to its origin)' },
  { name: 'title', required: false, check: (value) => typeof value === 'string' && value.trim().length > 0,
    describe: 'a non-empty string when present' },
]);

export const PUBLIC_SUMMARY = deepFreeze({
  counts: 'Found {count} {issues} in this change{breakdown}.',
  improvement: ' {count} is a suggested improvement rather than a defect.',
  improvements: ' {count} are suggested improvements rather than defects.',
  index: '- {mark} [{severity}] {location}{suggestion}: {title}',
  suggestion: ' (improvement suggestion)',
  remainder: '{count} more {issues} not listed here ({reasons}).',
});

export const CODE_OWNED_HEADINGS = deepFreeze([
  '## Summary',
  '## Change Context',
  '## Findings',
  '## Findings held back by admission',
  '## Unverified / pipeline-degraded findings',
  '## Eliminated findings',
  '## Review Dimensions Summary',
  '## Review Methodology',
]);

// Agents are asked for 1 to 4 lines; a longer exact quote is more specific, and chars bounds its cost.
export const ANCHOR_LIMITS = deepFreeze({ lines: 8, chars: 400 });

export const LOCATION_RIGHTS = deepFreeze({
  confirmed: { body: true, sourceLink: true, inline: true, fence: true, patch: true, fixTask: true },
  relocated: { body: true, sourceLink: true, inline: true, fence: true, patch: true, fixTask: true },
  unconfirmed: { body: true, sourceLink: false, inline: false, fence: false, patch: false, fixTask: false },
});
export const LOCATION_STATUSES = deepFreeze(Object.keys(LOCATION_RIGHTS));

export const DISPOSITION_RIGHTS = deepFreeze({
  deliver: { inline: true, body: true, report: 'finding', fixTask: true, patch: true, fence: true, sourceLink: true },
  body: { inline: false, body: true, report: 'finding', fixTask: true, patch: false, fence: false, sourceLink: true },
  held_back: { inline: false, body: false, report: 'unverified', fixTask: false, patch: false, fence: false, sourceLink: false },
  report_only: { inline: false, body: false, report: 'finding', fixTask: false, patch: false, fence: false, sourceLink: false },
  eliminate: { inline: false, body: false, report: 'eliminated', fixTask: false, patch: false, fence: false, sourceLink: false },
});
export const DISPOSITIONS = deepFreeze(Object.keys(DISPOSITION_RIGHTS));
export const STAGE_COSTS = deepFreeze({ verify: { attempts: 2, singletonRetries: 3 }, validate: { retryBatchDivisor: 5 }, grouping: { attempts: 1 }, writer: { attempts: 2 }, discoveryPlan: { attempts: 2 * DISCOVERY_TRANSPORT_LIMITS.maxParts } });

const SOURCE_REFERENCE = {
  type: 'object', $comment: 'source-reference', properties: {
    file: { type: 'string', $comment: 'repo-path' },
    line_start: { type: 'integer', minimum: 1 }, line_end: { type: 'integer', minimum: 1 },
    anchor: { type: 'string', minLength: 1 },
  }, required: ['file', 'line_start', 'line_end', 'anchor'], additionalProperties: false,
};

export const SEVERITY_ORDER = deepFreeze(['critical', 'high', 'medium', 'low']);

// Use full schema fragments for arrays because the host requires items; scalar fields can use type shorthand.
// Verification stamps origin, so discovery does not require it.
export const FINDING_PROP_TYPES = deepFreeze({
  // Discovery confidence is retained for older artifact consumers, never for routing or ranking.
  id: 'string', file: 'string', line_start: 'number', line_end: 'number',
  title: 'string', description: 'string', severity: 'string', confidence: 'number',
  dimension: 'string', origin: 'string', evidence: 'string',
  anchor: { type: 'string', description: 'Exact text, copied from the source at the PR head, of the 1 to 4 contiguous lines in file this finding is about; at most 400 characters.' },
  // Optional prose fields must be omitted when inapplicable; emitting null would violate their schema types.
  suggestion: 'string', claude_md_rule: 'string',
  // Delivery applies deterministic fix checks before rendering a committable fence.
  // The field alone does not guarantee that a patch will ship.
  suggested_fix_code: { type: 'string', description: 'Complete replacement for file lines line_start through line_end, including indentation; include line_end. Omit if uncertain or incomplete.' },
  cross_file_refs: { type: 'array', items: { type: 'string', $comment: 'repo-path' } },
  sites: { discovery: true, type: 'array', description: 'Additional locations of this issue.', items: {
    type: 'object', properties: {
      file: { type: 'string', $comment: 'repo-path' },
      line_start: { type: 'integer', minimum: 1 }, line_end: { type: 'integer', minimum: 1 },
      anchor: { type: 'string' },
    }, required: ['file', 'line_start', 'line_end', 'anchor'], additionalProperties: false,
  } },
});

// Stage discovery fields independently of the downstream verification and delivery wire.
export const DISCOVERY_FINDING_PROP_TYPES = deepFreeze(Object.fromEntries(Object.entries(FINDING_PROP_TYPES)
  .filter(([, schema]) => schema.discovery !== false)
  .map(([name, schema]) => {
    if (name === 'evidence') return [name, { type: 'string', minLength: 1, pattern: '\\S' }];
    if (name === 'description') return [name, { type: 'string', description: 'One prose paragraph of at most 500 characters; code belongs in evidence.' }];
    if (name === 'confidence') return [name, { type: 'number', description: 'Certainty the issue exists, from 0 to 100.' }];
    if (name === 'severity') return [name, { type: 'string', enum: SEVERITY_ORDER }];
    if (typeof schema === 'string') return [name, schema];
    const { discovery, ...wireSchema } = schema;
    return [name, wireSchema];
  })));

const RECURRENCE_RETURN_PROPERTIES = {
  site_confirmations: { type: 'array', items: {
    type: 'object', properties: {
      file: { type: 'string' }, line_start: { type: 'integer', minimum: 1 },
      line_end: { type: 'integer', minimum: 1 }, confirmed: { type: 'boolean' },
    }, required: ['file', 'line_start', 'line_end', 'confirmed'], additionalProperties: false,
  } },
};

export const RESOLVED_SITE_SCHEMA = deepFreeze({ type: 'array', items: {
  ...FINDING_PROP_TYPES.sites.items,
  properties: { ...FINDING_PROP_TYPES.sites.items.properties,
    location_status: { type: 'string', enum: LOCATION_STATUSES },
    diff_validation: { type: 'object', properties: { in_diff: { type: ['boolean', 'null'] } }, required: ['in_diff'], additionalProperties: false },
  }, required: [...FINDING_PROP_TYPES.sites.items.required, 'location_status', 'diff_validation'],
} });

export const DELIVERY_GROUP_SCHEMA = deepFreeze({ type: 'object', properties: {
  issue_key: { type: 'string' }, lead_id: { type: 'string' }, finding_ids: { type: 'array', items: { type: 'string' } },
}, required: ['issue_key', 'lead_id', 'finding_ids'], additionalProperties: false });

// Flat required fields must be unconditional for every dimension in a dispatch to avoid forcing fabricated sibling fields.
export const FINDING_REQUIRED = deepFreeze(['id', 'file', 'line_start', 'title', 'description', 'severity', 'confidence', 'dimension']);

const closedDispatchRow = (properties, optional = []) => ({
  type: 'object', properties, required: Object.keys(properties).filter((key) => !optional.includes(key)), additionalProperties: false,
});

const POLICY_SUBJECTS = {
  test_defect: { dimension: 'test_coverage', kind: 'defective_test', stamp: 'effective_test_kind' },
  coverage: { dimension: 'test_coverage', kind: 'critical_gap' },
  ordinary: { original: true }, unresolved: { defaultDisposition: 'held_back' },
};

const QUALITY_ADMISSION = {
  field: 'quality_basis', promotion: { predicate: 'present_defect', kind: 'current_correctness' }, kinds: {
    current_correctness: { description: 'Present production defect.', required: [], predicates: ['present_defect'], phase: 'semantic', core: true, tier: 'main' },
    duplication: { description: 'Duplicated behavior identified by duplicate_of.', required: ['duplicate_of'], predicates: ['resolved_duplicate', 'confirmed_duplication'], phase: 'semantic', tier: 'suggestion' },
    simpler_equivalent: { description: 'Simpler replacement preserving observable behavior.', required: ['behavior_preserved'], anyOf: ['suggestion', 'suggested_fix_code'], predicates: ['concrete_equivalent', 'behavior_preserved'], phase: 'semantic', tier: 'suggestion' },
    stack_idiom: { description: 'Behavior-preserving replacement grounded in existing repository precedent.', required: ['precedent'], predicates: ['resolved_precedent', 'precedent_not_added', 'applicable'], phase: 'semantic', tier: 'suggestion' },
    other: { description: 'No demonstrated defect, duplication, simpler equivalent or applicable precedent.', required: [], predicates: [], phase: 'semantic', tier: 'suggestion' },
  },
};

// Shared dispatches must not require fields from irrelevant sibling dimensions.
export const DIMENSIONS = deepFreeze([
  { dimension: 'bug', core: true, agentType: 'code-gauntlet:bug-detector', conditionalFlag: null, schemaExtra: { hidden_errors: { type: 'string', description: 'How an error is hidden or silently swallowed.' } },
    requiredExtra: [], requiredWhenDimension: [], modelOverride: null, promptExtra: null },
  { dimension: 'security', core: true, agentType: 'code-gauntlet:security-reviewer', conditionalFlag: null, schemaExtra: { attack_vector: { type: 'string', description: 'Concrete attack path and its preconditions.' } },
    requiredExtra: ['attack_vector'], requiredWhenDimension: [], modelOverride: 'opus', promptExtra: null },
  { dimension: 'cross_file_impact', core: true, agentType: 'code-gauntlet:cross-file-impact', conditionalFlag: DEEP,
    schemaExtra: { affected_consumers: { type: 'array', description: 'Repository paths of consumers affected by the change.', items: { type: 'string', $comment: 'repo-path' } } }, requiredExtra: ['affected_consumers'],
      requiredWhenDimension: [], modelOverride: null, promptExtra: null },
  { dimension: 'test_coverage', agentType: AGENT_TYPE_TEST_ANALYZER, conditionalFlag: DEEP,
    defaultDisposition: 'held_back', defaultTier: 'main', admission: { field: 'test_kind', promotion: { predicate: 'present_defect', kind: 'production_defect', stamp: 'effective_test_kind' }, kinds: {
      defective_test: { required: [], predicates: ['pr_owned_test', 'confirmed_test_defect', 'test_diff_site_for_inline'], phase: 'semantic', tier: 'main' },
      critical_gap: { required: ['criticality', 'failure_scenario', 'searched_paths', 'candidate_tests'], optional: ['production_element'], predicates: ['criticality_at_least_8', 'resolved_production_element', 'complete_searches', 'complete_behavioral_absence'], phase: 'semantic', tier: 'main' },
      production_defect: { required: [], predicates: ['present_defect'], phase: 'semantic', dimension: 'bug', core: true, tier: 'main' },
      additional_case: { required: [], predicates: [], phase: 'deterministic', defaultDisposition: 'report_only', tier: 'suggestion' },
    } },
    // Bound the impact scale at dispatch.
    schemaExtra: {
      criticality: { type: 'number', minimum: 1, maximum: 10, description: 'Impact of the untested behavior on a 1 to 10 scale.' },
      failure_scenario: { type: 'string', description: 'Concrete input or condition and the failure it exposes.' },
      searched_paths: { type: 'array', $comment: 'search-paths', description: 'Repository files or directories searched for coverage.', items: { type: 'string', $comment: 'repo-path' } },
      candidate_tests: { type: 'array', description: 'Inspected tests, including their input and assertion.', items: {
        ...SOURCE_REFERENCE, properties: { ...SOURCE_REFERENCE.properties, input: { type: 'string' }, assertion: { type: 'string' } },
        required: [...SOURCE_REFERENCE.required, 'input', 'assertion'],
      } },
      production_element: { ...SOURCE_REFERENCE, description: 'Source reference to the production behavior whose coverage is assessed.' },
    },
    requiredExtra: ['criticality', 'failure_scenario'], requiredWhenDimension: [], modelOverride: null, promptExtra: null },
  { dimension: 'convention', agentType: 'code-gauntlet:conventions-and-intent', conditionalFlag: DEEP, functionalRouting: true, agentFallback: true,
    schemaExtra: { rule_source: { type: 'string', description: 'Basis for the cited rule: documented_rule, code_comment, repo_precedent, or self_inconsistency.' } }, requiredExtra: [], requiredWhenDimension: ['claude_md_rule'], modelOverride: null,
    promptExtra: null },
  { dimension: 'intent', core: true, agentType: 'code-gauntlet:conventions-and-intent', conditionalFlag: DEEP,
    schemaExtra: { spec_text: { type: 'string', description: 'Quoted specification or requirement contradicted by the implementation.' } }, requiredExtra: [], requiredWhenDimension: ['spec_text'], modelOverride: null,
      promptExtra: null },
  { dimension: 'comment_accuracy', agentType: 'code-gauntlet:conventions-and-intent', conditionalFlag: DEEP, defaultTier: 'suggestion', aliases: ['comment-accuracy', 'documentation', 'doc-accuracy'], schemaExtra: {},
    requiredExtra: [], requiredWhenDimension: [], modelOverride: null, promptExtra: null },
  { dimension: 'type_design', agentType: 'code-gauntlet:type-design-analyzer', conditionalFlag: DEEP,
    defaultDisposition: 'held_back', defaultTier: 'suggestion', admission: QUALITY_ADMISSION,
    schemaExtra: { invalid_state_example: { type: 'string', description: 'Concrete invalid state permitted by the type design.' } }, requiredExtra: [], requiredWhenDimension: [], modelOverride: null,
      promptExtra: null },
  { dimension: 'simplification', agentType: 'code-gauntlet:code-simplifier', conditionalFlag: DEEP,
    defaultDisposition: 'held_back', defaultTier: 'suggestion', admission: QUALITY_ADMISSION,
    schemaExtra: {}, requiredExtra: [], requiredWhenDimension: [], modelOverride: null,
      promptExtra: null },
].map((row) => ({
  core: false,
  defaultDisposition: 'deliver', defaultTier: 'main', aliases: [], admission: null,
  ...row, policySubjects: POLICY_SUBJECTS,
  schemaExtra: { ...row.schemaExtra, ...(row.admission ? {
    [row.admission.field]: { type: 'string', enum: Object.keys(row.admission.kinds), description: row.admission === QUALITY_ADMISSION
      ? 'Basis for the finding. '
        + Object.entries(row.admission.kinds).map(([kind, rule]) => `${kind}: ${rule.description}`).join(' ')
      : 'defective_test: a PR-owned test that would still pass if the behavior it tests broke; production_defect: present production defect; critical_gap: no test covers important surviving behavior; additional_case: any other coverage case.' },
    ...(row.admission === QUALITY_ADMISSION ? {
      duplicate_of: { ...SOURCE_REFERENCE, description: 'Source reference to the existing implementation duplicated here.' },
      precedent: { ...SOURCE_REFERENCE, description: 'Source reference to an existing repository idiom supporting the change.' },
      behavior_preserved: { type: 'string', description: 'Why the simpler equivalent preserves observable behavior.' },
    } : {}),
    ...row.schemaExtra,
  } : {}) },
  requiredWhenDimension: [...row.requiredWhenDimension, ...(row.admission ? [row.admission.field] : [])],
})));


export const DISCOVERY_DISPATCHES = deepFreeze(['parallel', 'uncovered']);
const DISCOVERY_REVIEWER_KEYS = ['agentType', 'dimension', 'dispatch', 'conditionalFlag', 'label', 'objective', 'tools', 'color', 'modelOverride'];
export function discoveryReviewer(row) {
  if (!row || Object.keys(row).length !== DISCOVERY_REVIEWER_KEYS.length
    || DISCOVERY_REVIEWER_KEYS.some((key) => !Object.hasOwn(row, key))
    || !/^code-gauntlet:[a-z][a-z0-9-]*$/.test(row.agentType)
    || !DIMENSIONS.some((d) => d.dimension === row.dimension)
    || !DISCOVERY_DISPATCHES.includes(row.dispatch)
    || ![null, DEEP].includes(row.conditionalFlag)
    || !['label', 'objective'].every((key) => typeof row[key] === 'string' && row[key].trim())
    || !Array.isArray(row.tools) || !row.tools.length || row.tools.some((t) => !['Read', 'Grep', 'Glob', 'LSP'].includes(t))
    || !['red', 'blue', 'green', 'yellow', 'purple', 'cyan', 'magenta'].includes(row.color)
    || !(row.modelOverride === null || (typeof row.modelOverride === 'string' && row.modelOverride.trim()))) {
    throw new Error('Invalid discovery reviewer registry row');
  }
  return row;
}

// One row owns a supplemental role's scheduling, contract, tools and presentation.
export const DISCOVERY_REVIEWERS = deepFreeze([
  { agentType: 'code-gauntlet:gap-hunter', dimension: 'bug', dispatch: 'uncovered', conditionalFlag: DEEP, label: 'Gap Hunter',
    objective: 'Focus on the supplied uncovered regions and fact cards; report any defect you find, including findings anchored outside the assignment.',
    tools: ['Read'], color: 'cyan', modelOverride: 'sonnet' },
].map(discoveryReviewer));
// A supplemental reviewer only follows up on what these leave uncovered.
const PRIMARY_AGENT_TYPES = deepFreeze([...DIMENSIONS, ...DISCOVERY_REVIEWERS.filter((row) => row.dispatch === 'parallel')].map((row) => row.agentType));
export const DISCOVERY_AGENT_TYPES = deepFreeze([...new Set([...DIMENSIONS, ...DISCOVERY_REVIEWERS].map(row => row.agentType))]);

export const VERIFY_REFERENCE_FIELDS = deepFreeze(Object.keys(SOURCE_REFERENCE.properties));
export const VERIFY_REFERENCE_DESCRIPTORS = deepFreeze(Object.fromEntries(Object.entries(Object.assign({}, ...DIMENSIONS.map((row) => row.schemaExtra)))
  .filter(([, schema]) => schema.$comment === 'source-reference' || schema.items?.$comment === 'source-reference' || schema.$comment === 'search-paths')
  .map(([key, schema]) => [key, schema.$comment === 'search-paths' ? 'search_paths' : schema.type === 'array' ? 'reference_list' : 'reference'])));

const PATH_ROLE_SCHEMA = { type: 'string', enum: ['source', 'test', 'non_source', 'unknown'] };
const DIFF_FACT_SCHEMA = { type: 'object', properties: { in_diff: { type: ['boolean', 'null'] } }, required: ['in_diff'], additionalProperties: false };
const RESOLVED_REFERENCE_SCHEMA = { type: 'object', properties: {
  ...Object.fromEntries(Object.entries(SOURCE_REFERENCE.properties).filter(([key]) => key !== 'anchor')), path_role: PATH_ROLE_SCHEMA, file_added: { type: ['boolean', 'null'] },
  location_status: { type: 'string', enum: LOCATION_STATUSES }, diff_validation: DIFF_FACT_SCHEMA,
}, required: ['file', 'path_role', 'file_added', 'location_status', 'diff_validation'], additionalProperties: false };
const SEARCH_FACT_SCHEMA = { type: 'object', properties: {
  path: { type: 'string' }, available: { type: 'boolean' }, kind: { type: 'string', enum: ['file', 'directory', 'unknown'] },
}, required: ['path', 'available', 'kind'], additionalProperties: false };

export const VERIFY_FACT_PROPERTIES = deepFreeze({
  path_role: PATH_ROLE_SCHEMA, file_added: { type: ['boolean', 'null'] },
  blame_class: { type: 'string', enum: ['new', 'pre_existing', 'surfaced', 'unknown'] },
  blame_source: { type: 'string', enum: ['git_blame', 'local_diff', 'cross_file_refs', 'off_diff', 'removed_loss', 'unavailable'] },
  resolved_references: { type: 'object', properties: Object.fromEntries(Object.entries(VERIFY_REFERENCE_DESCRIPTORS).map(([key, kind]) => {
    const schema = kind === 'search_paths' ? SEARCH_FACT_SCHEMA : RESOLVED_REFERENCE_SCHEMA;
    return [key, kind !== 'reference' ? { type: 'array', items: schema } : schema];
  })), additionalProperties: false },
});

export const ADMISSION_PREDICATES = deepFreeze({
  pr_owned_test: { fact: 'pr_owned_test' },
  confirmed_test_defect: { references: ['primary'], description: 'Actual incorrect assertion, ineffective mock, missing wait, isolation failure or other broken/noisy changed test.' },
  test_diff_site_for_inline: { placement: true },
  criticality_at_least_8: { fact: 'criticality' },
  resolved_production_element: { fact: 'production_element', references: ['production_element'], description: 'The resolved element is production behavior; directory names do not establish this.' },
  complete_searches: { fact: 'searches', references: ['searched_paths', 'candidate_tests'], description: 'Completed coverage investigation inspecting inputs, assertions, helpers and indirect integration coverage, including searches with no candidates.' },
  complete_behavioral_absence: { references: ['production_element', 'searched_paths', 'candidate_tests'], description: 'The entire named behavior has no effective coverage; an extra branch/case or indirect surviving coverage rejects absence.' },
  present_defect: { references: ['primary'], description: 'A present production correctness failure.' },
  resolved_duplicate: { fact: 'duplicate_of' },
  confirmed_duplication: { references: ['primary', 'duplicate_of'], description: 'The resolved source duplicates the same behavior.' },
  concrete_equivalent: { fact: 'equivalent', references: ['primary'], description: 'A concrete equivalent fix exists.' },
  behavior_preserved: { references: ['primary'], description: 'Equivalent return values, side effects and error paths.' },
  resolved_precedent: { fact: 'precedent' },
  precedent_not_added: { fact: 'precedent_not_added' },
  applicable: { references: ['primary', 'precedent'], description: 'The existing repository precedent applies here.' },
});
export const ASSESSED_PREDICATES = deepFreeze(Object.keys(ADMISSION_PREDICATES).filter((key) => ADMISSION_PREDICATES[key].references));
const ASSESSMENT = { type: 'object', properties: {
  predicate: { type: 'string', enum: ASSESSED_PREDICATES },
  status: { type: 'string', enum: ['confirmed', 'rejected', 'unresolved'] },
  references: { type: 'array', items: { type: 'string' } },
}, required: ['predicate', 'status', 'references'], additionalProperties: false };
// Confirmed rows run from most to least serious so disagreement has one declared order.
// Only code-checked counter-evidence refutes.
export const VERDICT_ROUTES = deepFreeze({
  confirmed: {
    present_failure: { route: 'posted', status: 'admitted', tier: 'main', severityFloor: 'medium' },
    latent: { route: 'posted-latent', status: 'admitted', tier: 'suggestion', severity: 'low' },
    artifact_defect: { route: 'posted-artifact', status: 'admitted', tier: 'suggestion', severity: 'low' },
    comment_defect: { route: 'report-only', status: 'report_only', tier: 'suggestion', severity: 'low', challenge: true },
    no_practical_effect: { route: 'report-only', status: 'report_only', tier: 'suggestion', challenge: true },
  },
  overrides: [
    { when: { dimension: 'security', phase: 'validation', claim: 'refuted' }, route: 'not-established', status: 'held_back', tier: 'main', challenge: true },
    { when: { dimension: 'security', phase: 'challenge', claim: 'refuted', verified: true, validatorRefuted: true, validatorVerified: true, challengerRefuted: true, challengerVerified: true }, route: 'eliminated', status: 'report_only', tier: 'suggestion' },
    { when: { dimension: 'security', phase: 'challenge', anyVerifiedRefutation: true }, route: 'report-only', status: 'report_only', tier: 'main' },
  ],
  refuted: { verified: { route: 'eliminated', status: 'report_only', tier: 'suggestion' },
    unverified: { route: 'not-established', status: 'held_back', tier: 'main', challenge: true } },
  not_established: { route: 'not-established', status: 'held_back', tier: 'main', challenge: true },
});
// Every reader pair selects an established answer or preserves uncertainty.
export const VERDICT_RESOLUTIONS = deepFreeze({
  confirmed: { confirmed: 'more_serious', refuted_verified: 'challenger', refuted_unverified: 'validator', not_established: 'validator' },
  refuted_verified: { confirmed: 'validator', refuted_verified: 'challenger', refuted_unverified: 'validator', not_established: 'validator' },
  refuted_unverified: { confirmed: 'challenger', refuted_verified: 'challenger', refuted_unverified: 'challenger', not_established: 'challenger' },
  not_established: { confirmed: 'challenger', refuted_verified: 'challenger', refuted_unverified: 'challenger', not_established: 'challenger' },
});
export const CONSEQUENCE_ORDER = deepFreeze(Object.keys(VERDICT_ROUTES.confirmed));
// Length and blank checks stay local so prose quality cannot retry a whole reader answer.
export const CONFIRMED_COMMENT_SCHEMA = deepFreeze({
  type: 'object', properties: {
    title: { type: 'string', minLength: 1, maxLength: 100, pattern: '^[^\\r\\n]*\\S[^\\r\\n]*$',
      description: 'One line for the PR author: one confirmed issue, narrowed to what you verified; no trailing period needed, ceiling 100 characters.' },
    body: { type: 'string', minLength: 1, maxLength: 400, pattern: '\\S',
      description: 'One or two sentences for the PR author: one confirmed issue, what is wrong and what happens, narrowed to what you verified; ceiling 400 characters.' },
    fix: { type: 'string', maxLength: 200,
      description: 'One sentence for the PR author naming the correction you verified, ceiling 200 characters; empty if no correction can be confirmed.' },
  }, required: ['title', 'body'], additionalProperties: false,
});
const READER_COMMENT_SCHEMA = { type: 'object',
  properties: Object.fromEntries(Object.entries(CONFIRMED_COMMENT_SCHEMA.properties)
    .map(([key, { type, description }]) => [key, { type, description }])),
  required: Object.keys(CONFIRMED_COMMENT_SCHEMA.properties), additionalProperties: false };
export const VERDICT_PROPERTIES = deepFreeze({
  claim: { type: 'string', enum: ['confirmed', 'refuted', 'not_established'] },
  consequence: { type: 'string', enum: CONSEQUENCE_ORDER },
  comment: {},
  justification: { type: 'string', minLength: 1, pattern: '\\S' },
  refutation_kind: { type: 'string', enum: ['premise_false', 'guard_exists', 'no_reachable_caller'] },
  refutation: { ...SOURCE_REFERENCE, description: `Executable counter-evidence: at most ${ANCHOR_LIMITS.lines} inclusive source lines.`,
    properties: { ...SOURCE_REFERENCE.properties, anchor: { type: 'string', minLength: 1, maxLength: ANCHOR_LIMITS.chars, pattern: `^(?:[^\\n]*\\n){0,${ANCHOR_LIMITS.lines - 1}}[^\\n]*$` },
      line_end: { type: 'integer', minimum: 1, description: `Inclusive end, no more than ${ANCHOR_LIMITS.lines - 1} after line_start.` } } },
  missing_fact: { type: 'string', minLength: 1, pattern: '\\S' },
  latent_condition: { type: 'string', minLength: 1, pattern: '\\S' },
});
export const VERDICT_CASES = deepFreeze({
  confirmed: ['consequence', 'latent_condition', 'comment'],
  refuted: ['refutation_kind', 'refutation'],
  not_established: ['missing_fact'],
});
function verdictSchema(extra = {}, requiredExtra = [], reader = false) {
  const properties = { ...VERDICT_PROPERTIES, ...(reader ? { comment: READER_COMMENT_SCHEMA } : {}), ...extra };
  return { type: 'object', properties,
    required: ['claim', 'justification', ...requiredExtra], additionalProperties: false,
    oneOf: Object.entries(VERDICT_CASES).map(([claim, fields]) => ({ type: 'object',
      properties: { claim: { type: 'string', const: claim }, justification: VERDICT_PROPERTIES.justification,
        ...Object.fromEntries(fields.map((key) => [key, properties[key]])), ...extra },
      required: ['claim', 'justification', ...fields.filter((key) => key !== 'latent_condition' && (key !== 'comment' || reader)), ...requiredExtra],
      additionalProperties: false,
      ...(claim === 'confirmed' ? { allOf: [{ if: { properties: { consequence: { const: 'latent' } }, required: ['consequence'] }, then: { required: ['latent_condition'] } }] } : {}),
    })),
  };
}
// Stored verdicts may lack reader prose; dispatch alone requires its structure.
export const VERDICT_SCHEMA = deepFreeze(verdictSchema());
export const READER_VERDICT_SCHEMA = deepFreeze(verdictSchema({}, [], true));
const VALIDATION_IDENTITY = {
  finding_id: { type: 'string' }, site_confirmations: RECURRENCE_RETURN_PROPERTIES.site_confirmations,
};
export const VALIDATION_VERDICT_SCHEMA = deepFreeze(verdictSchema(VALIDATION_IDENTITY, ['finding_id']));
export const READER_VALIDATION_VERDICT_SCHEMA = deepFreeze(verdictSchema(VALIDATION_IDENTITY, ['finding_id'], true));
// Stage-owned identities and code-check receipts are not model verdict fields.
export const VERDICT_ENTRY_SCHEMA = deepFreeze(verdictSchema({
  id: { type: 'string' }, finding_id: { type: 'string' }, site_confirmations: RECURRENCE_RETURN_PROPERTIES.site_confirmations,
  refutation_check: { type: 'object', properties: { verified: { type: 'boolean' }, reason: { type: 'string' } }, required: ['verified'], additionalProperties: false },
}, ['id']));
export const VALIDATION_RETURN_PROPERTIES = deepFreeze({ ...RECURRENCE_RETURN_PROPERTIES, ...VERDICT_PROPERTIES, comment: CONFIRMED_COMMENT_SCHEMA });
export const ADMISSION_STAMP_PROPERTIES = deepFreeze({
  policy_subject: { type: 'string', enum: Object.keys(POLICY_SUBJECTS) },
  admission_assessments: { type: 'array', items: ASSESSMENT },
  admission: { type: 'object', properties: {
    version: { type: 'integer', enum: [1] }, input_proof: { type: 'string' },
    input_fields: { type: 'array', items: { type: 'string' } },
    status: { type: 'string', enum: ['admitted', 'report_only', 'held_back'] },
    reasons: { type: 'array', items: { type: 'object', properties: {
      predicate: { type: 'string' }, status: { type: 'string', enum: ['report_only', 'held_back'] },
    }, required: ['predicate', 'status'], additionalProperties: false } },
    kind: { type: 'string' }, core: { type: 'boolean' }, tier: { type: 'string', enum: ['main', 'suggestion'] },
    inline_eligible: { type: 'boolean' },
  }, required: ['version', 'input_proof', 'input_fields', 'status', 'reasons', 'kind', 'core', 'tier', 'inline_eligible'], additionalProperties: false },
  body_fix_task_eligible: { type: 'boolean' },
});
export const VERIFY_FACT_KEYS = deepFreeze(Object.keys(VERIFY_FACT_PROPERTIES));

export function dimensionRow(dimension) {
  return DIMENSIONS.find((row) => row.dimension === dimension || row.aliases.includes(dimension));
}

// Policy and routing match a dimension case-insensitively, as the filter guards do;
// intake stays exact so its required-field rules key on the declared name.
const policyRow = (dimension) => dimensionRow(typeof dimension === 'string' ? dimension.toLowerCase() : dimension);

const LOSS_ADMISSION = dimensionRow('test_coverage').admission.kinds.critical_gap;
export const REMOVED_LOSS_FIELDS = deepFreeze([...LOSS_ADMISSION.required, ...LOSS_ADMISSION.optional]);
export const DISPATCH_RESULTS = deepFreeze({
  [AGENT_TYPE_TEST_ANALYZER]: {
    removed_test_audit: {
      type: 'array', items: closedDispatchRow({
        id: { type: 'string', minLength: 1 },
        status: { type: 'string', minLength: 1, enum: ['removed_with_code', 'covered_elsewhere', 'lost'] },
        covered_by: { type: 'array', items: closedDispatchRow({
          file: { type: 'string', minLength: 1 }, line: { type: 'integer', minimum: 1 },
          input: { type: 'string', minLength: 1 }, assertion: { type: 'string', minLength: 1 },
        }) },
        losses: { type: 'array', items: closedDispatchRow({
          file: { type: 'string', minLength: 1 }, line: { type: 'integer', minimum: 1 },
          title: { type: 'string', minLength: 1 }, description: { ...DISCOVERY_FINDING_PROP_TYPES.description, minLength: 1 },
          severity: { type: 'string', minLength: 1, enum: SEVERITY_ORDER },
          confidence: { type: 'number', minimum: 0, maximum: 100 },
          ...Object.fromEntries(REMOVED_LOSS_FIELDS.map((key) => {
            const schema = dimensionRow('test_coverage').schemaExtra[key] || FINDING_PROP_TYPES[key];
            const typed = typeof schema === 'string' ? { type: schema } : schema;
            return [key, typed.type === 'string' ? { ...typed, minLength: 1 } : typed];
          })),
          anchor: FINDING_PROP_TYPES.anchor,
        }, ['anchor', ...LOSS_ADMISSION.optional]) },
      }),
    },
  },
});

export function producerRow(finding) {
  const rows = DIMENSIONS.filter((row) => row.agentType.split(':').pop() === finding.agent);
  return rows.length === 1 && rows[0].admission ? rows[0] : dimensionRow(finding.dimension);
}

export function findingPolicy(finding, effective = true) {
  const original = dimensionRow(finding.origin_dimension);
  const promotion = original?.admission?.kinds[finding[original.admission.field]]?.dimension
    || original?.admission?.kinds[original.admission.promotion?.kind]?.dimension;
  const producer = DIMENSIONS.filter((candidate) => candidate.agentType.split(':').pop() === finding.agent);
  const typedProducer = producer.length === 1 && producer[0].admission ? producer[0] : null;
  const row = typedProducer
    || DIMENSIONS.find((candidate) => typeof finding.dimension === 'string' && candidate.admission?.kinds[finding[candidate.admission.field]]?.dimension === finding.dimension)
    || (original && (original.dimension === finding.dimension || promotion === finding.dimension)
      ? original : null)
    || policyRow(finding.dimension) || producer.find((candidate) => candidate.agentFallback) || producer[0];
  const subject = row?.policySubjects[finding.policy_subject];
  const stampedKind = effective && finding.admission?.status === 'admitted' ? finding.admission.kind : undefined;
  const selected = stampedKind && stampedKind === row?.admission?.promotion?.kind ? row
    : subject?.dimension ? dimensionRow(subject.dimension) : row;
  const kind = selected?.admission?.kinds[stampedKind || subject?.kind || finding[selected.admission.field]];
  return { row: selected, kind, core: kind?.core ?? selected?.core ?? false,
    tier: kind?.tier ?? selected?.defaultTier, defaultDisposition: kind?.defaultDisposition ?? selected?.defaultDisposition };
}

export function normalizePipelineStamps(finding) {
  const { row } = findingPolicy({ ...finding, policy_subject: undefined });
  if (finding.origin_dimension !== row?.dimension) delete finding.origin_dimension;
  const subject = row?.policySubjects[finding.policy_subject];
  const promotion = row?.admission?.promotion;
  if ((subject?.stamp !== 'effective_test_kind' || subject.kind !== finding.effective_test_kind)
    && !(promotion?.stamp === 'effective_test_kind' && promotion.kind === finding.effective_test_kind
      && finding.admission?.kind === promotion.kind && finding.admission.status === 'admitted')) {
    delete finding.effective_test_kind;
  }
}

export const FINDING_PATH_DESCRIPTORS = deepFreeze(Object.fromEntries(Object.entries({
  ...FINDING_PROP_TYPES, ...Object.assign({}, ...DIMENSIONS.map((row) => row.schemaExtra)),
}).filter(([, schema]) => JSON.stringify(schema).includes('repo-path'))));
export const FINDING_PATH_ARRAY_FIELDS = deepFreeze(Object.entries(FINDING_PATH_DESCRIPTORS)
  .filter(([, schema]) => schema.type === 'array' && schema.items.$comment === 'repo-path').map(([key]) => key));

// Identifiers must not collide; structural paths and suggestion code retain their own semantics.
export const FINDING_REWRITE_EXEMPT_FIELDS = deepFreeze(['id', 'challenge_finding_id', 'consolidation_key', 'consolidation_primary', 'delivery_group', 'file', ...Object.keys(FINDING_PATH_DESCRIPTORS), ...Object.keys(ADMISSION_STAMP_PROPERTIES), 'resolved_references', 'site_requests', 'resolved_sites', 'suggested_fix_code', 'removed_test', 'anchor', 'claimed_line_start', 'claimed_line_end']);

// Keep pipeline stamp names code-owned so disclosure can use a safe other fallback for unknown fields.
export const PIPELINE_FINDING_FIELDS = deepFreeze([
  ...Object.keys(ADMISSION_STAMP_PROPERTIES),
  'origin_dimension', 'effective_test_kind', 'reference_diagnostics',
  ...VERIFY_FACT_KEYS,
  'trace_id', 'discovery_agent', 'discovery_dimension',
  'removed_test',
  'location_status', 'claimed_line_start', 'claimed_line_end',
  'agent', 'body', 'line', 'end_line', 'verified', 'validation', 'challenge', 'challenge_finding_id',
  'validation_justification', 'challenge_justification', 'elimination_reason',
  'reachability',
  'verdict', 'validator_verdict', 'challenge_verdict', 'verdict_route', 'refutation_check', 'validator_refutation_check', 'challenge_refutation_check',
  'severity_downgraded', 'original_severity',
  'report_destination', 'report_tag', 'eliminated_by', 'replay_belt',
  'demoted_by', 'demotion_reason',
  'agent_count', 'severity_raised', 'consensus_count', 'consensus_boost', 'corroborated_by', 'corroborations',
  'singleton_penalty', 'contradiction', 'security_escalation', 'escalation_note',
  'consolidation_key', 'consolidation_primary', 'routed_by', 'promoted_from', 'promotion_reason',
  ...['suggestion', 'claude_md_rule', 'spec_text', 'suggested_fix_code'].flatMap((field) =>
    [`${field}_removed_by`, `${field}_removal_reason`]),
]);

export const FINDING_TEXT_FIELD_NAMES = deepFreeze([...new Set([
  ...Object.keys(FINDING_PROP_TYPES),
  ...DIMENSIONS.flatMap((dimension) => Object.keys(dimension.schemaExtra || {})),
  ...PIPELINE_FINDING_FIELDS,
])]);

export const AGENTS = deepFreeze([...new Set([...DIMENSIONS, ...DISCOVERY_REVIEWERS].map((d) => d.agentType))]);

// Key display labels by agent because a shared dispatch contributes one aggregate row, not one row per dimension.
export const AGENT_LABELS = deepFreeze({
  'code-gauntlet:bug-detector': 'Correctness & Error Handling',
  'code-gauntlet:security-reviewer': 'Security',
  'code-gauntlet:cross-file-impact': 'Cross-file Impact',
  [AGENT_TYPE_TEST_ANALYZER]: 'Test Coverage',
  'code-gauntlet:conventions-and-intent': 'Conventions & Intent',
  'code-gauntlet:type-design-analyzer': 'Type Design',
  'code-gauntlet:code-simplifier': 'Code Simplification',
  ...Object.fromEntries(DISCOVERY_REVIEWERS.map((r) => [r.agentType, r.label])),
});

// Presentation branding is separate from the machine-parsed product slug, so changing display text cannot rename the wire protocol.
export const BRAND_MARK = '\u2694\uFE0F';
export const BRAND_NAME = 'Code Gauntlet';
export const SEVERITY_EMOJI = deepFreeze({
  critical: '\u{1F534}', high: '\u{1F7E0}', medium: '\u{1F7E1}', low: '\u{1F4A1}',
});
export const SEVERITY_EMOJI_FALLBACK = SEVERITY_EMOJI.low;

export const RULE_SOURCE_LABELS = deepFreeze({
  documented_rule: 'Cited rule',
  code_comment: 'Cited comment',
  repo_precedent: 'Repo precedent',
  self_inconsistency: 'Inconsistency',
});
export const RULE_SOURCE_LABEL_FALLBACK = 'Cited rule';

export const STAGE_DEFAULTS = deepFreeze({
  validator: 'sonnet', challenger: 'sonnet', grouper: 'sonnet', executor: 'sonnet',
  'artifact-writer': 'sonnet',
});

// Pin first-party IDs so the session's model variant cannot cascade into agents.
const MODEL_IDS = deepFreeze({ sonnet: 'claude-sonnet-5-5', opus: 'claude-opus-5-5', haiku: 'claude-haiku-4-5-20251001' });
export const MODEL_ALIASES = deepFreeze(Object.keys(MODEL_IDS));
export const pinsModelIds = (provider) => provider === undefined || provider === null || provider === 'firstParty';
// Claude Code must resolve user mappings itself, including suffixes, overrides and allowlists.
const toModelId = (m, provider, mappedAliases) =>
  (pinsModelIds(provider) && !mappedAliases?.includes(m) ? (MODEL_IDS[m] || m) : m);

// A gateway may preserve first-party model names while forwarding schemas to another backend.
// Gate conditional schemas separately from model pinning for that host constraint.
export const conditionalSchemaActive = (policy) => {
  const p = policy || {};
  return pinsModelIds(p.provider) && !p.gateway;
};

export function resolvePolicy(agentType, opts = {}, dimensions = DIMENSIONS) {
  if (opts.subagentModelEnv) {
    // Preserve explicit third-party deployment IDs so the override remains an escape hatch from alias mapping.
    return { model: toModelId(opts.subagentModelEnv, opts.provider, opts.mappedAliases) };
  }
  const dim = dimensions.find((d) => d.agentType === agentType) || DISCOVERY_REVIEWERS.find((r) => r.agentType === agentType);
  const model = toModelId(dim?.modelOverride || STAGE_DEFAULTS[agentType.split(':').pop()] || 'sonnet', opts.provider, opts.mappedAliases);
  return { model };
}

export function modelFor(agentType, policy, dimensions = DIMENSIONS) {
  return resolvePolicy(agentType, {
    subagentModelEnv: policy.subagentModel, provider: policy.provider, mappedAliases: policy.mappedAliases,
  }, dimensions).model;
}

export function resolvedDispatchModels(policy) {
  const types = [...AGENTS, 'code-gauntlet:change-summarizer', ...Object.keys(STAGE_DEFAULTS).map((name) => `code-gauntlet:${name}`)];
  return Object.fromEntries(types.map((type) => [type, modelFor(type, policy)]));
}

const PROFILE_DEFAULTS = deepFreeze({
  reporting: 'every_issue', challenge: 'finding', inlineBar: null, reviewers: null,
});

const profileList = (value, allowed) => Array.isArray(value) && value.length > 0
  && new Set(value).size === value.length && value.every((item) => allowed.includes(item));

export function validInlineBar(bar) {
  return bar === null || (Array.isArray(bar) && bar.length > 0 && bar.every((row) => isPlainObject(row)
    && Object.keys(row).every((key) => ['agents', 'consequences'].includes(key))
    && (!Object.hasOwn(row, 'agents') || (Number.isSafeInteger(row.agents) && row.agents > 0))
    && (!Object.hasOwn(row, 'consequences') || profileList(row.consequences, CONSEQUENCE_ORDER))));
}

export function modelProfile(row) {
  const agents = Object.keys(resolvedDispatchModels({})).map((type) => type.split(':').pop());
  if (!isPlainObject(row) || Object.keys(row).some((key) => key !== 'effort' && !Object.hasOwn(PROFILE_DEFAULTS, key))
    || !isPlainObject(row.effort) || Object.entries(row.effort).some(([name, effort]) =>
      !agents.includes(name) || !['low', 'medium', 'high'].includes(effort))) {
    throw new Error('Invalid model profile effort or row shape');
  }
  const profile = { ...PROFILE_DEFAULTS, ...row };
  if (!['finding', 'issue', 'off'].includes(profile.challenge)
    || !validInlineBar(profile.inlineBar)
    || !(profile.reviewers === null || (profileList(profile.reviewers, DISCOVERY_AGENT_TYPES)
      && profile.reviewers.some((type) => PRIMARY_AGENT_TYPES.includes(type))))) {
    throw new Error('Invalid model profile pipeline settings');
  }
  return profile;
}

// Effort and reporting are generated into the agents pinned to this row's model. The other settings
// are pipeline-wide and follow the model the policy resolves for the bug detector.
export const MODEL_PROFILES = deepFreeze(Object.fromEntries(Object.entries({
  'claude-sonnet-5-5': {
    effort: {
      'bug-detector': 'high', 'cross-file-impact': 'high', 'test-analyzer': 'high',
      'conventions-and-intent': 'high', 'type-design-analyzer': 'high', 'code-simplifier': 'high',
      'gap-hunter': 'high', validator: 'medium', challenger: 'high', grouper: 'low',
      'change-summarizer': 'medium', executor: 'low', 'artifact-writer': 'low',
    },
    reporting: 'every_issue', challenge: 'finding', inlineBar: null, reviewers: null,
  },
  'claude-opus-5-5': {
    effort: { 'security-reviewer': 'high' },
    reporting: 'every_issue', challenge: 'finding', inlineBar: null, reviewers: null,
  },
}).map(([id, row]) => [id, modelProfile(row)])));

// Generation uses the pinned model's row, even when the agent frontmatter names its alias.
for (const [type, id] of Object.entries(resolvedDispatchModels({}))) {
  if (!Object.hasOwn(MODEL_PROFILES[id]?.effort || {}, type.split(':').pop())) {
    throw new Error(`Missing model profile effort for ${type} on ${id}`);
  }
}

export function profileFor(policy, profiles = MODEL_PROFILES) {
  const id = modelFor('code-gauntlet:bug-detector', policy);
  // Other providers keep the bare alias, which still names a model with a row here.
  const row = [id, MODEL_IDS[id], MODEL_IDS.sonnet].find((key) => Object.hasOwn(profiles, key));
  return { ...PROFILE_DEFAULTS, ...profiles[row] };
}

export const REQUIRED = deepFreeze(['mode', 'repoRoot', 'outputDir', 'headShaShort', 'nonce', 'generatedAt', 'diffPath', 'changedFiles',
  'changedLines', 'riskTable', 'policy', 'limits', 'configEcho', 'pluginRoot', 'reviewScope']);

export const DELIVERY_TIERS = deepFreeze(['all', 'main_only']);

export const SCOPE_ANSWERS = deepFreeze(['light', 'full']);

// Provider and gateway answer different questions: model naming and whether conditional schemas reach another backend.
export const POLICY_PROVIDERS = deepFreeze(['firstParty', 'bedrock', 'vertex', 'foundry']);

export const CONTROL_RE = /[\u0000-\u001F\u007F]/;

// Absent caps mean no ceiling; defaulting one would silently narrow a review.
export const LIMIT_DEFAULTS = deepFreeze({
  summarizeBucketSize: 20,
  validateBatch: 25,
  // Small verify slices limit the blast radius of a bad inline transcription.
  verifySliceSize: 25,
  maxLineSpan: 100,
});

export const LIGHT_SCOPE_MAX_CHANGED_LINES = 50;

export const TRUSTED_SCRIPT_BASENAMES = deepFreeze({
  discovery: 'plan_discovery.py',
  assemble: 'assemble_artifacts.py',
  verify: 'verify_findings.py',
  refutations: 'check_refutations.py',
});

export const FIELD_RENAMES = deepFreeze({ body: 'description', line: 'line_start', blame_tag: 'origin' });

export const INJECTION_STRIPPED_PROSE_FIELDS = deepFreeze(['suggestion', 'claude_md_rule', 'spec_text']);

export const AGENT_BUG_DETECTOR = 'bug-detector';

export const AGENT_TEST_ANALYZER = 'test-analyzer';

export const AGENT_SECURITY_REVIEWER = 'security-reviewer';

export const AGENT_CONVENTIONS = 'conventions-and-intent';

// Display limits do not bound the whole report or return payload; findings.json retains unfolded values and cardinality.
export const REPORT_FOLD_LIMITS = deepFreeze({
  proseChars: 4000,
  summaryChars: 12000,
  summaryIndexChars: 12000,
  evidenceLines: 40,
  evidenceChars: 8000,
  inlineChars: 512,
});

// Some key bodies also fit ordinary words and hashes ("risk-", "disk-<sha>"). Those need a word edge,
// which an escape or color code also makes, or a body that mixes digits and capitals.
const WORD_EDGE = String.raw`(?:(?<![A-Za-z0-9])|(?<=\\[abefnrtv0])|(?<=\\[0-7]{3})|(?<=\\x[0-9A-Fa-f]{2})|(?<=\\u[0-9A-Fa-f]{4})|(?<=%[0-9A-Fa-f]{2})|(?<=[\[;0-9]m))`;
const MIXED_BODY = String.raw`(?=[A-Za-z_-]{0,60}[0-9])(?=[a-z0-9_-]{0,60}[A-Z])`;

// What may sit between a private key's lines when code or a diff quotes it: string syntax, diff and
// comment prefixes, and line numbers. Some of it is also key text, so a repeat that
// a short last line follows is bounded to keep matching linear.
const KEY_GAP = String.raw`(?:[ \t\r\n"',>#*|-]|\\[nr]|//[ \t]|[0-9]{1,6}[ \t]*[|:]|\+(?=[ \t\r\n-]))`;

// Self-identifying credential shapes, joined into one alternation for both runtimes, so use only
// syntax JavaScript and Python regexes share. Bare hex, base64 and generic assignments stay out:
// they also match hashes, digests and test data.
export const SECRET_PATTERNS = deepFreeze([
  // An installation token is an app id and a JWT, so its dots and dashes are part of the secret.
  String.raw`gh[pousr]_(?:[A-Za-z0-9.]{1,40}_)?eyJ[A-Za-z0-9_-]{10,}(?:\.[A-Za-z0-9_-]+){0,2}`,
  String.raw`gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}`,
  String.raw`(?:glpat|glrt|gldt|glptt|glcbt|glsoat|glimt|glft|glagent|gloas)-[A-Za-z0-9_-]{20,}(?:\.[0-9a-z]{2}\.[0-9a-z]{9}|\.[0-9a-z]{9})?`,
  // The provider's documented placeholder keys end in EXAMPLE and are not secrets.
  String.raw`(?:AKIA|ASIA)(?![A-Z2-7]{9}EXAMPLE)[A-Z2-7]{16}(?![A-Za-z0-9])`,
  String.raw`(?:aws_secret_access_key|AWS_SECRET_ACCESS_KEY|[Ss]ecretAccessKey)["']?[ \t]*[=:]>?[ \t]*["']?(?![A-Za-z0-9/+]{30}EXAMPLEKEY)[A-Za-z0-9/+]{40}(?![A-Za-z0-9/+=])`,
  String.raw`(?:xox[abeoprs]|xapp)-(?=[A-Za-z-]{0,20}[0-9])[A-Za-z0-9-]{20,}`,
  String.raw`https://hooks\.slack\.com/(?:services|workflows|triggers)/[A-Za-z0-9/]{30,}`,
  String.raw`https://(?:[a-z]+\.)?discord(?:app)?\.com/api/webhooks/[0-9]{17,20}/[A-Za-z0-9_-]{60,}`,
  String.raw`(?:AIza[A-Za-z0-9_-]{35}|GOCSPX-[A-Za-z0-9_-]{28})(?![A-Za-z0-9_-])`,
  String.raw`ya29\.[A-Za-z0-9_-]{40,}`,
  String.raw`(?:${WORD_EDGE}[sr]k_(?:live|test)_|[sr]k_(?:live|test)_${MIXED_BODY})[A-Za-z0-9]{16,}|whsec_[A-Za-z0-9+/=]{24,}`,
  String.raw`sk-or-v1-[0-9a-f]{64}`,
  String.raw`(?:${WORD_EDGE}sk-|sk-(?=(?:[a-z]+-)?${MIXED_BODY}))(?:(?:ant|proj|svcacct|admin|or)-[A-Za-z0-9_-]{40,}|[A-Za-z0-9]{32,})`,
  String.raw`(?:xai-|gsk_|vck_|lin_api_)[A-Za-z0-9]{40,}`,
  String.raw`(?:hf_[A-Za-z0-9]{34}|npm_[A-Za-z0-9]{36})(?![A-Za-z0-9])`,
  String.raw`(?:pypi-AgEI[A-Za-z0-9_-]{50,}|dckr_[po]at_[A-Za-z0-9_-]{27,}|rubygems_[0-9a-f]{48})`,
  String.raw`SG\.[A-Za-z0-9_-]{22}\.[A-Za-z0-9_-]{43}`,
  String.raw`(?:do[opr]_v1_[0-9a-f]{64}|shp(?:at|ca|pa|ss)_[0-9a-fA-F]{32}|dapi[0-9a-f]{32}|glsa_[A-Za-z0-9]{32}_[0-9a-f]{8})(?![A-Za-z0-9])`,
  String.raw`(?:hvs\.[A-Za-z0-9_-]{24,}|AGE-SECRET-KEY-1[A-Z0-9]{58})`,
  // A longer header (one with a certificate) is matched only from near the start of its run, because
  // trying every position in a long run is quadratic.
  String.raw`(?:eyJ[A-Za-z0-9_-]{10,1000}|(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{0,12}eyJ[A-Za-z0-9_-]{1001,})\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{20,}`,
  // The header alone is ordinary prose, so key material must follow it, raw or as an escaped string.
  String.raw`-----BEGIN [A-Z0-9 ]{0,40}PRIVATE KEY(?: BLOCK)?-----(?:${KEY_GAP}|\+?[A-Za-z][A-Za-z-]*: (?:(?!\\[nr])[^\n])*(?:\n|\\[nr]))*[A-Za-z0-9+/=]{16,}(?:${KEY_GAP}+[A-Za-z0-9+/=]{16,})*(?:${KEY_GAP}{0,40}(?:[A-Za-z0-9+/=]{1,15}${KEY_GAP}{0,40})?-----END [A-Z0-9 ]{0,40}PRIVATE KEY(?: BLOCK)?-----)?`,
]);

export const KNOB_VOCAB = deepFreeze({
  modes: ['headless', 'interactive'],
  headless: ['headless'],
  interactive: ['interactive'],
  envDefault: ['env', 'default'],
  fixed: ['fixed'],
  discovery: ['discovery'],
  modelTiers: ['optimized'],
  deliveryChannels: ['chat', 'pr_comments', 'markdown'],
  postModes: ['dry-run', 'live'],
  draftPolicies: ['review', 'skip'],
  reviewedPolicies: ['incremental', 'full', 'skip'],
  prNotFoundPolicies: ['local', 'error'],
  receiptEntryKeys: ['value', 'source'],
});

export function identityCheck(identity, name, fields = PR_IDENTITY_FIELDS) {
  const field = fields.find((entry) => entry.name === name);
  return Boolean(field && field.check(identity[name]));
}

export const REPORT_PLACED_FIELDS = deepFreeze([
  'sites',
  'id', 'file', 'line_start', 'line_end', 'title', 'description', 'severity',
  'confidence', 'dimension', 'origin', 'change_origin', 'change_relevance', 'evidence', 'suggestion',
  'claude_md_rule', 'rule_source', 'spec_text', 'cross_file_refs',
]);
