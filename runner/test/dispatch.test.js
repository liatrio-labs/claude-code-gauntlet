import { test } from 'node:test';
import assert from 'node:assert/strict';
import { setTimeout as delay } from 'node:timers/promises';
import { AgentFailure, createDispatcher, DEFAULT_LIMITS } from '../dispatch.js';

const schema = { type: 'object', properties: { n: { type: 'integer' } }, required: ['n'], additionalProperties: false };
const options = { label: 'x', schema };

function dispatcher(run, limits = {}) {
  const stopper = new AbortController();
  return { stopper, ...createDispatcher({ adapter: { run }, limits: { ...DEFAULT_LIMITS, retryDelayMs: 1, ...limits },
    signal: stopper.signal, stop: (reason) => stopper.abort(reason) }) };
}

test('no more than maxParallel calls run at once, and all of them finish', async () => {
  let running = 0;
  let most = 0;
  const { agent } = dispatcher(async () => {
    running += 1;
    most = Math.max(most, running);
    await delay(5);
    running -= 1;
    return { value: { n: 1 } };
  }, { maxParallel: 3 });
  await Promise.all(Array.from({ length: 10 }, () => agent('p', options)));
  assert.equal(most, 3);
});

test('a rate limit is retried up to the limit; any other failure is not', async () => {
  const limited = (failures) => {
    let left = failures;
    return dispatcher(async () => {
      if (left-- > 0) throw new AgentFailure('slow down', { rateLimited: true });
      return { value: { n: 7 }, usage: { input: 5 } };
    }, { maxRetries: 2 });
  };
  const recovers = limited(2);
  assert.deepEqual(await recovers.agent('p', options), { n: 7 });
  assert.deepEqual([recovers.calls[0].attempts, recovers.calls[0].usage], [3, { input: 5 }]);
  await assert.rejects(limited(3).agent('p', options), /slow down/);

  const broken = dispatcher(async () => { throw new AgentFailure('crashed'); });
  await assert.rejects(broken.agent('p', options), { message: 'crashed', permanent: false });
  assert.equal(broken.calls[0].attempts, 1);
  assert.equal(broken.stopper.signal.aborted, false);
});

test('an answer that breaks its schema goes back once with the reason, then fails', async () => {
  const answering = (...answers) => {
    const prompts = [];
    return { prompts, ...dispatcher(async ({ prompt }) => { prompts.push(prompt); return { value: { n: answers.shift() } }; }) };
  };
  const corrected = answering('one', 1);
  assert.deepEqual(await corrected.agent('p', options), { n: 1 });
  assert.match(corrected.prompts[1], /^p\n\n.*does not match its schema: \$\.n: type/);

  const stubborn = answering('one', 'two', 3);
  await assert.rejects(stubborn.agent('p', options), /does not match its schema/);
  assert.equal(stubborn.prompts.length, 2);
});

test('a call past its deadline fails alone', async () => {
  const { agent, stopper } = dispatcher(({ signal }) => new Promise((_, reject) => {
    const timer = setTimeout(() => {}, 10_000);
    signal.addEventListener('abort', () => { clearTimeout(timer); reject(signal.reason); });
  }), { callTimeoutMs: 20 });
  await assert.rejects(agent('p', options), /no answer within 20 ms/);
  assert.equal(stopper.signal.aborted, false);
});

test('a permanent failure or the call limit stops the review and every later call', async () => {
  const cases = [
    [async () => { throw new AgentFailure('bad credential', { permanent: true }); }, {}, 'bad credential'],
    [async () => ({ value: { n: 1 } }), { maxCalls: 1 }, 'the review reached its limit of 1 agent calls'],
  ];
  for (const [run, limits, reason] of cases) {
    const { agent, stopper } = dispatcher(run, limits);
    await Promise.allSettled([agent('p', options), agent('p', options)]);
    assert.equal(stopper.signal.reason.message, reason);
    await assert.rejects(agent('p', options), { message: reason, permanent: true });
  }
});
