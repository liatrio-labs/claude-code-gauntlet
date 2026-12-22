// Bounds every agent call: how many at once, how many in all, how long, and how often retried.
import { setTimeout as delay } from 'node:timers/promises';
import { plainCopy, schemaErrors } from '../workflows/host/pipelineHost.js';

export const DEFAULT_LIMITS = Object.freeze({
  maxParallel: 8,
  maxCalls: 400,
  maxRetries: 3,
  retryDelayMs: 15_000,
  callTimeoutMs: 20 * 60_000,
  reviewTimeoutMs: 90 * 60_000,
});

// `rateLimited` is retried. `permanent` means no later call can succeed, so it stops the review.
export class AgentFailure extends Error {
  constructor(message, { permanent = false, rateLimited = false } = {}) {
    super(message);
    this.permanent = permanent;
    this.rateLimited = rateLimited;
  }
}

function slots(count) {
  const waiting = [];
  let free = count;
  return {
    async take() {
      if (free > 0) free -= 1;
      else await new Promise((resolve) => { waiting.push(resolve); });
    },
    give() {
      const next = waiting.shift();
      if (next) next();
      else free += 1;
    },
  };
}

// adapter.run({ prompt, label, agentType, model, schema, signal }) resolves to { value, usage }.
// It must settle soon after `signal` aborts. `stop` ends the whole review with a reason.
export function createDispatcher({ adapter, limits, signal, stop }) {
  const pool = slots(limits.maxParallel);
  const calls = [];
  let started = 0;

  async function attempt(prompt, options) {
    signal.throwIfAborted();
    if (started >= limits.maxCalls) stop(new Error(`the review reached its limit of ${limits.maxCalls} agent calls`));
    signal.throwIfAborted();
    started += 1;
    const deadline = AbortSignal.timeout(limits.callTimeoutMs);
    try {
      const answer = await adapter.run({ ...options, prompt, signal: AbortSignal.any([signal, deadline]) });
      // Null is the pipeline's own word for an agent that gave no answer.
      if (answer.value === null) return answer;
      const errors = schemaErrors(answer.value, options.schema);
      if (errors.length) throw new AgentFailure(`the answer does not match its schema: ${errors.join('; ')}`);
      return answer;
    } catch (error) {
      if (deadline.aborted && !signal.aborted) {
        throw new AgentFailure(`no answer within ${limits.callTimeoutMs} ms`);
      }
      throw error;
    }
  }

  async function agent(prompt, options) {
    await pool.take();
    const call = { label: options.label, agentType: options.agentType, model: options.model, attempts: 0, usage: null, error: null };
    calls.push(call);
    try {
      for (;;) {
        call.attempts += 1;
        try {
          const answer = await attempt(prompt, options);
          call.usage = answer.usage ?? null;
          return plainCopy(answer.value);
        } catch (error) {
          if (error.permanent) stop(error);
          if (!error.rateLimited || call.attempts > limits.maxRetries) throw error;
          await delay(limits.retryDelayMs * 2 ** (call.attempts - 1), undefined, { signal });
        }
      }
    } catch (error) {
      call.error = signal.aborted ? String(signal.reason?.message ?? signal.reason) : error.message;
      throw new Error(call.error);
    } finally {
      pool.give();
    }
  }

  return { agent, calls };
}
