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
