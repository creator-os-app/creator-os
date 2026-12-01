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

## Revision round (Muse packet bebj3f, Dec 1): Nik approved V1 redo; two revisions
Run `omworks.py v3r` and `omworks.py v2r` (pickups `omi-pickup-*.mp4` and `omi-app-birthday-reminder-screen(-v2).mp4` from the Omi folder, saved locally as PK_REC, PK_ASK, PK_CLOSE, BDAY2). Outputs `omi-v3-barber-rev2.mp4`, `omi-v2-chair-rev2.mp4`.
- Barber rev2: swap "And it remembers every word for me" for pickup "It records when I press it" (the take's own "This is Omi" stays; do not say it twice); swap the ask line for the pickup "With Omi Pro, I can ask it what he wanted, and it tells me"; cut "They're going fast though" (Nik: no scarcity lines); ends "...Omi takes the notes. Link below."
- Chair rev2: base final up to "It caught that mid-shift", then pickup "No phone, no notes, it just saved. Link below."; face through "saved", then the birthday app screen (transcript: birthday, December 3, Lego set, Chase Mergel's birthday) under "Link below" and held 2.5 s so the video ENDS on the app screen. Audio padded with silence; video held with tpad.
- Pitfall again: a part's `hi` must be >= the last wanted word's Whisper END time (+ a bit) but below the next word's start, or the word is dropped and later phrase lookups fail.
- Ambiguity I resolved by judgment: Muse's "OUT/IN" lines did not match the take; I replaced only the sentence that overclaims. If Nik wants the whole press stretch redone, rebuild with the pickup's "This is Omi".

## Barber Chair, final form (Dec 1, `omworks.py v2s` -> omi-v2-chair-rev4.mp4, 17.1 s)
Tristen's direction (supersedes Muse packet bebj3f for the chair): his chair dictation says "my wife's birthday" (it was really a client's), so do NOT use its audio. Instead: ~2.3 s SILENT clip of him standing at the chair talking to the pendant (`omi-barber-chair-take.mp4` ss 14.8) over his continuing narration at "Now I just say it out loud"; then the birthday app screen under "mid-shift" covering the hard cut into the pickup "No phone, no notes, it just saved. Link below."; back to his face; END ON HIM (no app screen at the end, no hold). Muse's birthday screen: `omi-app-birthday-reminder-FINAL.mp4` (11.3 MB: connector download is blocked over 10 MB, but `curl "https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t"` worked here), clean steady stretch ~17-20 s, crop y=45 to hide the "Audio's still on its way" banner. A slight punch-in on the second talking segment hides the pause-cut jump. Lessons: never put two inserts back to back for <2 s each; give each insert its own beat; a cut that "looks silly" = a visible jump cut or a hard voice/lighting change: cover it with an insert or punch-in.
Note: "$60 Lego set" is visible in that screen; flag it.
