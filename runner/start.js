// One review from start to finish: prepare the input, run the pipeline, save the files.
import { realpath } from 'node:fs/promises';
import { createDispatcher, DEFAULT_LIMITS } from './dispatch.js';
import { shareHistory } from './gitHistory.js';
import { prepareReview } from './prepare.js';
import { refuseUsedFolder, runReview } from './review.js';

// `makeAdapter({ repoRoot, history, readable })` builds the host adapter once the repository is known.
export async function startReview({ target, repoRoot, outputDir: requested, makeAdapter, signal }) {
  // Preparation empties an earlier review's files, so a used folder is refused before it starts.
  await refuseUsedFolder(requested);
  // Preparation resolves links too, and the adapter must open the same folder to agents.
  const outputDir = await realpath(requested);
  const stopper = new AbortController();
  const running = signal ? AbortSignal.any([signal, stopper.signal]) : stopper.signal;
  let adapter;
  let history;
  let calls = [];
  const rateRisk = async (prompt, schema, context) => {
    history = await shareHistory(context.repoRoot, running);
    adapter = makeAdapter({ repoRoot: context.repoRoot, history, readable: [outputDir] });
    const dispatcher = createDispatcher({ adapter, limits: DEFAULT_LIMITS, signal: running, stop: (reason) => stopper.abort(reason) });
    calls = dispatcher.calls;
    return dispatcher.agent(prompt, { label: 'rate-risk', agentType: null, schema });
  };
  try {
    const { args, reason } = await prepareReview({ target, repoRoot, outputDir, rateRisk, signal: running });
    if (reason) return { ok: true, reviewed: false, reason };
    const result = await runReview({ args, adapter, signal: running });
    return { ...result, reviewed: result.ok, outputDir: args.outputDir, calls: [...calls, ...result.calls] };
  } finally {
    await history?.remove();
  }
}
