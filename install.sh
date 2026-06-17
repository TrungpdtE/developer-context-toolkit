#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/core/utils.sh"
source "$TOOLKIT_ROOT/core/ui/menu.sh"

PLATFORM_LABEL="macOS $(sw_vers -productVersion 2>/dev/null || printf unknown)"
ALL_LABEL="Install Everything"

FEATURE_DIRS=()
while IFS= read -r feature_dir; do
  FEATURE_DIRS+=("$feature_dir")
done < <("$TOOLKIT_ROOT/core/discover_features.sh" macos)

[ "${#FEATURE_DIRS[@]}" -gt 0 ] || die "no macOS-compatible features found"

SELECTED=()
for feature_dir in "${FEATURE_DIRS[@]}"; do
  if read_saved_selection "$(feature_id "$feature_dir")"; then
    SELECTED+=("1")
  else
    SELECTED+=("0")
  fi
done

run_menu

selected_ids=()
installed=0
for i in "${!FEATURE_DIRS[@]}"; do
  if [ "${SELECTED[$i]}" = "1" ]; then
    feature_dir="${FEATURE_DIRS[$i]}"
    "$feature_dir/install-macos.sh"
    selected_ids+=("$(feature_id "$feature_dir")")
    installed=$((installed + 1))
  fi
done

save_selections ${selected_ids+"${selected_ids[@]}"}

if [ "$installed" -eq 0 ]; then
  info "No features selected."
else
  info ""
  info "Installed $installed feature(s)."
  info "Open System Settings > Keyboard > Keyboard Shortcuts > Services to assign keyboard shortcuts."
fi
