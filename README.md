# UGC editing skills

Claude Code skills, scripts and standing rules for Tristen's UGC video editing.

| Skill | What it is |
|---|---|
| `ugc-edit-toolkit` | The shared workflow + all scripts (transcribe, captions, cutaways, B-roll inserts, audio, QC) and lessons learned |
| `script-driven-edit` | The cekat-ads auto-edit: script as JSON, film lines with retakes, best take per line chosen automatically, Remotion render with captions/labels/demos/end card; also the teleprompter script format |
| `apob-blonde-swap` | APOB reels: replace the brunette AI character with the blonde one |
| `lumimeds-cutaway-edits` | LumiMeds videos matched to reference videos (no other woman, no flashes) |
| `promocut-app-videos` | PromoCut app promo: phone screen cutaways, logo overlay, end card |
| `munchies-lifestyle-videos` | MUNCHIES! lifestyle testimonial: product-first open, captions, optional music |
| `humecare-brand-fixes` | HumeCare / HumeCare+ brief rules and cap, and the native rebuild of a finished video with a corrected on-screen name |
| `public-locomotion-spec-videos` | Public Locomotion / Arc spec videos (Zipper, Hour Six + 3 B-roll builds), no-price rules, ending cut-off lesson |
| `altrx-sermorelin-videos` | altRx sermorelin V01-V03: hook, price-with-"if prescribed", logo placement, caption fixes |
| `omi-barber-videos` | Omi pendant barber videos: V1 revision, Chair, Barber, 30 Ideas; reference style (captions, hook banner, pills, app cut-in) |
| `earth-wave-tallow-clay` | Earth Wave round 2: his tight cuts + B-roll inserts, line-up rules, end-tail lesson |
| `mindchuk-videos` | MindChuk 4 native-look videos: his talking heads + thread/feed screen recordings, masking/banners/AI-note rules |
| `oraku-seedance-videos` | Oraku Seedance 2.5 videos: talking head + generation recording + clip, round-2 revisions |
| `lumimeds-roster-batch` | LumiMeds Roster 7 Tirzepatide talking heads: title + Clean Minimal captions, script alignment, closing swaps |
| `abstract-chimp-fission` | Abstract Chimp / Fission shoes: Script 1 hook variants + Script 2 direct cut, v1/v2 with website B-roll, brand-name caption fixes |
| `solisrx-hook-variations` | SOLISRX A/B videos, hook variations, price-free B-roll, Muse handoff |

Plus 12 external skills (ghost-editor, claude-shorts, iart-ai packs) installed at session start from `.claude/skills.lock`
(pinned to the commits that were security-reviewed) and `yt-dlp`.

## How a new session gets everything
`.claude/settings.json` runs `.claude/hooks/session-start.sh` (cloud sessions only): installs the pinned external skills,
`yt-dlp`, and the Python packages the scripts need. The skills in `.claude/skills/` and `CLAUDE.md` are picked up automatically.

See `docs/SESSIONS.md` for a map of the old sessions, what is still open, and what can be ignored.

## Adding a new brand
After a job, copy the closest playbook folder, fill in the brief rules, the approach, the checks and the open issues,
add any new script to `ugc-edit-toolkit/scripts/`, commit, and merge to `main`.

## History
This repo used to hold the Creator OS web app (Next.js + Supabase). That idea was dropped; its code remains in git history.
