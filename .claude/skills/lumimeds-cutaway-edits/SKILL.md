---
name: lumimeds-cutaway-edits
description: Recreate the LumiMeds (Sermorelin) creator videos in the style of the reference videos (talking head + blue keyword captions + stock B-roll cutaways + pink cards + white end card), using Tristen's own takes. Use for LumiMeds / Sermorelin / "90-day timeline" / "Biological age" edits or any edit that must match a reference cut.
---

# LumiMeds cutaway edits

**Brief:** two videos, "90-day timeline" (~41 s) and "Biological age" (~33 s). Match the reference videos (cutaways, blue keyword captions, white end card with a down arrow). Tristen supplied 10 takes (5 per script) and picks 2 per script (4 total).

**Hard rules (he got angry about both):** the woman from the reference videos must never appear; NO yellow/white flashes. Only him, B-roll, overlays.

**Approach:** `scripts/lumi.py <script 1|2> <take> <out.mp4>`
- Aligns the reference transcript to the take's transcript (difflib on words) to map reference time -> take time.
- Cutaways are lifted from the reference video at those mapped times. Trim 0.1-0.3 s off both cutaway edges so none of her appears (her talking-head and her flash effects sit at the edges); keep her baked-in captions (inpainting left smudges).
- Captions: word-by-word, blue ExtraBold keyword + small white words (`KEYS` list), shadow, no captions during cutaways.
- End card: white rounded box + pill ("Want the research behind the timeline? / It's below" or "Want the longevity research? / Start below").
- Pink cards (script 1 only) are plain graphics: ask before keeping them, he may count them as flashes.

**Take choice:** score takes by word-match to the reference transcript, loudness, sharpness. Chosen: script 1 -> c08, c04; script 2 -> c06, c01.
**Open issue:** his takes follow the reference scripts, not the PDF script (week 5-6, "COA public" etc.): confirm which script the company wants. Final files: `LumiMeds_Video1_90day_A/B`, `LumiMeds_Video2_BioAge_A/B`.

**Measured gap (style_card, Nov 30):** Video 2 is much slower than its reference (13 vs ~38 cuts/min, first cut 6.1 s vs 0.2 s) and ~25% darker; Video 1 is close. If asked to improve Video 2, add quick cuts/cutaways early and brighten, WITHOUT reintroducing flashes or the other woman.
