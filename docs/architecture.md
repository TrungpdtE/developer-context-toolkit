# Architecture

Developer Context Toolkit uses a plugin architecture.

Core responsibilities:

- Discover feature folders
- Parse `feature.json`
- Filter by platform
- Filter unavailable app-specific features
- Render an interactive menu
- Dispatch to feature-owned install/uninstall scripts
- Record installed features
- Save previous selections

Feature responsibilities:

- Describe itself in `feature.json`
- Own platform-specific install and uninstall scripts
- Store feature assets locally
- Avoid depending on other features

This split keeps the core stable while allowing the feature ecosystem to grow.

## macOS

macOS features are installed as Automator workflow bundles in:

```text
~/Library/Services
```

Each workflow runs a shell script from the feature manifest.

## Windows

Windows features are installed as per-user registry context menu entries under:

```text
HKCU:\Software\Classes
```

The registry command is stored in `feature.json` under `windows.command`.
