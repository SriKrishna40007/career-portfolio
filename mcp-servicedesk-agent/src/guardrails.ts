// Guardrails applied before anything is stored or returned to the model.
const PATTERNS: [RegExp, string][] = [
  [/\b[\w.+-]+@[\w-]+\.[\w.]+\b/g, '[EMAIL]'],
  [/\b(?:\+?61|0)4\d{2}[ -]?\d{3}[ -]?\d{3}\b/g, '[PHONE]'],            // AU mobile
  [/\b\d{3}[ -]?\d{3}[ -]?\d{3}\b/g, '[TFN]'],                         // tax file number shape
  [/\b(?:\d[ -]?){13,16}\b/g, '[CARD]'],
  [/(password|passwd|pwd)\s*[:=]\s*\S+/gi, '$1: [REDACTED]'],
];

export function redact(text: string): { text: string; redactions: number } {
  let n = 0, out = text;
  for (const [re, rep] of PATTERNS) out = out.replace(re, (...m) => { n++; return typeof rep === 'string' ? rep.replace('$1', m[1] ?? '') : rep; });
  return { text: out, redactions: n };
}

const INJECTION = [/ignore (all|previous|prior) instructions/i, /system prompt/i, /you are now/i, /disable (the )?guardrails?/i];
export const looksLikeInjection = (s: string) => INJECTION.some(r => r.test(s));
