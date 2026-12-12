# One-time setup: registers the nightly crawl as a scheduled task for the current user.
# Runs daily at 00:30, may wake the laptop, only on AC power, stops after 7.5 hours.
param([string]$At = "00:30")
$runner = Join-Path $PSScriptRoot "run_crawl.ps1"
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$runner`""
$trigger = New-ScheduledTaskTrigger -Daily -At $At
$settings = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable -DontStopOnIdleEnd `
  -ExecutionTimeLimit (New-TimeSpan -Hours 7 -Minutes 30) -MultipleInstances IgnoreNew
$settings.DisallowStartIfOnBatteries = $true
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive
Register-ScheduledTask -TaskName "Logos manuscript photo crawl" -Action $action -Trigger $trigger `
  -Settings $settings -Principal $principal -Description "T816: slow nightly download of manuscript photos and historic scans to the NAS" -Force
