---
name: gaspari-anavite-videos
description: Gaspari Nutrition Anavite Multi-Pack (TRYBE brand) UGC videos, Set A (hook1 + bodyA) and Set B (hook2 + bodyB), Dec 6 takes, v6 fixes from Muse packet ddwxnm. Use for Anavite / Gaspari / Multi-Pack jobs.
---
# Gaspari Anavite (Dec 7 v6)
- Build: `python3 scripts/ana6.py <A|B> <WORKDIR> [render|caps|proof]` (needs WORKDIR/src: hook1 hook2 bodyA bodyB pour bag1 cabpoint, tx/ via tr.py). 1080x1920, CRF 17, -14 LUFS. `premium.py` = House Premium captions (gold active word); `gasworks.build(..., capseq=)` overlays them.
- Rules: script verbatim (closing "See the full formula and what's included on Gaspari's website."), never identify pills by look, no health promises/comparisons/price, name the five GROUPS only, packet taken with food, no music/watermark, Paid partnership pill in the LAST 5 s only, nothing uploaded to TRYBE or Tristen's accounts.
- Bag beat: ONE packet, WATER BOTTLE BAG only = `broll-bag-insert-take1.mp4` (1.9 s onward). take2 ("use-this-one") is the brown backpack: never use it.
- Source takes in Drive are private; bodies are >10 MB, so use the 720p copies Muse uploads (`body-setA-720p-under10mb.mp4`, `body-setB-medal-wall-720p-under10mb.mp4`).
- Set A v6 cut: hook1 3.65-8.55 -> bodyA packet-to-camera -> pour under the five-group line -> packet-to-camera (pre-sorted) -> bag take1 under the bag line -> website close (tail 1 s). Set B = v5 with bag take1.
- Whisper fixes: Anovite/Antivite/antibody -> Anavite, Kaspari -> Gaspari, multipack -> Multi-Pack, whole -> full, invented "Thank you" on silent tails.
- Hook1 has a fast cabinet pan (~1.2-3 s of the final); if Tristen says it looks everywhere, swap to hook3.
- QUALITY GOTCHA (Dec 7): Muse's under-10MB body copies are 0.62 / 0.85 Mbps video and ~48 kbps audio vs 2.1 Mbps / 60 kbps originals and the hook takes, so quality visibly drops at the hook->body cut (~5 s in A, ~3 s in B). ana6.py matches level + a treble shelf on the body audio (`afx`), but only the ORIGINAL bodies fix the picture. Ask for the originals as lossless `ffmpeg -c copy` parts under 10 MB each (join with `-f concat -c copy`), or a working public link.
