#!/usr/bin/env node
// Terminal entry: prints one JSON result and exits 0 on success, 1 on failure, 2 on bad usage.
import { mkdir, mkdtemp, readFile } from 'node:fs/promises';
import { constants, tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { loadPipeline } from '../workflows/host/pipelineHost.js';
import { replayRecord } from './replay.js';

const USAGE = `usage: cli.js replay RECORD.json [--pipeline FILE] [--output-dir DIR]

replay  Run a recorded review again without calling a model, and compare the result.
`;

async function replay([recordPath], options, signal) {
  const record = JSON.parse(await readFile(recordPath, 'utf8'));
  const outputDir = options['output-dir'] ? resolve(options['output-dir']) : await mkdtemp(join(tmpdir(), 'code-gauntlet-replay-'));
  await mkdir(outputDir, { recursive: true });
  return replayRecord({ record, pipeline: loadPipeline(options.pipeline), outputDir, signal });
}

function parse(argv) {
  const { positionals: [command, ...rest], values } = parseArgs({
    args: argv, allowPositionals: true, options: { pipeline: { type: 'string' }, 'output-dir': { type: 'string' } },
  });
  if (command !== 'replay' || rest.length !== 1) throw new Error('expected: replay RECORD.json');
  return { rest, values };
}

async function main() {
  let request;
  try { request = parse(process.argv.slice(2)); } catch (error) {
    process.stderr.write(`${error.message}\n${USAGE}`);
    return 2;
  }
  // Waiting for the abort to unwind is what lets every child stop before the runner exits.
  const stopper = new AbortController();
  let stoppedBy = null;
  for (const name of ['SIGINT', 'SIGTERM', 'SIGHUP']) {
    process.on(name, () => { stoppedBy ??= name; stopper.abort(new Error(`stopped by ${name}`)); });
  }
  let code;
  try {
    const result = await replay(request.rest, request.values, stopper.signal);
    process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
    code = result.ok ? 0 : 1;
  } catch (error) {
    process.stdout.write(`${JSON.stringify({ ok: false, failures: [error.message] }, null, 2)}\n`);
    code = 1;
  }
  return stoppedBy ? 128 + constants.signals[stoppedBy] : code;
}

process.exitCode = await main();
