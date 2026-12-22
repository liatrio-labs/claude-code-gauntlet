#!/usr/bin/env node
// Turn a review Claude Code already ran into a replayable record, without calling a model.
//
//   node workflows/test/tools/stored_review.mjs <session>/workflows/wf_<id>.json [--pipeline FILE] [--out FILE]
//
// By default the review replays through the pipeline version it ran on. --pipeline replays it
// through another build, which shows whether a change alters any prompt or the result. Agent types, models
// and schemas are not compared, because Claude Code does not store them with the call.
// A record holds the reviewed code and local paths, so keep it out of the repository.
import { readFileSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual, parseArgs } from 'node:util';
import { attemptCounter, loadPipeline, pipelineFromSource, RECORD_VERSION, recordReview, replayHost } from '../../host/pipelineHost.js';

const jsonLines = (path) => readFileSync(path, 'utf8').split('\n').filter(Boolean).map((line) => JSON.parse(line));
const decoded = (value) => (typeof value === 'string' ? JSON.parse(value) : value);

// Claude Code prefixes a workflow agent's prompt with a frame and indents each line by two spaces.
const PROMPT_FRAME = 'The computed task text follows:\n';
function promptOf(transcript) {
  const content = jsonLines(transcript)[0].message.content;
  const text = typeof content === 'string' ? content : content.map((block) => block.text ?? '').join('');
  const start = text.indexOf(PROMPT_FRAME);
  if (start < 0) throw new Error(`${transcript}: no workflow prompt frame`);
  return text.slice(start + PROMPT_FRAME.length).replace(/^ {2}/gm, '');
}

export function readStoredReview(path) {
  const run = JSON.parse(readFileSync(path, 'utf8'));
  const session = join(dirname(path), '..', 'subagents', 'workflows', basename(path, '.json'));
  const journal = jsonLines(join(session, 'journal.jsonl'));
  const answers = new Map(journal.filter((row) => row.type === 'result').map((row) => [row.agentId, row.result]));
  const nextAttempt = attemptCounter();
  // A failed call has no result row. Claude Code answers the pipeline with null there too.
  const calls = journal.filter((row) => row.type === 'started').map(({ agentId, label }, seq) => ({
    seq, label, attempt: nextAttempt(label), prompt: promptOf(join(session, `agent-${agentId}.jsonl`)),
    result: answers.get(agentId) ?? null,
  }));
  return { version: RECORD_VERSION, source: run.script, args: decoded(run.args), calls, envelope: decoded(run.result) };
}

export async function replayStoredReview(path, pipelinePath) {
  const stored = readStoredReview(path);
  const pipeline = pipelinePath ? loadPipeline(pipelinePath) : pipelineFromSource(stored.source);
  const host = replayHost(stored);
  const record = await recordReview(pipeline, stored.args, host);
  // Claude Code stores the Unicode line and paragraph separators in a prompt as newlines.
  const differences = host.differences().filter(({ kind, recorded, sent }) =>
    kind !== 'prompt' || recorded !== sent.replace(/[\u2028\u2029]/g, '\n'));
  return { record, differences, sameEnvelope: isDeepStrictEqual(record.envelope, stored.envelope) };
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const { values, positionals } = parseArgs({ allowPositionals: true,
    options: { pipeline: { type: 'string' }, out: { type: 'string' } } });
  const { record, differences, sameEnvelope } = await replayStoredReview(positionals[0], values.pipeline);
  if (values.out) writeFileSync(values.out, JSON.stringify(record));
  console.log(JSON.stringify({ pipelineVersion: record.pipelineVersion, calls: record.calls.length, sameEnvelope,
    differences: differences.map(({ label, attempt, kind }) => `${label}#${attempt} ${kind}`) }, null, 2));
  process.exitCode = sameEnvelope && !differences.length ? 0 : 1;
}
