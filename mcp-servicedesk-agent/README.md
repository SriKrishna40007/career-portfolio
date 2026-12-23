# MCP Service-Desk Agent (TypeScript)

An AI service-desk assistant built on the **Model Context Protocol (MCP)**: a TypeScript MCP server exposes tools, and a Claude-powered agent uses them with guardrails and an evaluation suite.

## Architecture
```
user question ─▶ agent (Claude, tool use) ─▶ MCP client ─stdio─▶ MCP server
                                                              ├─ search_kb      (BM25 over markdown KB)
                                                              ├─ create_ticket  (validated, PII-redacted, auto-prioritised)
                                                              └─ get_ticket
```
- **Guardrails**: prompt-injection detection, PII redaction (email, AU mobile, TFN-shaped numbers, card numbers, passwords) before anything is stored, zod input validation, audit log of every tool call (stderr JSON).
- **Grounded answers**: the agent must search first and cite the KB article id.
- **Evals** (`npm run eval`): retrieval hit@1/hit@3, ticket-priority accuracy, injection blocking, redaction; plus agent tool-use checks and **LLM-as-judge** scoring when `ANTHROPIC_API_KEY` is set. CI fails if offline evals regress.

## Run
```bash
npm install
npm test                         # 9 tests incl. a real MCP client <-> server round trip
npm run eval                     # offline evals; add ANTHROPIC_API_KEY for agent + judge evals
ANTHROPIC_API_KEY=... npm run agent -- "My VPN keeps asking for MFA since I got a new phone"
```

### Use it from Claude Desktop / Claude Code
Add to your MCP config (adjust the path):
```json
{ "mcpServers": { "servicedesk": { "command": "node", "args": ["C:/path/to/mcp-servicedesk-agent/dist/src/server.js"] } } }
```

## Current offline eval results
| Metric | Result |
|---|---|
| Retrieval hit@1 | 6/8 |
| Retrieval hit@3 | 8/8 |
| Priority accuracy | 4/4 |
| Injection blocked | 2/2 |
| PII redaction | 1/1 |

## Next steps (to make it "shipped to real users")
- Deploy the agent behind a small web chat (e.g. Azure Container Apps) and let 3–5 people use it; record their feedback and the online eval scores here.
- Replace BM25 with embeddings once the KB grows past ~50 articles.
