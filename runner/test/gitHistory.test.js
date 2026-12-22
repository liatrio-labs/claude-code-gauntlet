import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { shareHistory } from '../gitHistory.js';

const git = (cwd, args, env = {}) => execFileSync('git', args, { cwd, encoding: 'utf8', env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', ...env } });

test('agents get the history of a checkout or a linked worktree, and none of its configuration', async () => {
  const folder = realpathSync(mkdtempSync(join(tmpdir(), 'history-')));
  const main = join(folder, 'main');
  const linked = join(folder, 'linked');
  git(folder, ['init', '-q', main]);
  writeFileSync(join(main, 'a.txt'), 'hello\n');
  git(main, ['add', '.']);
  git(main, ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'one']);
  writeFileSync(join(main, 'a.txt'), 'private\n');
  git(main, ['-c', 'user.name=t', '-c', 'user.email=t@t', 'stash']);
  git(main, ['remote', 'add', 'origin', 'https://user:secret@example.com/x.git']);
  git(main, ['update-ref', 'refs/remotes/origin/base', 'HEAD']);
  git(main, ['worktree', 'add', '-q', '--detach', linked]);
  for (const repoRoot of [main, linked]) {
    const history = await shareHistory(repoRoot);
    assert.equal(git(repoRoot, ['log', '--format=%s', 'origin/base'], history.env), 'one\n');
    assert.match(git(repoRoot, ['blame', 'a.txt'], history.env), /hello/);
    assert.equal(git(repoRoot, ['status', '--short'], history.env), '');
    assert.equal(git(repoRoot, ['stash', 'list'], history.env), '');
    assert.doesNotMatch(readFileSync(join(history.env.GIT_DIR, 'config'), 'utf8'), /secret|remote/);
    assert.ok(history.hidden.includes(join(main, '.git')) && history.hidden.includes(join(repoRoot, '.git')));
    await history.remove();
    assert.equal(existsSync(history.env.GIT_DIR), false);
  }
});

test('a folder without history is refused plainly', async () => {
  await assert.rejects(shareHistory(undefined), /absolute repoRoot/);
  await assert.rejects(shareHistory(mkdtempSync(join(tmpdir(), 'plain-'))), /git rev-parse failed: .*not a git repository/);
});
