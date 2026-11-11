# CreatorCut — Test Footage Shot List (Phase 0)

These clips become the **test fixtures** that every CreatorCut feature is measured against. A feature
is only called "Working" once it passes on these clips on your PC.

Total: about **20 files, ~40 minutes of footage, ~8–12 GB**. Most clips are short. Plan on one or two
sessions.

---

## Before you start

**iPhone settings** (menu names can differ slightly between iOS versions):

1. **Settings → Camera → Formats → High Efficiency** (HEVC). Leave Apple ProRes **off** unless a
   clip says otherwise.
2. **Settings → Camera → Record Video → 4K at 30 fps** (the baseline). Turn **HDR Video OFF** for the
   baseline. Clip 05 turns it on.
3. **Settings → Apps → Photos → Transfer to Mac or PC → Keep Originals.** This one matters most.
   Without it the iPhone converts the videos to H.264 during transfer and strips HDR and metadata,
   which ruins the tests.

**Every clip:**
- Start recording, then **say the clip ID out loud** ("Clip zero four").
- **Clap three times**, hands visible near your face. Do the same at the end. The claps let us
  measure audio/video sync.
- Use a tripod or stable surface unless the clip says handheld.
- Use the built-in mic unless the clip says otherwise.
- Vertical (9:16) unless the clip says landscape.

---

## The clips

### Required

| ID | What to film | Camera / format | Length | Tests |
|---|---|---|---|---|
| **CC01** | **Clean read** of Script A below. No fillers. Natural pace and natural short pauses. | Rear 1×, 4K30, HDR off | ~1 min | Transcription accuracy and word timing baseline |
| **CC02** | **Script A with mistakes:** read the version with `[um]` and `[PAUSE]` markers exactly as marked. | same | ~1.5 min | Filler and silence detection with known ground truth |
| **CC03** | **Retakes:** read Script B, including every deliberate restart and flub. | same | ~1.5 min | Retake detection; must keep emphasis repeats |
| **CC04** | **Your real take.** Film one piece of content exactly the way you normally do (camera, mic, lighting, style). Don't tidy it: keep the restarts, ums and "let me do that again"s. | Your normal setup | 2–4 min | Real-world rough cut (the most important clip) |
| **CC05** | **HDR:** like CC04 but shorter, with **HDR Video ON** and **4K60**. Include a bright window and a darker corner in the frame. | Rear 1×, 4K60, HDR on | ~1 min | Dolby Vision/HDR → SDR colour handling |
| **CC06** | **Selfie camera, handheld** at arm's length, the way UGC is often filmed. Talk, and walk a few steps partway through. | Front camera, 4K30, HDR off | ~1 min | Front-camera format, shake, handheld face tracking |
| **CC07** | **Face movement (landscape):** frame wide with room on both sides. Do these while talking: start centred → lean toward camera → move to the left third → right third → stand up and sit back down → turn to profile for ~3 s → cover your face with a product for ~2 s → step out of frame for ~3 s and come back. | Rear 1×, 4K30, **landscape 16:9** | ~1.5 min | Face tracking, auto-zoom, 16:9 → 9:16 reframing |
| **CC09a** | **Background, plain wall.** Talk, hold up a product, move your hands near the edges of the frame. | Rear 1×, 4K30 | ~20 s | Background removal, easy case |
| **CC09b** | **Background, busy** (shelves, kitchen, bedroom). Same actions; also flip or shake your hair. | same | ~20 s | Background removal, hard edges and hair |
| **CC09c** | **Backlit:** sit with a window behind you. | same | ~20 s | Background removal + exposure |
| **CC10a** | **Noise: fan or AC running.** Say Script C. | Rear 1×, 4K30 | ~30 s | Noise removal |
| **CC10b** | **Noise: TV or music playing** in the background. Script C. | same | ~30 s | Voice isolation |
| **CC10c** | **Echoey room** (bathroom or empty kitchen). Script C. | same | ~30 s | De-reverb |
| **CC10d** | **Outdoors** with some wind or traffic. Script C. | same, handheld OK | ~30 s | Wind/traffic noise |
| **CC11** | **Long take:** 15–20 minutes unscripted, e.g. talk through 3–4 products or tell a story. Mistakes are fine. | Rear 1×, 4K30, HDR off | 15–20 min | Speed, memory and stability on a long file |
| **CC12a–e** | **Batch set:** five separate short clips, same setup, each a different hook (e.g. "3 things I wish I knew about…"). Each one should have at least one "um" and one pause. | Rear 1×, 4K30, HDR off | 20–45 s each | Batch editing with presets |
| **CC13** | **Low light:** evening, one lamp only. | Rear 1×, 4K30, HDR off | ~45 s | Noise/grain; face detection in low light |

### Optional (film only if they apply to you)

| ID | What to film | Why |
|---|---|---|
| **CC08** | A second person walks behind you, then sits beside you and you both talk. Landscape. | The tracker should stay on the right speaker |
| **CC10e** | Repeat CC10a with **the wireless/lav mic you actually use** (e.g. DJI/Rode). | Real mic path, separate audio track |
| **CC14** | 30 s in **ProRes / ProRes Log**, but only if you'd really shoot this way. About 6 GB/min. | ProRes can't be decoded on the GPU; tests the slow path and Log colour |
| **CC15** | Any other camera mode you really use (Cinematic, Action mode, 0.5× ultra-wide). | Mode-specific formats |

---

## Scripts

### Script A (CC01 clean, CC02 with markers)

Clean version (CC01):

