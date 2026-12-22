// Runs a recorded review again with no model call, saves its files, and reports every difference.
import { writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { isDeepStrictEqual } from 'node:util';
import { fnv1a32, RECORD_VERSION, replayHost } from '../workflows/host/pipelineHost.js';
import { claimOutputDir, ENVELOPE } from './review.js';
import { saveArtifacts } from './save.js';

const REQUEST_FIELDS = ['prompt', 'agentType', 'model', 'schema'];

// Returns the path of the first difference, or null.
export function firstDifference(actual, expected, path = '$') {
  if (isDeepStrictEqual(actual, expected)) return null;
  const nested = [actual, expected].every((value) => value !== null && typeof value === 'object');
  if (nested) {
    for (const key of new Set([...Object.keys(expected), ...Object.keys(actual)])) {
      const difference = firstDifference(actual[key], expected[key], `${path}.${key}`);
      if (difference) return difference;
    }
  }
  return path;
}

// The recorded folder may hold a finished review or belong to another machine. The plan proves its
// own bytes, so moving its paths means proving it again; the content expectations stay as recorded.
export function relocate(persistReturn, from, to) {
  const move = (path) => (path.startsWith(`${from}/`) ? to + path.slice(from.length) : path);
  const planPath = persistReturn.planPath && move(persistReturn.planPath);
  const entries = persistReturn.entries.map(({ path, text }) => {
    if (path !== persistReturn.planPath) return { path: move(path), text };
    const { planChecksum: _, ...plan } = JSON.parse(text);
    for (const row of [...plan.expect, ...plan.derive, plan.postReview, plan.checkpoint]) {
      row.path = move(row.path);
      if (row.source) row.source = move(row.source);
    }
    return { path: planPath, text: JSON.stringify({ ...plan, planChecksum: fnv1a32(JSON.stringify(plan, null, 2)) }) };
  });
  return { ...persistReturn, ...(planPath ? { planPath } : {}), entries };
}

export async function replayRecord({ record, pipeline, outputDir, signal }) {
  if (record?.version !== RECORD_VERSION) {
    throw new Error(`the record's version is ${record?.version}; this runner reads version ${RECORD_VERSION}`);
  }
  // The replay host skips fields a record leaves out, which would pass a request nobody compared.
  const partial = record.calls.find((call) => !REQUEST_FIELDS.every((field) => Object.hasOwn(call, field)));
  if (partial) throw new Error(`recorded call ${partial.label}#${partial.attempt} does not hold its whole request`);
  await claimOutputDir(outputDir, { host: 'replay', pipelineVersion: pipeline.version, headShaShort: record.args.headShaShort });
  const host = replayHost(record);
  const envelope = await pipeline.run(record.args, host);
  const failures = host.differences().map(({ label, attempt, kind }) => `call ${label}#${attempt}: ${kind}`);
  const difference = firstDifference(envelope, record.envelope);
  if (difference) failures.push(`the result differs from the record at ${difference}`);

  let saved = false;
  // Only the return channel hands its files to the host; a writer agent's files were its own work.
  if (!failures.length && envelope.persistReturn) {
    const envelopePath = join(outputDir, ENVELOPE);
    await writeFile(envelopePath, JSON.stringify({
      ...envelope, persistReturn: relocate(envelope.persistReturn, record.args.outputDir, outputDir),
    }));
    const receipt = await saveArtifacts({ envelopePath, outputDir, python: record.args.python, signal });
    saved = receipt.ok;
    if (!saved) failures.push(...receipt.errors, ...receipt.gaps);
  }
  return { ok: failures.length === 0, pipelineVersion: pipeline.version, calls: record.calls.length, failures, saved, outputDir };
}
