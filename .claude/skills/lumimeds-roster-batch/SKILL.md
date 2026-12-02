---
name: lumimeds-roster-batch
description: LumiMeds Roster 7-video batch (Tirzepatide education talking heads, Dec 2-8 on @lumi_tristen): title text + Clean Minimal captions, script alignment, closing-line swaps. Muse packets ntrj63/pw66ei. Use for LumiMeds roster/batch jobs.
---
# LumiMeds roster (Dec 2)
Takes in Drive UGC Uploads (`lumimeds-take-v1..v7`, `v2-redo-line`), sample `lumimeds-sample-karson-tesa-guide.mp4` (52.5 s, one shot, title text only, no word captions), scripts in packet #ntrj63 (stored in `lm/scripts.json` form inside `lmworks.py` usage). Deliverables `lumimeds-v1-full-guide.mp4` ... `v7-no-workout.mp4` (Dec 2-8). Captions: Clean Minimal (sentence case, white, soft shadow, phrase pops in as one unit, ~30% up), title top-centre whole video (y~265).
Rules: scripts word for word, closing disclaimer stays; if a take differs, trust the TAKE and flag; brief warns about GLP-1/NAD+ claims (only brief language).
Closing-line fixes (Muse #pw66ei): V2 closing replaced by `v2-redo-line`; V5 closing from V4's clean "Reminder, this is for educational purposes only."; V7 "Remember" -> V6's clean closing. Join at the word gap (prev word end + 0.08 / donor start 0.12 before "Reminder"), 12 ms fades. V5 slur at ~22 s left as delivered (Muse: no fix).
`lmworks.py <v1..v7> <take>`: Whisper -> `fix_asr` (Tirz/NAD+/Serm/habits spellings) -> `align` to the script (reports differences; keeps his words, numbers/gonna/wanna not flagged as spelling) -> tight cut -> captions. Slow (~5 min/video on CPU): run in background, 4 at a time.
Open: music/SFX "same as the sample" not extractable (baked into the sample's audio): needs the track from Muse/brand. Tristen said he will fix some of these videos when home (not yet specified).

## Refilm V2-V7 (Dec 2 evening, Muse packet z4no8h) -- batch 1 V2-V7 SCRAPPED after Tristen's haircut; V1 stands
Takes `lumimeds-refilm-take-v2..v7` (12-18 MB: over the connector's 10 MB limit, so pull with `curl -L "https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t"`). Deliverables `lumimeds-vN-...-final.mp4`. NEW exact titles: V2 "5 Worst Tirzepatide Mistakes", V3 "Why Weight Loss Slows Down on Tirzepatide", V4 "The 4 Stages of Tirzepatide", V5 "Tirzepatide: NAD+ or Sermorelin?", V6 "Still Craving Sweets on Tirzepatide?", V7 "Tirzepatide Without Working Out" (title fades in over 0.3 s, stays all video).
Now with music + SFX like the sample: `make_music_bed.py` bed at 0.11 under the voice + generated whoosh on the title and soft pops at ~every other cut (`sfx_track` in lmworks.py), voice loudnorm. NOT the brand's actual music (unobtainable): flag it.
ASR fixes learned: Tirz = ters/turs/tours/tears/tiers; Serm = cerme/cirm/sherm; "Mind her" = Reminder; near-sound script preference (skill/scale, Tirz/Serm) because Muse QCs the takes against the script; takes have ONE stereo audio track (no separate DJI track). Whole batch ~25 min CPU: run V2 first (posts first), then the rest 3 at a time.
Brief says books in the background: refilm setup has none; Muse said proceed.
