# CreatorCut — Repository Research & Architecture Proposal

Status: **Research only. Nothing is implemented.** Awaiting approval before any build work.
Date: 2026-11-11

Honesty labels follow the Creator OS convention: Designed / Implemented / Tested / Working / Deployed.
Everything below is **Designed** at most.

---

## 0. Method and limits

- Each repository was shallow-cloned **read-only into a scratch directory outside this repo**, with
  bounded history fetched for activity analysis. **No code was executed, installed, or copied into
  creator-os.** No third-party test suites were run (that would mean executing untrusted code), so
  test numbers below are *static counts of test functions*, not pass results.
- Features were judged from source, not READMEs. "Implemented in code" means the code path exists
  and is wired to a tool/UI; it does **not** mean we verified it works on Windows.
- Licence findings are engineering analysis, not legal advice. Anything we ship commercially should
  get a lawyer's review of the final dependency list.

Snapshot (HEAD at time of inspection):

| | MakeMyClip/editor | AH64-dll/OpenEdit | roughcut-ai-local-first-editor | canhta/vibecut |
|---|---|---|---|---|
| Licence | **MIT** | **MIT + MPL-2.0 + OFL-1.1** (+ GPL-3 runtime download) | **GPL-3.0-only** | **GPL-3.0-only** |
| Language | TypeScript (Node ≥ 24) | Python 3.11+ (+ Node, MLT) | Rust (Tauri 2) + React | Rust (egui/wgpu) |
| First → last commit | 2026-05-27 → 2026-11-07 | 2026-07-14 → 2026-10-17 | 2026-06-10 → 2026-11-08 | 2026-11-04 → 2026-11-11 |
| Commits | 156 | 631 | 175 | 1,176 (in **7 days**) |
| Contributors | 1 effectively (155/156) | 1 human + coding agent ("bandit31" 493, "opencode" 27) | 1 | 1 (two identities) + coding agent |
| Releases | v0.0.1 → v0.4.1, npm, semantic-release | v1.3.0, v1.3.1 tags (pyproject says 1.4.0) | v0.1.0, v0.2.0 (.dmg, macOS only) | only `nightly` + a fixtures tag |
| Static test count | ~698 (vitest) | ~1,508 (pytest) | ~229 (Rust) | ~1,938 (Rust incl. proptest) |
| CI OS | Ubuntu only | Ubuntu + **Windows** + macOS | mac/Ubuntu/Windows (core tests only, without whisper) | Ubuntu + **Windows** + macOS |
| Size | 2.6 MB | 54 MB | 21 MB | 31 MB |

---

## 1. Repository comparison

### Requirements coverage (from source inspection)

Legend: ✅ implemented in code · ◐ partial / naive · 🍎 macOS-only · ✗ not found

