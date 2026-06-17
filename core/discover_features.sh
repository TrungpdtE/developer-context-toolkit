#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/utils.sh"

platform="${1:-macos}"

discover_features | while IFS= read -r feature_dir; do
  if [ "$platform" = "macos" ] && feature_available_macos "$feature_dir"; then
    printf '%s\t%s\t%s\n' "$(feature_category "$feature_dir")" "$(feature_name "$feature_dir")" "$feature_dir"
  elif [ "$platform" != "macos" ] && feature_supports_platform "$feature_dir" "$platform"; then
    printf '%s\t%s\t%s\n' "$(feature_category "$feature_dir")" "$(feature_name "$feature_dir")" "$feature_dir"
  fi
done | sort -f | cut -f3-
