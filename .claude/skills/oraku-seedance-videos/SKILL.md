---
name: oraku-seedance-videos
description: Oraku (AI video generator site, TRYBE brand) videos that show Seedance 2.5 generations: talking head + screen recording + generated clip. Round 2 revisions (barber, dog walk) and round 3 packet (motorcycle, boxing, pool, car). Muse packets t0wdbk/n975km/kdrr0s/cwmlnh. Use for Oraku jobs.
---
# Oraku (Dec 2)
Assets: Drive folder "Oraku" (id 11bOMXGUe7JVZyJrZQNSJh6o6xDqxsZWO): per concept `oraku-r2-recording-*` (generation screen recording), `-playback`, `oraku-r2-clip-*` (finished clip, no speech), round-1 `oraku-v2-talking-head`, `oraku-v4-talking-head` (+ the old finals `oraku-v2-salon-promo-review`, `oraku-v4-speedtest-review`). Deliver in chat; Muse uploads to Drive 02 Needs Review after Tristen approves.

## Rules (guide + packets)
- Name "Oraku" spoken exactly once, in the closing line ("Go try Oraku at oraku.com"); never call it an app; no free claims; 1080p+ 9:16; captions House Premium (heavy sans, uppercase, white, thick black outline, active word gold #FFC933).
- Show the Seedance 2.5 selector from the NEW recording on screen (that is the point of the revision).
- Line-up check line by line: if a spoken line contradicts the new footage, flag it (do not force it).
- Muse's mapping got corrected: Revision 1 = barber video (chair set), Revision 2 = DOG WALK video (walk set), NOT the salon-promo/speed-test names or the product hero set (read the newest Oraku post before building).

## Build (`scripts/okworks.py <barber|walk>`)
Rebuild from the raw talking head (exact words, pauses > 0.35 s cut), not from the old final. Timeline: pill (white two-line "Salon promo. / Zero filming" or "Is it actually fast?") -> screen recording full-screen under "I typed one sentence..." (model list with Seedance 2.5 highlighted, then the typed prompt + Generate; walk adds the "Making your video" progress at 1.6x) with a dark "One sentence" pill -> generated clip full-screen on "this is what it made" / "the video existed" -> face with a dark pill ("No camera", "No filming, no editing") -> closing with "oraku.com" pill -> 1.5 s tail with the clip behind the pill. Captions run over everything. Screen recordings are 720x1566: crop 720x1280 from y=150 (no status/Safari bar). Avoid the Control Center flash at the end of the walk recording (~31 s).
Selector windows: chair recording model list only at ~2.4-3.4 s (typed prompt ~9-12 s, Settings panel after 12 s: keep it out); walk recording selector ~9-10 s, typed prompt ~8 s, progress 12-20 s. ASR writes Oraku as oracu/oracoo: fixed in `load()`.

## Flags raised on this job
Walk recording's prompt reads "Terrier down a small town street at golden hour..." while he says "a man walking his dog": clip fits, typed text differs. Dog is Tristen's brindle Staffy (golden retriever before): Muse said correct.
