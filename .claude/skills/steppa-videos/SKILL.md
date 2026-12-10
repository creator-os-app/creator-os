---
name: steppa-videos
description: Steppa (step-challenge app, TRYBE brand, "Ani Creator Playbook") 3 UGC videos from Muse's packet claude-packet-2026-12-10-steppa-3-clips.md: payouts, coffee, moneyline. Face window over his own Steppa screen recording, top text-hook banner, word-by-word captions. Use for Steppa jobs.
---
# Steppa videos (Dec 10)
**Brief:** 15-30 s, 1080x1920, text hook on screen in first second, spoken hook within 2 s, a viral screen (win / step tracker / challenge) by second 10, mechanic line word for word ("You join a challenge with an entry fee, hit your daily steps, and finishers share the prize pool."), ends on "Download Steppa on the App Store.", captions on and never over app numbers, real app screens only, say "challenge" (never bet/gambling), no earnings promises, no Apple-sponsor implication, skip the projected winnings ($45-$63) part of the recording.
**Build:** `scripts/stp1.py <payouts|coffee|moneyline> WORKDIR` (WORKDIR/src: take1-3.mp4, reca.mp4 (joinparts of recording a), hb.mp4 (health chart b), punky.mp4, win.jpg; WORKDIR/tx/take*.json from tr2.py). Config + overlay anchors by spoken word in `CFG` (`W:word#n` = nth occurrence). QC with `scripts/stpqc.py`.
- Silence cut per phrase (onset/offset snapped to the speech envelope; outdoor noise floor ~-28 dB so threshold = head noise + 8 dB, Whisper starts are 0.3 s off).
- Overlays: win card (1400 tall) / recording crop 980 wide / punky B-roll, rounded corners on dark bg; face window 330 px bottom-left only on recording shots; hook banner 0-5.5 s; single-word captions at y 1625; caption fixes Stepa/Step -> Steppa, 17 -> Seventeen, "7" + ",500" merged.
- Recording a: tracker is clean at ~3.3 s, $88,500 + stats at 7.0 s (static; it scrolls to projected winnings from ~8 s, never show). Banners (X) are at ~5 s and ~24 s in b, avoid.
- Clean audio chain (highpass 80, two-pass loudnorm -14).
**Only the 720p chat copies are downloadable** (connector 10 MB cap); the 1080 originals sit in 02 Needs Review. Finals are 15-30 MB: hand over with SendUserFile.
**Flags:** coffee hook/line "free ... cost me nothing but steps" clashes with the entry fee (riskiest claim); moneyline "put money on your own daily walk" / "put an entry fee on her" can read as betting; payouts/moneyline end on "...App Store today" (brief wants it to end on the Store line); confirm per-video rate in the submission flow.
