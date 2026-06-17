#!/usr/bin/env bash
set -euo pipefail

TOOLKIT_NAME="developer-context-toolkit"
TOOLKIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FEATURES_DIR="$TOOLKIT_ROOT/features"
CONFIG_DIR="$TOOLKIT_ROOT/config"
CONFIG_FILE="$CONFIG_DIR/config.json"
STATE_DIR="${HOME}/.local/share/${TOOLKIT_NAME}"
STATE_FILE="$STATE_DIR/installed-macos.txt"
SERVICES_DIR="${HOME}/Library/Services"

die() {
  printf '%s: %s\n' "$TOOLKIT_NAME" "$*" >&2
  exit 1
}

info() {
  printf '%s\n' "$*"
}

ensure_dir() {
  mkdir -p "$1"
}

json_get() {
  local file="$1"
  local key="$2"
  plutil -extract "$key" raw -o - "$file" 2>/dev/null || true
}

json_list() {
  local file="$1"
  local key="$2"
  osascript -l JavaScript "$TOOLKIT_ROOT/core/read_json_array.js" "$file" "$key" 2>/dev/null || true
}

feature_id() {
  json_get "$1/feature.json" "id"
}

feature_name() {
  json_get "$1/feature.json" "name"
}

feature_description() {
  json_get "$1/feature.json" "description"
}

feature_category() {
  json_get "$1/feature.json" "category"
}

feature_macos_service_name() {
  local value
  value="$(json_get "$1/feature.json" "macos.service_name")"
  [ -n "$value" ] || value="$(feature_name "$1")"
  printf '%s\n' "$value"
}

feature_macos_script() {
  json_get "$1/feature.json" "macos.script"
}

feature_windows_command() {
  json_get "$1/feature.json" "windows.command"
}

feature_windows_scope() {
  local value
  value="$(json_get "$1/feature.json" "windows.scope")"
  [ -n "$value" ] || value="DirectoryBackground"
  printf '%s\n' "$value"
}

discover_features() {
  find "$FEATURES_DIR" -mindepth 2 -maxdepth 2 -name feature.json -print |
    while IFS= read -r manifest; do
      dirname "$manifest"
    done |
    sort
}

feature_supports_platform() {
  local feature_dir="$1"
  local platform="$2"
  json_list "$feature_dir/feature.json" "platforms" | grep -Fqx "$platform"
}

dependency_available_macos() {
  local dependency="$1"

  case "$dependency" in
    app:*)
      [ -d "/Applications/${dependency#app:}.app" ] ||
        [ -d "$HOME/Applications/${dependency#app:}.app" ]
      ;;
    command:*)
      command -v "${dependency#command:}" >/dev/null 2>&1
      ;;
    *)
      return 0
      ;;
  esac
}

feature_available_macos() {
  local feature_dir="$1"
  local dependency

  feature_supports_platform "$feature_dir" "macos" || return 1
  while IFS= read -r dependency; do
    [ -n "$dependency" ] || continue
    dependency_available_macos "$dependency" || return 1
  done < <(json_list "$feature_dir/feature.json" "requires.macos")
  return 0
}

workflow_path_for_feature() {
  local service_name
  service_name="$(feature_macos_service_name "$1")"
  printf '%s/%s.workflow\n' "$SERVICES_DIR" "$service_name"
}

record_installed_feature() {
  local id="$1"
  ensure_dir "$STATE_DIR"
  touch "$STATE_FILE"
  if ! grep -Fqx "$id" "$STATE_FILE"; then
    printf '%s\n' "$id" >>"$STATE_FILE"
  fi
}

forget_installed_feature() {
  local id="$1"
  local tmp
  [ -f "$STATE_FILE" ] || return 0
  tmp="$(mktemp)"
  grep -Fvx "$id" "$STATE_FILE" >"$tmp" || true
  mv "$tmp" "$STATE_FILE"
}

is_installed_feature() {
  local id="$1"
  [ -f "$STATE_FILE" ] && grep -Fqx "$id" "$STATE_FILE"
}

confirm_overwrite() {
  local path="$1"
  local answer
  [ ! -e "$path" ] && return 0
  printf 'Already exists: %s\n' "$path"
  printf 'Overwrite? [y/N] '
  IFS= read -r answer
  case "$answer" in
    y|Y|yes|YES) return 0 ;;
    *) return 1 ;;
  esac
}

read_saved_selection() {
  local id="$1"
  [ -f "$CONFIG_FILE" ] || return 1
  [ "$(json_get "$CONFIG_FILE" "$id")" = "true" ]
}

save_selections() {
  local selected_ids feature_dir id selected first=1 selected_id
  selected_ids="$(printf '%s\n' "$@")"
  ensure_dir "$CONFIG_DIR"
  {
    printf '{\n'
    while IFS= read -r feature_dir; do
      id="$(feature_id "$feature_dir")"
      selected="false"
      while IFS= read -r selected_id; do
        [ -n "$selected_id" ] || continue
        if [ "$selected_id" = "$id" ]; then
          selected="true"
          break
        fi
      done <<EOF
$selected_ids
EOF
      if [ "$first" -eq 0 ]; then
        printf ',\n'
      fi
      first=0
      printf '  "%s": %s' "$id" "$selected"
    done < <(discover_features)
    printf '\n}\n'
  } >"$CONFIG_FILE"
}
