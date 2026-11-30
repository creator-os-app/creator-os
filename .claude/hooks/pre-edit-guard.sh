#!/bin/bash
# PreToolUse guard for Edit / Write / MultiEdit.
#  - DENY edits to real env files (.env, .env.local, ...). .env.example is allowed.
#  - ASK before changing an existing SQL migration (applied migrations must be append-only; add a new one instead).
set -uo pipefail
f="$(jq -r '.tool_input.file_path // empty' 2>/dev/null)"
[ -n "$f" ] || exit 0
base="$(basename "$f")"
emit() { jq -n --arg d "$1" --arg r "$2" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:$d,permissionDecisionReason:$r}}'; }
case "$base" in
  .env.example) exit 0 ;;
  .env|.env.*|*.env)
    emit deny "Blocked: $base may hold real secrets. Never write secrets to env files, git or chat (SECURITY_AND_OWNERSHIP.md). Edit .env.example for placeholders only." ; exit 0 ;;
esac
case "$f" in
  */supabase/migrations/*.sql|supabase/migrations/*.sql)
    if [ -e "$f" ]; then
      emit ask "This changes an existing migration. Once a migration has run anywhere it must stay as-is, so add a new migration instead. Confirm only if it has never been executed."
    fi ;;
esac
exit 0
