#!/bin/bash
# Usage: bash setup_workdir.sh [dir]   Creates a work dir the scripts expect and copies scripts + assets into it.
set -euo pipefail
W="${1:-$HOME/ugc-work}"; S="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$W"/{frames,build,out,tx,kp,ph}
cp "$S"/scripts/*.py "$S"/scripts/*.js "$W"/ 2>/dev/null || true
cp "$S/assets/promocut_logo_raw.png" "$W/build/logo_raw.png"
echo "work dir ready: $W   (run scripts from there; python3 -I script.py ...)"
