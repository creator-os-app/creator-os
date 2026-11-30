---
name: solisrx-hook-variations
description: SOLISRX (TRYBE brand) health-platform UGC videos: Video A (QMAX concept) and Video B (ED platform concept), captioned + clean versions, hook variations, phone-site and B-roll cutaways with NO prices on screen, handoff via Muse. Use for SOLISRX / QMAX / Muse job packets.
---

# SOLISRX (TRYBE): 2 videos, hook variations

**Packet (from Muse, Nov 29 2026):** $150 per approved submission, deadline Dec 5. Video A = approved QMAX concept (mains cutai-3/5/6 = Tristen's Cut AI cuts; hooks cutai-1/2/4 medleys), Video B = ED platform concept (mains extra-1/2; hooks extra-3..8). 30-45 s, vertical.

**Rules:** captions verbatim to what he said, brand spelled **SOLISRX**, product **QMAX**; clean audio only (highpass 80 + loudnorm, no denoise); no added claims, **no pricing**, no results/performance claims, nothing implying a condition beyond the script; ban anything that sounds like an ad read. Deliver captioned (the submission version) AND clean (no captions, text or music). Names: `solisrx-a-qmax-review.mp4` / `-clean.mp4`, `solisrx-b-platform-review.mp4` / `-clean.mp4`. Muse QCs, Tristen approves the exact files, Muse submits. Do not message the brand or upload anywhere else.

**Build:**
- `scripts/solis.py A|B0` = plain main + captions + clean. Best mains: A = cutai-3 (95% word match), B = extra-1 (99%).
- `scripts/solis3.py <name>`: 6 variations (`VARS`): hook1/2/3 for A and B = [hook segment] + full main, B-roll inserts placed by finding phrases in the transcript (`plan`). Hook medleys cutai-1/2/4 contain 3 hooks (1: "Nobody likes talking about this", 2: "I finally found a way...", 3: "This is the most private way..."); B hooks: extra-3 ("Did you know men can now discuss ED treatment..."), extra-5 ("Men's sexual health shouldn't be an uncomfortable conversation"). Hooks are separate shots: a visible jump cut is expected.
- B-roll (Muse supplied): site recordings shown as a phone card (solisrx.co visible), door pickup (cut 4.4 s onward), couch (trim before the camera reach at the end), QMAX page frozen just above the price (Video B only; it says "treatment for erectile dysfunction").
- **Price risk:** the site recordings show "From $99", "$149 per month" and Black Friday pricing. Use only price-free moments (hero 0-2.4 s, menu->Clinic 20-24 s of the homepage-qmax recording, QMAX page frozen at 27.0 s cropped above the price). Confirm none is visible.

**Handoff:** post a short fyi reply to Muse on Crosswalk only when Tristen says so. Files (30-38 MB) cannot be uploaded to Drive from a session (10 MB connector limit): Tristen drops them in "02 - Needs Review".
**Checks to repeat:** brand pronunciation (Whisper hears "Solus/Solace RX"), compliance wording is not ours to judge, play-through QC by Tristen.
