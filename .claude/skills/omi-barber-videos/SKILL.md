---
name: omi-barber-videos
description: Omi (AI pendant, TRYBE brand, contact Nik Shevchenko) barber UGC videos: V1 revision, Barber Chair, The Barber, 30 Ideas from Muse packet f295vc + style addendum neixkm. Use for Omi / Omi Pro / pendant / barber-chair-dictation jobs.
---
# Omi barber videos (Nov 30)
Source: Muse packet #f295vc and addendum #neixkm; Drive folder "Omi" (id 1kY--B7up59JlEAYiDqS54yieY3edYvpP). Deliver in chat; Tristen approves exact files; Muse QCs and uploads. Final names: omi-v1-redo-final.mp4, omi-v2-chair-final.mp4, omi-v3-barber-final.mp4, omi-v4-30ideas-final.mp4.

## Style (the addendum REPLACED the packet's wrong "no captions" line; read Crosswalk for addenda before answering style questions)
Copy `omi-v1-style-reference.mp4` (a TRYBE screen recording of the original V1; style only, never footage):
- Bold white ALL-CAPS captions, black outline, 1-3 words per chunk, centered at y~830 of 1280, running over the app footage too.
- White rounded hook banner top-left for ~3.5 s, two lines (bold + smaller). Hooks: V1 "Barbers hear everything / and forget half of it", Chair "30 ideas a day / and I lose most of them", Barber "Your barber forgets / half of what you tell him", 30 Ideas "I get 30 ideas a day / I used to lose every one".
- Black pill at top center: "This is Omi" on the intro line; "Press once to capture" on the press line (not on Barber Chair).
- App screen recording (`omi-v1-app-screen-recording.mp4`, 720x1566: crop y from 70, 720x1280) full-screen under the summary/takeaways/app lines, then back to his face. No music, 9:16, highpass 80 + loudnorm.

## Content rules
Keep every spoken word and every "This is Omi" line; V1 redo ends "I'll leave the link below" (Nik's two fixes: "with Omi Pro", no omi.me). V3 uses take 1 (take 2 ends "so links below"). V2 cuts to `omi-barber-chair-take.mp4` (speech from ~14.6 s to 25.7 s) at "Now I just say it out loud". Transcript fixes: merge "-dos"/"-shift" and "omi" + ".me" tokens. Chair dictation: the small.en default garbled it; beam_size=5 gave "Hey Omi, I'm running out of the salon right now and I'm only going to remind myself that my wife's birthday is in the next four days..." (stored by hand; moderate confidence; check with Tristen).
The app screen shows his real notes ("Hair Appointment and Gaming", "Punky's Heartworm Shots"): flag it.

## Gotchas
- `hi` cut for a talking part must be >= the last kept word's whisper END time, or its last word is dropped ("out loud" lost "loud" once).
- Packet said 4 videos; Tristen said 3 total (one a revision): ask which to drop (V2 and V4 open almost the same).

## Build
`scripts/omworks.py <v1|v2|v3|v4>`; needs `om/<NAME>.mp4` (V1, V2, V3a, V4, CHAIR, APP1) and `tx/om_<NAME>.json` word timings.
