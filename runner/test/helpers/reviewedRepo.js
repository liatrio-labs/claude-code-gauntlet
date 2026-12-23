// A real repository with one changed file, and a stand-in for the model. Preparation, the
// pipeline's scripts and saving all run for real.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, realpathSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { validArgs } from '../../../workflows/test/helpers/argsFixtures.js';
import { asDispatched, makeCtx, makeFinding } from '../../../workflows/test/helpers/pipelineMock.js';

export function reviewedRepo() {
  const folder = realpathSync(mkdtempSync(join(tmpdir(), 'runner-')));
  const repoRoot = join(folder, 'repo');
  const git = (...args) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', ...args],
    { cwd: repoRoot, encoding: 'utf8', env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null' } });
  execFileSync('git', ['init', '-q', '-b', 'main', repoRoot]);
  const commit = (text) => { writeFileSync(join(repoRoot, 'a.js'), text); git('add', '.'); git('commit', '-qm', 'change'); };
  commit('const a = 1;\n');
  git('checkout', '-qb', 'topic');
  commit('const a = 1;\nexport const run = (value) => {\n  return process(value);\n};\n');
  return { repoRoot, outputDir: join(folder, 'review'), target: { kind: 'branch', branch: 'topic', base: 'main' } };
}

export function standIn() {
  const finding = makeFinding('F1', { file: 'a.js', line_start: 3, line_end: 3, evidence: 'The caller passes null.' });
  const mock = makeCtx(validArgs(), { findings: [finding] });
  return { name: 'stand-in', violations: mock.violations, run: async ({ prompt, signal: _, ...call }) => {
    if (call.label === 'rate-risk') return { value: { riskTable: [{ path: 'a.js', risk: 'high' }], summary: 'One file.' } };
    return { value: asDispatched(await mock.agent(prompt, call), call.schema) };
  } };
}
