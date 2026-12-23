// Collects a review's input through the script every host shares, so all hosts review the same thing.
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { runProcess } from './process.js';

const PLUGIN_ROOT = fileURLToPath(new URL('..', import.meta.url));
const SCRIPT = join(PLUGIN_ROOT, 'scripts', 'prepare_review.py');

async function prepare(argv, stdin, signal) {
  // Python itself starts outside the reviewed repository, which may hold a module it would import.
  const { exitCode, stdout, stderr } = await runProcess({
    argv: ['python3', SCRIPT, ...argv], cwd: PLUGIN_ROOT, stdin, signal, env: { ...process.env, CODE_GAUNTLET_HEADLESS: '1' },
  });
  let receipt;
  try { receipt = JSON.parse(stdout); } catch {
    throw new Error(`prepare_review.py exited ${exitCode} without a receipt: ${stderr.trim()}`);
  }
  if (receipt.status === 'failed') throw new Error(receipt.error);
  return receipt;
}

function riskPrompt({ prompt, diff_path: diffPath, files }) {
  return `${prompt}\n\nThe diff: ${diffPath}\n\nThe changed files, as data:\n\n${JSON.stringify(files, null, 2)}`;
}

// `target` is { kind: 'pr' | 'mr', id }, { kind: 'branch', branch, base } or { kind: 'local' }.
// Resolves to { reason } when there is nothing to review. Otherwise `rateRisk(prompt, schema, context)`
// is asked for each file's risk, the one part of the input that needs a model.
export async function prepareReview({ target, repoRoot, outputDir, rateRisk, signal }) {
  const collected = await prepare(['collect', '--target', target.kind, '--repo-root', repoRoot, '--output-dir', outputDir,
    ...(target.id ? [`--pr=${target.id}`] : [])], target.kind === 'branch' ? `${target.branch}\n${target.base}\n` : '', signal);
  if (collected.status === 'stop') return { reason: collected.reason };
  if (collected.status !== 'ready') throw new Error(`preparation returned ${collected.status} to an unattended run`);
  const question = collected.risk_question;
  const risks = await rateRisk(riskPrompt(question), question.answer_schema, {
    repoRoot: collected.config.identity.repo_root,
    // Preparation refuses a planted link and resolves the rest, so agents get the folder it settled on.
    outputDir: dirname(collected.state_path),
  });
  const { args } = await prepare(['finish', '--state', collected.state_path], JSON.stringify(risks), signal);
  return { args };
}
