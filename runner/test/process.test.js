import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { runProcess } from '../process.js';

const node = (code, options = {}) => runProcess({ argv: [process.execPath, '-e', code], ...options });

const alive = (pid) => {
  try { process.kill(pid, 0); return true; } catch { return false; }
};
async function assertGone(pid) {
  for (let i = 0; i < 50 && alive(pid); i += 1) await delay(20);
  assert.equal(alive(pid), false, `process ${pid} is still running`);
}

async function readPids(file) {
  for (;;) {
    try {
      const pids = readFileSync(file, 'utf8').split(' ');
      if (pids.length === 3) return pids.slice(0, 2).map(Number);
    } catch { /* not written yet */ }
    await delay(20);
  }
}

const SPAWN_SLEEPER = `const c = require('child_process').spawn(process.execPath, ['-e', 'setInterval(() => {}, 1000)'], { stdio: 'inherit' });
  process.stderr.write(String(c.pid) + '\\n');`;

test('a child gets its input and environment, and its exit code and output come back', async () => {
  const result = await node(`process.stdin.on('data', (d) => process.stdout.write(d + process.env.WORD)); process.stdin.on('end', () => process.exit(3))`,
    { stdin: 'in ', env: { WORD: 'out' } });
  assert.deepEqual([result.exitCode, result.stdout], [3, 'in out']);
});

test('a missing program and a child that ignores a large input are both reported plainly', async () => {
  await assert.rejects(runProcess({ argv: ['/no/such/program'] }), /could not run \/no\/such\/program/);
  assert.equal((await node('process.exit(4)', { stdin: 'x'.repeat(5_000_000) })).exitCode, 4);
});

test('an abort stops a child that ignores SIGTERM, and the children it started', async () => {
  const stopper = new AbortController();
  const file = join(mkdtempSync(join(tmpdir(), 'runner-')), 'pids');
  const running = node(`process.on('SIGTERM', () => {}); ${SPAWN_SLEEPER}
    require('fs').writeFileSync(process.env.PIDS, process.pid + ' ' + c.pid + ' '); setInterval(() => {}, 1000)`,
  { signal: stopper.signal, env: { PIDS: file } });
  const pids = await readPids(file);
  stopper.abort(new Error('enough'));
  await assert.rejects(running, /enough/);
  for (const pid of pids) await assertGone(pid);
});

test('a descendant left behind by a finished child is stopped too', async () => {
  const { stderr } = await node(`${SPAWN_SLEEPER} c.unref(); setTimeout(() => process.exit(0), 50)`);
  await assertGone(Number(stderr));
});

test('output past the limit stops the child', async () => {
  await assert.rejects(node(`setInterval(() => process.stdout.write('x'.repeat(1000)), 1)`, { maxOutputBytes: 5000 }), /wrote more than 5000 bytes/);
});
