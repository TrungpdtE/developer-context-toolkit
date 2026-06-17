#!/usr/bin/env python3
"""Scaffold first-party plugins for Developer Context Toolkit.

Runtime installers do not depend on this file. The platform architecture is
plugin-based: every generated feature can be installed independently.
"""

from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).resolve().parents[1]
FEATURES_DIR = ROOT / "features"


def sh(text: str) -> str:
    return dedent(text).strip() + "\n"


COMMON_TARGET = r'''
target="${1:-$PWD}"
if [ -f "$target" ]; then
  target="$(dirname "$target")"
fi
'''


def win_ps(command: str, scope: str = "DirectoryBackground") -> dict[str, str]:
    return {"scope": scope, "command": command}


FEATURES = [
    {
        "id": "open-vscode",
        "name": "Open VSCode Here",
        "category": "Developer",
        "description": "Open the selected folder in Visual Studio Code.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": ["app:Visual Studio Code"], "windows": ["command:code"]},
        "macos": sh(COMMON_TARGET + 'open -a "Visual Studio Code" "$target"'),
        "windows": win_ps('cmd.exe /c code "%V"'),
    },
    {
        "id": "open-cursor",
        "name": "Open Cursor Here",
        "category": "Developer",
        "description": "Open the selected folder in Cursor.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": ["app:Cursor"], "windows": ["command:cursor"]},
        "macos": sh(COMMON_TARGET + 'open -a Cursor "$target"'),
        "windows": win_ps('cmd.exe /c cursor "%V"'),
    },
    {
        "id": "open-intellij",
        "name": "Open IntelliJ Here",
        "category": "Developer",
        "description": "Open the selected folder in IntelliJ IDEA.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": ["app:IntelliJ IDEA"], "windows": []},
        "macos": sh(COMMON_TARGET + 'open -a "IntelliJ IDEA" "$target"'),
        "windows": win_ps('powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process idea64.exe -ArgumentList \\"%V\\""'),
    },
    {
        "id": "open-terminal",
        "name": "Open Terminal Here",
        "category": "Terminal",
        "description": "Open the platform terminal in the selected folder.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'open -a Terminal "$target"'),
        "windows": win_ps('powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process wt.exe -ArgumentList \\"-d\\",\\"%V\\""'),
    },
    {
        "id": "open-powershell",
        "name": "Open PowerShell Here",
        "category": "Windows",
        "description": "Open PowerShell in the selected folder.",
        "platforms": ["windows"],
        "requires": {"windows": []},
        "windows": win_ps('powershell.exe -NoExit -Command "Set-Location -LiteralPath \\"%V\\""'),
    },
    {
        "id": "open-windows-terminal",
        "name": "Open Windows Terminal Here",
        "category": "Windows",
        "description": "Open Windows Terminal in the selected folder.",
        "platforms": ["windows"],
        "requires": {"windows": ["command:wt"]},
        "windows": win_ps('wt.exe -d "%V"'),
    },
    {
        "id": "open-ghostty",
        "name": "Open Ghostty Here",
        "category": "Terminal",
        "description": "Open Ghostty in the selected folder.",
        "platforms": ["macos"],
        "requires": {"macos": ["app:Ghostty"]},
        "macos": sh(COMMON_TARGET + 'open -a Ghostty "$target"'),
    },
    {
        "id": "open-iterm",
        "name": "Open iTerm Here",
        "category": "Terminal",
        "description": "Open iTerm in the selected folder.",
        "platforms": ["macos"],
        "requires": {"macos": ["app:iTerm"]},
        "macos": sh(COMMON_TARGET + 'open -a iTerm "$target"'),
    },
    {
        "id": "copy-path",
        "name": "Copy Path",
        "category": "Clipboard",
        "description": "Copy the selected item path.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('printf "%s\\n" "$@" | pbcopy'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Set-Clipboard -Value \\"%V\\""'),
    },
    {
        "id": "copy-relative-path",
        "name": "Copy Relative Path",
        "category": "Clipboard",
        "description": "Copy selected paths relative to the current git root when available.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(r'''
base="$(git -C "$(dirname "${1:-$PWD}")" rev-parse --show-toplevel 2>/dev/null || pwd)"
for item in "$@"; do
  case "$item" in
    "$base"/*) printf '%s\n' "${item#$base/}" ;;
    *) printf '%s\n' "$item" ;;
  esac
done | pbcopy
'''),
        "windows": win_ps('powershell.exe -NoProfile -Command "$p=\\"%V\\"; try {$root=(git -C $p rev-parse --show-toplevel)} catch {$root=(Get-Location).Path}; Set-Clipboard -Value ([IO.Path]::GetRelativePath($root,$p))"'),
    },
    {
        "id": "copy-file-name",
        "name": "Copy File Name",
        "category": "Clipboard",
        "description": "Copy selected file or folder names.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('for item in "$@"; do basename "$item"; done | pbcopy'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Set-Clipboard -Value ([IO.Path]::GetFileName(\\"%V\\"))"'),
    },
    {
        "id": "copy-sha256",
        "name": "SHA256",
        "category": "Clipboard",
        "description": "Copy SHA256 hashes for selected files.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('shasum -a 256 "$@" | pbcopy'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Get-FileHash -Algorithm SHA256 -LiteralPath \\"%1\\" | Select-Object -ExpandProperty Hash | Set-Clipboard"', "File"),
    },
    {
        "id": "copy-md5",
        "name": "Copy MD5",
        "category": "Clipboard",
        "description": "Copy MD5 hashes for selected files.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('md5 -r "$@" | pbcopy'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Get-FileHash -Algorithm MD5 -LiteralPath \\"%1\\" | Select-Object -ExpandProperty Hash | Set-Clipboard"', "File"),
    },
    {
        "id": "git-init",
        "name": "Initialize Git Repository",
        "category": "Git",
        "description": "Run git init in the selected folder.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": ["command:git"], "windows": ["command:git"]},
        "macos": sh(COMMON_TARGET + 'git -C "$target" init'),
        "windows": win_ps('cmd.exe /c git -C "%V" init'),
    },
    {
        "id": "create-readme",
        "name": "Create README",
        "category": "Developer",
        "description": "Create a starter README.md.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + r'''
name="$(basename "$target")"
cat >"$target/README.md" <<EOF
# $name

## Overview

## Usage
EOF
'''),
        "windows": win_ps('powershell.exe -NoProfile -Command "$n=Split-Path -Leaf \\"%V\\"; Set-Content -Path \\"%V\\README.md\\" -Value \\"# $n`n`n## Overview`n`n## Usage\\""'),
    },
    {
        "id": "create-license",
        "name": "Create LICENSE",
        "category": "Developer",
        "description": "Create a minimal MIT LICENSE.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'printf "MIT License\\n\\nCopyright (c) %s\\n" "$(date +%Y)" >"$target/LICENSE"'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Set-Content -Path \\"%V\\LICENSE\\" -Value \\"MIT License`n`nCopyright (c) $((Get-Date).Year)\\""'),
    },
    {
        "id": "create-env",
        "name": "Create .env",
        "category": "Developer",
        "description": "Create an empty .env file.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + ': >"$target/.env"'),
        "windows": win_ps('powershell.exe -NoProfile -Command "New-Item -Path \\"%V\\.env\\" -ItemType File -Force"'),
    },
    {
        "id": "create-gitignore",
        "name": "Create .gitignore",
        "category": "Developer",
        "description": "Create a practical default .gitignore.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'printf ".DS_Store\\nnode_modules/\\n.venv/\\n.env\\ndist/\\nbuild/\\n" >"$target/.gitignore"'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Set-Content -Path \\"%V\\.gitignore\\" -Value \\".DS_Store`nnode_modules/`n.venv/`n.env`ndist/`nbuild/\\""'),
    },
    {
        "id": "initialize-python-project",
        "name": "Initialize Python Project",
        "category": "Developer",
        "description": "Create a Python project skeleton.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'mkdir -p "$target/src" "$target/tests"; : >"$target/src/__init__.py"; printf "[project]\\nname = \\"app\\"\\nversion = \\"0.1.0\\"\\n" >"$target/pyproject.toml"'),
        "windows": win_ps('powershell.exe -NoProfile -Command "New-Item -ItemType Directory -Force -Path \\"%V\\src\\",\\"%V\\tests\\"; New-Item -ItemType File -Force -Path \\"%V\\src\\__init__.py\\"; Set-Content -Path \\"%V\\pyproject.toml\\" -Value \\"[project]`nname = \\\\\\"app\\\\\\"`nversion = \\\\\\"0.1.0\\\\\\"\\""'),
    },
    {
        "id": "initialize-java-project",
        "name": "Initialize Java Project",
        "category": "Developer",
        "description": "Create a Java source skeleton.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'mkdir -p "$target/src/main/java" "$target/src/test/java"; printf "public class Main { public static void main(String[] args) { System.out.println(\\"Hello\\"); } }\\n" >"$target/src/main/java/Main.java"'),
        "windows": win_ps('powershell.exe -NoProfile -Command "New-Item -ItemType Directory -Force -Path \\"%V\\src\\main\\java\\",\\"%V\\src\\test\\java\\"; Set-Content -Path \\"%V\\src\\main\\java\\Main.java\\" -Value \\"public class Main { public static void main(String[] args) { System.out.println(\\\\\\"Hello\\\\\\"); } }\\""'),
    },
    {
        "id": "initialize-node-project",
        "name": "Initialize Node Project",
        "category": "Developer",
        "description": "Create a Node package.json.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'if command -v npm >/dev/null 2>&1; then (cd "$target" && npm init -y); else printf "{\\"name\\":\\"app\\",\\"version\\":\\"0.1.0\\"}\\n" >"$target/package.json"; fi'),
        "windows": win_ps('powershell.exe -NoProfile -Command "if (Get-Command npm -ErrorAction SilentlyContinue) { Push-Location \\"%V\\"; npm init -y; Pop-Location } else { Set-Content -Path \\"%V\\package.json\\" -Value \'{\\"name\\":\\"app\\",\\"version\\":\\"0.1.0\\"}\' }"'),
    },
    {
        "id": "initialize-docker-project",
        "name": "Initialize Docker Project",
        "category": "Docker",
        "description": "Create Dockerfile, compose file, and .dockerignore.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'printf "FROM alpine:latest\\nWORKDIR /app\\nCMD [\\"sh\\"]\\n" >"$target/Dockerfile"; printf "services:\\n  app:\\n    build: .\\n" >"$target/docker-compose.yml"; printf ".git\\nnode_modules\\n.venv\\n" >"$target/.dockerignore"'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Set-Content -Path \\"%V\\Dockerfile\\" -Value \\"FROM alpine:latest`nWORKDIR /app`nCMD [\\\\\\"sh\\\\\\"]\\"; Set-Content -Path \\"%V\\docker-compose.yml\\" -Value \\"services:`n  app:`n    build: .\\""'),
    },
    {
        "id": "docker-compose-up",
        "name": "Docker Compose Up",
        "category": "Docker",
        "description": "Run docker compose up -d in the selected folder.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": ["command:docker"], "windows": ["command:docker"]},
        "macos": sh(COMMON_TARGET + '(cd "$target" && docker compose up -d)'),
        "windows": win_ps('cmd.exe /c cd /d "%V" && docker compose up -d'),
    },
    {
        "id": "create-empty-file",
        "name": "Create Empty File",
        "category": "Files",
        "description": "Create an empty text file.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'file="$target/untitled.txt"; i=1; while [ -e "$file" ]; do file="$target/untitled-$i.txt"; i=$((i+1)); done; : >"$file"'),
        "windows": win_ps('powershell.exe -NoProfile -Command "$p=\\"%V\\untitled.txt\\"; $i=1; while(Test-Path $p){$p=\\"%V\\untitled-$i.txt\\"; $i++}; New-Item -ItemType File -Path $p"'),
    },
    {
        "id": "create-markdown",
        "name": "Create Markdown",
        "category": "Files",
        "description": "Create a Markdown file.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh(COMMON_TARGET + 'printf "# Untitled\\n" >"$target/untitled.md"'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Set-Content -Path \\"%V\\untitled.md\\" -Value \\"# Untitled\\""'),
    },
    {
        "id": "duplicate-as-backup",
        "name": "Duplicate As Backup",
        "category": "Files",
        "description": "Duplicate selected items with a timestamped backup suffix.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('stamp="$(date +%Y%m%d-%H%M%S)"; for item in "$@"; do cp -R "$item" "$item.backup-$stamp"; done'),
        "windows": win_ps('powershell.exe -NoProfile -Command "$s=Get-Date -Format yyyyMMdd-HHmmss; Copy-Item -LiteralPath \\"%1\\" -Destination \\"%1.backup-$s\\" -Recurse"', "File"),
    },
    {
        "id": "compress-folder",
        "name": "Compress Folder",
        "category": "Files",
        "description": "Create a zip archive.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('for item in "$@"; do parent="$(dirname "$item")"; name="$(basename "$item")"; (cd "$parent" && zip -r "$name.zip" "$name"); done'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Compress-Archive -LiteralPath \\"%V\\" -DestinationPath \\"%V.zip\\" -Force"'),
    },
    {
        "id": "extract-zip",
        "name": "Extract ZIP",
        "category": "Files",
        "description": "Extract zip archives.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('for item in "$@"; do case "$item" in *.zip) unzip -q "$item" -d "$(dirname "$item")" ;; esac; done'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Expand-Archive -LiteralPath \\"%1\\" -DestinationPath (Split-Path \\"%1\\") -Force"', "File"),
    },
    {
        "id": "archive-folder",
        "name": "Archive Folder",
        "category": "Productivity",
        "description": "Move selected items into an Archive folder.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('for item in "$@"; do dir="$(dirname "$item")"; mkdir -p "$dir/Archive"; mv "$item" "$dir/Archive/"; done'),
        "windows": win_ps('powershell.exe -NoProfile -Command "$a=Join-Path \\"%V\\" Archive; New-Item -ItemType Directory -Force -Path $a; Get-ChildItem \\"%V\\" | Move-Item -Destination $a"'),
    },
    {
        "id": "rename-sequentially",
        "name": "Rename Sequentially",
        "category": "Files",
        "description": "Rename selected files sequentially.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('i=1; for item in "$@"; do dir="$(dirname "$item")"; ext="${item##*.}"; mv "$item" "$dir/file-$(printf "%03d" "$i").$ext"; i=$((i+1)); done'),
        "windows": win_ps('powershell.exe -NoProfile -Command "$i=1; Get-ChildItem \\"%V\\" -File | ForEach-Object { Rename-Item $_.FullName (\'file-{0:D3}{1}\' -f $i,$_.Extension); $i++ }"'),
    },
    {
        "id": "rename-snake-case",
        "name": "Rename Snake Case",
        "category": "Files",
        "description": "Rename selected files to snake_case.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('for item in "$@"; do dir="$(dirname "$item")"; base="$(basename "$item" | tr "[:upper:] " "[:lower:]_")"; mv "$item" "$dir/$base"; done'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Get-ChildItem \\"%V\\" | ForEach-Object { Rename-Item $_.FullName ($_.Name.ToLower().Replace(\' \',\'_\')) }"'),
    },
    {
        "id": "rename-camel-case",
        "name": "Rename Camel Case",
        "category": "Files",
        "description": "Rename selected files to a simple camelCase form.",
        "platforms": ["macos", "windows"],
        "requires": {"macos": [], "windows": []},
        "macos": sh('for item in "$@"; do dir="$(dirname "$item")"; base="$(basename "$item" | sed -E "s/[^A-Za-z0-9]+/ /g" | awk \'{for(i=1;i<=NF;i++){w=tolower($i); if(i==1) printf w; else printf toupper(substr(w,1,1)) substr(w,2)}} END{print ""}\')"; mv "$item" "$dir/$base"; done'),
        "windows": win_ps('powershell.exe -NoProfile -Command "Get-ChildItem \\"%V\\" | ForEach-Object { $parts=$_.BaseName -split \'[^A-Za-z0-9]\'; $name=$parts[0].ToLower()+(($parts[1..($parts.Length-1)]|ForEach-Object{$_.Substring(0,1).ToUpper()+$_.Substring(1).ToLower()}) -join \'\')+$_.Extension; Rename-Item $_.FullName $name }"'),
    },
    {
        "id": "png-to-jpg",
        "name": "PNG to JPG",
        "category": "Images",
        "description": "Convert PNG images to JPG.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('for item in "$@"; do case "$item" in *.png|*.PNG) sips -s format jpeg "$item" --out "${item%.*}.jpg" >/dev/null ;; esac; done'),
    },
    {
        "id": "jpg-to-png",
        "name": "JPG to PNG",
        "category": "Images",
        "description": "Convert JPG images to PNG.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('for item in "$@"; do case "$item" in *.jpg|*.jpeg|*.JPG|*.JPEG) sips -s format png "$item" --out "${item%.*}.png" >/dev/null ;; esac; done'),
    },
    {
        "id": "resize-images",
        "name": "Resize Images",
        "category": "Images",
        "description": "Create 1200px-wide image copies.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('for item in "$@"; do sips --resampleWidth 1200 "$item" --out "${item%.*}-1200.${item##*.}" >/dev/null; done'),
    },
    {
        "id": "create-pdf",
        "name": "Create PDF",
        "category": "Images",
        "description": "Create a PDF from selected images.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('out="$(dirname "${1:-$PWD}")/images-$(date +%Y%m%d-%H%M%S).pdf"; /System/Library/Automator/Combine\\ PDF\\ Pages.action/Contents/Resources/join.py -o "$out" "$@" 2>/dev/null || true'),
    },
    {
        "id": "merge-pdf",
        "name": "Merge PDF",
        "category": "Images",
        "description": "Merge selected PDFs.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('out="$(dirname "${1:-$PWD}")/merged-$(date +%Y%m%d-%H%M%S).pdf"; /System/Library/Automator/Combine\\ PDF\\ Pages.action/Contents/Resources/join.py -o "$out" "$@" 2>/dev/null || true'),
    },
    {
        "id": "restart-finder",
        "name": "Restart Finder",
        "category": "macOS",
        "description": "Restart Finder.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('killall Finder'),
    },
    {
        "id": "toggle-hidden-files-macos",
        "name": "Toggle Hidden Files",
        "category": "macOS",
        "description": "Toggle hidden file visibility in Finder.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('current="$(defaults read com.apple.finder AppleShowAllFiles 2>/dev/null || printf false)"; if [ "$current" = "true" ] || [ "$current" = "1" ]; then defaults write com.apple.finder AppleShowAllFiles -bool false; else defaults write com.apple.finder AppleShowAllFiles -bool true; fi; killall Finder'),
    },
    {
        "id": "toggle-file-extensions-macos",
        "name": "Toggle File Extensions",
        "category": "macOS",
        "description": "Toggle file extensions in Finder.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('current="$(defaults read NSGlobalDomain AppleShowAllExtensions 2>/dev/null || printf false)"; if [ "$current" = "true" ] || [ "$current" = "1" ]; then defaults write NSGlobalDomain AppleShowAllExtensions -bool false; else defaults write NSGlobalDomain AppleShowAllExtensions -bool true; fi; killall Finder'),
    },
    {
        "id": "empty-trash",
        "name": "Empty Trash",
        "category": "macOS",
        "description": "Empty the user's Trash.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('osascript -e \'tell application "Finder" to empty trash\''),
    },
    {
        "id": "reveal-package-contents",
        "name": "Reveal Package Contents",
        "category": "macOS",
        "description": "Open package contents for selected bundles.",
        "platforms": ["macos"],
        "requires": {"macos": []},
        "macos": sh('for item in "$@"; do open "$item/Contents"; done'),
    },
    {
        "id": "restart-explorer",
        "name": "Restart Explorer",
        "category": "Windows",
        "description": "Restart Windows Explorer.",
        "platforms": ["windows"],
        "requires": {"windows": []},
        "windows": win_ps('powershell.exe -NoProfile -Command "Stop-Process -Name explorer -Force; Start-Process explorer"', "Desktop"),
    },
    {
        "id": "toggle-hidden-files-windows",
        "name": "Toggle Hidden Files",
        "category": "Windows",
        "description": "Toggle hidden file visibility in Explorer.",
        "platforms": ["windows"],
        "requires": {"windows": []},
        "windows": win_ps('powershell.exe -NoProfile -Command "$k=\'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced\'; $v=(Get-ItemProperty $k).Hidden; Set-ItemProperty $k Hidden ($(if($v -eq 1){2}else{1})); Stop-Process -Name explorer -Force; Start-Process explorer"', "Desktop"),
    },
    {
        "id": "toggle-file-extensions-windows",
        "name": "Toggle File Extensions",
        "category": "Windows",
        "description": "Toggle file extensions in Explorer.",
        "platforms": ["windows"],
        "requires": {"windows": []},
        "windows": win_ps('powershell.exe -NoProfile -Command "$k=\'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced\'; $v=(Get-ItemProperty $k).HideFileExt; Set-ItemProperty $k HideFileExt ($(if($v -eq 0){1}else{0})); Stop-Process -Name explorer -Force; Start-Process explorer"', "Desktop"),
    },
]


def write_feature(feature: dict) -> None:
    feature_dir = FEATURES_DIR / feature["id"]
    for subdir in ["assets", "workflow", "registry", "icons"]:
        (feature_dir / subdir).mkdir(parents=True, exist_ok=True)
        (feature_dir / subdir / ".gitkeep").write_text("", encoding="utf-8")

    manifest = {
        "id": feature["id"],
        "name": feature["name"],
        "description": feature["description"],
        "platforms": feature["platforms"],
        "category": feature["category"],
        "requires": feature.get("requires", {}),
    }
    if "macos" in feature:
        manifest["macos"] = {
            "type": "automator-workflow",
            "service_name": feature["name"],
            "script": feature["macos"],
        }
    if "windows" in feature:
        manifest["windows"] = {
            "type": "registry-context-menu",
            "scope": feature["windows"]["scope"],
            "command": feature["windows"]["command"],
        }

    (feature_dir / "feature.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (feature_dir / "README.md").write_text(
        dedent(
            f"""\
            # {feature["name"]}

            {feature["description"]}

            Category: {feature["category"]}

            Platforms: {", ".join(feature["platforms"])}

            ## Install independently

            macOS:

            ```sh
            ./install-macos.sh
            ```

            Windows:

            ```powershell
            .\\install-windows.ps1
            ```
            """
        ),
        encoding="utf-8",
    )
    (feature_dir / "install-macos.sh").write_text(
        dedent(
            """\
            #!/usr/bin/env bash
            set -euo pipefail
            feature_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
            "$feature_dir/../../core/installer.sh" install "$feature_dir"
            """
        ),
        encoding="utf-8",
    )
    (feature_dir / "uninstall-macos.sh").write_text(
        dedent(
            """\
            #!/usr/bin/env bash
            set -euo pipefail
            feature_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
            "$feature_dir/../../core/installer.sh" uninstall "$feature_dir"
            """
        ),
        encoding="utf-8",
    )
    (feature_dir / "install-windows.ps1").write_text(
        dedent(
            """\
            $ErrorActionPreference = "Stop"
            $FeatureDir = Split-Path -Parent $MyInvocation.MyCommand.Path
            & (Join-Path $FeatureDir "..\\..\\core\\installer.ps1") install $FeatureDir
            """
        ),
        encoding="utf-8",
    )
    (feature_dir / "uninstall-windows.ps1").write_text(
        dedent(
            """\
            $ErrorActionPreference = "Stop"
            $FeatureDir = Split-Path -Parent $MyInvocation.MyCommand.Path
            & (Join-Path $FeatureDir "..\\..\\core\\installer.ps1") uninstall $FeatureDir
            """
        ),
        encoding="utf-8",
    )
    (feature_dir / "install-macos.sh").chmod(0o755)
    (feature_dir / "uninstall-macos.sh").chmod(0o755)


def main() -> None:
    FEATURES_DIR.mkdir(parents=True, exist_ok=True)
    for feature in FEATURES:
        write_feature(feature)
    print(f"Generated {len(FEATURES)} features.")


if __name__ == "__main__":
    main()
