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

## Round 3 action batch (Dec 2): motorcycle, boxing, pool, car  (`scripts/ok3works.py <mc|bx|pl|car>`)
Packets cwmlnh + rdcycz (final scripts) + jh72ub (takes) + cs9v6t (Tristen: IGNORE the 25-30 s target, natural length, never pad/stretch/hold). Deliverables oraku-r3-{motorcycle,boxing,pool,car}-review.mp4. Takes: `oraku-r3-take-*.mp4` (19-22 s); recordings `oraku-r3-recording-*`; clips `oraku-r3-clip-*` (9 s, 24 fps, no speech).
- Beat: face hook -> clip full-screen on the visual description ("a rider, a bike, a coastal highway", "a resort dive... water droplets", "vintage muscle car... donut") -> screen recording (typed prompt card with "Seedance 2.5" + Generate; motorcycle also the model list at ~11.5-12.5 s; boxing adds "Making your video" at 2x on "built the entire scene") -> clip again on the reaction lines -> face for the closing. Clip windows are split so the two halves use different parts of the 9 s clip.
- Rules: Oraku ONLY in the spoken closing: no on-screen pill/label with the name (round 2's "oraku.com" pill was copied from his old finals; the site name still shows inside the screen recordings' header). Clip audio mixed at ~0.14 under his voice (amix normalize=0). No end hold beyond 0.4 s.
- Captions follow what he SAID (Seed/Sea Dance -> "Seedance 2.5", oracu/oracoo/orakoo -> Oraku / oraku.com): boxing "doesn't even exist", "the entire scene"; motorcycle "Creators paid thousands", "alongside them"; car "before I got my coffee cold", "cost a fortune".
- Recording windows (REC_*): car typing with keyboard up (<8 s) shows a greyed Generate: use ss 7.9 (card + Generate, then progress at ~10 s).
- Flags: boxing says "AI video" (his line); car prompt text does not mention the donut (clip does).

## Round 3 REVISIONS (Dec 3): motorcycle, boxing, car  (`scripts/ok4works.py <mc|bx|car> <proof|render>`)
Packets f1wn5x (scripts + Resume Checkpoint) + g0f1cr (takes landed): Doguhan's feedback — car: show the car/street under "this car does not exist"; boxing: brand mention too late; motorcycle: no shot used twice in the opening, brand mention late. Takes: `oraku-r3-revision-take-{motorcycle,car,boxing}.mp4` in UGC Uploads (pulled with `gdrive.py`, full size). Assets unchanged: `oraku-r3-recording-*` / `oraku-r3-clip-*` from the Oraku folder. Deliverables `oraku-r3-{motorcycle,boxing,car}-revision.mp4`.
- NEW RULE for these three: Oraku spoken in the FIRST line and the closing (overrides "closing only"). Still no on-screen name pill; captions of his words only.
- Proof gate: `proof` mode builds the caption-less cut, writes `build/ok4_<k>_captions.txt`; post contact sheet (1 frame/s) + caption text + beat timeline to Muse before `render`. Tristen said "Render" and skipped waiting for Muse's pass; Muse QCs the finals when he forwards them.
- Beats used: motorcycle face 0-5 / rec 5-10 (prompt card, model list with Seedance 2.5, Generate; rec ss 8.0) / full 9 s clip 10-19 / face (the 9 s clip is shorter than the section; do not stretch or reuse) ; boxing face / clip 0-5.2 / rec ss 5.2 / clip from 5.2 on "picked Seedance 2.5... entire scene" / face; car face / clip 0-3 (car on the street) on "this car does not exist. Neither does that street" / rec ss 7.9 / clip from 3.0 (donut, interior, rear) / face. Continue the clip where the previous window ended so no shot repeats.
- ASR fixes (check by ear): "I take one sentence" -> type, "close road" -> closed road, "Unprompt" -> One prompt, "It exceeded 2.5" -> Picked Seedance 2.5, oruku -> Oraku. Captions keep his extra words ("does not even exist", "coffee even got cold", "a whole night", "cost a fortune").
- Flags: his takes end ~0.1 s after the last word (nothing to keep as tail; kept to file end + 0.15 s fade, told him a re-film with a silent beat is the fix); car recording has one frame of the site's own "VI4T3" animation glitch near 8 s.
