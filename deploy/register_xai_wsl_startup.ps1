# Starts the Ubuntu WSL distribution at Windows logon. WSL systemd then starts
# the enabled XAI apps, tunnel, backup timer and health timer.
# Run once from Windows PowerShell as the Windows user who owns the study.
$ErrorActionPreference = 'Stop'

$taskName = 'XAI as Closure - start WSL services'
$wsl = Join-Path $env:SystemRoot 'System32\wsl.exe'
$action = New-ScheduledTaskAction -Execute $wsl -Argument '-d Ubuntu-22.04 -- true'
$trigger = New-ScheduledTaskTrigger -AtLogOn
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 5)
$description = 'Starts the XAI as Closure WSL instance so its systemd services start after Windows logon.'

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger `
  -Settings $settings -Description $description -Force | Out-Null

Write-Host "Registered: $taskName"
