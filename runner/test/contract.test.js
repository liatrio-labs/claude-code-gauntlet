import { parallel } from '../../workflows/host/pipelineHost.js';
import { hostContract } from '../../workflows/test/helpers/hostContract.js';
import { createDispatcher, DEFAULT_LIMITS } from '../dispatch.js';

hostContract('runner', (answer) => {
  const stopper = new AbortController();
  const adapter = { run: async ({ prompt, ...call }) => ({ value: await answer(prompt, call) }) };
  const { agent } = createDispatcher({ adapter, limits: DEFAULT_LIMITS, signal: stopper.signal, stop: (reason) => stopper.abort(reason) });
  return { agent, parallel };
});
