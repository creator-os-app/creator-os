---
name: mindchuk-videos
description: MindChuk (private-number text-to-notes product, $55 one payment, TRYBE brand, contact Zach Willing) 4 native-look talking-head videos with his own phone screen recordings: forgetting loop, graveyard, saved reels, my system. Muse packets ie6xay/rbf3e4/e3qfwg/bt1par/l19swh/hiz645/pr8s6z. Use for MindChuk jobs.
---
# MindChuk videos (Dec 1)
Footage: Drive "UGC Uploads" (names: `MindChuk - V1..V4 talking head - ...`, `screen rec - thread reminder send`, `feed walkthrough take 1/2`). Deliver in chat; Tristen approves exact files; never contact the brand.

## Brand rules (packet #ie6xay)
$55 ONE payment, no subscription/free trial framing, no urgency/countdown, no invented credentials or features. NEVER write/say AI ("refund issue", zero tolerance) -- BUT Tristen (Dec 1) said his OWN notes/messages stay in on screen, including his "#reels study AI trends ..." notes in the thread and feed: `ALLOW_OWN_NOTES=True` in mcworks.py (flag it every time; `aidet.py` finds those notes by template matching, and the build guard can keep them out if the brand objects). Never show his number (+1 (217) 571-3385): crop the header chip (thread y<300 hidden; typing crop y>=410). Native look: his real room and voice, big word-by-word captions (white caps, yellow current word), audio loudnorm only (no highpass/cleanup).

## Screen-recording hazards (all handled by crops/windows in `SRC` and `V`)
- THREAD (28 s): app-switcher frames 1-3 s; typing + send 3.5-11 s; scroll 14-28 s; Instagram banners ~21 and ~24 at the top (cropped).
- FEED take 2: Courtney Amaya (salon client) iMessage banners at ~39-45 and ~56 overlap the #REELS filter; the banner's message text reaches y~225, so FEED crop starts at y=250 (190 was NOT enough). "No results found" (two tags) 31-38 s: skip. Good windows: feed scroll 11-18 s, #INSTAGRAM 26-30, #REELS 42-45, #BRAINSTORM 47.4-50, #GIFT 53.4-55.5.
- Take line-up per video is in `V` (phrase, offset, length, source, source start, speed); typing is sped 2.4-3x to fit the spoken line.

## Flags to raise
- V4 he says "two hundred seventy-FIVE thousand texts"; brand figure is 270,000 (checked with a spelled-out prompt): caption his words, flag, ask for a re-record.
- V1 reminder line is paraphrased ("Remind me to film that video in 30 minutes"), caption actual words. V1 hook "If you have ADHD..." (brand's own hook; health-term flag). V1 38.6 s vs 45-58 s target.
- He says "mind chuck" / "minechuck" / "Mindchuck": caption "MindChuk" (loader fixes).
- V3 "tap one tag" shows the #REELS filter whose notes contain "AI".

## Build
`scripts/mcworks.py <v1|v2|v3|v4>`; needs `mc/V1..V4.mp4`, `mc/THREAD.mp4`, `mc/FEED2.mp4`, `tx/mc_V*.json` (and `build/ai_*.json` from `aidet.py` for the guard).
