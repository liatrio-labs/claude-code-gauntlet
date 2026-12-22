// Gives agents the repository's history without its git configuration, which can hold a token in
// a remote address or a header. Agents get a second git folder that borrows the first one's objects.
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { isAbsolute, join } from 'node:path';
import { runProcess } from './process.js';

export async function shareHistory(repoRoot, signal) {
  const git = async (...args) => {
    const { exitCode, stdout, stderr } = await runProcess({ argv: ['git', ...args], cwd: repoRoot, signal });
    if (exitCode !== 0) throw new Error(`git ${args[0]} failed: ${stderr.trim()}`);
    return stdout.trim();
  };
  if (typeof repoRoot !== 'string' || !isAbsolute(repoRoot)) throw new Error('the pipeline input needs an absolute repoRoot');
  const common = await git('rev-parse', '--path-format=absolute', '--git-common-dir');
  const folder = await mkdtemp(join(tmpdir(), 'code-gauntlet-git-'));
  const remove = () => rm(folder, { recursive: true, force: true });
  try {
    // The user's own ignore and attribute files are unreadable to an agent, and git warns about each.
    await git('clone', '--quiet', '--mirror', '--shared', '--template=', '--origin', 'origin', '-c', 'core.excludesFile=/dev/null',
      '-c', 'core.attributesFile=/dev/null', repoRoot, folder);
    await git('--git-dir', folder, 'config', '--remove-section', 'remote.origin');
    // A stash holds edits the user never meant to share.
    await git('--git-dir', folder, 'update-ref', '-d', 'refs/stash');
    await git('--git-dir', folder, 'read-tree', 'HEAD');
  } catch (error) {
    await remove();
    throw error;
  }
  return {
    env: { GIT_DIR: folder, GIT_WORK_TREE: repoRoot, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_NOSYSTEM: '1' },
    readable: [folder, join(common, 'objects')],
    hidden: [...new Set([join(repoRoot, '.git'), common])],
    remove,
  };
}
