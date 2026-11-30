---
name: abstract-chimp-fission
description: Abstract Chimp (barefoot shoes, the Fission.01) UGC videos on TRYBE: Script 1 with swappable hooks and the fast direct-response Script 2, v1 (his footage) and v2 (website product B-roll), brand-name caption fixes, the pull-copy download route. Use for Abstract Chimp, Fission, barefoot shoe videos, or Muse packet tmoq15.
---

# Abstract Chimp, Fission variation (Muse packet tmoq15, Nov 30 2026)

**Terms:** TRYBE, 15% of GMV, deadline Dec 6 2026. Tristen approves exact files before Muse submits. Do not upload or message the brand.
**Rules:** captions spell **"Abstract Chimp"** and **"Fission"** (Whisper hears "Abstract Gym" / "abstract to gym"); NO medical claims (comfort and his experience only); clean audio (highpass 80 + loudnorm, no denoise); no copyrighted music; 9:16; hook within 2-3 s; "natural light, talking to camera" (Larsen).
**Drive:** folder "01 Editing Queue" id `10G3RLns9IcA4ylxzK6L3fPgOCw8AoogZ`; takes `abstract-chimp-1130-take-N.mp4`. Link downloads FAIL (Drive sign-in page): use the connector `download_file_content` (files save under the session's tool-results folder; copy and rename them). Takes: 1,3,5,8 = Script 1 full; 6 = hook "skeptic" ("I thought barefoot shoes were a total gimmick..."); 7 = hook "side-by-side" ("See how this one squeezes your toes together? These suck. These let your feet actually be feet."); 4 = hook "prison" ("Regular shoes are a prison for your feet..."); 2 = Script 2 (only take).

## What was built (`scripts/abstractchimp.py <name> <v1|v2>`)
Names: `s1-hookA-skeptic`, `s1-hookB-sidebyside`, `s1-hookC-prison`, `s2-direct`. Work dir needs `ac/t1..t8.mp4`, `tx/ac_t*.json` (word timings via `tr.py`), and for v2 `site/media/*`.
- **Script 1 body = take 3** (cleanest delivery; takes 1/5 garble lines, take 8 trails off). Hook segment + body, pauses > 0.30 s cut (`tighten`), 12 ms audio fades at every cut, captions via `promocut.py`.
- **Script 2 = take 2**, cut tight: removed sentences #2, #4, #13, #15 of take 2 (`drop = {2, 4, 13, 15}` in `plan`: "I have clients who swear by barefoot shoes...", "I'm sorry, but they do", "These were built just right", "Every single shift"), punch-in zoom on alternate sentences to hide jump cuts. ~38-41 s (Script 2 38.4 s, hook variants 41.7 / 41.1 s after the cut-off fix).
- Fixes in captions: brand/shoe names, "than your feet" -> "then your feet", hook 6 "it worked" -> "I worked", "game change" -> "game changer".
- **v1** = his footage only. **v2** = + website B-roll full-screen, only where it matches the words and NEVER over his own demos (shoe-in-hand windows, `demo` map in `plan`: take 3 shoe demos at 6.0-17.5 s, take 2 at 21.5-36.0 s). **FINAL v2 = shoe COLOUR PHOTOS ONLY (black/cream/white from the Shopify feed), no exercise footage**: Tristen said "i like v2 but lets just show the different colors of shoes and not the random guy doing exercises". Shots: 4 colour photos cycling over "all day every day ... walking my dog" (S1), black/cream/white over "your feet are gonna notice" (S1) and "only $85" (S2), black over "Fission from Abstract Chimp" (S2), white/cream/black over "game changer" (S2). Prices never shown. The brand product video is NOT used (preference: colour photos, not exercise footage).
- Ranking given to Tristen: 1 Script 1 + prison hook (names the brand by ~5 s), 2 Script 2 direct, 3 Script 1 + skeptic hook; side-by-side hook last ("These suck" is ambiguous).

## Website B-roll how-to
abstractchimp.com blocks plain curl (bot check, 403) but loads in the preinstalled Playwright Chromium with a mobile user-agent. Needs `abstractchimp.com`, `www.abstractchimp.com`, `cdn.shopify.com` allowed (added to the cekat-ads environment). Shopify product feed: in the page run `fetch('/products/the-fission-bagheera.js')` (also `-sandman`, `-coco-leaf`) -> `media[]` gives 1000-2048 px photos and a product video (`cdn.shopify.com/videos/.../HD-1080p...mp4`, 25 s, 606x1080; first 2 s has someone with burned-in text, other people appear: Muse should confirm brand-site footage is OK for TRYBE). Black Friday $68 banner and a 20%-off description exist: keep prices off screen.

## Bug fixed (Nov 30): repeated word at cut joins
Script 2 cut each kept sentence separately with head/tail padding, so two sentences with no pause between them overlapped by up to 0.17 s and replayed the end of the first ("flat" said twice, a stutter). `build_base` now moves any overlapping join to the midpoint. ALWAYS check consecutive segments for overlapping source ranges and transcribe the OUTPUT audio for adjacent repeated words after cutting per sentence.

## Lessons
- Brand named by second 5 only in the prison hook; skeptic/side-by-side say it ~11 s in (packet set no deadline, flag it).
- Script 1 take 3 starts with him stepping into his seat (speech starts at 0.0 s, cannot trim).
- Files are 29-37 MB: not uploadable to Drive from a session; send in chat.


## Cut-off lesson
Whisper word ends come early (the "five" of "$85" was clipped). `tighten` keeps head 0.12 s / tail 0.28 s around each cut, bounded by neighbouring words, and joins that overlap are moved to the midpoint. Check the output transcript for cut words and repeated words.
