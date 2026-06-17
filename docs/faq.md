# FAQ

## Does this require admin permissions?

No. macOS workflows are installed in the current user's `~/Library/Services`.
Windows context menu entries are installed under `HKCU`.

## Are features hardcoded?

No. The installer discovers `features/*/feature.json` dynamically.

## Can I add private plugins?

Yes. Add a folder under `features/` with a valid `feature.json` and install scripts.

## Why does an app-specific feature not appear?

The installer hides app-specific features when the required app or command is not detected.

## Where are previous selections stored?

```text
config/config.json
```

## Where are installed feature records stored?

macOS:

```text
~/.local/share/developer-context-toolkit/installed-macos.txt
```

Windows:

```text
%LOCALAPPDATA%\developer-context-toolkit\installed-windows.txt
```
