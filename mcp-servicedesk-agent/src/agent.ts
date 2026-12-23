// Service-desk agent: Claude + MCP tools. Usage: ANTHROPIC_API_KEY=... node dist/agent.js "my VPN keeps asking for MFA"
import { pathToFileURL } from 'node:url';
import Anthropic from '@anthropic-ai/sdk';
import { connect, textOf } from './mcpClient.js';
import { looksLikeInjection } from './guardrails.js';

const SYSTEM = `You are an IT service-desk assistant for a Melbourne company.
Always call search_kb first. Answer only from the articles you retrieved and cite the article id in brackets.
If the articles do not solve the problem, call create_ticket with a short summary and the right category.
Never ask for passwords, MFA codes or recovery keys. Keep answers under 120 words.`;

export async function runAgent(question: string, opts: { model?: string; maxTurns?: number } = {}) {
  if (looksLikeInjection(question)) return { answer: 'I can only help with IT support questions.', toolCalls: [] as string[] };
  const mcp = await connect();
  const tools = (await mcp.listTools()).tools.map(t => ({ name: t.name, description: t.description ?? '', input_schema: t.inputSchema as any }));
  const claude = new Anthropic();
  const messages: Anthropic.MessageParam[] = [{ role: 'user', content: question }];
  const toolCalls: string[] = [];
  try {
    for (let turn = 0; turn < (opts.maxTurns ?? 5); turn++) {
      const res = await claude.messages.create({ model: opts.model ?? process.env.ANTHROPIC_MODEL ?? 'claude-sonnet-5-5', max_tokens: 800, system: SYSTEM, tools, messages });
      messages.push({ role: 'assistant', content: res.content });
      const uses = res.content.filter((c): c is Anthropic.ToolUseBlock => c.type === 'tool_use');
      if (!uses.length) return { answer: res.content.filter(c => c.type === 'text').map(c => (c as Anthropic.TextBlock).text).join('\n'), toolCalls };
      const results: Anthropic.ToolResultBlockParam[] = [];
      for (const u of uses) {
        toolCalls.push(u.name);
        const r = await mcp.callTool({ name: u.name, arguments: u.input as Record<string, unknown> });
        results.push({ type: 'tool_result', tool_use_id: u.id, content: textOf(r) });
      }
      messages.push({ role: 'user', content: results });
    }
    return { answer: 'Stopped: too many tool calls.', toolCalls };
  } finally { await mcp.close(); }
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const q = process.argv.slice(2).join(' ') || 'My VPN keeps asking for MFA after I got a new phone';
  runAgent(q).then(r => { console.log(r.answer); console.error('tools used:', r.toolCalls.join(' -> ')); });
}