| Requirement | MakeMyClip | OpenEdit | RoughCut | VibeCut |
|---|---|---|---|---|
| Local processing | ✅ | ✅ | ✅ | ✅ |
| Browser interface | ✅ React UI on 127.0.0.1 | ✅ FastAPI-served UI | ✗ (Tauri webview only) | ✗ native egui |
| Windows desktop app | ✗ | ◐ zip + PowerShell installer, opens browser | ✗ no Windows release | ◐ Windows package via nightly |
| FFmpeg rendering | ✅ CLI subprocess | ✅ via MLT/melt + FFmpeg | ✅ CLI subprocess | ✅ linked libav (LGPL build) |
| GPU encode (NVENC) | ✗ | ◐ referenced, "not guaranteed" | ✗ | ✅ h264_nvenc/amf/mf fallbacks |
| AI transcription | ✅ whisper.cpp (user installs) | ◐ optional faster-whisper | ✅ whisper-rs in-process | ✅ whisper-rs + sherpa-onnx |
| Word-level timestamps | ✅ whisper `-ml` | ◐ | ✅ + wav2vec2 forced alignment | ✅ + candle alignment |
| Silence removal | ✅ | ✅ | ✅ (transcript gaps) | ◐ |
| Filler-word removal | ✗ | ◐ word list in agent skill | ✅ stoplist + waveform snapping | ✅ `fillers` module |
| Retake detection | ◐ exact adjacent repeat of 2–12 words only | ◐ | ✅ segment similarity ≥ 0.93 | ◐ |
| Word-level captions | ✅ burned (drawtext) | ✅ | ◐ SRT export | ✅ styled, bilingual |
| Face tracking | ✗ | ◐ OpenCV grabCut object tracking, no face detector | 🍎 Apple Vision; returns "Unavailable" on Windows | ✅ YuNet + SFace re-ID (ONNX via tract) |
| Automatic zooms | ✗ (manual Ken Burns only) | ✗ | ◐ 9:16 crop framed on face (macOS only) | ◐ shorts reframing |
| Background removal | ✗ (chroma key only) | ✗ | ✗ | ✗ (chroma key + masks) |
| Audio enhancement | ✗ | ✗ | ✗ | ◐ loudness normalisation only |
| Batch editing | ◐ via agent | ◐ | ✅ batch cuts / shorts | ✅ shorts batch export |
| Reversible timeline | ✅ forward/inverse op log, crash reconcile | ✅ edit graph + history | ✅ undoable edits | ✅ multitrack undo |
| Local project storage | ✅ JSON files | ✅ SQLite + files | ✅ SQLite | ✅ project crate |
| AI-directed editing | ✅ via external agent (MCP) | ✅ MCP + built-in agent | ✅ local LLM (Ollama/llama.cpp) + MCP | ✅ MCP + CLI |
| NLE export (FCPXML/Premiere) | ✅ | ✗ | ✅ (XML, FCPXML, EDL, OTIO) | ✗ |

**No repository covers background removal or real audio enhancement (denoise/voice isolation), and none
has face-driven automatic zoom working on Windows.** Those are ours to build regardless of foundation.

### Per-repository assessment

**MakeMyClip/editor — best engineered small core, cleanest licence.**
- Real strengths: a well-designed non-destructive timeline document with an op log of
  forward/inverse batches and a revision counter that detects a crash between file writes
  (`src/timeline/doc-op-log.ts`); a compile step from document to FFmpeg plan; FCPXML 1.10 and
  xmeml export; filter-string escaping tests; a `doctor` setup check. Windows binary discovery
  (winget/Scoop/Chocolatey paths) exists in code.
- Weak spots: CI is Ubuntu-only, so Windows is untested. Retake detection only catches *exact*
  immediate repeats ("I want to show, I want to show you"); paraphrased retakes are missed. No filler
  words, face work, background removal, audio enhancement or GPU encode. No LLM of its own; the
  "AI editing" is an external agent calling its tools. Captions use `drawtext`, which the bundled
  `ffmpeg-static` build lacks.
- Licence catch: the MIT package depends on **`ffmpeg-static`, which is GPL-3.0-or-later** and downloads
  a GPL FFmpeg build.
- Maintenance: active (65 commits this month), single maintainer → bus-factor 1.

**AH64-dll/OpenEdit — broad but heavy and risky.**
- Real strengths: Windows is in the CI matrix and the release workflow builds a Windows x64 zip;
  large pytest suite; durable render jobs; preview caching.
- Weak spots: the stack is very heavy (Python + Node 24 + downloaded Shotcut/MLT runtime +
  Playwright Chromium + optional Remotion). Most commits come from a coding agent at very high
  velocity (468 in July), followed by a stabilisation report listing API breaks. No commits since
  2026-10-17. No face detection, background removal or audio enhancement.
- **Security red flag:** the most recent commit ("Add token file requested by user") adds
  `thk_live_token.txt` to the repository root. The filename and prefix suggest a live credential in a
  public repo. I did not read its contents. This is a supply-chain hygiene concern: we should not
  run this project's installer, which downloads runtimes.
- Licence: the package is MIT, but it vendors MPL-2.0 code (file-level copyleft) and an OFL font, its
  installer pulls a GPL-3 Shotcut runtime, and an optional Remotion path is under Remotion's own
  source-available licence, which requires a paid company licence above a small headcount.

