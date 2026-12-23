// Runs one review from a finished pipeline input, with agents supplied by a host adapter.
import { createHash } from 'node:crypto';
import { mkdir, readdir, writeFile } from 'node:fs/promises';
import { isAbsolute, join } from 'node:path';
import { loadPipeline, parallel, runScript } from '../workflows/host/pipelineHost.js';
import { createDispatcher, DEFAULT_LIMITS } from './dispatch.js';
import { saveArtifacts } from './save.js';

export const MANIFEST = 'runner-manifest.json';
export const ENVELOPE = 'runner-envelope.json';

const used = (outputDir) => new Error(`${outputDir} already holds a review; prepare each review in its own folder`);

// Claude Code leaves no manifest, so its reviews are known by their report. An envelope without a
// manifest is not this runner's work either, and may be a link planted in the reviewed repository.
export async function refuseUsedFolder(outputDir) {
  const taken = (name) => name === MANIFEST || name === ENVELOPE || name.startsWith('code-gauntlet-report-');
  const names = await readdir(outputDir).catch((error) => {
    if (error.code === 'ENOENT') return [];
    throw error;
  });
  if (names.some(taken)) throw used(outputDir);
}

// Artifact names carry only the commit, so a folder can hold one review. An exclusive create
// is what keeps a second review, started at the same moment, out of it.
export async function claimOutputDir(outputDir, manifest) {
  await mkdir(outputDir, { recursive: true });
  await refuseUsedFolder(outputDir);
  try {
    await writeFile(join(outputDir, MANIFEST), `${JSON.stringify(manifest, null, 2)}\n`, { flag: 'wx' });
  } catch (error) {
    throw error.code === 'EEXIST' ? used(outputDir) : error;
  }
}

export async function runReview({ args, adapter, limits = {}, signal }) {
  if (typeof args?.outputDir !== 'string' || !isAbsolute(args.outputDir)) {
    throw new Error('the pipeline input needs an absolute outputDir');
  }
  const bounds = { ...DEFAULT_LIMITS, ...limits };
  const pipeline = loadPipeline();
  const input = { ...args, persist: { ...args.persist, returnPrimaries: true } };
  await claimOutputDir(args.outputDir, {
    host: adapter.name,
    pipelineVersion: pipeline.version,
    headShaShort: args.headShaShort,
    inputSha256: createHash('sha256').update(JSON.stringify(input)).digest('hex'),
    startedAt: new Date().toISOString(),
  });

  const stopper = new AbortController();
  const timer = setTimeout(() => stopper.abort(new Error(`the review took longer than ${bounds.reviewTimeoutMs} ms`)),
    bounds.reviewTimeoutMs);
  const running = signal ? AbortSignal.any([signal, stopper.signal]) : stopper.signal;
  const { agent, calls } = createDispatcher({ adapter, limits: bounds, signal: running, stop: (reason) => stopper.abort(reason) });
  const script = (request) => {
    running.throwIfAborted();
    return runScript(request, { signal: running });
  };
  try {
    const envelope = await pipeline.run(input, { agent, parallel, runScript: script });
    // The pipeline tolerates failed agents, so a stopped review can still return ok. Nothing of it
    // is written, or a reader of the folder would take it for a finished one.
    if (running.aborted) return { ok: false, error: String(running.reason?.message ?? running.reason), envelope, calls };
    const envelopePath = join(args.outputDir, ENVELOPE);
    // The folder can sit in the reviewed repository, which may hold a link under this name.
    await writeFile(envelopePath, JSON.stringify(envelope), { flag: 'wx' });
    if (!envelope.ok) return { ok: false, error: envelope.error, envelope, calls };
    const receipt = await saveArtifacts({ envelopePath, outputDir: args.outputDir, python: args.python });
    return { ok: receipt.ok, error: receipt.ok ? null : [...receipt.errors, ...receipt.gaps].join('; '), envelope, receipt, calls };
  } finally {
    clearTimeout(timer);
  }
}
