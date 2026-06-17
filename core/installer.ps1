$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$StateDir = Join-Path $env:LOCALAPPDATA "developer-context-toolkit"
$StateFile = Join-Path $StateDir "installed-windows.txt"

function Get-Feature {
  param([string]$FeatureDir)
  Get-Content (Join-Path $FeatureDir "feature.json") -Raw | ConvertFrom-Json
}

function Get-RegistryRoots {
  param([string]$Scope)
  switch ($Scope) {
    "File" { @("HKCU:\Software\Classes\*\shell") }
    "Directory" { @("HKCU:\Software\Classes\Directory\shell") }
    "DirectoryBackground" { @("HKCU:\Software\Classes\Directory\Background\shell") }
    "Desktop" { @("HKCU:\Software\Classes\DesktopBackground\shell") }
    default { @("HKCU:\Software\Classes\Directory\Background\shell") }
  }
}

function Install-Feature {
  param([string]$FeatureDir)
  $Feature = Get-Feature $FeatureDir
  $Scope = if ($Feature.windows.scope) { $Feature.windows.scope } else { "DirectoryBackground" }
  $Command = $Feature.windows.command
  foreach ($RootKey in Get-RegistryRoots -Scope $Scope) {
    $Key = Join-Path $RootKey $Feature.id
    $CommandKey = Join-Path $Key "command"
    New-Item -Path $CommandKey -Force | Out-Null
    New-ItemProperty -Path $Key -Name "MUIVerb" -Value $Feature.name -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $Key -Name "Icon" -Value "shell32.dll,1" -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $CommandKey -Name "(default)" -Value $Command -PropertyType String -Force | Out-Null
  }
  New-Item -ItemType Directory -Force -Path $StateDir | Out-Null
  $Installed = @()
  if (Test-Path $StateFile) {
    $Installed = @(Get-Content $StateFile)
  }
  if ($Installed -notcontains $Feature.id) {
    Add-Content -Path $StateFile -Value $Feature.id
  }
  Write-Host "Installed $($Feature.name)"
}

function Uninstall-Feature {
  param([string]$FeatureDir)
  $Feature = Get-Feature $FeatureDir
  $Scope = if ($Feature.windows.scope) { $Feature.windows.scope } else { "DirectoryBackground" }
  foreach ($RootKey in Get-RegistryRoots -Scope $Scope) {
    $Key = Join-Path $RootKey $Feature.id
    if (Test-Path $Key) {
      Remove-Item -Path $Key -Recurse -Force
    }
  }
  if (Test-Path $StateFile) {
    $Remaining = @(Get-Content $StateFile | Where-Object { $_ -ne $Feature.id })
    Set-Content -Path $StateFile -Value $Remaining
  }
  Write-Host "Removed $($Feature.name)"
}

switch ($args[0]) {
  "install" { Install-Feature -FeatureDir $args[1] }
  "uninstall" { Uninstall-Feature -FeatureDir $args[1] }
  default { throw "usage: installer.ps1 install|uninstall FEATURE_DIR" }
}
