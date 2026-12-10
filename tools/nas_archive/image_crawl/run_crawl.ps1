# Nightly runner for the manuscript photo crawl (T816). Called by the Windows scheduled task
# "Logos manuscript photo crawl". Pulls the latest catalog, then crawls for a limited window.
param(
  [string]$Dest = "\\192.168.1.201\AI.Workspace\01-Projects\Logos\staging\logos-archive",
  [double]$MaxHours = 7,
  [double]$MaxGB = 60,
  [double]$RateMbps = 6,
  [string]$StatusCopy = "$env:USERPROFILE\OneDrive\Desktop\Git Projects\03_World_View\_logos_image_crawl_status"
)
$ErrorActionPreference = "Continue"
$Repo = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))
$LogDir = Join-Path $env:LOCALAPPDATA "LogosImageCrawl"
New-Item -ItemType Directory -Force -Path $LogDir, $StatusCopy | Out-Null
$Log = Join-Path $LogDir ("run_" + (Get-Date -Format "yyyyMMdd_HHmm") + ".log")
"start $(Get-Date -Format o)" | Out-File $Log
git -C $Repo pull --ff-only 2>&1 | Out-File $Log -Append
if (-not (Test-Path $Dest)) { "NAS not reachable: $Dest" | Out-File $Log -Append; exit 2 }
$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command py).Source }
& $py -I (Join-Path $PSScriptRoot "image_crawl.py") --dest $Dest --max-hours $MaxHours --max-gb $MaxGB `
   --rate-mbps $RateMbps --status-copy $StatusCopy 2>&1 | Out-File $Log -Append
"end $(Get-Date -Format o)" | Out-File $Log -Append
