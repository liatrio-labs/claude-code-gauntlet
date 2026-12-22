// Runs one child process and leaves nothing of it behind.
import { spawn } from 'node:child_process';

const KILL_GRACE_MS = 2000;
const MAX_OUTPUT_BYTES = 64 * 1024 * 1024;

function signalGroup(pid, name) {
  try { process.kill(-pid, name); } catch (error) {
    // ESRCH: the group is gone. macOS answers EPERM for a group holding only a zombie.
    if (error.code !== 'ESRCH' && error.code !== 'EPERM') throw error;
  }
}

// Resolves once the child has exited and its pipes are closed. When `signal` aborts, it stops
// the whole process group and rejects with the signal's reason.
export function runProcess({ argv, cwd, env = process.env, stdin = '', signal, maxOutputBytes = MAX_OUTPUT_BYTES }) {
  if (process.platform === 'win32') throw new Error('the runner needs POSIX process groups; Windows is not supported');
  return new Promise((resolve, reject) => {
    if (signal?.aborted) { reject(signal.reason); return; }
    // A detached child leads its own group, which is what makes its descendants reachable.
    const child = spawn(argv[0], argv.slice(1), { cwd, env, detached: true, stdio: 'pipe' });
    const output = { stdout: [], stderr: [] };
    let bytes = 0;
    let failure = null;
    let killTimer = null;

    const stop = (reason) => {
      if (failure) return;
      failure = reason;
      if (child.pid === undefined) return;
      signalGroup(child.pid, 'SIGTERM');
      killTimer = setTimeout(() => signalGroup(child.pid, 'SIGKILL'), KILL_GRACE_MS);
    };
    const onAbort = () => stop(signal.reason);
    signal?.addEventListener('abort', onAbort, { once: true });
    const settle = (finish) => {
      clearTimeout(killTimer);
      signal?.removeEventListener('abort', onAbort);
      finish();
    };

    for (const name of ['stdout', 'stderr']) {
      child[name].on('data', (chunk) => {
        bytes += chunk.length;
        if (bytes > maxOutputBytes) stop(new Error(`${argv[0]} wrote more than ${maxOutputBytes} bytes`));
        else output[name].push(chunk);
      });
    }
    child.on('error', (error) => settle(() => reject(new Error(`could not run ${argv[0]}: ${error.message}`))));
    // A descendant that outlives the child would hold the pipes open and keep running.
    child.on('exit', () => signalGroup(child.pid, 'SIGKILL'));
    child.on('close', (exitCode, exitSignal) => settle(() => {
      if (failure) { reject(failure); return; }
      resolve({ exitCode, exitSignal,
        stdout: Buffer.concat(output.stdout).toString('utf8'), stderr: Buffer.concat(output.stderr).toString('utf8') });
    }));
    // A child may exit without reading its input; its exit code tells the story.
    child.stdin.on('error', () => {});
    child.stdin.end(stdin);
  });
}
