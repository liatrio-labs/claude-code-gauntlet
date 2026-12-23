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
// A host with a shell may add a third.
//
// runScript({ label, argv, cwd, outputPath }) runs one of the plugin's scripts, without a shell.
//   - `cwd` is the repository under review, so a program found there must never run.
//   - Resolves to { exitCode, stdout, stderr, output } whatever the exit code is. `output` is the
//     text of the file at `outputPath`, resolved against `cwd`, or null.
//   - Rejects when the script did not start or did not finish.
//   - Without this call, the executor agent runs each script and copies its answer back.
//
// An agent failure that no retry can repair, such as an unknown model or a rejected credential,
// rejects with an Error whose `permanent` is true. The review then ends with `ok: false` and
// nothing to post. A usage limit or a lost connection is not permanent.
//
// The pipeline has no clock, disk or randomness. The time and the run's nonce arrive in `args`,
// and a resumed run gets its finished phases back through `args.checkpoints`.
import { execFile } from 'node:child_process';
import { accessSync, constants, readFileSync, statSync } from 'node:fs';
import { basename, delimiter, extname, isAbsolute, join, resolve } from 'node:path';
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

// The answer can hold every finding of a slice, so the default buffer is too small.
const SCRIPT_MAX_BUFFER = 64 * 1024 * 1024;

// `cwd` is the repository under review, which may hold a program named like the interpreter.
// Windows looks there first, and so does a relative PATH entry, so only absolute entries count.
function findProgram(name) {
  if (isAbsolute(name)) return name;
  if (basename(name) !== name) throw new Error(`${name} is a relative path`);
  const extensions = process.platform === 'win32' && !extname(name)
    ? (process.env.PATHEXT || '.COM;.EXE').split(';').filter(Boolean) : [''];
  for (const folder of (process.env.PATH || '').split(delimiter).filter(isAbsolute)) {
    for (const extension of extensions) {
      const path = join(folder, name + extension);
      try { accessSync(path, constants.X_OK); if (statSync(path).isFile()) return path; } catch { /* not in this folder */ }
    }
  }
  throw new Error(`${name} is not on PATH`);
}

// A host with a local shell can use this as its `runScript`.
export function runScript({ argv: [command, ...args], cwd, outputPath }, { timeout = 600_000, signal } = {}) {
  return new Promise((done, fail) => {
    execFile(findProgram(command), args, { cwd, timeout, signal, maxBuffer: SCRIPT_MAX_BUFFER }, (error, stdout, stderr) => {
      if (error && !Number.isInteger(error.code)) return fail(error);
      let output = null;
      if (outputPath) try { output = readFileSync(resolve(cwd, outputPath), 'utf8'); } catch { /* the script wrote no file */ }
      return done({ exitCode: error ? error.code : 0, stdout, stderr, output });
    });
  });
}

// Runs inside the sandbox. Values cross as JSON text, and errors as their message and permanence,
// because the pipeline compares prototypes and an object from outside would fail that comparison.
const SANDBOX = `(body) => {
  const inside = async (call) => {
    let text;
    try { text = await call(); } catch (error) {
      throw Object.assign(new Error(String(error?.message ?? error)), error?.permanent === true ? { permanent: true } : {});
    }
    return JSON.parse(text);
  };
  return async (args, agent, parallel, runScript) => JSON.stringify(await body(JSON.parse(args),
    (prompt, options) => inside(() => agent(prompt, JSON.stringify(options))),
    (thunks) => inside(() => parallel(thunks)),
    undefined,
    runScript && ((request) => inside(() => runScript(JSON.stringify(request))))));
}`;

// The bundle is an async function body that ends in a top-level return, so it cannot be imported.
// Its context has the language and nothing else, as the Workflow sandbox does, so a stray use of
// the clock or a Node global fails here too. It is not a security boundary: load only pipelines
// you would run directly.
export function pipelineFromSource(source) {
  const version = /^const PIPELINE_VERSION = '([^']+)'/m.exec(source)?.[1];
  if (!version) throw new Error('not a built Code Gauntlet pipeline: no PIPELINE_VERSION');
  const body = `(async (args, agent, parallel, pipeline, runScript) => {${source.replace(/^export const meta\b/m, 'const meta')}\n})`;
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
          async (thunks) => JSON.stringify(plainCopy(await host.parallel(thunks))),
          host.runScript && (async (request) => JSON.stringify(plainCopy(await host.runScript(JSON.parse(request))))));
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

// An absent field is recorded as null, so a replay notices one that appears or disappears.
const agentRequest = (prompt, { label, agentType = null, model = null, schema = null }) => ({ label, agentType, model, schema, prompt });

export const RECORD_VERSION = 1;

// Runs one review and returns the record that replayHost answers from.
export async function recordReview(pipeline, args, host) {
  const calls = [];
  const nextAttempt = attemptCounter();
  const record = async (request, run) => {
    const call = { seq: calls.length, label: request.label, attempt: nextAttempt(request.label), ...request };
    calls.push(call);
    try {
      call.result = plainCopy(await run());
      return call.result;
    } catch (error) {
      call.error = String(error?.message ?? error);
      if (error?.permanent === true) call.permanent = true;
      throw error;
    }
  };
  const recording = {
    agent: (prompt, options) => record(agentRequest(prompt, options), () => host.agent(prompt, options)),
    parallel: (thunks) => host.parallel(thunks),
  };
  if (host.runScript) recording.runScript = (request) => record(request, () => host.runScript(request));
  const received = plainCopy(args);
  const envelope = await pipeline.run(received, recording);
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
  const answer = ({ label, ...request }) => {
    const attempt = nextAttempt(label);
    const key = `${label}#${attempt}`;
    const call = recorded.get(key);
    const at = { label, attempt };
    if (!call) {
      found.push({ ...at, kind: 'unrecorded' });
      throw new Error(`replay: ${key} was not recorded`);
    }
    recorded.delete(key);
    for (const [field, value] of Object.entries(plainCopy(request))) {
      if (Object.hasOwn(call, field) && JSON.stringify(call[field]) !== JSON.stringify(value)) {
        found.push({ ...at, kind: field, recorded: call[field], sent: value });
      }
    }
    if (Object.hasOwn(call, 'error')) throw Object.assign(new Error(call.error), call.permanent ? { permanent: true } : {});
    return plainCopy(call.result);
  };
  // The pipeline takes a different route when a host can run scripts, so the replay offers the
  // call only if the recorded host did.
  const ranScripts = record.calls.some((call) => Object.hasOwn(call, 'argv'));
  return {
    agent: async (prompt, options) => answer(agentRequest(prompt, options)),
    ...(ranScripts ? { runScript: async (request) => answer(request) } : {}),
    parallel,
    differences: () => [...found, ...[...recorded.values()].map(({ label, attempt }) => ({ label, attempt, kind: 'unused' }))],
  };
}
