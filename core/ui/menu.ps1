param(
  [array]$Features,
  [string]$Title,
  [string]$PlatformLabel,
  [string]$AllLabel,
  [hashtable]$InitialSelection = @{}
)

$Selected = @()
for ($i = 0; $i -lt $Features.Count; $i++) {
  $Selected += [bool]$InitialSelection[$Features[$i].id]
}
$Cursor = 0

function Test-AllSelected {
  foreach ($Item in $script:Selected) {
    if (-not $Item) {
      return $false
    }
  }
  return $true
}

function Toggle-All {
  $Value = -not (Test-AllSelected)
  for ($i = 0; $i -lt $script:Selected.Count; $i++) {
    $script:Selected[$i] = $Value
  }
}

function Toggle-Cursor {
  if ($script:Cursor -eq $script:Features.Count) {
    Toggle-All
  } else {
    $script:Selected[$script:Cursor] = -not $script:Selected[$script:Cursor]
  }
}

function Draw-Menu {
  Clear-Host
  Write-Host "==================================="
  Write-Host $script:Title
  Write-Host "==================================="
  Write-Host ""
  Write-Host "Detected Platform"
  Write-Host $script:PlatformLabel
  Write-Host ""
  Write-Host "Available Features"
  Write-Host ""

  $LastCategory = ""
  for ($i = 0; $i -lt $script:Features.Count; $i++) {
    $Feature = $script:Features[$i]
    if ($Feature.category -ne $LastCategory) {
      Write-Host $Feature.category
      $LastCategory = $Feature.category
    }
    $Pointer = if ($i -eq $script:Cursor) { ">" } else { " " }
    $Mark = if ($script:Selected[$i]) { "x" } else { " " }
    Write-Host ("{0} [{1}] {2}" -f $Pointer, $Mark, $Feature.name)
  }

  $Pointer = if ($script:Cursor -eq $script:Features.Count) { ">" } else { " " }
  $Mark = if (Test-AllSelected) { "x" } else { " " }
  Write-Host ("{0} [{1}] {2}" -f $Pointer, $Mark, $script:AllLabel)
  Write-Host ""
  Write-Host "Up/Down or j/k = Move"
  Write-Host "Space = Select"
  Write-Host "a = Select/Deselect All"
  Write-Host "Enter = Confirm"
  Write-Host "q = Quit"
}

while ($true) {
  Draw-Menu
  $Key = [Console]::ReadKey($true)
  switch ($Key.Key) {
    "Enter" { break }
    "Q" { exit 0 }
    "Spacebar" { Toggle-Cursor }
    "A" { Toggle-All }
    "J" {
      if ($Cursor -lt $Features.Count) {
        $Cursor++
      }
    }
    "K" {
      if ($Cursor -gt 0) {
        $Cursor--
      }
    }
    "DownArrow" {
      if ($Cursor -lt $Features.Count) {
        $Cursor++
      }
    }
    "UpArrow" {
      if ($Cursor -gt 0) {
        $Cursor--
      }
    }
  }
}

$Result = @()
for ($i = 0; $i -lt $Features.Count; $i++) {
  if ($Selected[$i]) {
    $Result += $Features[$i].id
  }
}

$Result
