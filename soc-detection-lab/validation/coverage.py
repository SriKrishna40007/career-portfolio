"""Detection coverage: which simulated ATT&CK techniques produced an alert from our rules?

  python validation/coverage.py --simulated simulation/simulation-log.csv --alerts alerts.json [--md report.md]

alerts.json: Wazuh alerts exported as a JSON list (or one JSON object per line), each with rule.id and rule.mitre.id.
"""
from __future__ import annotations
import argparse, csv, json, sys


def load_alerts(path: str) -> list[dict]:
    text = open(path, encoding="utf-8").read().strip()
    if text.startswith("["):
        return json.loads(text)
    return [json.loads(l) for l in text.splitlines() if l.strip()]


def techniques_detected(alerts: list[dict]) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for a in alerts:
        rule = a.get("rule", {})
        for t in rule.get("mitre", {}).get("id", []):
            found.setdefault(t, set()).add(str(rule.get("id")))
    return found


def coverage(simulated: list[str], alerts: list[dict]) -> tuple[list[dict], float]:
    det = techniques_detected(alerts)
    rows = []
    for t in simulated:
        hit = det.get(t) or next((v for k, v in det.items() if k.startswith(t + ".") or t.startswith(k + ".")), None)
        rows.append({"technique": t, "detected": bool(hit), "rules": ",".join(sorted(hit)) if hit else ""})
    pct = 100 * sum(r["detected"] for r in rows) / len(rows) if rows else 0.0
    return rows, pct


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulated", required=True); ap.add_argument("--alerts", required=True); ap.add_argument("--md")
    a = ap.parse_args(argv)
    sim = [r["technique"] for r in csv.DictReader(open(a.simulated, encoding="utf-8-sig"))]
    rows, pct = coverage(sim, load_alerts(a.alerts))
    lines = ["| Technique | Detected | Rule IDs |", "|---|---|---|"] + [f"| {r['technique']} | {'yes' if r['detected'] else '**no**'} | {r['rules']} |" for r in rows]
    lines.append(f"\nCoverage: **{pct:.0f}%** of simulated techniques")
    out = "\n".join(lines)
    print(out)
    if a.md:
        open(a.md, "w", encoding="utf-8").write(out + "\n")
    return 0 if pct == 100 else 1


if __name__ == "__main__":
    sys.exit(main())
