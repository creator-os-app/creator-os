#!/bin/bash
# PostToolUse: after Claude edits a TypeScript file in the app, run `tsc --noEmit`.
# Silent when clean. On errors, prints them to stderr and exits 2 so Claude sees and fixes them.
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}"
f="$(jq -r '.tool_input.file_path // empty' 2>/dev/null)"
case "$f" in
  *.ts|*.tsx|*.mts|*.cts) ;;
  *) exit 0 ;;
esac
[ -x node_modules/.bin/tsc ] || exit 0   # dependencies not installed yet: do nothing
out="$(timeout 90 node_modules/.bin/tsc --noEmit 2>&1)"; rc=$?
if [ $rc -ne 0 ]; then
  { echo "TypeScript errors after editing $f:"; echo "$out" | head -40; } >&2
  exit 2
fi
exit 0
