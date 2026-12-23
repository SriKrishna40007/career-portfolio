<#
  Collects Essential Eight evidence from the tenant into CSV/JSON files (read-only).
  Connect-MgGraph -Scopes "Policy.Read.All","Reports.Read.All","RoleManagement.Read.Directory","DeviceManagementManagedDevices.Read.All","AuditLog.Read.All"
#>
param([string]$Out = ".\evidence")
New-Item -ItemType Directory -Force -Path $Out | Out-Null

# Conditional Access policies (input for validator/check_ca.py)
Get-MgIdentityConditionalAccessPolicy -All | ConvertTo-Json -Depth 10 | Out-File "$Out\ca_policies.json" -Encoding utf8

# MFA registration (E8: multi-factor authentication)
Get-MgReportAuthenticationMethodUserRegistrationDetail -All |
  Select-Object UserPrincipalName, IsMfaRegistered, IsAdmin, MethodsRegistered |
  Export-Csv "$Out\mfa_registration.csv" -NoTypeInformation

# Privileged role members (E8: restrict administrative privileges)
Get-MgDirectoryRole -All | ForEach-Object {
  $role = $_
  Get-MgDirectoryRoleMember -DirectoryRoleId $role.Id -All | ForEach-Object {
    [pscustomobject]@{ Role = $role.DisplayName; MemberId = $_.Id; Upn = $_.AdditionalProperties.userPrincipalName }
  }
} | Export-Csv "$Out\privileged_roles.csv" -NoTypeInformation

# Device compliance (E8: patch OS / application hardening)
Get-MgDeviceManagementManagedDevice -All |
  Select-Object DeviceName, OperatingSystem, OsVersion, ComplianceState, IsEncrypted, LastSyncDateTime |
  Export-Csv "$Out\device_compliance.csv" -NoTypeInformation

# Stale accounts: no sign-in for 90 days (needs Entra ID P1)
$cut = (Get-Date).AddDays(-90)
Get-MgUser -All -Property UserPrincipalName,AccountEnabled,SignInActivity |
  Where-Object { $_.AccountEnabled -and $_.SignInActivity.LastSignInDateTime -and $_.SignInActivity.LastSignInDateTime -lt $cut } |
  Select-Object UserPrincipalName, @{n='LastSignIn';e={$_.SignInActivity.LastSignInDateTime}} |
  Export-Csv "$Out\stale_accounts.csv" -NoTypeInformation

Write-Host "Evidence written to $Out. Next: python validator/check_ca.py $Out\ca_policies.json"
