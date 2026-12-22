import { asText } from './wire.js';
import { deliveryAllows } from './location.js';
import { CONSEQUENCE_ORDER, SEVERITY_ORDER } from './registry.js';

function groupTier(finding) {
  return (finding.report_tag ?? finding.report_destination ?? finding.admission?.tier ?? 'main') === 'main' ? 1 : 0;
}

export function severityRank(severity) {
  const index = SEVERITY_ORDER.indexOf(asText(severity).trim().toLowerCase());
  return index < 0 ? 0 : SEVERITY_ORDER.length - index;
}

export function groupSeverityRank(finding) { return severityRank(finding.severity); }

export function severityRaised(finding) {
  return Boolean(finding.original_severity) && severityRank(finding.original_severity) < groupSeverityRank(finding);
}

// Agreement between agents breaks a tie that severity and consequence leave open. A group counts as
// raised only when no member was reported at the severity the group posts at.
export function groupEvidence(members) {
  const top = Math.max(...members.map(groupSeverityRank));
  return { agent_count: new Set(members.map((f) => f.agent)).size,
    severity_raised: members.every((f) => groupSeverityRank(f) < top || severityRaised(f)) };
}

// Rows are alternatives: an issue earns an inline comment when it meets every condition of one row.
export function earnsInline(members, bar) {
  if (!bar) return true;
  const { agent_count } = groupEvidence(members);
  return bar.some((row) => agent_count >= (row.agents ?? 1)
    && (!row.consequences || members.some((f) => row.consequences.includes(f.verdict?.consequence))));
}

export function rankKey(finding) {
  const consequence = CONSEQUENCE_ORDER.indexOf(finding.verdict?.consequence);
  return [-groupSeverityRank(finding), Math.max(0, consequence), -(finding.agent_count ?? 1), (finding.severity_raised ?? severityRaised(finding)) ? 1 : 0, (finding.dimension ?? '').toLowerCase() === 'security' ? 0 : 1,
    finding.origin === 'unknown' ? 1 : 0, -groupTier(finding), deliveryAllows(finding, 'inline') ? 0 : 1,
    asText(finding.file), Number(finding.line_start) || 0, asText(finding.id)];
}

export function compareFindings(a, b) {
  const ka = rankKey(a), kb = rankKey(b);
  for (let i = 0; i < ka.length; i++) if (ka[i] !== kb[i]) return ka[i] < kb[i] ? -1 : 1;
  return 0;
}

export function rankFindings(findings) { return [...findings].sort(compareFindings); }

export function chooseGroupLead(members) { return rankFindings(members)[0]; }

export function groupDelivery(primary, corroborators = []) {
  const members = [primary, ...corroborators];
  const severity = SEVERITY_ORDER[SEVERITY_ORDER.length - Math.max(...members.map(groupSeverityRank))] ?? 'low';
  const tier = members.some((f) => groupTier(f)) ? 'main' : 'suggestion';
  return { ...primary, severity, report_tag: tier, report_destination: tier, ...groupEvidence(members) };
}
