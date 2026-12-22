// Saves a review through the script Claude Code's own return route uses.
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { pythonArgv } from '../workflows/host/pipelineHost.js';
import { runProcess } from './process.js';

const PLUGIN_ROOT = fileURLToPath(new URL('..', import.meta.url));

// A stop does not reach a save: the review is finished by then, and a killed save would leave part
// of it in the folder. Saving is local file work, so its own limit only catches a hang.
const SAVE_TIMEOUT_MS = 60_000;

export async function saveArtifacts({ envelopePath, outputDir, python }) {
  const script = join(PLUGIN_ROOT, 'scripts', 'materialize_artifacts.py');
  const { exitCode, stdout, stderr } = await runProcess({
    argv: [...pythonArgv(python), script, '--output-dir', outputDir, '--task', envelopePath], signal: AbortSignal.timeout(SAVE_TIMEOUT_MS),
  });
  try {
    return JSON.parse(stdout);
  } catch {
    throw new Error(`materialize_artifacts.py exited ${exitCode} without a receipt: ${stderr.trim()}`);
  }
}
