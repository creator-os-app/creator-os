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
