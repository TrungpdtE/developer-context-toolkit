param(
  [string]$Platform = "windows",
  [switch]$OnlyAvailable
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$FeaturesDir = Join-Path $Root "features"

function Test-Dependency {
  param([string]$Dependency)

  if ([string]::IsNullOrWhiteSpace($Dependency)) {
    return $true
  }

  if ($Dependency.StartsWith("command:")) {
    $Command = $Dependency.Substring("command:".Length)
    return [bool](Get-Command $Command -ErrorAction SilentlyContinue)
  }

  if ($Dependency.StartsWith("app:")) {
    $Name = $Dependency.Substring("app:".Length)
    $Paths = @(
      (Join-Path $env:LOCALAPPDATA "Programs\$Name"),
      (Join-Path $env:ProgramFiles $Name),
      (Join-Path ${env:ProgramFiles(x86)} $Name)
    )
    foreach ($Path in $Paths) {
      if ($Path -and (Test-Path $Path)) {
        return $true
      }
    }
    return $false
  }

  return $true
}

Get-ChildItem -Path $FeaturesDir -Filter "feature.json" -Recurse |
  Sort-Object FullName |
  ForEach-Object {
    $FeatureDir = Split-Path -Parent $_.FullName
    $Feature = Get-Content $_.FullName -Raw | ConvertFrom-Json
    if ($Feature.platforms -notcontains $Platform) {
      return
    }

    if ($OnlyAvailable -and $Feature.requires -and $Feature.requires.windows) {
      foreach ($Dependency in $Feature.requires.windows) {
        if (-not (Test-Dependency $Dependency)) {
          return
        }
      }
    }

    $FeatureDir
  }
