#!/usr/bin/env node
// Terminal entry: prints one JSON result and exits 0 on success, 1 on failure, 2 on bad usage.
import { mkdtemp, readFile } from 'node:fs/promises';
import { constants, tmpdir } from 'node:os';
import { delimiter, isAbsolute, join, resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { loadPipeline } from '../workflows/host/pipelineHost.js';
import { codexAdapter } from './codex/adapter.js';
import { replayRecord } from './replay.js';
import { startReview } from './start.js';

const USAGE = `usage: cli.js replay RECORD.json [--pipeline FILE] [--output-dir DIR]
       cli.js review --host codex --model NAME (--pr N | --mr N | --branch NAME --base NAME | --local)
                     [--repo-root DIR] [--output-dir DIR]

replay  Run a recorded review again without calling a model, and compare the result.
review  Review a change and save the report. It posts nothing. Check the change out first. Every agent uses the named model.
`;

const ADAPTERS = { codex: codexAdapter };

async function replay([recordPath], options, signal) {
  const record = JSON.parse(await readFile(recordPath, 'utf8'));
  const outputDir = options['output-dir'] ? resolve(options['output-dir']) : await mkdtemp(join(tmpdir(), 'code-gauntlet-replay-'));
  return replayRecord({ record, pipeline: loadPipeline(options.pipeline), outputDir, signal });
}

function reviewTarget({ pr, mr, branch, base, local }) {
  const targets = [
    ...(pr ? [{ kind: 'pr', id: pr }] : []), ...(mr ? [{ kind: 'mr', id: mr }] : []),
    ...(branch ? [{ kind: 'branch', branch, base }] : []), ...(local ? [{ kind: 'local' }] : []),
  ];
  if (targets.length !== 1) throw new Error('review needs one of --pr, --mr, --branch or --local');
  if (Boolean(branch) !== Boolean(base)) throw new Error('--branch and --base go together');
  return targets[0];
}

async function review(_, options, signal) {
  const outputDir = options['output-dir'] ? resolve(options['output-dir']) : await mkdtemp(join(tmpdir(), 'code-gauntlet-review-'));
  const { envelope, ...result } = await startReview({
    target: reviewTarget(options), repoRoot: resolve(options['repo-root'] ?? '.'), outputDir, signal,
    makeAdapter: (context) => ADAPTERS[options.host]({ model: options.model, ...context }),
  });
  return result;
}

const text = { type: 'string' };
const COMMANDS = {
  replay: { run: replay, files: 1, options: { pipeline: text, 'output-dir': text }, check: () => {} },
  review: {
    run: review, files: 0,
    options: { host: text, model: text, pr: text, mr: text, branch: text, base: text, local: { type: 'boolean' }, 'repo-root': text, 'output-dir': text },
    check(options) {
      for (const name of ['host', 'model']) if (!options[name]) throw new Error(`review needs --${name}`);
      if (!Object.hasOwn(ADAPTERS, options.host)) throw new Error(`unknown host ${options.host}`);
      reviewTarget(options);
    },
  },
};

function parse([name, ...argv]) {
  const command = Object.hasOwn(COMMANDS, name ?? '') ? COMMANDS[name] : null;
  if (!command) throw new Error('expected a command: replay or review');
  const { positionals, values } = parseArgs({ args: argv, allowPositionals: true, options: command.options });
  if (positionals.length !== command.files) throw new Error(`${name} takes ${command.files ? 'one file' : 'no file'}`);
  command.check(values);
  return { run: command.run, positionals, values };
}

async function main() {
  let request;
  try { request = parse(process.argv.slice(2)); } catch (error) {
    process.stderr.write(`${error.message}\n${USAGE}`);
    return 2;
  }
  // Children work inside the reviewed repository, where a relative PATH entry would find its programs.
  process.env.PATH = (process.env.PATH ?? '').split(delimiter).filter(isAbsolute).join(delimiter);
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
    process.stdout.write(`${JSON.stringify({ ok: false, error: error.message }, null, 2)}\n`);
    code = 1;
  }
  return stoppedBy ? 128 + constants.signals[stoppedBy] : code;
}

process.exitCode = await main();
