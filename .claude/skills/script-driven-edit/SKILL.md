---
name: script-driven-edit
description: The cekat-ads pipeline, ported: Tristen writes a script as a JSON file (lines, highlighted words, graphics "beats"), films the lines in any order with retakes, and the tool automatically picks the best take of every line, cuts pauses, and renders a finished 1080x1920 ad with word-timed captions, pop-up labels, demo/phone clips, logos and an end card (Remotion). Use when Tristen has a script to film, wants "the auto-edit", or asks to make an ad from raw takes + a script; also for writing teleprompter scripts.
---

# Script-driven edit (from cekat-ads)

Project folder: `.claude/skills/script-driven-edit/project/` (Remotion + Python). It was built for Cekat.AI ads and
also produced the original APOB scripts. Smoke-tested in a cloud session (3-line script on a real take -> 1080x1920 in ~30 s).

## Make an ad
1. **Script** in `project/scripts/<name>.json`. Copy `scripts/a_11pm.json` (Cekat) or `scripts/apob/1_reaction.json` (shows a custom `brand` block: logo, colours).
   Each line: `say` (exact spoken words), `highlight` (words shown big in the brand colour), `beats` (graphics tied to the line):
   `label` (pop-up pill with emoji), `channels`, `demo` (a clip/phone mockup: `src`, `from`, `rate`, `full` for full-screen), `logos`, `stat`, `end` (end card).
   Timing words: `at` / `until` = a word in the line, `"start"`, `"end"`, `"next"` (end of next line) or `"+2.5"` seconds.
2. **Film** vertically, one line after another. Retakes are fine; the best take of each line is chosen automatically (later takes win ties).
3. **Footage** into `project/footage/<name>/` (download from Drive, see ugc-edit-toolkit).
4. **Build** (first time in a session: `cd project && npm install`; needs `faster-whisper rapidfuzz numpy` and `HF_HUB_DISABLE_XET=1`):
   ```bash
   python3 tools/make_edl.py scripts/<name>.json footage/<name> out/<name>.props.json
   npm run render -- out/<name>.mp4 --props=out/<name>.props.json
   ```
   `make_edl.py` prints which take/second it used for every line: CHECK it before rendering. It normalises footage (HDR -> SDR), transcribes with word timings,
   fuzzy-matches each script line to the takes, cuts pauses > 0.4 s, and places the beats.
   Rendering uses the preinstalled Chromium (`/opt/pw-browsers/chromium`).
5. QC like any edit (frame sheets, captions read aloud, loudness) and deliver (see ugc-edit-toolkit/references/delivery.md).
   `tools/capture_demo.js` records the cekat.ai chat demo (needs cekat.ai allowed).

## Writing scripts for Tristen (standing rule)
Teleprompter style: show ONLY the words he says out loud. No brackets, stage directions, shot notes, emoji, timings or editing notes.
One spoken line per paragraph, blank line between lines, a plain heading per script ("SCRIPT 1"). Write brand names the way he should say them ("A-Pob AI").
Prep checklists (screen recordings a brief requires) go in a separate short list. Editing notes live in the JSON / an EDIT_NOTES file. See `project/scripts/apob/TELEPROMPTER.md` and `EDIT_NOTES.md` for the format and the APOB brief rules.

## When to use this vs the ffmpeg toolkit
- **This:** new ad from his own script and fresh takes; many retakes; graphics/labels/demos driven by the script; Remotion look.
- **ugc-edit-toolkit:** fixing or re-doing an existing finished video, matching a reference cut, patching exports (APOB blonde swap), brand-specific one-offs.

## Known limits
- Theme defaults to Cekat blue; other brands need a `brand` block (see APOB JSON) and their own logo in `public/brands/<brand>/` (the 111 MB of brand media from the original repo was not copied; it lives in the cekat-ads repo, tristenwhitney-dev/cekat-ads).
- The pipeline's own finished ads (`ads/`, 182 MB) were not copied either.
