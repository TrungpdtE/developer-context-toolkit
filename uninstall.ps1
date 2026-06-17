$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$StateFile = Join-Path $env:LOCALAPPDATA "developer-context-toolkit\installed-windows.txt"
$ConfigDir = Join-Path $Root "config"
$ConfigFile = Join-Path $ConfigDir "config.json"
$Discover = Join-Path $Root "core\discover_features.ps1"
$Menu = Join-Path $Root "core\ui\menu.ps1"

if (-not (Test-Path $StateFile)) {
  Write-Host "No installed Windows features recorded."
  exit 0
}

$InstalledIds = @(Get-Content $StateFile)
$FeatureDirs = @(& $Discover -Platform "windows")
$Features = @()
foreach ($FeatureDir in $FeatureDirs) {
  $Feature = Get-Content (Join-Path $FeatureDir "feature.json") -Raw | ConvertFrom-Json
  if ($InstalledIds -contains $Feature.id) {
    $Feature | Add-Member -NotePropertyName feature_dir -NotePropertyValue $FeatureDir
    $Features += $Feature
  }
}

if ($Features.Count -eq 0) {
  Write-Host "No installed Windows features recorded."
  exit 0
}

$SelectedIds = @(& $Menu -Features $Features -Title "Developer Context Toolkit Uninstaller" -PlatformLabel "Windows $([Environment]::OSVersion.Version)" -AllLabel "Remove Everything" -InitialSelection @{})

$Removed = 0
foreach ($Feature in $Features) {
  if ($SelectedIds -contains $Feature.id) {
    & (Join-Path $Feature.feature_dir "uninstall-windows.ps1")
    $Removed++
  }
}

$Config = @{}
if (Test-Path $ConfigFile) {
  $Object = Get-Content $ConfigFile -Raw | ConvertFrom-Json
  $Object.PSObject.Properties | ForEach-Object { $Config[$_.Name] = [bool]$_.Value }
}
foreach ($Id in $SelectedIds) {
  $Config[$Id] = $false
}
New-Item -ItemType Directory -Force -Path $ConfigDir | Out-Null
$Config | ConvertTo-Json | Set-Content -Path $ConfigFile -Encoding UTF8

Write-Host ""
Write-Host "Removed $Removed feature(s)."
