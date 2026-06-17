# Feature Development Guide

Create a new folder:

```text
features/my-feature/
├── feature.json
├── README.md
├── install-macos.sh
├── uninstall-macos.sh
├── install-windows.ps1
├── uninstall-windows.ps1
├── assets/
├── workflow/
├── registry/
└── icons/
```

Minimal `feature.json`:

```json
{
  "id": "open-neovim",
  "name": "Open Neovim Here",
  "description": "Open the selected folder in Neovim.",
  "platforms": ["macos", "windows"],
  "category": "Developer",
  "requires": {
    "macos": ["command:nvim"],
    "windows": ["command:nvim"]
  },
  "macos": {
    "type": "automator-workflow",
    "service_name": "Open Neovim Here",
    "script": "target=\"${1:-$PWD}\"\nopen -a Terminal \"$target\""
  },
  "windows": {
    "type": "registry-context-menu",
    "scope": "DirectoryBackground",
    "command": "cmd.exe /c nvim \"%V\""
  }
}
```

Install scripts can delegate to the core:

```sh
#!/usr/bin/env bash
set -euo pipefail
feature_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
"$feature_dir/../../core/installer.sh" install "$feature_dir"
```

```powershell
$ErrorActionPreference = "Stop"
$FeatureDir = Split-Path -Parent $MyInvocation.MyCommand.Path
& (Join-Path $FeatureDir "..\..\core\installer.ps1") install $FeatureDir
```

Run the installer. The feature appears automatically.

## Categories

Recommended categories:

- Developer
- Git
- Docker
- Clipboard
- Files
- Images
- Terminal
- macOS
- Windows
- Productivity

## Dependency Detection

Use `requires` to hide unavailable app-specific features:

```json
{
  "requires": {
    "macos": ["app:Visual Studio Code", "command:git"],
    "windows": ["command:code"]
  }
}
```
