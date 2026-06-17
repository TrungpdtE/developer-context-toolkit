#!/usr/bin/env bash
set -euo pipefail
feature_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
"$feature_dir/../../core/installer.sh" uninstall "$feature_dir"
