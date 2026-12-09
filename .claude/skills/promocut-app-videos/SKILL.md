---
name: promocut-app-videos
description: PromoCut (AI video editor iOS app by Dipper LLC) creator videos: talking head + real phone screen recordings as cutaways + app-logo overlay + logo end card. Use for PromoCut briefs or any app-promo UGC that must show the mobile app on screen.
---

# PromoCut app videos

**Brief must-haves:** 9:16, 12-45 s (under 60), say "PromoCut" within the first 3-5 s, clear CTA ("Download PromoCut on the App Store / try it free today"), him on camera well lit, the **mobile app on screen (never desktop)**, an overlay of the app logo, point to the iOS app. Own words, not an ad read; bold hooks welcome (the "don't download PromoCut" reverse-psychology hooks were approved).

**Build:** `scripts/promocut.py <1|2|3> out.mp4` (configs in `CFG` at the bottom).
- Talking head full-frame with word-by-word captions (current word yellow).
- Phone screen recordings (720x1566) cropped to the app area and shown as a rounded card over a blurred, darkened copy of him; app logo (small, top-left) while the app is on screen; sped/trimmed to the spoken line (`seg(t0,t1,src,ss,se)` maps source seconds to timeline seconds).
- End card at the CTA line: "CUT" icon, "PromoCut", "Download on the App Store" button, "Try it free today"; dims the video underneath.
- Logo: `assets/promocut_logo_raw.png` (crop of the App Store icon; ask for the real file if available). No official Apple badge available.

**Footage notes:** Tristen's screen recordings (Ireland trip, Spain food market) show his camera roll including other people and a child: tell him and offer to swap or cover. Captions use Inter ExtraBold, not CapCut's font.

## Revisions from the brand (Megan Lee, Nov 30; Muse packet e2knt8) — `scripts/pcfix.py`
The "submitted" DR videos are identical to the builds from `promocut.py` (DR1 = config 1 "Seriously, don't download", DR2 = config 3 "Listen, whatever you do..."); rebuild natively from the old raw takes (pc/p1.mp4, p3.mp4, screen recordings s1/s2, tx/p*.json) instead of patching.
- DR2 comma fix: `caption_img` strips punctuation (`clean`); `pcfix.py dr2` keeps the comma on "do," so the caption reads "do, do not". Output promocut-dr2-editor-callout-rev2.mp4.
- DR1 pipeline speed-up: replaced the three app segments with picker (S1 6-20 s) -> prompt typing (22-33) -> creation/polaroid (34-51, ~4.5x) -> finished video (52-55.7, 1x), same 21.1 s total; face segments, words, captions and the App Store card timing untouched. Output promocut-dr1-the-copy-rev2.mp4.
Run from the work dir that holds pc/, tx/, build/logo_raw.png: `python3 pcfix.py <dr1|dr2> out.mp4`.

## Dec 8 revisions (Muse packet geit7e) — `scripts/pc3.py` + `scripts/pcjobs.py` (1080x1920 native builder, same look as promocut.py x1.5)
- Vacations rev2 (Amanda Varis notes: footage held too long, rough face/app cuts): voice = whole take continuous, picture-only cutaways alternating face/app every 1.5-3.3 s (no hold over 4.2 s, no shot under 1.4 s); end card pops on the spoken "Download" (RMS onset, Whisper was 0.25 s late) over a blurred dark app frame (no face at the end). `python3 -I pcjobs.py vac /root/pc2`.
- Recordings can be 480x1044 (same aspect as 720x1566): crop=480:980:0:64 for the card. Vacations recording map (s): Create home 0-3, picker grid 4-46, Idea prompt typing 53-60 (text complete ~60), Thinking/polaroids 64-80, finished video 96-122 (walk+cat 96-99, hotel 114, birthday cake 117-122).
- Logo from promocut-logo.jpg: crop (21,11,369,359) of the 387x395 jpg, rounded mask 0.225.
- Smallbiz Set A (14.2 MB) / Set B (12.1 MB) takes exceed the Drive connector cap: need <10 MB parts from Muse (stream copy) or Tristen's sign-in.

## Dec 8 packet continued: Memory Keeper + Busy Business Owner Set A/B (`scripts/pcjobs.py <mk|seta|setb> /root/pc2`)
- Memory Keeper (Thanksgiving) rev2: faces captioned, screen runs caption-free, picker -> typing -> creation -> finished family video (t4scr); card on the RMS onset of "Download" (27.02).
- Set A/B takes >10 MB: Muse posts <10 MB stream-copy parts; rejoin with concat FILTER (trim part1 at the keyframe join, part2 whole; identical join frame verified), then tr2.py.
- Set A/B overlay pool = hscr (haircut showcase recording, 112 s: picker 4-26, Idea typing 38-52, creation 56-78, finished video 80-110 with in-app captions, so cap False there). Picture-only cutaways, voice continuous, App Store card on the "Download" onset (A 25.58, B 23.52). Set B: PromoCut lands ~8 s, accepted, not re-timed. Set A says PromoCut at ~5.2 s.

## Home videos (Dec 8, Muse packet nl3lw6): `scripts/pc4.py` + `pcjobs4.py <one-sentence|confession> <WORKDIR>`
Face take (voice continuous, picture-only cutaways to the screen recording as a rounded card over the blurred face, logo top-left) -> FINISHED app export plays full-bleed with its OWN sound (bear-logo outro trimmed) -> closing "Download..." line as VO over the App Store card (no face), card pops on the RMS onset of "Download". House Premium captions on face segments only (blank_wins for cutaways/export/card); white hook card top, 3 s, Noto emoji. Voice = highpass 80 + two-pass -14; export sound separately matched to -14.
- Screen recordings arrive as 3-8 numbered parts, lossless: `ffmpeg -f concat -safe 0 -c:v copy -an` (durations sum exactly). Ireland recording has NO keystroke typing (the sentence is pasted at ~24.9 s); Spain recording types it live.
- GOTCHA: packet file names were swapped vs content: `promocut-ireland-export.mp4` = SPAIN video, `promocut-ireland-export-b.mp4` = IRELAND video. Always contact-sheet the exports and match each to its recording's prompt/polaroids (Ireland prompt "Make me a video, cut out all my ums..." -> church/owl video).
- Spain recording: skip 3-4 s (altRx icon in Photos), Create-home flash ~17.8-18.2 between picker and Media, and the "Video assembled" idle stretch (banners). Export tails: Spain export content ends 31.0 (black 31.9), Ireland export content ends ~32.7 (black 33.2).
- Result length 48-56 s (full export plays), over the brief's 45 s target; voice cut points (20.56/20.66 and 14.32/14.35) sit in real gaps.
- **Tristen's verdict on the first cut ("way too long"): do NOT insert the export or play it with its own sound.** Use `pcjobs4.py <job> <WORKDIR> short` (pc4.build_inline): his voice is the whole timeline (22.98 s / 16.6 s + 0.75 s tail), the export plays MUTED as picture only under the end of his narration, card on the "Download" onset (20.69 / 14.38), ending on his closing line. Output names `promocut-<job>-v2.mp4`.
