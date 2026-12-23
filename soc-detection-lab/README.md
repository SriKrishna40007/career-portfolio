# SOC Detection Lab — Wazuh + Sysmon + Atomic Red Team + Threat Intel + Cloudflare WAF

A home Security Operations Centre lab that goes end to end: **simulate an attack → detect it → triage with a playbook → write the incident report → prove coverage**.

```
Windows 11 VM (Sysmon + Wazuh agent) ──▶ Wazuh manager/indexer/dashboard (Docker, Ubuntu VM)
        ▲                                       │ custom rules (MITRE-mapped) + threat-intel CDB list
        │ Atomic Red Team tests                 ▼
   simulation/run_atomics.ps1            alerts ─▶ validation/coverage.py ─▶ coverage report
Public test site ◀── Cloudflare (free) WAF custom rules + rate limiting (Terraform)
```

## Contents
| Path | What |
|---|---|
| `wazuh/local_rules.xml` | 7 custom detections: encoded PowerShell, scheduled task, Run key, local account creation, discovery, shadow-copy deletion, blocklisted IP — each mapped to MITRE ATT&CK |
| `wazuh/agent_ossec_snippet.xml` | collect the Sysmon channel on the Windows agent |
| `intel/feed_to_cdb.py` | turn an abuse.ch IP blocklist into a Wazuh CDB list (skips internal ranges, de-duplicates) |
| `simulation/run_atomics.ps1` | safe Atomic Red Team runs with cleanup and a log for coverage |
| `validation/coverage.py` | which simulated techniques produced alerts → markdown coverage table |
| `cloudflare/main.tf` | WAF custom rules (secret/admin probes, non-AU admin challenge, bad user agents) + login rate limiting |
| `playbooks/` | IR-01 encoded PowerShell, IR-02 persistence, IR-03 ransomware precursor, incident report template |
| `tests/` | rule well-formedness, unique IDs, regex examples, feed parser, coverage maths |

## Build the lab (free, ~1 day)
1. **VMs** (VirtualBox/Hyper-V): Ubuntu 22.04 (4 vCPU, 8 GB RAM) and a Windows 11 evaluation VM. Snapshot the Windows VM before any test.
2. **Wazuh** on Ubuntu: follow the official single-node Docker deployment (`wazuh-docker` repo, `single-node/`, generate certs, `docker compose up -d`).
3. **Windows agent**: install the Wazuh agent pointing at the manager; install **Sysmon** with a community config (e.g. SwiftOnSecurity `sysmonconfig-export.xml`): `sysmon64 -accepteula -i sysmonconfig-export.xml`; add `wazuh/agent_ossec_snippet.xml`.
4. **Rules**: copy `wazuh/local_rules.xml` to `/var/ossec/etc/rules/local_rules.xml` inside the manager container, test with `wazuh-logtest`, restart.
5. **Threat intel**: `python intel/feed_to_cdb.py --url https://feodotracker.abuse.ch/downloads/ipblocklist.txt --out malicious-ips`, copy to `/var/ossec/etc/lists/`, add `<list>etc/lists/malicious-ips</list>` to the manager's `ossec.conf`.
6. **Simulate**: on the Windows VM (admin PowerShell) run `simulation/run_atomics.ps1`.
7. **Prove it**: export the `soclab` alerts as JSON, run `python validation/coverage.py --simulated simulation/simulation-log.csv --alerts alerts.json --md docs/coverage.md`.
8. **Respond**: pick two alerts, follow the playbook, and write two incident reports in `docs/incidents/`.
9. **Cloudflare**: add a free domain/site, `terraform -chdir=cloudflare apply -var zone_id=...`, then test with `curl https://<site>/.env` (expect 403) and screenshot the Security Events log.

## Tests
```bash
pip install pytest && pytest -q    # 5 tests
```

## Lab results (fill in after you run it — this is what interviewers ask about)
| Item | Result |
|---|---|
| Techniques simulated | |
| Detected by custom rules | |
| False positives found and tuned | |
| Incident reports written | |
| Cloudflare WAF blocks observed | |
