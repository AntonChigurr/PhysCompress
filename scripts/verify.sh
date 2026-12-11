#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
log="$1"
shift
lake build 2>&1 | tee "$log"
python3 scripts/audit.py "$log" "$@"
