# Developer Context Toolkit

Developer Context Toolkit is a cross-platform plugin platform for developer context-menu actions, Quick Actions, Finder Services, Windows Explorer menus, and productivity utilities.

The project supports:

- macOS Finder Services and Quick Actions
- Windows 10 and Windows 11 Explorer context menus
- Plugin-based feature discovery
- Independent feature installation and uninstallation
- Saved installer selections in `config/config.json`
- No Homebrew, npm, pip, or external runtime dependencies

## Screenshots

Installer preview:

```text
===================================
Developer Context Toolkit
===================================

Detected Platform
macOS 14.x

Available Features

Developer
> [ ] Open VSCode Here
  [ ] Open Cursor Here
  [ ] Create README
  [ ] Create LICENSE
  [ ] Create .env

Git
  [ ] Initialize Git Repository

Docker
  [ ] Docker Compose Up
  [ ] Initialize Docker Project

  [ ] Install Everything

Up/Down or j/k = Move
Space = Select
a = Select/Deselect All
Enter = Confirm
q = Quit
```

## Installation

macOS:

```sh
./install.sh
```

Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\install.ps1
```

The installer detects supported features, hides unavailable app-specific actions where possible, loads previous selections from `config/config.json`, and installs selected features.

## Uninstallation

macOS:

```sh
./uninstall.sh
```

Windows PowerShell:

```powershell
.\uninstall.ps1
```

The uninstaller is interactive and supports removing one feature, a selected group, or everything with `a`.

## Project Structure

```text
developer-context-toolkit/
├── install.sh
├── install.ps1
├── uninstall.sh
├── uninstall.ps1
├── README.md
├── LICENSE
├── config/
│   └── config.json
├── core/
│   ├── discover_features.sh
│   ├── discover_features.ps1
│   ├── installer.sh
│   ├── installer.ps1
│   └── ui/
│       ├── menu.sh
│       └── menu.ps1
├── features/
│   └── open-vscode/
│       ├── feature.json
│       ├── README.md
│       ├── install-macos.sh
│       ├── uninstall-macos.sh
│       ├── install-windows.ps1
│       ├── uninstall-windows.ps1
│       ├── assets/
│       ├── workflow/
│       ├── registry/
│       └── icons/
└── docs/
```

## Architecture

The toolkit is a plugin platform. The installer never hardcodes first-party features. It discovers `features/*/feature.json`, filters by platform and optional dependencies, and calls the feature's platform-specific install script.

Each feature is independent:

- No feature depends on another feature
- Each feature owns its manifest, docs, install scripts, uninstall scripts, and assets
- Developers add features by adding folders, not by editing installer logic

## Supported Platforms

- macOS on Apple Silicon
- macOS on Intel Macs
- Windows 10
- Windows 11

macOS features install Automator workflow bundles into:

```text
~/Library/Services
```

Windows features install per-user registry context menu entries under:

```text
HKCU:\Software\Classes
```

No administrator permission is required for bundled Windows features.

## Supported Features

Developer:

- Open VSCode Here
- Open Cursor Here
- Open IntelliJ Here
- Create README
- Create LICENSE
- Create .env
- Create .gitignore
- Initialize Python Project
- Initialize Java Project
- Initialize Node Project

Git:

- Initialize Git Repository

Docker:

- Initialize Docker Project
- Docker Compose Up

Clipboard:

- Copy Path
- Copy Relative Path
- Copy File Name
- Copy SHA256
- Copy MD5

Files:

- Create Empty File
- Create Markdown
- Duplicate As Backup
- Compress Folder
- Extract ZIP
- Archive Folder
- Rename Sequentially
- Rename Snake Case
- Rename Camel Case

Images:

- PNG to JPG
- JPG to PNG
- Resize Images
- Create PDF
- Merge PDF

Terminal:

- Open Terminal Here
- Open Ghostty Here
- Open iTerm Here

macOS:

- Restart Finder
- Toggle Hidden Files
- Toggle File Extensions
- Empty Trash
- Reveal Package Contents

Windows:

- Restart Explorer
- Toggle Hidden Files
- Toggle File Extensions
- Open PowerShell Here
- Open Windows Terminal Here

## Plugin Examples

Community plugins can add folders such as:

```text
features/open-neovim/
features/kubernetes/
features/terraform/
features/aws/
features/azure/
features/unity/
features/unreal/
features/android-studio/
features/postman/
features/ollama/
features/codex/
```

No installer changes are required.

## Feature Development

Read [docs/feature-development.md](docs/feature-development.md).

## FAQ

Read [docs/faq.md](docs/faq.md).

## License

MIT License. See [LICENSE](LICENSE).
