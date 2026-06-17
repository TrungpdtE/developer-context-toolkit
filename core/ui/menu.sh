#!/usr/bin/env bash
set -euo pipefail

all_selected() {
  local selected
  for selected in "${SELECTED[@]}"; do
    [ "$selected" = "1" ] || return 1
  done
  return 0
}

toggle_all() {
  local value="1"
  if all_selected; then
    value="0"
  fi
  for i in "${!SELECTED[@]}"; do
    SELECTED[$i]="$value"
  done
}

toggle_cursor() {
  local index="$CURSOR"
  if [ "$index" -eq "${#FEATURE_DIRS[@]}" ]; then
    toggle_all
    return 0
  fi
  if [ "${SELECTED[$index]}" = "1" ]; then
    SELECTED[$index]="0"
  else
    SELECTED[$index]="1"
  fi
}

move_down() {
  if [ "$CURSOR" -lt "${#FEATURE_DIRS[@]}" ]; then
    CURSOR=$((CURSOR + 1))
  fi
}

move_up() {
  if [ "$CURSOR" -gt 0 ]; then
    CURSOR=$((CURSOR - 1))
  fi
}

draw_menu() {
  local index=0 marker pointer category last_category=""
  clear 2>/dev/null || true
  cat <<EOF
===================================
Developer Context Toolkit
===================================

Detected Platform
${PLATFORM_LABEL}

Available Features

EOF

  for feature_dir in "${FEATURE_DIRS[@]}"; do
    category="$(feature_category "$feature_dir")"
    if [ "$category" != "$last_category" ]; then
      printf '%s\n' "$category"
      last_category="$category"
    fi
    [ "$index" -eq "$CURSOR" ] && pointer=">" || pointer=" "
    [ "${SELECTED[$index]}" = "1" ] && marker="x" || marker=" "
    printf '%s [%s] %s\n' "$pointer" "$marker" "$(feature_name "$feature_dir")"
    index=$((index + 1))
  done

  [ "$CURSOR" -eq "${#FEATURE_DIRS[@]}" ] && pointer=">" || pointer=" "
  all_selected && marker="x" || marker=" "
  printf '%s [%s] %s\n' "$pointer" "$marker" "$ALL_LABEL"
  cat <<'EOF'

Up/Down or j/k = Move
Space = Select
a = Select/Deselect All
Enter = Confirm
q = Quit
EOF
}

run_menu() {
  CURSOR=0
  while true; do
    draw_menu
    IFS= read -rsn1 key || key=""
    case "$key" in
      "")
        return 0
        ;;
      q|Q)
        exit 0
        ;;
      " ")
        toggle_cursor
        ;;
      a|A)
        toggle_all
        ;;
      j)
        move_down
        ;;
      k)
        move_up
        ;;
      $'\033')
        IFS= read -rsn2 rest || rest=""
        case "$rest" in
          "[A") move_up ;;
          "[B") move_down ;;
        esac
        ;;
    esac
  done
}
