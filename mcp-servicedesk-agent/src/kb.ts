// Tiny BM25 search over markdown knowledge-base articles (no external services needed).
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

export interface Doc { id: string; title: string; text: string; tokens: string[] }
export interface Hit { id: string; title: string; score: number; snippet: string }

const STOP = new Set('a an and are as at be by for from has if in is it of on or that the then to was with your user users'.split(' '));
export const tokenize = (s: string) => s.toLowerCase().match(/[a-z0-9]+/g)?.filter(t => !STOP.has(t)) ?? [];

export function loadKb(dir: string): Doc[] {
  return readdirSync(dir).filter(f => f.endsWith('.md')).sort().map(f => {
    const text = readFileSync(join(dir, f), 'utf8');
    const title = (text.match(/^#\s+(.+)$/m)?.[1] ?? f).trim();
    return { id: f.replace(/\.md$/, ''), title, text, tokens: tokenize(text) };
  });
}

export function search(docs: Doc[], query: string, k = 3, k1 = 1.5, b = 0.75): Hit[] {
  const q = tokenize(query);
  if (!q.length || !docs.length) return [];
  const avg = docs.reduce((s, d) => s + d.tokens.length, 0) / docs.length;
  const df = (t: string) => docs.filter(d => d.tokens.includes(t)).length;
  return docs.map(d => {
    let score = 0;
    for (const t of new Set(q)) {
      const tf = d.tokens.filter(x => x === t).length;
      if (!tf) continue;
      const idf = Math.log(1 + (docs.length - df(t) + 0.5) / (df(t) + 0.5));
      score += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * d.tokens.length / avg));
    }
    const line = d.text.split('\n').find(l => q.some(t => l.toLowerCase().includes(t)) && !l.startsWith('#')) ?? '';
    return { id: d.id, title: d.title, score: Number(score.toFixed(3)), snippet: line.slice(0, 200) };
  }).filter(h => h.score > 0).sort((a, b) => b.score - a.score).slice(0, k);
}
