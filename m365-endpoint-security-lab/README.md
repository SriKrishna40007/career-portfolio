# M365 Endpoint & Identity Security Lab — Entra ID, Conditional Access, Intune, Essential Eight evidence

Hands-on Microsoft 365 security administration in a free developer/trial tenant, done as code:

| Area | How | Path |
|---|---|---|
| Conditional Access baseline (MFA for all, block legacy auth, admins need MFA + compliant device, block outside AU, break-glass exclusion) | Terraform `azuread` provider, report-only first | `terraform/main.tf` |
| Intune Windows compliance (BitLocker, Secure Boot, Defender RTP, firewall, min OS) + Windows Update ring | Microsoft Graph PowerShell | `intune/New-WindowsBaseline.ps1` |
| Essential Eight evidence: CA policies, MFA registration, privileged role members, device compliance, stale accounts | Graph PowerShell (read-only) | `scripts/Export-E8Evidence.ps1` |
| Automated policy review: flags missing MFA, legacy auth, unprotected admins, lock-out risk, disabled policies | Python + tests | `validator/check_ca.py` |

## Build it (free)
1. Get a tenant: Microsoft 365 Developer Program sandbox (if eligible) or a Microsoft 365 E5 / Business Premium trial (includes Entra ID P1 and Intune).
2. Create two break-glass accounts and put them in the `CA-Exclude-BreakGlass` group after `terraform apply` (store their passwords offline).
3. `az login` (Global Admin) → `cd terraform && terraform init && terraform apply` — policies are created in **report-only**.
4. Enrol a Windows 11 VM into Intune (Settings > Accounts > Access work or school), then `pwsh intune/New-WindowsBaseline.ps1` and assign the policies to a "Lab Devices" group.
5. Wait for sign-ins, review **Entra > Sign-in logs > Report-only** results, then `terraform apply -var policy_state=enabled`.
6. `pwsh scripts/Export-E8Evidence.ps1` → `python validator/check_ca.py evidence/ca_policies.json --breakglass-group <objectId>`.
7. Screenshot: CA report-only results, device compliance, validator output → `docs/`.

## Tests
```bash
pip install pytest && pytest -q     # 4 tests (good baseline = 0 findings, weak tenant = 3 HIGH)
python validator/check_ca.py samples/ca_policies_weak.json
```

## Lab results (fill in after running in your tenant)
| Item | Result |
|---|---|
| CA policies deployed (report-only → enforced) | |
| Devices enrolled / compliant | |
| Validator findings before → after | |
| Evidence pack collected | |