**RoughCut — closest product fit to UGC talking-head editing, but GPL and macOS-only.**
- Real strengths: the most complete rough-cut logic (silence + fillers snapped to the waveform +
  similarity-based takes); forced alignment with wav2vec2; a semantic "make this N minutes" planner;
  hybrid BM25 and embedding transcript search; shorts with face framing; NLE exports; local LLM via
  Ollama or llama.cpp.
- Weak spots: releases ship only as a macOS `.dmg`. Face detection is **Apple Vision only**, and on
  Windows the code returns `Unavailable("face detection needs macOS")`. Windows CI only runs core
  tests without the whisper feature. There is no browser UI, because the frontend is bound to Tauri
  IPC. Single maintainer.
- Licence: **GPL-3.0-only.**

**VibeCut — most technically ambitious, too young to depend on.**
- Real strengths: a native Rust editor with strict lints (`unsafe` forbidden, no `unwrap`), cargo-deny,
  and a careful **LGPL-only FFmpeg build** (`--disable-gpl --disable-nonfree`), with NVENC → AMF → Media
  Foundation encoder fallback on Windows. ONNX face detection (YuNet), face re-ID (SFace), CLIP, and
  a model catalog that records licence provenance for each model.
- Weak spots: the entire history is 7 days old (1,176 commits). No versioned release exists. The UI is
  native egui, so there is no browser interface. The Light-ASD active-speaker model is "intentionally
  absent" from the catalog. No background removal or denoise.
- Licence: **GPL-3.0-only.**

---

## 2. Recommended foundation

**Recommendation: build CreatorCut as an independent codebase. Do not fork any of the four.**
Use them as follows:

| Repo | Role | Why |
|---|---|---|
| MakeMyClip | **Design reference; selective MIT reuse is allowed** (with copyright notice) | Its timeline op-log, compile-to-FFmpeg and FCPXML ideas match our needs. MIT allows reuse. We'd drop `ffmpeg-static`. Because it is small and young, reimplementing the ideas may be as cheap as importing them; decide module by module. |
| RoughCut | **Study only (ideas, no code)** | Best rough-cut heuristics, but GPL-3.0-only and macOS-centric. |
| VibeCut | **Study only (ideas, no code)** | Good reference for an LGPL FFmpeg build, encoder fallback and a model-licence catalog. GPL-3.0-only and one week old. |
| OpenEdit | **Avoid** | Heavy stack, agent-generated churn, committed credential, mixed licences. |

Why not fork:
1. **Licence posture.** Creator OS is a company product (`creator-os-app` org). Forking either GPL
   project makes CreatorCut GPL-3.0 the moment we distribute it. GPL obligations apply only when the
   software is distributed, so private single-user use is legally fine. But that would block any
   future closed or commercial distribution. **This is your decision** (see §4, Decision D-1).
2. **Platform fit.** None of the four delivers browser UI + Windows desktop + CUDA/NVENC together.
   The two with the best AI logic (RoughCut, VibeCut) have no browser UI, and RoughCut's face path
   is macOS-only.
3. **Maturity.** All four are under six months old, three have one maintainer, and two show
   agent-generated commit velocity. None is a stable upstream to track.

---

## 3. Proposed architecture

One local engine, two front doors (browser and desktop), and a separate GPU worker.

