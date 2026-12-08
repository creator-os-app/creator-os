---
name: altrx-sermorelin-videos
description: altRx (TRYBE brand, sermorelin via licensed provider, $89/month if prescribed) UGC videos: V01 Recovery, V02 Sleep, V03 Pricing from Muse packet g1jfa5 + logo addendum tkv84k. Use for altRx / AltRx / sermorelin / peptide-provider jobs.
---
# altRx sermorelin videos (Nov 30)
Source: Muse packets #g1jfa5 + #tkv84k, Drive "01 Editing Queue" (id 10G3RLns9IcA4ylxzK6L3fPgOCw8AoogZ), files `altrx-V0x_*`. Brief rules also in `altrx.md` in Drive (AltRx folder 1i4jc_PhuSwInMNjYtSIz2xJ9psq7MOcI is empty). Deliver in chat; Tristen approves exact files; never contact the brand.

## Rules
- 9:16, 30-60 s, burned-in captions + on-screen hook text for the first ~2 s (Tristen likes 1.5-2 s). Hook text was meant to come from the packet section 05, which was NOT in this chat: I wrote hooks from his words (V01 "Who's actually prescribing it?", V02 "8 hours of sleep, still need coffee?", V03 "Forget the introductory price.").
- Price once per video, spoken AND on screen with "if prescribed": "$89/month, locked in for life, if prescribed". No other pricing.
- Captions spell "altRx" and "sermorelin" (Whisper writes Cermorellin/Cermorellone, "Alt -R -Act/-Eck/-X", "For scribed" = "If prescribed", "80 hours" = "Eight hours"; fixes in `load()`).
- Never say HGH/growth hormone; no body/weight/results claims or imagery; no injection footage; no before/after pictures; TRYBE10 is void (CYBER15 only, verbatim CTA, Nov 30 - Dec 5).
- Audio highpass 80 + loudnorm; source clips are full-range (yuvj420p): scale with in_range=pc:out_range=tv; SDR bt709.
- Logo: upper-right, fully inside the frame (Tristen: "toward the top corner but not in it completely"), ~100 px at 720 width, x margin 34, y 56. The real logo file was not available; the reference (`altrx-REFERENCE-logo-placement.mp4`) only shows it clipped (DARK wordmark on mint-blue gradient square, not white as the packet says), so `logo()` is a recreation. Replace with the real file when Tristen sends it.
- Tristen removed the "Paid partnership with altRx" top pill after seeing it; the brief says disclosure should be visible: flag it and suggest the post caption/TRYBE field.

## Takes chosen
V01 = V01_MAIN_T01 (only take); V02 = T02 (cleaner); V03 = T01 (T02 has long pauses; V03 was filmed in a car, not a living room). V01 alternate hooks H1-H3 are separate short clips (only on request).

## Build
`scripts/axworks.py <v01|v02|v03|h1|h2|h3>`; needs `ax/<NAME>.mp4` and `tx/ax_<NAME>.json`. Ending keeps >= 0.75 s tail + 0.15 s fade (see ugc-edit-toolkit lessons).

## GLP-1 batch (Dec 8, Muse packet be9q82 + logo addendum xah8or) — `scripts/ax2.py`
Six ~20 s talking takes (bad-influence, nostalgia, worth-every-penny, double-standard, the-leak, no-insurance), native 720x1280 HEVC full-range -> 1080x1920. Work dir /root/ax2 (src/, tx/ from tr2.py, out/). `python3 ax2.py all --logo logo.png`.
- REAL logo = Drive 01 `altrx-logo.jpg` (a 302x273 screenshot of the icon): crop (19,16,258,255), rounded-rect alpha mask (r 22.5%, 3 px inset to kill white corners) -> logo.png. Placed 150 px tall, 45 px from right, 30 px from top. Never use the old `logo()` recreation again.
- Hook card (2 s, white rounded, bold black Inter ExtraBold 84) at y=205 so it clears the logo (y 30-180). Captions House Premium (all caps, so AltRx shows as ALTRX). Whisper fixes in `fixwords`: Alt -R -X / UltaRx / MultiRx / Altarex / AltarX -> AltRx, "GOP one" -> GLP-1, "$1 ,000".
- Audio highpass 80 + two-pass loudnorm -14 (landed -14.2..-14.5). Tail >=0.75 s via tpad clone + 0.15 s fade. Finals are 24-31 MB: SendUserFile, he uploads to 02 by hand. Without --logo the script only makes out/prep-*.
