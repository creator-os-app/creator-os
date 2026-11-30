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

# App dependencies (Next.js app). Runs only when package.json / package-lock.json / this script changed
# since the last successful install. The hash file lives in node_modules, so it disappears with the packages.
cd "${CLAUDE_PROJECT_DIR:-.}"
hashes=node_modules/.session-start.sha256
if ! sha256sum --check --status "$hashes" 2>/dev/null; then
  rm -f "$hashes"
  if npm install --no-audit --no-fund --loglevel=error; then
    sha256sum .claude/hooks/session-start.sh package.json package-lock.json > "$hashes" || rm -f "$hashes"
    echo "app dependencies installed"
  else
    echo "WARNING: npm install failed; typecheck and build will not work until it is fixed" >&2
  fi
fi

# yt-dlp: command-line downloader for video/audio links (pinned)
if ! python3 -c 'import importlib.metadata as m,sys; sys.exit(0 if m.version("yt-dlp")=="2026.11.23" else 1)' 2>/dev/null; then
  python3 -m pip install -q "yt-dlp==2026.11.23" >/dev/null 2>&1 && echo "installed yt-dlp 2026.11.23" || { echo "WARNING: yt-dlp install failed" >&2; fail=1; }
fi
exit 0
