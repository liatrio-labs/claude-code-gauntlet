// Reads one of the plugin's agent definitions. Its header sets the agent's effort and tools.
import { readFile } from 'node:fs/promises';

const AGENTS = new URL('../agents/', import.meta.url);
const PREFIX = 'code-gauntlet:';

function headerValue(header, name) {
  const value = new RegExp(`^${name}: *(.*)$`, 'm').exec(header)?.[1];
  if (value === undefined) throw new Error(`the agent file has no ${name}`);
  return value.replace(/^"(.*)"$/, '$1');
}

export async function readAgent(agentType) {
  const name = agentType.startsWith(PREFIX) ? agentType.slice(PREFIX.length) : '';
  if (!/^[a-z-]+$/.test(name)) throw new Error(`unknown agent ${agentType}`);
  const text = await readFile(new URL(`${name}.md`, AGENTS), 'utf8');
  const [, header, instructions] = /^---\n([\s\S]*?)\n---\n([\s\S]*)$/.exec(text);
  const tools = headerValue(header, 'tools');
  return { effort: headerValue(header, 'effort'), tools: tools === '[]' ? [] : tools.split(/, */), instructions: instructions.trim() };
}
