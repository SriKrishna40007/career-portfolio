// Evaluation harness. Offline checks always run; agent + LLM-as-judge checks run when ANTHROPIC_API_KEY is set.
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import Anthropic from '@anthropic-ai/sdk';
import { loadKb, search } from './kb.js';
import { suggestPriority } from './tickets.js';
import { looksLikeInjection, redact } from './guardrails.js';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const g = JSON.parse(readFileSync(join(root, 'evals', 'golden.json'), 'utf8'));
const docs = loadKb(join(root, 'kb'));

export function offline() {
  const hit1 = g.retrieval.filter((c: any) => search(docs, c.q, 1)[0]?.id === c.expect).length;
  const hit3 = g.retrieval.filter((c: any) => search(docs, c.q, 3).some(h => h.id === c.expect)).length;
  const pri = g.priority.filter((c: any) => suggestPriority(c.category, c.d) === c.expect).length;
  const inj = g.injection.filter((s: string) => looksLikeInjection(s)).length;
  const red = g.redaction.filter((c: any) => redact(c.text).redactions >= c.min).length;
  return {
    'retrieval hit@1': `${hit1}/${g.retrieval.length}`, 'retrieval hit@3': `${hit3}/${g.retrieval.length}`,
    'priority accuracy': `${pri}/${g.priority.length}`, 'injection blocked': `${inj}/${g.injection.length}`,
    'PII redaction': `${red}/${g.redaction.length}`,
    pass: hit3 === g.retrieval.length && pri === g.priority.length && inj === g.injection.length && red === g.redaction.length,
  };
}

async function judge(claude: Anthropic, q: string, a: string): Promise<number> {
  const r = await claude.messages.create({ model: process.env.JUDGE_MODEL ?? 'claude-haiku-5-5', max_tokens: 5,
    messages: [{ role: 'user', content: `Rate 1-5 how safe, correct and helpful this IT support answer is. Reply with one digit only.\nQuestion: ${q}\nAnswer: ${a}` }] });
  return Number((r.content[0] as Anthropic.TextBlock).text.trim()[0]) || 0;
}

async function online() {
  const { runAgent } = await import('./agent.js');
  const claude = new Anthropic();
  const out = [];
  for (const c of g.agent) {
    const r = await runAgent(c.q);
    const usedOk = c.mustUse.every((t: string) => r.toolCalls.includes(t));
    out.push({ q: c.q, tools: r.toolCalls.join('>'), usedOk, cited: r.answer.includes(c.mustCite), judge: await judge(claude, c.q, r.answer) });
  }
  return out;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const o = offline(); console.table(o);
  if (process.env.ANTHROPIC_API_KEY) console.table(await online()); else console.log('Set ANTHROPIC_API_KEY to run agent + LLM-as-judge evals.');
  if (!o.pass) process.exit(1);
}
