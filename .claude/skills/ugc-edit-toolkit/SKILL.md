---
name: ugc-edit-toolkit
description: Tristen's UGC video editing toolkit: find raw takes in Google Drive, transcribe with word timings, build captioned vertical (9:16) edits with cutaways, B-roll and end cards in Python + ffmpeg, check them frame by frame, and hand them off. Use for any request to edit, re-cut, caption, re-do or deliver a UGC / brand-platform video (APOB, LumiMeds, PromoCut, Munchies, SOLISRX, or a new brand), or when asked to match a reference video.
---

# UGC edit toolkit

Everything here was built and corrected by hand with Tristen over many rounds. Read
`references/lessons.md` BEFORE editing: it lists the mistakes already made and the rules he has repeated.

## Workflow (in order)
1. **Get the brief and the files.** Brief = PDF / Notion / screenshots (read them all; ask for what is missing).
   Raw takes are in Google Drive "UGC Uploads" (see `references/delivery.md` for ids). File names are hashes:
   download, transcribe, and identify takes by what is said.
2. **Download:** `curl -sSL -o f.mp4 "https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t"`
   (drive.usercontent.google.com must be allowed). Notion pages need app.notion.com + file.notion.com +
   img.notionusercontent.com allowed and a headless render (`scripts/pw2.js`, Playwright) to find media URLs.
3. **Transcribe with word timings:** `python3 -I scripts/tr.py in.mp4 out.json` -> `[[start,end,word],...]`.
   Needs `faster-whisper` and `HF_HUB_DISABLE_XET=1` (the session-start hook sets both up). It decodes audio with ffmpeg
   itself because PyAV raised `metadata_errors` here. Whisper mishears brand names (SOLISRX heard as "Solus RX",
   APOB as "Apop"): fix them from the brief, and say so.
4. **Style card (when a reference video exists):** `python3 -I scripts/style_card.py reference.mp4 [--words ref_words.json]`
   writes `style_card.md` + `sheet.jpg`: cuts/min, shot lengths, first-cut time, dominant colours, brightness, saturation,
   loudness, and flash/wash count (and words/min with word timings). Use it to set targets BEFORE building. After building, run
   `style_card.py reference.mp4 --vs mine.mp4` for a side-by-side with a verdict (pacing, brightness, loudness, more flashes than
   the reference). It cannot see fonts, captions or zoom moves: read the sheet. Idea borrowed from the free `copy-video-style` skill.
4b. **Look at the footage:** contact sheets with `ffmpeg -vf "fps=1/2,scale=100:-2,tile=12x1"`; per-frame sheets
   (30 fps, tiny scale, timestamps drawn) at every cut or transition. Do not trust a sheet downscaled below ~70 px
   for face-sized details.
5. **Build.** Pattern: decode base video to raw RGB frames, composite with PIL, pipe to ffmpeg, copy audio from the
   source. Reusable parts: `promocut.py` (`chunks`, `caption_img`: word-by-word captions, spoken word highlighted),
   `solis.py` (concat clips + `fix_words` brand spelling + loudnorm), `solis3.py` (hook variations + phone-card and
   full-screen B-roll inserts), `lumi.py` (reference-matching edit with cutaways), `engine.py` (APOB character swap).
   Scripts assume a work dir with `frames/ build/ out/ tx/` and media folders; run `scripts/setup_workdir.sh`.
6. **Audio:** `highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11`. No denoise chains unless asked.
7. **QC before sending** (never skip; with a reference, include the `--vs` comparison): frame sheets at every join and insert, a scan for single-frame flashes
   (mean-brightness jumps), caption text printed and read, `ebur128` loudness, ffprobe for size/length/aspect.
8. **Deliver:** `SendUserFile` (see `references/delivery.md`). State plainly what is imperfect and that you judged
   from frames/loudness numbers, not real-time playback.

## Brand playbooks (rules + exact approach per brand)
`apob-blonde-swap`, `lumimeds-cutaway-edits`, `promocut-app-videos`, `munchies-lifestyle-videos`, `solisrx-hook-variations`.
For a new brand, copy the closest playbook and add a new skill folder after the job.
