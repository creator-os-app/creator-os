---
name: cibo-videos
description: Cibo (TRYBE brand, photo food-tracking app) 2 talking-take videos (V1 Story, V2 Guessing) with his screen recording held on the 459 kcal result screen under his voice. Muse packet tlowqm + Drive claude-packet-2026-12-08-cibo-2-videos.md. Use for Cibo / calorie-photo-app jobs.
---
# Cibo x2 (Dec 8)
Build: `python3 -I ugc-edit-toolkit/scripts/cb1.py <v1|v2> /root/cb`. Work dir src: t1 t2 (takes), recc (rec = part1+part2 concat -c copy, crop=720:1280:0:150: 9:16, never stretched), res (rec 25.35 live 0.76 s then the settled frame held 14 s via tpad clone).
- Outputs (captioned House Premium + clean): cibo-v1-story-v1, cibo-v1-story-clean-v1, cibo-v2-guessing-v1, cibo-v2-guessing-clean-v1. Clean chain only (highpass 80 + loudnorm -14).
- Recording map (s): home 0-7, camera 8-12 (bright 9.5-10.95 and 11.3-12.7; DARK dip 11.0-11.25, avoid), analyzing mascot 13-21 (trim to ~1.9 s = cs 19.4-21.3, silent), result 21.4-24.5 (no 459 visible), scrolled settled state 25.7-26.4 shows Products incl. Kiwi + 459 kcal + 24/46/20 macros in one frame (the hold frame), save 34, streak rocket 35-38. Rec has no audio.
- Structure: face -> camera overlay under "take one photo" (voice continues) -> silent analyzing lead-in -> result held under his voice for the numbers + kiwi line -> face. Captions held on screen beats (numbers stay readable).
- Cuts from 10 ms RMS valleys (V1 cut 9.62 between "photo." and "459"; V2 8.86). Whisper hears Cibo as "SIBO" (FIXW), "I" as "they", collapses some words to 0 s (TFIX re-times them or a card flashes).
- Lessons: (1) gasworks overlay start at a time shared by a cut + inserted lead-in must map to the LATER segment (fin_s, half-open) or a 1-frame face flash / overlay over the lead-in; (2) caption cards linger up to 0.35 s past the last word: pass premium.make_seq(blank_wins=screen windows); (3) check camera footage luma for exposure dips before choosing the cs.
- Deviations from the packet wording (report): V1 "I just wanted", "got the kiwi" (not caught), "I've ever found", "within a week", "and then you're done"; V2 "I would have said", "and it even counted the kiwi".

## Alternate hooks (Muse packet b3xulu, Dec 8): `scripts/cb2.py <v1|v2> /root/cb`
Same pipeline as cb1.py on a composite take: v1 = hookA[0:5.74] + t1[4.62:] (gain -4.5 dB on the hook), v2 = hookB[0:3.90] + t2[4.32:]; joins sit in the RMS valleys before "This is my actual breakfast" (t1 4.74) / "Same breakfast" (t2 4.44); cut/ov/TFIX shifted by the splice offset (+1.12 / -0.42). Hook takes are standing kitchen shots (different framing from the seated rest), hooks <2 MB download fine. Outputs cibo-v1-story-hookA-v1.mp4, cibo-v2-guessing-hookB-v1.mp4 (clean twins are made too but not requested).
