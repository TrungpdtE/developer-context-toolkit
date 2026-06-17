#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/utils.sh"

escape_xml() {
  printf '%s' "$1" |
    sed \
      -e 's/&/\&amp;/g' \
      -e 's/</\&lt;/g' \
      -e 's/>/\&gt;/g' \
      -e 's/"/\&quot;/g'
}

write_macos_workflow() {
  local feature_dir="$1"
  local workflow_path="$2"
  local name script escaped_name escaped_script
  name="$(feature_macos_service_name "$feature_dir")"
  script="$(feature_macos_script "$feature_dir")"
  escaped_name="$(escape_xml "$name")"
  escaped_script="$(escape_xml "$script")"

  mkdir -p "$workflow_path/Contents"
  cat >"$workflow_path/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>NSServices</key>
  <array>
    <dict>
      <key>NSMenuItem</key>
      <dict>
        <key>default</key>
        <string>${escaped_name}</string>
      </dict>
      <key>NSMessage</key>
      <string>runWorkflowAsService</string>
      <key>NSSendTypes</key>
      <array>
        <string>public.item</string>
      </array>
    </dict>
  </array>
</dict>
</plist>
EOF
  cat >"$workflow_path/Contents/document.wflow" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>actions</key>
  <array>
    <dict>
      <key>action</key>
      <dict>
        <key>ActionBundlePath</key>
        <string>/System/Library/Automator/Run Shell Script.action</string>
        <key>ActionName</key>
        <string>Run Shell Script</string>
        <key>ActionParameters</key>
        <dict>
          <key>COMMAND_STRING</key>
          <string>${escaped_script}</string>
          <key>inputMethod</key>
          <integer>1</integer>
          <key>shell</key>
          <string>/bin/bash</string>
        </dict>
      </dict>
      <key>isViewVisible</key>
      <false/>
    </dict>
  </array>
  <key>workflowMetaData</key>
  <dict>
    <key>workflowTypeIdentifier</key>
    <string>com.apple.Automator.servicesMenu</string>
  </dict>
</dict>
</plist>
EOF
}

install_macos_feature() {
  local feature_dir="$1"
  local id workflow_path
  id="$(feature_id "$feature_dir")"
  workflow_path="$(workflow_path_for_feature "$feature_dir")"
  ensure_dir "$SERVICES_DIR"
  if ! confirm_overwrite "$workflow_path"; then
    info "Skipped $(feature_name "$feature_dir")."
    return 0
  fi
  rm -rf "$workflow_path"
  write_macos_workflow "$feature_dir" "$workflow_path"
  record_installed_feature "$id"
  info "Installed $(feature_name "$feature_dir")"
}

uninstall_macos_feature() {
  local feature_dir="$1"
  local id workflow_path
  id="$(feature_id "$feature_dir")"
  workflow_path="$(workflow_path_for_feature "$feature_dir")"
  if [ -d "$workflow_path" ]; then
    rm -rf "$workflow_path"
    info "Removed $(feature_name "$feature_dir")"
  else
    info "Not installed: $(feature_name "$feature_dir")"
  fi
  forget_installed_feature "$id"
}

case "${1:-}" in
  install)
    install_macos_feature "$2"
    ;;
  uninstall)
    uninstall_macos_feature "$2"
    ;;
  *)
    die "usage: installer.sh install|uninstall FEATURE_DIR"
    ;;
esac