```
┌──────────────── Windows 11 PC ─────────────────────────────────────────────┐
│                                                                            │
│  Browser (Chrome/Edge)          Desktop app (Electron shell)               │
│        │  http://127.0.0.1:<port> + token   │ same UI, native dialogs/tray │
│        └───────────────┬────────────────────┘                              │
│                        ▼                                                   │
│  ┌─────────── Engine (Node/TypeScript, local HTTP + WebSocket) ─────────┐  │
│  │ Project store   Timeline doc + op log (undo/redo, AI proposals)      │  │
│  │ Media ingest    ffprobe, iPhone HEVC/HDR/VFR handling, proxies       │  │
│  │ Job queue       CPU pool + GPU semaphore (1 heavy GPU job at a time) │  │
│  │ Render compiler timeline → FFmpeg filtergraph / ASS captions         │  │
│  │ AI director     LLM → validated edit ops (never raw FFmpeg)          │  │
│  │ MCP server      optional: Claude Desktop/Code can drive the editor   │  │
│  └──────┬───────────────────────────┬───────────────────────────────────┘  │
│         │ spawn (args array)        │ JSON-RPC over stdio / localhost      │
│         ▼                           ▼                                      │
│   FFmpeg / ffprobe            AI worker (Python, CUDA)                     │
│   (LGPL build, NVENC/NVDEC)    ASR + alignment, VAD, filler classifier,    │
│                                face detect/track, segmentation, denoise    │
│                                LLM runtime: llama.cpp server (local)       │
│                                                                            │
│  Storage: %USERPROFILE%\CreatorCut\<project>\                              │
│    project.json (timeline doc) · oplog.json · project.sqlite (transcripts, │
│    analysis caches, jobs) · proxies\ · cache\ · exports\                   │
│    Source media is never modified.                                         │
└────────────────────────────────────────────────────────────────────────────┘
```

Key decisions (proposed):

- **Engine in TypeScript (Node LTS).** It shares types with the React UI and the existing Creator OS
  Next.js/TS stack, and it is where MakeMyClip's MIT design can be reused.
- **AI in a separate Python worker.** The useful models (faster-whisper/CTranslate2, onnxruntime-gpu,
  MediaPipe, DeepFilterNet) live in Python with CUDA support. The worker is stateless and per-job:
  input files go in, JSON or mask videos come out. It can crash without corrupting a project.
- **FFmpeg runs as a subprocess, never linked.** This keeps a clean licence boundary and lets us swap
  builds. Arguments are passed as an array (no shell), and filtergraphs go through an escaping layer
  with tests.
- **Desktop shell: Electron.** It runs the Node engine natively. Tauri would need a Node sidecar
  anyway, and app size doesn't matter next to multi-GB models. The same UI build serves the browser.
- **Reversible timeline.**
  - Source media is immutable.
  - The timeline is a JSON document of clips that reference source ranges.
  - Every change is an op batch with forward and inverse ops.
  - AI output is a **proposal** (diff + reasons + confidence) that the user accepts as a single undo
    step.
  - Analysis results (transcripts, faces, masks) are cached by content hash and model version, so
    undo never re-runs AI.
- **AI-directed editing.** The LLM gets a compact transcript and analysis summary plus a tool schema,
  and emits ops. Ops are validated (schema, time bounds, no overlaps) before they can become a
  proposal. Two backends:
  - **Local (default, $0):** llama.cpp with a 7–8B Apache-2.0 model.
  - **Claude API (optional):** under the Creator OS AI spend cap (D-015).
- **Render path for iPhone 17 Pro footage:**
  1. Probe colour (HLG/Dolby Vision, 10-bit HEVC), rotation and VFR.
  2. Normalise to a CFR mezzanine or proxy.
  3. Tone-map HDR → SDR (libplacebo or zscale) when exporting SDR.
  4. Encode with `hevc_nvenc`/`h264_nvenc`.
  5. Verify the output with ffprobe.
- **Security:** bind to 127.0.0.1 only, require a per-install token for the HTTP API and the MCP
  server, never open a shell, and restrict file access to allowed project and media roots.

---

## 4. Licence compliance report

### Decisions required from you

- **D-1 Licence posture for CreatorCut.**
  - **(a)** Keep it proprietary-compatible (recommended): use only MIT/BSD/Apache/ISC/MPL-unmodified
    deps, and treat LGPL as dynamic/subprocess only. Allows future commercial distribution.
  - **(b)** Make it GPL-3.0: we could reuse RoughCut and VibeCut code, but we must release source to
    anyone we distribute to.
