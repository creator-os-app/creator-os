---
name: munchies-lifestyle-videos
description: MUNCHIES! (garden gummies, kiwi bursts / mango crush) lifestyle UGC testimonials: product-first opening cutaway, captions in the safe area, light punch-in cuts, optional music bed, 1080x1920. Use for Munchies briefs or similar snack/product testimonial edits.
---

# MUNCHIES! lifestyle UGC

**Brief:** 1 video per creator, 20-45 s, 1080x1920 vertical, captions required (CapCut Classic font, synced, inside the safe area), light cuts/music/transitions welcome, **show the MUNCHIES! pack and gummies early**, good light and clear audio, "less scripted review, more bringing a friend along", hook -> set the scene -> experience -> natural CTA.

**Build:** `scripts/munchies.py <1|2|3> out.mp4`
- Detects when the pack is on screen (colour mask: green pack for kiwi, orange for mango), takes the best 1 s window and opens the video on it with a slow push-in so the product is in the first second.
- Captions word-by-word (white, current word yellow), 14% punch-in on alternate sentences, upscaled to 1080x1920 (source is 720p, so slightly soft: say so).
- Music: a short original soft bed (generated with numpy: chords + pluck + soft kick, mixed low under the voice (bed volume 0.20, see `scripts/make_music_bed.py`)) because no licensed library is available; always also deliver the version without music.
- Fix transcription: "face planning" -> "face planting"; "Munchies" capitalised.

**Open items:** the brief wants real activities (porch, etc.); his takes are talking head only. Page 2 of the brief and the two inspo videos were never seen.
