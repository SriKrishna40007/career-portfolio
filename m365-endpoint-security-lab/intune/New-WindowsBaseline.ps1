<#
  Creates the Intune Windows compliance policy and a Windows Update ring with Microsoft Graph PowerShell.
  Install-Module Microsoft.Graph -Scope CurrentUser
  Connect-MgGraph -Scopes "DeviceManagementConfiguration.ReadWrite.All"
#>
[CmdletBinding(SupportsShouldProcess)]
param([string]$MinOsVersion = "10.0.22631")

$compliance = @{
  "@odata.type"            = "#microsoft.graph.windows10CompliancePolicy"
  displayName              = "WIN-Compliance-Baseline"
  description              = "BitLocker, Secure Boot, Defender real-time protection, firewall, minimum OS (Essential Eight: patch OS)"
  bitLockerEnabled         = $true
  secureBootEnabled        = $true
  codeIntegrityEnabled     = $true
  osMinimumVersion         = $MinOsVersion
  defenderEnabled          = $true
  rtpEnabled               = $true
  antivirusRequired        = $true
  antiSpywareRequired      = $true
  activeFirewallRequired   = $true
  passwordRequired         = $true
  passwordMinimumLength    = 12
  scheduledActionsForRule  = @(@{
    ruleName = "PasswordRequired"
    scheduledActionConfigurations = @(@{ actionType = "block"; gracePeriodHours = 24 })
  })
}

$updateRing = @{
  "@odata.type"                       = "#microsoft.graph.windowsUpdateForBusinessConfiguration"
  displayName                         = "WIN-UpdateRing-Broad"
  description                         = "Quality updates within 2 days, feature updates deferred 30 days"
  qualityUpdatesDeferralPeriodInDays  = 2
  featureUpdatesDeferralPeriodInDays  = 30
  deadlineForQualityUpdatesInDays     = 3
  deadlineForFeatureUpdatesInDays     = 7
  deadlineGracePeriodInDays           = 1
  automaticUpdateMode                 = "autoInstallAtMaintenanceTime"
  microsoftUpdateServiceAllowed       = $true
}

if ($PSCmdlet.ShouldProcess("Intune", "Create compliance policy and update ring")) {
  $p = New-MgDeviceManagementDeviceCompliancePolicy -BodyParameter $compliance
  $r = New-MgDeviceManagementDeviceConfiguration -BodyParameter $updateRing
  Write-Host "Created compliance policy $($p.Id) and update ring $($r.Id). Assign both to the 'Lab Devices' group in the Intune portal."
}