> Okay, so I've been testing this vitamin C serum for about three weeks now, and I want to give you my
> honest review. First, the texture. It's lightweight, it absorbs fast, and it doesn't leave my skin
> sticky, which is huge for me because I wear makeup over it every day. Second, the results. My dark
> spots from last summer are noticeably lighter, and my skin just looks brighter in the morning. Third,
> the price. It's twenty-eight dollars for a one-ounce bottle, which lasted me about six weeks. Would I
> buy it again? Honestly, yes. If you have dull skin or dark spots, this is a really easy one to add to
> your routine. Link is below.

Marked version (CC02). Say `um` / `uh` / `like` / `you know` exactly where marked, and hold each pause
for the stated time (count it in your head):

> Okay, so **[um]** I've been testing this vitamin C serum for about three weeks now, and I want to give
> you my honest review. **[PAUSE 2s]** First, the texture. It's **[uh]** lightweight, it absorbs fast,
> and it doesn't leave my skin sticky, which is **[like]** huge for me because I wear makeup over it every
> day. **[PAUSE 4s]** Second, the results. My dark spots from last summer are **[um]** noticeably lighter,
> and my skin just looks, **[you know]**, brighter in the morning. **[PAUSE 1s]** Third, the price.
> **[uh]** It's twenty-eight dollars for a one-ounce bottle, which lasted me about six weeks.
> **[PAUSE 3s]** Would I buy it again? **[um] [PAUSE 1s]** Honestly, yes. If you have dull skin or dark
> spots, this is **[like]** a really easy one to add to your routine. **[PAUSE 2s]** Link is below.

### Script B (CC03 retakes)

Each line marks the take that should be **CUT** and the one that should be **KEPT**. Read straight
through without stopping the recording.

1. *Exact restart:* "This cleanser is— This cleanser is the one I use every single night."
   (cut the first "This cleanser is—")
2. *False start mid-word:* "The pack— the packaging is fully recyclable." (cut "The pack—")
3. *Paraphrased retake:* "It foams up really quick and it's, um— actually let me say that again.
   **[PAUSE 2s]** It lathers fast and rinses off clean." (cut from "It foams" through "say that again")
4. *Flub + laugh:* "I've been using it for three weaks— *(laugh)* okay. I've been using it for three
   weeks." (cut the first attempt and the laugh)
5. *Long-pause retake:* "My skin feels tight after— **[PAUSE 3s]** My skin never feels tight or dry after
   using it." (cut the first attempt and the pause)
6. *Emphasis, KEEP it:* "It's very, very gentle." (nothing cut)
7. *Emphasis, KEEP it:* "No, no, no, you don't need a toner after this." (nothing cut)
8. *Explicit cue:* "And the best part is the scent, which— wait, cut that. **[PAUSE 1s]** The best part
   is that it's fragrance-free." (cut from "And the best part" through "cut that")
9. *Two full takes, second is better:* "If you have sensitive skin you should try it." **[PAUSE 2s]**
   "If you have sensitive skin, you need to try this one." (cut the first full sentence)

### Script C (CC10 noise clips)

> This is a sound test for CreatorCut. The quick brown fox jumps over the lazy dog. I'm speaking at my
> normal volume, about an arm's length from the phone. One, two, three, four, five.

---

## Getting the files to your PC

1. Install **Apple Devices** from the Microsoft Store (it provides the iPhone USB driver).
2. Connect the iPhone by USB, unlock it and tap **Trust**.
3. In File Explorer: **This PC → Apple iPhone → Internal Storage → DCIM**, then copy the `.MOV` files.
   - Don't use AirDrop alternatives, messaging apps, email, Google Photos or the iCloud website. They
     often recompress video.
4. Put them in **`C:\CreatorCut\fixtures\raw\`** and rename them with the clip ID first, keeping the
   original name, e.g. `CC03_IMG_4821.MOV`.

**Please don't upload the videos to GitHub or send them to me.** CreatorCut processes video on your PC,
and your face and voice shouldn't sit in a repo. What I need is the **probe report**, which contains
only technical metadata (resolution, codec, HDR, frame rate). The probe removes location/GPS tags and
shows your home folder as `~`.

## Running the probe

1. Install FFmpeg (personal dev use, see decision CC-D2): open PowerShell and run
   `winget install Gyan.FFmpeg`, then **close and reopen** PowerShell.
2. Download `tools/creatorcut/probe.ps1` from the repo branch (GitHub → file → *Download raw file*)
   into, for example, `C:\CreatorCut\`.
3. Run it in PowerShell:
   ```powershell
   cd C:\CreatorCut
   Unblock-File .\probe.ps1
   powershell -NoProfile -ExecutionPolicy Bypass -File .\probe.ps1 -FixturesDir C:\CreatorCut\fixtures\raw
   ```
   It takes about a minute plus a few seconds per clip. It only reads and reports. The one exception
   is a 5-second synthetic test video in `%TEMP%`, which it deletes.
4. Paste the contents of `%USERPROFILE%\CreatorCut\probe\probe-report.txt` into the chat.

You can run the probe **before filming** (without `-FixturesDir`) to check the PC, and again after.

## Notes I need from you (short is fine)

Copy this into a note or the chat once you've filmed:

```
CC02: any place you didn't follow the markers?
CC03: any line you skipped or changed?
CC04: what would you cut? Rough times are fine, e.g. "0:40 restarted intro", "cut the shipping part".
CC11: same, roughly.
CC12a–e: anything unusual?
General: your normal camera (front/rear), HDR on/off, mic, and do you ever shoot ProRes?
```

Exact word-level labels come later. Once transcription works (Phase 2), the tool proposes labels and
you confirm or correct them in a review pass. Those confirmed labels become the ground truth.
