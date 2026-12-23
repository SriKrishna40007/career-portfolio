<#
  Safe attack simulation for the lab VM ONLY (never run on a work or personal machine).
  Uses Atomic Red Team (https://github.com/redcanaryco/invoke-atomicredteam).
  Install once:  IEX (IWR 'https://raw.githubusercontent.com/redcanaryco/invoke-atomicredteam/master/install-atomicredteam.ps1' -UseBasicParsing); Install-AtomicRedTeam -getAtomics
  Each test is cleaned up afterwards. Results are logged to simulation-log.csv for validation/coverage.py.
#>
param([string]$Log = "$PSScriptRoot\simulation-log.csv")
Import-Module "C:\AtomicRedTeam\invoke-atomicredteam\Invoke-AtomicRedTeam.psd1" -Force

$tests = @(
  @{ Technique = 'T1059.001'; TestNumbers = 1 },   # PowerShell encoded command style
  @{ Technique = 'T1053.005'; TestNumbers = 1 },   # scheduled task
  @{ Technique = 'T1547.001'; TestNumbers = 1 },   # Run key
  @{ Technique = 'T1136.001'; TestNumbers = 1 },   # local account
  @{ Technique = 'T1033';     TestNumbers = 1 },   # whoami
  @{ Technique = 'T1490';     TestNumbers = 1 }    # shadow copy deletion (VM snapshot first!)
)
"technique,started_utc" | Out-File $Log -Encoding utf8
foreach ($t in $tests) {
  $start = (Get-Date).ToUniversalTime().ToString('s')
  Invoke-AtomicTest $t.Technique -TestNumbers $t.TestNumbers -GetPrereqs
  Invoke-AtomicTest $t.Technique -TestNumbers $t.TestNumbers
  "$($t.Technique),$start" | Out-File $Log -Append -Encoding utf8
  Start-Sleep -Seconds 20
  Invoke-AtomicTest $t.Technique -TestNumbers $t.TestNumbers -Cleanup
}
Write-Host "Done. Export alerts from Wazuh (Discover > rule.groups: soclab) as JSON, then run validation/coverage.py"
