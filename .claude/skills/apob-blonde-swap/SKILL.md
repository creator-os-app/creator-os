---
name: apob-blonde-swap
description: Redo the APOB AI (apob.ai) UGC reels so the brunette AI character ("Mia") and any face-swap character are replaced by the company's blonde character, keeping Tristen's talking head, captions, stickers and timing. Use when asked to redo APOB videos, swap the AI character, or fix APOB transitions.
---

# APOB: brunette -> blonde character

**Why:** APOB (a company brand platform) asked for every reel to be redone with their blonde example character. The company's examples were 5 videos + 17 stills on a Notion page ("Blonde"); they are not in this repo (download them again from the Notion link Tristen gives you; see toolkit workflow).

**Rules:** blonde only, no brunette frame anywhere (including 1-frame transition flashes), no blue-haired face-swap character, everything else unchanged. The name "Mia" in the app UI/prompt stays.

**Source:** original exports (apob1-6, 720x1280) plus raw takes and screen recordings in Drive "UGC Uploads" (`APOB - ...`). The exports are flattened (captions, stickers, PiP baked in), so the approach is *patching*, not rebuilding:
- `scripts/engine.py` + `run_v1/2/3/5/6.py` (per-video configs with timestamps): replace each brunette full-screen clip and phone-result with a blonde example clip; rebuild the PiP (Tristen's box) with the old caption erased (`pipclean.py`); rebuild the caption in the original style; key the PiP grow/shrink transitions onto the blonde clip (`find_growth`, `make_growth`, `find_shrink`); template-track and swap tiny avatar thumbnails and the big blue-haired card in the phone UI (`avatar_seq`, `trk_lib.py`).
- Each config lists: avatar swap windows, full-screen clips (with `growth`/`shrink` search windows and sticker times), and phone-result clips.
- apob4 (video face-swap demo of his own face) was never changed: ask what the company wants.

**Checks:** per-frame sheets of EVERY transition (start and end of each cutaway, the PiP grow/shrink), a brightness-jump scan, then read the captions. Final files were `apob{1,2,3,5,6}_blonde.mp4`.
**Known imperfections:** avatar thumbnails are pasted crops, not real APOB UI; apob2's phone screens show blonde clips instead of the app UI.
