---
name: humecare-brand-fixes
description: HumeCare / HumeCare+ (GLP-1 program, TRYBE brand) videos: the HumeCare+ name-fix rebuild of the "when are you done" video, the brand's brief rules and monthly cap, and how to rebuild a finished video natively from its raw take. Use for HumeCare, HumeCare+, "3 things", "when are you done", "wrong tissue", or any "rebuild this finished video with a corrected on-screen name" job.
---

# HumeCare / HumeCare+

## Brief (humecare.md in Drive, pulled Nov 27 2026)
$50 per approved submission. **Max 3 videos/month for Tristen (Elie Dibs, Nov 27: newest rule; the Notion brief's 5/month is superseded)**: confirm before a 4th. 30-60 s, vertical, TRYBE only, filmed WITHOUT product; talk as someone on a GLP-1 / who researched it. Say the brand by second 5. One angle per video, mention 2+ key points (doctor / scanner / formula / exit plan). Never word-for-word inspo hooks ("3 reasons why you will hate HumeCare" is retired). Third person for the scanner ("they send you a scanner"), never "my scanner". No explicit CTA. Reviews within 24 h, weekdays.
Drive: brief note `humecare.md` (id 1mQCc1STbRkVqWU73-vHF7-b66c4y2gzy); raw takes folder "HumeCare" (id 13tUxFOP5rV7hGMF58A0ZlxE7PS28lZWS, 14 hash-named takes + `humecare-v3-pick-compressed.mp4`); earlier finals in 02 - Needs Review: `humecare-whendone-v1-review` (1oNtQHHX2smuHpqfItOMnJ3nzKFrHAuvC), `humecare-3things-v1-review` (1nMWkD2yCJQ1CjqFkIJN8giv4vvJMI0TE), `humecare-wrongtissue-v1-review` (1Dl9p644OaJ04E7LS90ICdda4Dqi-S61r).
Gotcha: those finals are NOT link-downloadable (Drive returns a sign-in page): use the Drive connector `download_file_content` (it saves the file to disk).

## Job: name fix to "HumeCare+" (Muse packet qv3y7a + update ab0hj8, Nov 30 2026)
Rebuild the finals with HumeCare+ in ALL on-screen text (title card, badges, word captions), native caption rebuild (no patched overlays), everything else identical; deliver to Tristen in chat; Muse resubmits (pulled the 2 pending TRYBE submissions, accepting the cap risk).
Only "when are you done" was needed (Tristen: "we only need to fix one video"). `3things` and `wrongtissue` were NOT rebuilt.

**How it was done** (`scripts/humecare_plus.py`, run from a work dir with `hc/raw05.mp4` + `tx/hc_raw05.json`):
1. Transcribe the final and all raw takes; match by word similarity AND audio-envelope cross-correlation -> the final = raw take 5 (Drive title dfb6b35d...mp4, id 1LQl203Dd4NkjuWVtFpu7p418AYN1XLXJ), raw time = final + 3.70 before the cut, + 4.39 after; one jump cut at 11.27 s (found by frame-difference). No zoom: same framing, scaled to 1080x1920.
2. Measure the overlays on the final at full resolution: title card white rounded box x110-889, y140-340 (radius ~30), text Inter ExtraBold ~49 px, subtitle SemiBold ~33 px gray, centred on the CARD centre x=499.5 (not the frame centre); badges = near-black pills, 96 px high, Inter ExtraBold ~49 px, +80 px padding, at y 140-235, with a 4-frame pop-in. Timings: title 0-3.1; badges 12.70-13.83 HumeCare+, 14.10-16.17 "A doctor builds your dose", 16.77-20.67 "Fat vs. muscle, not just a number", 21.33-25.73 "A plan to get you off it", 27.17-30.5 "An actual finish line".
3. Captions: caps, white, thick black outline, centred ~x540 y~1330, 1-3 words progressive, newest word fades gray->white. Fix Whisper ("GOP one" -> GLP-1; brand -> HumeCare+).
4. Audio loudnorm to match the original (-15.1 LUFS; use I=-13.9 in one-pass to land at ~-15.3). Keep file < 10 MB (crf 21, maxrate 2200k) so it can be uploaded to Drive.
5. QC: side-by-side frames vs the original at 6 moments, title centred, brightness-step scan, loudness, caption text printed.

**Result:** Tristen said the text overlays "look perfect". He re-cut the dead space himself and sent that to Muse as the revision.

## Lessons from this job
- **Cut dead space.** The original (and my rebuild, which copied it) opened with ~0.76 s before the first word, plus pauses. Tristen trimmed it by hand. On any rebuild or new edit: start the video within ~0.1-0.15 s before the first word and cut pauses > 0.4 s unless a reference/brief says otherwise (`style_card.py` reports first-cut time and shot lengths). Ask only if the original timing must be kept identical.
- The spoken audio still says "HumeCare" (not changeable): say so when the brand name is on-screen only.
- Whisper hears "HumeCare" as "human care" in some takes: fix from the brief.
- Muse can be asked to confirm the exact filename; none was specified (`humecare-whendone-plus-review.mp4` was used).

## December batch (Dec 2, Muse packet rld42q): 3 new angles, `scripts/hcworks.py <v1|v2|v3> take.mp4 outname`
Takes in Drive "HumeCare" folder: `humecare-dec-v1-mom-glp1-take.mp4` (primary; `-alt` only if audio problem), `v2-paying-too-much`, `v3-food-noise`. Deliverables humecare-dec-v1-mom.mp4, humecare-dec-v2-paying.mp4, humecare-dec-v3-food-noise.mp4. Clean Minimal captions (sentence case, white, soft shadow, phrase pops in, no highlight), no title/music/product, loudnorm. Brand TEXT must read "HumeCare+" every time (native in the captions, spoken stays HumeCare). Whisper hears the name as Hume Care / Human care / Cume care: merged in `clean_words`. "500" -> "$500", "24 seven" -> "24/7" (flag the price). Packet had no script text: caption his actual words.
Flags raised: V2 says "$500 a month forever" and compares to "Med Spa runaround"; V3 says "This gives you a scanner..." / "I can see exactly what I'm losing" (brief: third person only, never "my scanner"); brief cap 3 videos/month (Elie Dibs, Nov 27) vs Nov batch count.
