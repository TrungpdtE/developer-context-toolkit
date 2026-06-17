$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$ConfigDir = Join-Path $Root "config"
$ConfigFile = Join-Path $ConfigDir "config.json"
$Discover = Join-Path $Root "core\discover_features.ps1"
$Menu = Join-Path $Root "core\ui\menu.ps1"

function Read-Config {
  if (Test-Path $ConfigFile) {
    $Object = Get-Content $ConfigFile -Raw | ConvertFrom-Json
    $Hash = @{}
    $Object.PSObject.Properties | ForEach-Object { $Hash[$_.Name] = [bool]$_.Value }
    return $Hash
  }
  return @{}
}

function Write-Config {
  param([string[]]$SelectedIds)
  New-Item -ItemType Directory -Force -Path $ConfigDir | Out-Null
  $Hash = @{}
  foreach ($Feature in $Features) {
    $Hash[$Feature.id] = $SelectedIds -contains $Feature.id
  }
  $Hash | ConvertTo-Json | Set-Content -Path $ConfigFile -Encoding UTF8
}

$FeatureDirs = @(& $Discover -Platform "windows" -OnlyAvailable)
if ($FeatureDirs.Count -eq 0) {
  throw "No Windows-compatible features found."
}

$Features = @()
foreach ($FeatureDir in $FeatureDirs) {
  $Feature = Get-Content (Join-Path $FeatureDir "feature.json") -Raw | ConvertFrom-Json
  $Feature | Add-Member -NotePropertyName feature_dir -NotePropertyValue $FeatureDir
  $Features += $Feature
}

$SelectedIds = @(& $Menu -Features $Features -Title "Developer Context Toolkit" -PlatformLabel "Windows $([Environment]::OSVersion.Version)" -AllLabel "Install Everything" -InitialSelection (Read-Config))

$Installed = 0
foreach ($Feature in $Features) {
  if ($SelectedIds -contains $Feature.id) {
    & (Join-Path $Feature.feature_dir "install-windows.ps1")
    $Installed++
  }
}

Write-Config -SelectedIds $SelectedIds
Write-Host ""
Write-Host "Installed $Installed feature(s)."
Write-Host "Restart Explorer if context menu entries do not appear immediately."
