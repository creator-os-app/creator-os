---
name: public-locomotion-spec-videos
description: Public Locomotion (Arc zip-on barefoot shoe) spec videos for brand contact Michael Byrne: two talking-head spec reads (Zipper, Hour Six) plus three B-roll builds from Muse packet o28il8 + addendum ctwinn. Use for Public Locomotion / Arc / OnMyFeetAllDay jobs.
---
# Public Locomotion spec videos (Nov 30)
Source: Muse packets #o28il8 and addendum #ctwinn, Drive "01 Editing Queue" (id 10G3RLns9IcA4ylxzK6L3fPgOCw8AoogZ). Spec videos go to brand contact Michael Byrne, NOT TRYBE. Never contact the brand; Tristen approves exact files.

## Rules (from the packet, confirmed by Tristen)
- NO pricing anywhere (spoken or on screen). `OnMyFeetAllDay-OFFER-V1.mp4` is banned (never download). One clip (named CLOSE2 in my local naming) says "The ARC is $220 per pair": excluded.
- Arc shoes only, no medical claims. Captions spell "Public Locomotion" and "Arc" exactly (Whisper hears "Ark"/"arc") and match what he said ("Links below" stays).
- Audio `highpass=80, loudnorm I=-16`, SDR bt709, 1080x1920. Tight cut, every word kept. B-roll full screen under his voice, matching the words; his in-read shoe demo stays where it lands. End on "Public Locomotion. The Arc."
- Filenames: `public-locomotion-zipper-v1-review.mp4`, `public-locomotion-hoursix-v1-review.mp4`; others `-on-in-seconds-`, `-12mm-`, `-tap-out-`.

## Gotchas
- File names are scrambled vs contents. Identify clips by transcript/frames (local names SPEC_Zipper, SPEC_HourSix, BODY1-4, SHOOK2/3, CLOSE1-4, FLEX1/2, VHOOK1, MAT, BC*, BCF*, SC*, SF*, HSC*, HOMEFEET).
- Drive link downloads return a sign-in page; use the Drive connector `download_file_content`.
- B-roll is 60 fps: `fps=30`. Shop-floor clips show the client's face at their start/end: use the feet-only middle (about 1.5-7 s). BC* wide shots show a client's head.
- "steel" in one body clip is "still". FLEX2 "The Ark" is "Arc". The close clip (named SHOOK3) is a slow drawn-out "Public... Locomotion, The Arc".
- ENDING CUT-OFF (Tristen caught it): Whisper ends drawn-out last words early. Keep >= 0.75 s after the last word (bounded by the clip) and a 0.15 s fade; the two spec reads end right at "Arc." in the source, so check the last second by hand.

## Build
`scripts/plworks.py <zipper|hoursix|inseconds|twelvemm|tapout>`: per-clip `tighten`, concat, loudnorm, B-roll windows by phrase (`cues` in `V`), captions via promocut. Needs `pl/<NAME>.mp4` and `tx/pl_<NAME>.json` word timings. Verify with frame sheets + re-transcribe the output.
