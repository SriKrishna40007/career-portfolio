"""Check exported Conditional Access policies against a security baseline (Essential Eight aligned).

  python validator/check_ca.py evidence/ca_policies.json [--breakglass-group <objectId>]

Accepts Graph PowerShell exports (PascalCase) or raw Graph API JSON (camelCase). Exit code 1 if any HIGH finding.
"""
from __future__ import annotations
import argparse, json, sys

GLOBAL_ADMIN = "62e90394-69f5-4237-9190-012177145e10"


def norm(o):
    """Lower-case every key recursively so PascalCase and camelCase exports look the same."""
    if isinstance(o, dict):
        return {k.lower(): norm(v) for k, v in o.items()}
    if isinstance(o, list):
        return [norm(v) for v in o]
    return o


def g(d, *path, default=None):
    for p in path:
        if not isinstance(d, dict) or d.get(p) is None:
            return default
        d = d[p]
    return d


def active(p):
    return str(p.get("state", "")).lower() in ("enabled", "enabledforreportingbutnotenforced")


def check(policies: list[dict], breakglass: str | None = None) -> list[dict]:
    ps = [norm(p) for p in (policies if isinstance(policies, list) else [policies])]
    f: list[dict] = []
    add = lambda sev, e8, msg: f.append({"severity": sev, "essential_eight": e8, "finding": msg})

    def users(p): return g(p, "conditions", "users", default={}) or {}
    def grants(p): return [c.lower() for c in (g(p, "grantcontrols", "builtincontrols", default=[]) or [])]

    mfa_all = [p for p in ps if active(p) and "all" in [u.lower() for u in users(p).get("includeusers", []) or []] and "mfa" in grants(p)]
    if not mfa_all:
        add("HIGH", "MFA", "No active policy requires MFA for all users")
    elif all(str(p["state"]).lower() != "enabled" for p in mfa_all):
        add("MEDIUM", "MFA", "MFA-for-all policy is still report-only; review sign-in logs and enforce")

    legacy = [p for p in ps if active(p) and "block" in grants(p)
              and set(c.lower() for c in g(p, "conditions", "clientapptypes", default=[]) or []) >= {"exchangeactivesync", "other"}]
    if not legacy:
        add("HIGH", "MFA", "Legacy authentication is not blocked (it bypasses MFA)")

    admin = [p for p in ps if active(p) and GLOBAL_ADMIN in (users(p).get("includeroles") or []) and "mfa" in grants(p)]
    if not admin:
        add("HIGH", "Restrict administrative privileges", "No dedicated policy protects Global Administrators")
    elif not any("compliantdevice" in grants(p) for p in admin):
        add("MEDIUM", "Restrict administrative privileges", "Admin policy does not require a compliant device")

    for p in ps:
        name = p.get("displayname", "?")
        excl = users(p).get("excludegroups") or []
        if active(p) and "block" in grants(p) and not excl:
            add("HIGH", "Availability", f"'{name}' blocks access with no break-glass exclusion (tenant lock-out risk)")
        if breakglass and active(p) and breakglass not in excl:
            add("MEDIUM", "Availability", f"'{name}' does not exclude the break-glass group")
        if str(p.get("state", "")).lower() == "disabled":
            add("LOW", "Hygiene", f"'{name}' is disabled; delete it or document why it is kept")
    return f


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("export"); ap.add_argument("--breakglass-group")
    a = ap.parse_args(argv)
    data = json.load(open(a.export, encoding="utf-8-sig"))
    findings = check(data, a.breakglass_group)
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    for x in sorted(findings, key=lambda x: order[x["severity"]]):
        print(f"[{x['severity']}] ({x['essential_eight']}) {x['finding']}")
    print(f"{len(findings)} finding(s)")
    return 1 if any(x["severity"] == "HIGH" for x in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