- **D-2 FFmpeg build.**
  - LGPL build (e.g. BtbN `win64-lgpl-shared`): loses `libx264`, so H.264 comes from NVENC.
  - GPL build (Gyan full): adds x264/x265/vid.stab, but must never be redistributed with a
    proprietary app without GPL compliance.
  - Recommendation: LGPL for anything we ship, and allow the user's own installed GPL FFmpeg for
    personal use.

### Source repositories

| Repo | Licence (verified in LICENSE / manifest) | Reuse in a proprietary-compatible CreatorCut | Notes |
|---|---|---|---|
| MakeMyClip/editor | MIT | **Allowed** with the MIT notice kept | Drop `ffmpeg-static` (GPL-3.0-or-later, verified on npm). Runtime deps hono, @modelcontextprotocol/sdk, execa, zod are MIT. |
| AH64-dll/OpenEdit | MIT, plus vendored MPL-2.0 (Diffusion), OFL-1.1 font | MIT parts allowed; MPL files must stay MPL and source-available; Shotcut/MLT runtime is GPL-3; Remotion has separate commercial terms | Not recommended (see security flag). |
| RoughCut | GPL-3.0-only | **Not allowed** (ideas only) | Algorithms and ideas aren't copyrightable; code and expression are. Write our own implementation from requirements, not by translating their files. |
| VibeCut | GPL-3.0-only | **Not allowed** (ideas only) | Same. Its model-licence catalog is a pattern worth copying in concept. |

### Model licences (each is a separate gate; recheck at adoption time)

| Use | Candidate | Licence | Verdict |
|---|---|---|---|
| ASR | OpenAI Whisper weights (large-v3, large-v3-turbo) | MIT | ✅ |
| ASR runtime | whisper.cpp / faster-whisper + CTranslate2 | MIT / MIT | ✅ |
| Verbatim ASR (keeps "um") | CrisperWhisper | **CC-BY-NC-4.0** | ❌ non-commercial; personal evaluation only |
| Alignment | WhisperX code; torchaudio wav2vec2 pipeline weights | BSD-2; verify per checkpoint | ◐ check each checkpoint |
| VAD | Silero VAD | MIT | ✅ |
| Face detect | MediaPipe Face Detector / OpenCV YuNet | Apache-2.0 / MIT | ✅ |
| Face models to avoid | InsightFace pretrained packs | non-commercial | ❌ |
| Detectors to avoid | Ultralytics YOLOv8/11 | **AGPL-3.0** | ❌ |
| Segmentation (fast) | MediaPipe Selfie Segmenter | Apache-2.0 | ✅ |
| Segmentation (quality) | BiRefNet / MODNet | MIT / Apache-2.0 | ✅ verify weights |
| Video matting to avoid | RobustVideoMatting | **GPL-3.0** | ❌ under D-1(a) |
| SAM 2 | Meta SAM 2 | Apache-2.0 | ✅ (heavy) |
| Denoise | DeepFilterNet / RNNoise (FFmpeg `arnndn`) | MIT-Apache / BSD | ✅ |
| Voice isolation | Demucs | MIT | ✅ (heavy) |
| NVIDIA Broadcast/Maxine SDK | proprietary EULA | ◐ review before use |
| Local LLM | Qwen-family models (Apache-2.0 variants) | Apache-2.0 | ✅ check the exact model card |
| Local LLM | Llama / Gemma | custom licences | ◐ allowed, with conditions |

---

## 5. Dependency list (proposed; nothing installed yet)

