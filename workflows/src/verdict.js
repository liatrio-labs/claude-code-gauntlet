import { severityRank } from './groupRanking.js';
import { VERDICT_ROUTES, VERDICT_CASES, CONSEQUENCE_ORDER, VERDICT_SCHEMA, VERDICT_RESOLUTIONS, CONFIRMED_COMMENT_SCHEMA } from './registry.js';
import { schemaErrors } from './schema.js';
import { deepClone } from './wire.js';

export function verdictRejections(value, schema = VERDICT_SCHEMA) {
  return schemaErrors(value, schema);
}

export function confirmedComment(finding) {
  const verdict = finding?.verdict;
  if (verdict?.claim !== 'confirmed' || !verdict.comment || typeof verdict.comment !== 'object' || Array.isArray(verdict.comment)) return null;
  const comment = { ...verdict.comment };
  // Optional prose cannot discard an established statement or revive discovery advice.
  for (const [key, schema] of Object.entries(CONFIRMED_COMMENT_SCHEMA.properties)) {
    if (!CONFIRMED_COMMENT_SCHEMA.required.includes(key)
      && (schemaErrors(comment[key], schema).length || !comment[key].trim())) delete comment[key];
  }
  return schemaErrors(comment, CONFIRMED_COMMENT_SCHEMA).length ? null : comment;
}

export function buildVerdict(value) {
  const comment = confirmedComment({ verdict: value });
  return Object.fromEntries(['claim', 'justification', ...VERDICT_CASES[value.claim]]
    .filter((key) => value[key] !== undefined && (key !== 'comment' || comment))
    .map((key) => [key, deepClone(key === 'comment' ? comment : value[key])]));
}

export function verdictState(verdict, check) {
  if (verdictRejections(verdict).length) return 'not_established';
  return verdict.claim === 'refuted' ? `refuted_${check?.verified === true ? 'verified' : 'unverified'}` : verdict.claim;
}

export function resolveVerdict(validator, challenger, validatorCheck, challengerCheck) {
  const choice = VERDICT_RESOLUTIONS[verdictState(validator, validatorCheck)][verdictState(challenger, challengerCheck)];
  if (choice === 'more_serious') return CONSEQUENCE_ORDER.indexOf(validator.consequence) < CONSEQUENCE_ORDER.indexOf(challenger.consequence) ? validator : challenger;
  return choice === 'validator' ? validator : challenger;
}

export function verdictRule(finding) {
  const value = finding.verdict;
  if (verdictRejections(value).length) return VERDICT_ROUTES.not_established;
  const context = { dimension: finding.dimension?.toLowerCase(), phase: finding.challenge_verdict ? 'challenge' : 'validation', claim: value.claim,
    verified: finding.refutation_check?.verified === true,
    validatorRefuted: finding.validator_verdict?.claim === 'refuted',
    validatorVerified: finding.validator_refutation_check?.verified === true,
    challengerRefuted: finding.challenge_verdict?.claim === 'refuted', challengerVerified: finding.challenge_refutation_check?.verified === true,
    anyVerifiedRefutation: (finding.challenge_verdict?.claim === 'refuted' && finding.challenge_refutation_check?.verified === true)
      || (finding.validator_verdict?.claim === 'refuted' && finding.validator_refutation_check?.verified === true) };
  const override = VERDICT_ROUTES.overrides
    .find((row) => Object.entries(row.when).every(([key, expected]) => context[key] === expected));
  if (override) return override;
  if (value.claim === 'refuted') return VERDICT_ROUTES.refuted[context.verified ? 'verified' : 'unverified'];
  return value.claim === 'confirmed' ? VERDICT_ROUTES.confirmed[value.consequence] : VERDICT_ROUTES.not_established;
}

// Reporters rate severity before anyone confirms the failure, so a floor corrects a low guess.
function raiseTo(floor, severity) {
  const rank = severityRank(severity);
  return floor && rank && rank < severityRank(floor) ? floor : severity;
}

export function routeVerdict(finding) {
  const rule = verdictRule(finding);
  // Each reader routes the finding again, so every pass starts from the severity the verdicts were given.
  if (finding.original_severity) finding.severity = finding.original_severity;
  delete finding.original_severity;
  delete finding.demoted_by;
  delete finding.demotion_reason;
  delete finding.route_reason;
  finding.verdict_route = rule.route;
  delete finding.reachability;
  finding.report_destination = finding.report_tag = rule.tier;
  const severity = rule.severity ?? raiseTo(rule.severityFloor, finding.severity);
  if (severity !== finding.severity) finding.original_severity = finding.severity;
  finding.severity = severity;
  if (rule.severity) {
    finding.demoted_by = 'consequence';
    finding.demotion_reason = finding.verdict.latent_condition ?? finding.verdict.justification;
  }
  return finding;
}
