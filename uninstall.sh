#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/core/utils.sh"
source "$TOOLKIT_ROOT/core/ui/menu.sh"

PLATFORM_LABEL="macOS $(sw_vers -productVersion 2>/dev/null || printf unknown)"
ALL_LABEL="Remove Everything"

ALL_FEATURES=()
while IFS= read -r feature_dir; do
  ALL_FEATURES+=("$feature_dir")
done < <(discover_features)

FEATURE_DIRS=()
for feature_dir in "${ALL_FEATURES[@]}"; do
  if is_installed_feature "$(feature_id "$feature_dir")"; then
    FEATURE_DIRS+=("$feature_dir")
  fi
done

[ "${#FEATURE_DIRS[@]}" -gt 0 ] || {
  info "No installed macOS features recorded."
  exit 0
}

SELECTED=()
for _ in "${FEATURE_DIRS[@]}"; do
  SELECTED+=("0")
done

run_menu

remaining_ids=()
removed=0
for i in "${!FEATURE_DIRS[@]}"; do
  if [ "${SELECTED[$i]}" = "1" ]; then
    feature_dir="${FEATURE_DIRS[$i]}"
    "$feature_dir/uninstall-macos.sh"
    removed=$((removed + 1))
  else
    feature_dir="${FEATURE_DIRS[$i]}"
    remaining_ids+=("$(feature_id "$feature_dir")")
  fi
done

save_selections ${remaining_ids+"${remaining_ids[@]}"}

if [ "$removed" -eq 0 ]; then
  info "No features selected."
else
  info ""
  info "Removed $removed feature(s)."
fi