| Layer | Dependency | Licence | Purpose |
|---|---|---|---|
| Engine | Node.js LTS, TypeScript | MIT, Apache-2.0 | runtime |
| Engine | Hono (or Fastify) | MIT | local HTTP/WebSocket API |
| Engine | zod | MIT | op and schema validation |
| Engine | better-sqlite3 | MIT | project index, transcripts, jobs |
| Engine | execa | MIT | safe subprocess spawning |
| Engine | @modelcontextprotocol/sdk | MIT | optional MCP surface |
| UI | React, Vite | MIT | browser UI |
| UI | wavesurfer.js (or custom canvas) | BSD-3 | waveform |
| Desktop | Electron, electron-builder | MIT | Windows app and installer |
| Media | FFmpeg/ffprobe, LGPL build | LGPL-2.1+ | decode, filter, NVENC encode |
| Media | libass (inside FFmpeg) | ISC | word-level styled captions |
| AI worker | Python 3.11/3.12 | PSF | runtime |
| AI worker | faster-whisper + CTranslate2 (CUDA 12, cuDNN) | MIT; NVIDIA EULA for CUDA libs | transcription |
| AI worker | onnxruntime-gpu | MIT | face, segmentation, VAD models |
| AI worker | MediaPipe | Apache-2.0 | face landmarks, selfie segmentation |
| AI worker | OpenCV (headless) | Apache-2.0 | tracking, smoothing |
| AI worker | DeepFilterNet | MIT/Apache-2.0 | speech enhancement |
| AI worker | Silero VAD | MIT | speech/silence |
| LLM | llama.cpp (server) | MIT | local LLM |
| Test | Vitest, Playwright, pytest | MIT | tests |

Excluded on purpose: `ffmpeg-static` (GPL), Ultralytics (AGPL), RVM (GPL), InsightFace weights (NC),
CrisperWhisper (NC), Remotion (commercial terms).

---

## 6. Development roadmap

Each phase ends with **acceptance tests on your real iPhone footage on your PC**. A phase is not
"Working" until those pass.

| Phase | Scope | Exit criteria |
|---|---|---|
| **P0 — Decisions & fixtures** (≈1 wk) | Settle D-1 and D-2; record a fixture set on the iPhone 17 Pro (HDR/SDR, 4K30/60, ProRes if used, VFR, portrait/landscape, scripted retakes + fillers + pauses); write a ground-truth annotation; Windows environment probe script (FFmpeg build, NVENC/NVDEC, CUDA, driver, VRAM) | Probe report from your PC; fixture set with human-labelled fillers, retakes, pauses |
| **P1 — Engine core** | Project storage, ingest/probe, iPhone colour/rotation/VFR handling, proxies, timeline doc + op log, FFmpeg render with NVENC, ffprobe verification, minimal browser UI (import, transcript-less timeline, preview, export) | Cut a 10-min 4K HDR clip to SDR 1080×1920 with A/V sync within ±1 frame; undo/redo property tests pass |
| **P2 — Transcript editing** | AI worker, transcription with CUDA, word alignment, transcript-driven cuts, silence removal (VAD + energy), word-level captions (ASS, styled) | WER and word-timing error measured on fixtures; captions within ±80 ms of speech |
| **P3 — Rough cut AI** | Filler detection (ASR + acoustic), retake detection (fuzzy + semantic), proposal review UI, AI director (local LLM → validated ops; optional Claude) | Precision/recall on labelled fixtures reported; every AI change reviewable and undoable in one step |
| **P4 — Look & sound** | Audio chain (denoise → EQ/de-ess → loudnorm −14 LUFS), face detection + smoothed tracking, automatic punch-in zooms and 9:16 reframing | No visible jitter (measured crop-path smoothness); loudness within ±1 LU |
| **P5 — Background & batch** | Background removal/replacement (segmentation + temporal smoothing), batch queue with presets, Electron packaging + installer | Batch of 10 clips runs unattended with resume after crash |
| **P6 — Beyond Cut.ai** | NLE export (FCPXML/xmeml), B-roll and overlay suggestions, hook/shorts finder, style memory per creator, Creator OS integration | Defined with you after P5 |

---

## 7. Performance risks (for your hardware)

