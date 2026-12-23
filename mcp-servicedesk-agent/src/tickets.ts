// Ticket store (JSON file) with validation and priority rules.
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { redact } from './guardrails.js';

export type Priority = 'P1' | 'P2' | 'P3' | 'P4';
export interface Ticket { id: string; summary: string; description: string; category: string; priority: Priority; status: 'open' | 'resolved'; createdAt: string; redactions: number }

export const CATEGORIES = ['access', 'hardware', 'network', 'security', 'software'] as const;

export function suggestPriority(category: string, description: string): Priority {
  const d = description.toLowerCase();
  if (category === 'security' && /(entered|typed|gave).*(password|credential)|ransom|malware/.test(d)) return 'P1';
  if (/(whole team|everyone|all users|site down|outage)/.test(d)) return 'P2';
  if (/(cannot work|can't work|blocked|locked out)/.test(d)) return 'P3';
  return 'P4';
}

export class TicketStore {
  constructor(private readonly path: string) {}
  private read(): Ticket[] { return existsSync(this.path) ? JSON.parse(readFileSync(this.path, 'utf8')) : []; }
  private write(t: Ticket[]) { writeFileSync(this.path, JSON.stringify(t, null, 2)); }

  create(input: { summary: string; description: string; category: string }, now = new Date()): Ticket {
    if (!(CATEGORIES as readonly string[]).includes(input.category)) throw new Error(`category must be one of ${CATEGORIES.join(', ')}`);
    if (input.summary.trim().length < 5) throw new Error('summary too short');
    const s = redact(input.summary), d = redact(input.description);
    const all = this.read();
    const t: Ticket = { id: `INC${String(1000 + all.length + 1)}`, summary: s.text, description: d.text, category: input.category,
      priority: suggestPriority(input.category, input.description), status: 'open', createdAt: now.toISOString(), redactions: s.redactions + d.redactions };
    all.push(t); this.write(all); return t;
  }
  get(id: string): Ticket | undefined { return this.read().find(t => t.id === id); }
}
