# Playbook IR-03 — Shadow copies deleted (rule 100105, T1490) — treat as P1

1. Isolate the host immediately; this usually happens minutes before encryption.
2. Identify the account and process; disable the account across the directory.
3. Check for lateral movement (new logons type 3/10 from this host) and mass file renames.
4. Preserve evidence (memory capture if possible) before re-imaging.
5. Restore from offline/immutable backup; confirm backups were not reachable from the host (Essential Eight: regular backups).
6. Notify management; if personal information is involved, assess Notifiable Data Breaches obligations (OAIC).