| Risk | Detail | Mitigation |
|---|---|---|
| **CPU is the bottleneck** | Ryzen 7 2700X (Zen+, 8C/16T, 2018). FFmpeg filters (scale, overlay, `zoompan`, subtitles, tone-mapping) run on the CPU even when NVDEC/NVENC handle decode and encode. | Do analysis and preview on 1080p proxies. Keep frames on the GPU where possible (`scale_cuda`, libplacebo/Vulkan tone-mapping). Avoid `zoompan`, which is slow and jitters; use crop+scale expressions or a GPU path. |
| **iPhone footage formats** | 10-bit HEVC HDR (Dolby Vision/HLG) and VFR. Possibly ProRes/ProRes Log on Pro models. | RTX 3060 NVDEC handles HEVC Main10; **ProRes has no NVDEC support**, so it is decoded on the CPU (slow at 4K). Normalise once to a mezzanine/proxy. Handle VFR→CFR explicitly to avoid A/V drift. Get HDR→SDR tone-mapping right or colours come out washed out. |
| **VRAM contention** | The RTX 3060 has 12 GB (check: an 8 GB variant exists). large-v3-turbo (~2–3 GB), an 8B Q4 LLM (~5–6 GB) and segmentation can't all stay resident while NVENC is running. | GPU scheduler with one heavy model at a time, unloading models between stages. |
| **NVENC limits** | Ampere has no AV1 encode. Consumer drivers cap concurrent NVENC sessions. Batch jobs could hit that cap. | Limit encode concurrency in the queue. Use HEVC/H.264 output. |
| **Per-frame AI throughput** | Background removal on 4K60 frames: piping raw RGB through processes is about 1.5 GB/s. | Run segmentation at reduced resolution, upscale and feather the mask, then composite in FFmpeg. Process only selected clips. Cache masks. |
| **Whisper drops fillers** | Whisper is trained to produce clean text and often omits "um"/"uh". Filler detection can't rely on ASR text alone. | Combine prompting, an acoustic filler/disfluency classifier on gaps (VAD + energy), and review UI. Measure recall on fixtures. |
| **Whisper hallucination on silence** | Long pauses can produce invented text. | Gate with VAD and check timestamps against audio energy. |
| **Disk I/O** | 4K HEVC footage is large and proxies double it. | Put projects and cache on an SSD; set cache size limits. |
| **Python packaging on Windows** | CUDA/cuDNN DLLs and wheels add multiple GB, and version conflicts are common. | Bundle an embedded Python environment. Pin versions in a lockfile. A `doctor` command verifies the setup. |

---

## 8. Testing strategy

1. **Unit:** op-log invariants with property tests (apply + inverse = identity; undo/redo
   round-trips; crash between writes reconciles), timeline → filtergraph compiler, FFmpeg argument
   escaping, caption layout.
2. **Golden media:** synthetic fixtures generated with FFmpeg `lavfi` (beeps, colour bars, tone + silence
   patterns) for exact cut-point and A/V-sync assertions, plus your labelled iPhone fixture set for
   real-world checks. Fixture licences are recorded.
3. **Render verification:** every export is checked with ffprobe (duration, streams, colour tags,
   CFR), A/V sync is measured by detecting beeps against flashes, and frames at cut boundaries are
   compared by SSIM/hash to spot glitches.
4. **AI quality metrics:** WER and word-timing error for ASR; precision and recall for silence,
   fillers and retakes against human labels; face-track jitter and crop-path smoothness; loudness
   (LUFS) and before/after noise estimates. Metrics are tracked per model version so regressions are
   visible.
5. **Integration and E2E:** Playwright against the browser UI (import → rough cut → undo → export),
   plus an Electron smoke test.
6. **Platform:** GitHub Actions `windows-latest` covers CPU paths (no GPU there). GPU and performance
   tests run on your PC through a local benchmark command that writes a report, and those results are
   checked in.
7. **Honesty gate:** a feature can be labelled **Working** only after it passes on your PC with your
   footage. Until then the UI labels it experimental.

---

## Next step

Approval needed on:
- **D-1:** licence posture (recommend proprietary-compatible).
- **D-2:** FFmpeg build (recommend LGPL, NVENC).
- The architecture: TS engine + Python AI worker + Electron + browser.
- Starting **P0**, which needs fixture footage from you.

No implementation starts before approval.
