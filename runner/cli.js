#!/usr/bin/env node
// Terminal entry: prints one JSON result and exits 0 on success, 1 on failure, 2 on bad usage.
import { mkdtemp, readFile } from 'node:fs/promises';
import { constants, tmpdir } from 'node:os';
import { delimiter, isAbsolute, join, resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { loadPipeline } from '../workflows/host/pipelineHost.js';
import { codexAdapter } from './codex/adapter.js';
import { shareHistory } from './gitHistory.js';
import { replayRecord } from './replay.js';
import { runReview } from './review.js';

const USAGE = `usage: cli.js replay RECORD.json [--pipeline FILE] [--output-dir DIR]
       cli.js review INPUT.json --host codex --model NAME

replay  Run a recorded review again without calling a model, and compare the result.
review  Run a review from a finished pipeline input file. Every agent uses the named model. It stops
        at the first call that needs a script, so it cannot finish a whole review yet.
`;

const ADAPTERS = { codex: codexAdapter };

async function replay([recordPath], options, signal) {
  const record = JSON.parse(await readFile(recordPath, 'utf8'));
  const outputDir = options['output-dir'] ? resolve(options['output-dir']) : await mkdtemp(join(tmpdir(), 'code-gauntlet-replay-'));
  return replayRecord({ record, pipeline: loadPipeline(options.pipeline), outputDir, signal });
}

async function review([inputPath], { host, model }, signal) {
  const args = JSON.parse(await readFile(inputPath, 'utf8'));
  const history = await shareHistory(args.repoRoot, signal);
  try {
    const adapter = ADAPTERS[host]({ model, repoRoot: args.repoRoot, history, readable: [args.outputDir] });
    const { envelope, ...result } = await runReview({ args, adapter, signal });
    return { ...result, outputDir: args.outputDir };
  } finally {
    await history.remove();
  }
}

const COMMANDS = {
  replay: { run: replay, options: { pipeline: { type: 'string' }, 'output-dir': { type: 'string' } }, required: [] },
  review: { run: review, options: { host: { type: 'string' }, model: { type: 'string' } }, required: ['host', 'model'] },
};

function parse([name, ...argv]) {
  const command = Object.hasOwn(COMMANDS, name ?? '') ? COMMANDS[name] : null;
  if (!command) throw new Error('expected a command: replay or review');
  const { positionals, values } = parseArgs({ args: argv, allowPositionals: true, options: command.options });
  if (positionals.length !== 1) throw new Error(`${name} takes one file`);
  for (const option of command.required) if (!values[option]) throw new Error(`${name} needs --${option}`);
  if (values.host && !Object.hasOwn(ADAPTERS, values.host)) throw new Error(`unknown host ${values.host}`);
  return { run: command.run, positionals, values };
}

async function main() {
  let request;
  try { request = parse(process.argv.slice(2)); } catch (error) {
    process.stderr.write(`${error.message}\n${USAGE}`);
    return 2;
  }
  // Children work inside the reviewed repository, where a relative PATH entry would find its programs.
  process.env.PATH = process.env.PATH.split(delimiter).filter(isAbsolute).join(delimiter);
  // Waiting for the abort to unwind is what lets every child stop before the runner exits.
  const stopper = new AbortController();
  let stoppedBy = null;
  for (const name of ['SIGINT', 'SIGTERM', 'SIGHUP']) {
    process.on(name, () => { stoppedBy ??= name; stopper.abort(new Error(`stopped by ${name}`)); });
  }
  let code;
  try {
    const result = await request.run(request.positionals, request.values, stopper.signal);
    process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
    code = result.ok ? 0 : 1;
  } catch (error) {
    process.stdout.write(`${JSON.stringify({ ok: false, failures: [error.message] }, null, 2)}\n`);
    code = 1;
  }
  return stoppedBy ? 128 + constants.signals[stoppedBy] : code;
}

process.exitCode = await main();
