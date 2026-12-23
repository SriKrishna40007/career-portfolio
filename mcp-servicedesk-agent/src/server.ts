#!/usr/bin/env node
// MCP server exposing service-desk tools over stdio. Works with Claude Desktop, Claude Code or any MCP client.
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { z } from 'zod';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { loadKb, search } from './kb.js';
import { TicketStore, CATEGORIES } from './tickets.js';
import { looksLikeInjection, redact } from './guardrails.js';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const docs = loadKb(process.env.KB_DIR ?? join(root, 'kb'));
const store = new TicketStore(process.env.TICKETS_FILE ?? join(root, 'tickets.json'));
const audit = (tool: string, detail: unknown) => console.error(JSON.stringify({ ts: new Date().toISOString(), tool, detail }));
const text = (t: string) => ({ content: [{ type: 'text' as const, text: t }] });

const server = new McpServer({ name: 'servicedesk', version: '1.0.0' });

server.registerTool('search_kb', {
  title: 'Search knowledge base',
  description: 'Search IT service-desk knowledge-base articles. Use before answering any how-to question.',
  inputSchema: { query: z.string().min(2).max(300), k: z.number().int().min(1).max(5).default(3) },
}, async ({ query, k }) => {
  if (looksLikeInjection(query)) { audit('search_kb', { blocked: 'injection' }); return text('Query refused by guardrail.'); }
  const hits = search(docs, query, k);
  audit('search_kb', { query: redact(query).text, hits: hits.map(h => h.id) });
  return text(JSON.stringify(hits, null, 2));
});

server.registerTool('create_ticket', {
  title: 'Create incident ticket',
  description: 'Create a ticket when the knowledge base does not solve the issue. Personal data is redacted automatically.',
  inputSchema: { summary: z.string().min(5).max(120), description: z.string().max(2000), category: z.enum(CATEGORIES) },
}, async (args) => {
  const t = store.create(args);
  audit('create_ticket', { id: t.id, priority: t.priority, redactions: t.redactions });
  return text(JSON.stringify(t, null, 2));
});

server.registerTool('get_ticket', {
  title: 'Get ticket status',
  description: 'Look up a ticket by id, e.g. INC1001.',
  inputSchema: { id: z.string().regex(/^INC\d{4}$/) },
}, async ({ id }) => {
  const t = store.get(id);
  return text(t ? JSON.stringify(t, null, 2) : `No ticket ${id}`);
});

await server.connect(new StdioServerTransport());
console.error(`servicedesk MCP server ready (${docs.length} KB articles)`);
