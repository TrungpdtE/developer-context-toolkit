$ErrorActionPreference = "Stop"
$FeatureDir = Split-Path -Parent $MyInvocation.MyCommand.Path
& (Join-Path $FeatureDir "..\..\core\installer.ps1") uninstall $FeatureDir
