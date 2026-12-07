---
name: groom-here-videos
description: Groom Here (TrimPod 3.0 body groomer, TRYBE brand) chest + legs revision redos, v3, from Muse packet k5e1zu (Mike's Dec 5 notes). Use for Groom Here / TrimPod / Brillo chest / legs-redo jobs.
---
# Groom Here v3 (Dec 7)
Builder: `ugc-edit-toolkit/scripts/gh3.py <legs|chest> <WORKDIR> [render|caps]` (needs WORKDIR/src/<name>.mp4, tx/ dir). Uses gasworks + premium (House Premium style) with HILITE=CF522A (Brand Match).
Rules: never say/caption "cut" (shave/nick), no price/discount/link. Clean chain only (highpass 80 + loudnorm -14). Export clean + captioned 1080x1920; fresh filenames groom-here-{chest,legs}-redo-v3-{clean,captioned}. Never upload.
Lessons:
- Whisper breaks on long files with trimmer noise (clip2 is 63 s, speech only at 3.9-12 s and a cut-off 2nd take at 57.8): run VAD, check which take is actually complete.
- Whisper hears "7D" as "70" and splits SkinSafe / TrimPod / "3 .0": gh3.py merges them. Always grep the captions txt for "70".
- Glide B-roll bank: the trimpod only enters the frame partway in (legs_ankle glide starts ~3.9 s), probe frames before picking the start.
- Silent B-roll-only beats: mute their audio (afx volume=0).
- Chest bank has no chest-only glide (neck/shoulder); no wide smooth-chest hold, results beat = touch-test clip.
