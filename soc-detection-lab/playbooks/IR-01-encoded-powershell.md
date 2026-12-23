# Playbook IR-01 — Encoded PowerShell (rule 100100, T1059.001 / T1027)

**Triage (15 min)**
1. Decode the command: `[Text.Encoding]::Unicode.GetString([Convert]::FromBase64String('<b64>'))`.
2. Parent process? Office/browser parent = likely initial access (escalate to P2). IT tooling (SCCM/Intune) = likely benign — document and tune.
3. Check the same host for rules 100101/100102 (persistence) and network events to the blocklist (100110) within ±30 min.

**Contain**: isolate the host (Defender "Isolate device" or disable NIC in the lab), disable the user's sessions.
**Eradicate**: remove persistence found in step 3; re-image if any payload executed.
**Recover**: restore from known-good snapshot; reset credentials used on the host.
**Report**: fill `incident_report_template.md`; add the hash/IP/domain to the intel list.
