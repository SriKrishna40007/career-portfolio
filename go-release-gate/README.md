# go-release-gate — a deployment policy gate in Go

A small REST service a CI/CD pipeline calls **before** it deploys. It blocks releases that break policy and says exactly why.

**Rules (per environment):** critical vulnerabilities never allowed · high findings limited (dev 10, test 5, prod 0) · SBOM required · prod images must be signed · no prod deploys on Fridays (change freeze). Every failed rule is reported, not just the first one.

## API
| Method | Path | Result |
|---|---|---|
| POST | `/v1/releases` | 200 allowed / 409 blocked (with reasons) / 400 invalid |
| GET | `/v1/releases/{id}` | stored decision |
| GET | `/v1/releases` | all decisions |
| GET | `/healthz` | liveness |

Auth: `Authorization: Bearer $GATE_TOKEN`. Request bodies are size-limited and unknown fields are rejected.

```bash
go test -race -cover ./...           # table-driven + HTTP tests, race detector
GATE_TOKEN=dev go run ./cmd/server
curl -s -X POST localhost:8080/v1/releases -H "Authorization: Bearer dev" \
  -d '{"id":"r1","service":"api","version":"1.0.0","environment":"prod","findings":{"high":1},"sbom":true,"signed":false}'
# -> 409 {"allowed":false,"reasons":["1 high finding(s) exceeds prod limit of 0","image is not signed"]}
docker build -t go-release-gate .     # distroless, non-root image
```

## Design notes
- `internal/gate`: pure policy logic + thread-safe in-memory store (swap for PostgreSQL in production).
- `internal/api`: Go 1.22+ `net/http` routing (`POST /v1/releases`, `{id}` path values), structured logging with `slog`.
- CI: `go vet`, `go test -race`, Docker build.
