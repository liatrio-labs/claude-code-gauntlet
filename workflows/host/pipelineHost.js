// The host interface: everything a program needs to run the built pipeline, and the only file
// under workflows/ that an adapter imports. workflows/test/helpers/hostContract.js checks a host.
//
// A host is an object with two calls.
//
// agent(prompt, { label, agentType, model, schema }) runs one agent to completion.
//   - Resolves to a JSON value that satisfies `schema`, copied so that no prototype, Set or Map
//     survives. A null inside the answer carries meaning and must arrive unchanged.
//   - Resolves to null when the agent gave no answer.
//   - Rejects when the call failed. The message reaches the report.
//   - `model` may be undefined, which means the agent definition's own model.
//
// parallel(thunks) runs zero-argument functions, at whatever concurrency the host allows.
//   - Resolves to their results in input order, each copied as above.
//   - A thunk that throws or rejects yields null in its place and never rejects the call.
//
// The pipeline has no clock, disk or randomness. The time and the run's nonce arrive in `args`,
// and a resumed run gets its finished phases back through `args.checkpoints`.
import { readFileSync } from 'node:fs';
import { createContext, runInContext } from 'node:vm';

// Shared rules a host needs. An adapter takes them from here and never from workflows/src.
export { schemaErrors } from '../src/schema.js';
export { fnv1a32, pythonArgv } from '../src/wire.js';

const BUILT_PIPELINE = new URL('../pipeline.js', import.meta.url);

export function plainCopy(value) {
  return value === undefined ? null : JSON.parse(JSON.stringify(value));
}

// A host without its own scheduler can use this as its `parallel`.
export async function parallel(thunks) {
  // A value in place of a function is a mistake in the caller, not a failed member.
  if (!thunks.every((thunk) => typeof thunk === 'function')) throw new TypeError('parallel() takes zero-argument functions');
  return Promise.all(thunks.map(async (thunk) => {
    try { return plainCopy(await thunk()); } catch { return null; }
  }));
}

// Runs inside the sandbox. Values cross as JSON text and errors as their message, because the
// pipeline compares prototypes and an object from outside would fail that comparison.
const SANDBOX = `(body) => {
  const inside = async (call) => {
    let text;
    try { text = await call(); } catch (error) { throw new Error(String(error?.message ?? error)); }
    return JSON.parse(text);
  };
  return async (args, agent, parallel) => JSON.stringify(await body(JSON.parse(args),
    (prompt, options) => inside(() => agent(prompt, JSON.stringify(options))),
    (thunks) => inside(() => parallel(thunks)),
    undefined));
}`;

// The bundle is an async function body that ends in a top-level return, so it cannot be imported.
// Its context has the language and nothing else, as the Workflow sandbox does, so a stray use of
// the clock or a Node global fails here too. It is not a security boundary: load only pipelines
// you would run directly.
export function pipelineFromSource(source) {
  const version = /^const PIPELINE_VERSION = '([^']+)'/m.exec(source)?.[1];
  if (!version) throw new Error('not a built Code Gauntlet pipeline: no PIPELINE_VERSION');
  const body = `(async (args, agent, parallel, pipeline) => {${source.replace(/^export const meta\b/m, 'const meta')}\n})`;
  return {
    version,
    async run(args, host) {
      const context = createContext({});
      runInContext('delete globalThis.Date; delete globalThis.console; delete Math.random;', context);
      const start = runInContext(SANDBOX, context)(runInContext(body, context));
      let envelope;
      try {
        envelope = await start(JSON.stringify(args),
          async (prompt, options) => JSON.stringify(plainCopy(await host.agent(prompt, JSON.parse(options)))),
          async (thunks) => JSON.stringify(plainCopy(await host.parallel(thunks))));
      } catch (error) { throw new Error(String(error?.message ?? error)); }
      return JSON.parse(envelope);
    },
  };
}

export function loadPipeline(path = BUILT_PIPELINE) {
  return pipelineFromSource(readFileSync(path, 'utf8'));
}

// A label names one logical operation; a repeated label is a later attempt at it.
export function attemptCounter() {
  const counts = new Map();
  return (label) => {
    const attempt = counts.get(label) ?? 0;
    counts.set(label, attempt + 1);
    return attempt;
  };
}

export const RECORD_VERSION = 1;

// Runs one review and returns the record that replayHost answers from.
export async function recordReview(pipeline, args, host) {
  const calls = [];
  const nextAttempt = attemptCounter();
  const agent = async (prompt, options) => {
    const { label, agentType = null, model = null, schema = null } = options;
    const call = { seq: calls.length, label, attempt: nextAttempt(label), agentType, model, schema, prompt };
    calls.push(call);
    try {
      call.result = plainCopy(await host.agent(prompt, options));
      return call.result;
    } catch (error) {
      call.error = String(error?.message ?? error);
      throw error;
    }
  };
  const received = plainCopy(args);
  const envelope = await pipeline.run(received, { agent, parallel: (thunks) => host.parallel(thunks) });
  return plainCopy({ version: RECORD_VERSION, pipelineVersion: pipeline.version, args: received, calls, envelope });
}

// Answers a review from a record. `differences()` lists each call that was not recorded, whose
// request changed, or that the review never made. A record may leave a request field out of every
// call, and then that field is not compared.
export function replayHost(record) {
  if (record.version !== RECORD_VERSION) throw new Error(`replay: record version ${record.version} is not ${RECORD_VERSION}`);
  const recorded = new Map(record.calls.map((call) => [`${call.label}#${call.attempt}`, call]));
  const nextAttempt = attemptCounter();
  const found = [];
  const agent = async (prompt, options) => {
    const attempt = nextAttempt(options.label);
    const key = `${options.label}#${attempt}`;
    const call = recorded.get(key);
    const at = { label: options.label, attempt };
    if (!call) {
      found.push({ ...at, kind: 'unrecorded' });
      throw new Error(`replay: ${key} was not recorded`);
    }
    recorded.delete(key);
    const { agentType = null, model = null, schema = null } = options;
    const request = plainCopy({ prompt, agentType, model, schema });
    for (const [field, value] of Object.entries(request)) {
      if (Object.hasOwn(call, field) && JSON.stringify(call[field]) !== JSON.stringify(value)) {
        found.push({ ...at, kind: field, recorded: call[field], sent: value });
      }
    }
    if (Object.hasOwn(call, 'error')) throw new Error(call.error);
    return plainCopy(call.result);
  };
  return {
    agent,
    parallel,
    differences: () => [...found, ...[...recorded.values()].map(({ label, attempt }) => ({ label, attempt, kind: 'unused' }))],
  };
}
