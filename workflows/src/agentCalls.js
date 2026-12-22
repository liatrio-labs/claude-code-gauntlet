import { schemaErrors } from './schema.js';
import { shellCommand } from './wire.js';

// Dispatch definitions are the inventory used by execution and schema audits.
export const AGENT_CALLS = [];
const ROOT_COMPOSITION = ['oneOf', 'allOf', 'anyOf'];

export function toolSchemaErrors(schema) {
  const errors = [];
  if (!schema || schema.type !== 'object' || !schema.properties) errors.push('root must be an object with properties');
  for (const key of ROOT_COMPOSITION) if (schema && Object.hasOwn(schema, key)) errors.push(`root ${key} is unsupported`);
  const visit = (node, path) => {
    if (!node || typeof node !== 'object') return;
    if (node.type === 'array' && !node.items) errors.push(`${path}: array lacks items`);
    if (node.type === 'object' && !node.properties) errors.push(`${path}: object lacks properties`);
    if (node.enum && (!Array.isArray(node.enum) || !node.enum.length)) errors.push(`${path}: enum must be nonempty`);
    for (const [key, value] of Object.entries(node.properties || {})) visit(value, `${path}.${key}`);
    if (node.items) visit(node.items, `${path}[]`);
    for (const key of ROOT_COMPOSITION) for (const child of node[key] || []) visit(child, `${path}.${key}`);
    for (const key of ['if', 'then', 'else', 'not']) if (node[key]) visit(node[key], `${path}.${key}`);
  };
  visit(schema, '$');
  return errors;
}

export function defineAgentCall(name, schemaFor, variants = () => [[]]) {
  if (AGENT_CALLS.some((call) => call.name === name)) throw new Error(`Duplicate agent call ${name}`);
  AGENT_CALLS.push({ name, schemaFor, variants });
  return (ctx, prompt, options, ...inputs) => tracked(ctx, name, options.label, () => {
    const schema = schemaFor(...inputs);
    const errors = toolSchemaErrors(schema);
    if (errors.length) throw new Error(`Invalid agent input_schema for ${name}: ${errors.join('; ')}`);
    return ctx.agent(prompt, { ...options, schema });
  });
}

// parallel() turns a rejection into an empty answer, so what a stage must know is kept here.
async function tracked(ctx, name, label, run, direct = false) {
  const request = { label, stage: name === 'refutations' ? label.split('-')[0] : name.split(':')[0], error: null, direct };
  if (ctx.agentRequests) ctx.agentRequests.push(request);
  try {
    return await run();
  } catch (error) {
    request.error = String(error?.message ?? error).replace(/\s+/g, ' ').trim();
    if (error?.permanent === true) request.permanent = true;
    throw error;
  }
}

// A script whose JSON answer the pipeline reads. A host with a shell runs it. Any other host has
// the executor agent run it, and the caller's receipt checks are the same for both.
// `outputPath` names the file that holds the answer; without one, the answer is stdout.
export function defineScriptCall(name, schemaFor, instruction = '') {
  const viaExecutor = defineAgentCall(name, schemaFor);
  return (ctx, { argv, outputPath = null }, { label, model }) => {
    if (typeof ctx.runScript !== 'function') {
      return viaExecutor(ctx, `${instruction}${shellCommand(argv)}`, { label, agentType: 'code-gauntlet:executor', model });
    }
    return tracked(ctx, name, label, async () => {
      const run = await ctx.runScript({ label, argv: argv.map((word) => String(word ?? '')), cwd: ctx.repoRoot, outputPath });
      // A script that fails prints its receipt instead of writing the file.
      const text = outputPath && run.exitCode === 0 ? run.output : run.stdout;
      let answer;
      try { answer = JSON.parse(text ?? ''); } catch {
        throw new Error(`script exited ${run.exitCode} without a JSON answer: ${String(run.stderr || '').trim().slice(-300) || 'no stderr'}`);
      }
      const errors = schemaErrors(answer, schemaFor());
      if (errors.length) throw new Error(`script answer does not match its schema: ${errors.join('; ')}`);
      return answer;
    }, true);
  };
}

// The first failure in a stage that no retry can repair, such as a rejected credential.
export function permanentFailure(requests, stage) {
  const request = requests.find((row) => row.stage === stage && row.permanent);
  return request ? `permanent-failure: ${request.label}: ${request.error}` : null;
}

export function repeatedRequestGap(requests, stage) {
  const calls = requests.filter((request) => request.stage === stage);
  const error = calls[0]?.error;
  return calls.length && error && /API Error:\s*400\b|invalid_request_error|input_schema/i.test(error)
    && calls.every((request) => request.error === error)
    ? `${stage}: all ${calls.length} agent requests failed with the same request error: ${error}` : null;
}

// Collapse only the call failures accounted for by the aggregate; other stage gaps remain evidence.
export function requestFailureGaps(gaps, requests, stage, aggregate) {
  const labels = new Set(requests.filter((request) => request.stage === stage).map((request) => request.label));
  return [...gaps.filter((gap) => !labels.has(gap.slice(0, gap.indexOf(': ')))), aggregate];
}
