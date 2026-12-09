---
name: autoreel-videos
description: AutoReel (AI listing-video tool for real estate, TRYBE brand, $40 per approved video + 8% ad spend) Winner 1 remake "I didn't film this... AI did." from Muse packet hlijqy + Drive claude-packet-2026-12-09-autoreel-winner1.md. Use for AutoReel jobs.
---
# AutoReel Winner 1 ("I didn't film this")
- Sources (Muse split HEVC parts): autoreel-take2 parts 0-4 (main), take3 (spare, not needed), house11-vertical part0+1, step1 part0+1, step2, step3. Join with `ugc-edit-toolkit/scripts/joinparts.py` (never `-c copy`).
- Build: `scripts/ar1.py out.mp4` from a work dir with src/{t2,house,step1,step2,step3}.mp4 and tx/t2.json (tr2.py). Cut list `P` is in S (take) seconds.
- Brand style overrides house style: white label hook "I DIDN'T FILM THIS" (black bold text, word drop, no outline/shadow), clean white-on-black-pill captions max 3 words, "AutoReel" spelled that way, voice-only audio (no music available), 30.9 s.
- Take 2 has ~4.3 s of room tone before the first word (real onset 4.5 s); whisper times are +-0.3 s off (late on the CTA), so ar1.py shifts per line. Whisper writes "listening" for "listing" and drops punctuation at line breaks (forced caption breaks in `BRK`).
- Flags: audio-only judged from loudness/frames; step1 sped ~2.3x to land on "uploaded the listing photos"; "$10 a video" / "free" claims are Take 2's own words (QC'd by Muse).
- Deliver `autoreel-winner1-v1.mp4` (31 MB, over the 10 MB Drive cap) with SendUserFile; Tristen drops it in 02 Needs Review by hand.
