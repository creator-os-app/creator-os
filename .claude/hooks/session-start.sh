#!/bin/bash
# Installs the reviewed Claude Code skills listed in .claude/skills.lock into ~/.claude/skills.
# Cloud sessions only. Idempotent: a skill is skipped when its pinned SHA is already installed.
set -uo pipefail
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0

LOCK="${CLAUDE_PROJECT_DIR:-.}/.claude/skills.lock"
DEST="$HOME/.claude/skills"
PINS="$DEST/.pins"
mkdir -p "$DEST" "$PINS"
fail=0

while read -r name repo sha mode; do
  case "$name" in ''|\#*) continue ;; esac
  if [ "$(cat "$PINS/$name" 2>/dev/null)" = "$sha" ]; then continue; fi
  tmp="$(mktemp -d)"
  if GIT_LFS_SKIP_SMUDGE=1 git -C "$tmp" init -q \
     && git -C "$tmp" remote add origin "https://github.com/$repo" \
     && GIT_LFS_SKIP_SMUDGE=1 git -C "$tmp" fetch -q --depth 1 origin "$sha" \
     && GIT_LFS_SKIP_SMUDGE=1 git -C "$tmp" checkout -q FETCH_HEAD \
     && [ "$(git -C "$tmp" rev-parse HEAD)" = "$sha" ]; then
    rm -rf "$tmp/.git"
    if [ "$mode" = "whole" ]; then
      rm -rf "${DEST:?}/$name"; cp -r "$tmp" "$DEST/$name"
    else
      for d in "$tmp"/skills/*/; do [ -f "$d/SKILL.md" ] && { rm -rf "${DEST:?}/$(basename "$d")"; cp -r "$d" "$DEST/$(basename "$d")"; }; done
    fi
    echo "$sha" > "$PINS/$name"
    echo "skill installed: $name"
  else
    echo "WARNING: could not install skill $name ($repo @ ${sha:0:7}); will retry next session" >&2
    fail=1
  fi
  rm -rf "$tmp"
done < "$LOCK"

# Python packages the editing scripts need (faster-whisper for word-timed transcripts, Pillow + numpy for frames)
if ! python3 -c 'import faster_whisper, PIL, numpy, rapidfuzz' 2>/dev/null; then
  python3 -m pip install -q faster-whisper pillow numpy rapidfuzz >/dev/null 2>&1 && echo "installed faster-whisper, pillow, numpy" || { echo "WARNING: python packages install failed (transcription/captions will not run)" >&2; fail=1; }
fi
# Script-driven edit project (Remotion): install node packages only when its package files changed
cd "${CLAUDE_PROJECT_DIR:-.}/.claude/skills/script-driven-edit/project" 2>/dev/null && {
  h=node_modules/.session-start.sha256
  if ! sha256sum --check --status "$h" 2>/dev/null; then
    rm -f "$h"
    if npm install --no-audit --no-fund --loglevel=error >/dev/null 2>&1; then sha256sum package.json package-lock.json > "$h" || rm -f "$h"; echo "script-driven-edit packages installed"; else echo "WARNING: npm install failed for script-driven-edit" >&2; fi
  fi
}
cd "${CLAUDE_PROJECT_DIR:-.}"
# The transcription model downloads from huggingface.co; the xet backend is blocked by the proxy
[ -n "${CLAUDE_ENV_FILE:-}" ] && ! grep -q HF_HUB_DISABLE_XET "$CLAUDE_ENV_FILE" 2>/dev/null && echo 'export HF_HUB_DISABLE_XET=1' >> "$CLAUDE_ENV_FILE"

# yt-dlp: command-line downloader for video/audio links (pinned)
if ! python3 -c 'import importlib.metadata as m,sys; sys.exit(0 if m.version("yt-dlp")=="2026.11.23" else 1)' 2>/dev/null; then
  python3 -m pip install -q "yt-dlp==2026.11.23" >/dev/null 2>&1 && echo "installed yt-dlp 2026.11.23" || { echo "WARNING: yt-dlp install failed" >&2; fail=1; }
fi
exit 0
