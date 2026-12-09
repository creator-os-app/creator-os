---
name: streaks-pack-videos
description: STREAKS (TRYBE, $50 per approved video) direct-response pack-opening videos: his face take + a phone screen recording lined up so his reaction lands on the pull reveal. Six videos (Dark Charizard, Bulova, Pikachu, Charizard V, Kenneth Cole, Legendary Charizard) from Muse packet xxsopa + addenda pblfgu/gtwnh4/bchdv5/oumabc/tasyav. Use for Streaks / pack opening / pull reveal jobs.
---
# Streaks pack-opening videos (Dec 7-8)
Builder: `ugc-edit-toolkit/scripts/st1.py <v1..v6> <WORKDIR>` (config table `CFG` holds every cut window). Sources: Drive 01 Editing Queue `STREAKS face-vN-*.mp4` (v1/v2 parts are split: join video with concat demuxer `-an -c:v copy`, audio per part with aresample/apad + concat filter) and `STREAKS recN ...mp4` screen recordings (720x1566, crop `crop=720:1280:0:143` before use: gasworks stretches overlays to 1080x1920).

## Structure (per video)
face hook (tight cut) -> screen lead-in (pack tap, box open, roulette; the rec's own audio) -> reaction: the rec's reveal frame lands on his FIRST reaction word, screen held over the value, then back to face -> CTA. Captions = House Premium on FACE segments only; screen beats stay caption-free (the app has its own text). Clean audio chain, 1080x1920, -14 LUFS.
Rules: never imply his prop cards came from the app; value said = value on screen; no guaranteed-win language; one category per video.

## Gotchas
- **Rec files were mislabeled**: `rec1 hot-this-week charizard-v` is really the Legendary Charizard pack ($145 Charizard), and `rec6 legendary-charizard` is the Hot This Week pack ($31.10 Charizard V). V4 uses rec6, V6 uses rec1. Always contact-sheet a rec before trusting its name.
- Reveal frames (rec time): rec2 36.5 (value ~38.5), rec5 15.1, rec3 25.4, rec6 20.8 ($31.10 ~22), rec4 12.6 ($34.10 ~14.4), rec1 12.4 ($145 ~13.4). The card roulette (many cards flicker) ends on the real pull; use the frame it settles. rec2 has an app-switcher glitch ~31-32.4.
- Speech onset is NOT Whisper's first word time (face1 said 2.36, real 3.07; face3 3.5 vs 4.03): find onset with 50 ms RMS before setting a start, or the head has 0.4-0.6 s of silence.
- tr2.py can silently drop a whole later chunk (face4: nothing after 15 s). Check the word count against the RMS energy map and re-transcribe the missing span alone.
- face6 CTA has a stumble and a 5 s pause: use only the clean re-read windows.
- Whisper writes "8950?" for $89.50 and "Beulova" for Bulova: FIXW in st1.py.
- Reaction words spoken over the reveal have no captions (face-only rule): flag it to him and Muse.

## Filenames
streaks-v1-dark-charizard, -v2-bulova, -v3-pikachu, -v4-charizard-v, -v5-kenneth-cole, -v6-legendary-charizard (.mp4 captioned, -clean.mp4). Finals are over 10 MB: send to Tristen with SendUserFile, he drops them in 02 Needs Review.

## Invicta floating-head pair (Dec 8, Muse packet dfnj06): `scripts/st3.py <v1|v2> <WORKDIR>` -> streaks-invicta-v1/v2.mp4
Format per Andrew (brand): full-frame screen recording (crop=720:1280:0:143 -> 1080x1920), Tristen's face in a 340 px circular bubble top-right (identical in both), stakes line first, tap as the opener ends, pull by ~8 s, value on screen under the value line, closer over the frozen result frame, 10-20 s, NO burned captions, voice = only audio (highpass 80 + 2-pass -14). Face gaps trimmed with the bubble cut in the silent gap; reveal sped 1.6-2.2x to fit the voice gap.
- GOTCHA: `streaks-pull-invicta-screenrec-wide.mp4` is NOT the Invicta pull: it is a Pokemon pack -> Pikachu SM162 $181. Only the tight recording has the Invicta S1 Rally $95.50 pull, so both videos were built from it (different face takes, v2 starts with a 1 s pack-swipe flash). Ask for the real wide file.
- Whisper drops the value line in face1 (13.4-16.6 s: "Invicta S1 Rally, $95.50"); use RMS speech windows (face1: 3.4-8.75, 13.45-17.95, 22.45-24.0; face2: 4.2-8.5, 10.1-14.6; closer file 2.8-4.3).
- The app's "Open $50/$100 Pack" button is visible on the pack screens (brand rule is never to STATE the pack price): flagged to Tristen/Muse.
