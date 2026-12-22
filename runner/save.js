// Saves a review through the script Claude Code's own return route uses.
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { pythonArgv } from '../workflows/host/pipelineHost.js';
import { runProcess } from './process.js';

const PLUGIN_ROOT = fileURLToPath(new URL('..', import.meta.url));

export async function saveArtifacts({ envelopePath, outputDir, python, signal }) {
  const script = join(PLUGIN_ROOT, 'scripts', 'materialize_artifacts.py');
  const { exitCode, stdout, stderr } = await runProcess({
    argv: [...pythonArgv(python), script, '--output-dir', outputDir, '--task', envelopePath], signal,
  });
  try {
    return JSON.parse(stdout);
  } catch {
    throw new Error(`materialize_artifacts.py exited ${exitCode} without a receipt: ${stderr.trim()}`);
  }
}
