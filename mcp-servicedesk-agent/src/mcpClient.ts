// Starts the MCP server as a child process and connects to it over stdio.
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

export async function connect(env: Record<string, string> = {}): Promise<Client> {
  const serverPath = join(dirname(fileURLToPath(import.meta.url)), 'server.js');
  const transport = new StdioClientTransport({ command: process.execPath, args: [serverPath], env: { ...process.env, ...env } as Record<string, string>, stderr: 'ignore' });
  const client = new Client({ name: 'servicedesk-agent', version: '1.0.0' });
  await client.connect(transport);
  return client;
}

export const textOf = (r: any): string => (r.content ?? []).map((c: any) => c.text ?? '').join('\n');
