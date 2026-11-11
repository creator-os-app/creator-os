# CreatorCut — Decision Log

| ID | Decision | Status | Date |
|---|---|---|---|
| CC-D1 | **Licence posture: proprietary-compatible.** CreatorCut may depend only on MIT / BSD / Apache-2.0 / ISC / Zlib / PSF code, MPL-2.0 libraries used unmodified, and LGPL components used via subprocess or dynamic linking. No GPL / AGPL / non-commercial (NC) code or model weights in anything we ship. RoughCut and VibeCut (GPL-3.0-only) are idea references only: no code is copied, translated or paraphrased from them. MakeMyClip (MIT) code may be reused with its copyright notice kept in `THIRD_PARTY_NOTICES`. | Approved by founder | 2026-11-11 |
| CC-D2 | **FFmpeg build: LGPL** for anything we package (e.g. BtbN `win64-lgpl-shared`), invoked as a subprocess. H.264/HEVC encoding uses NVENC (`h264_nvenc` / `hevc_nvenc`), with no libx264/libx265. A user-installed GPL FFmpeg may be used for personal development and testing but is never bundled. | Approved by founder | 2026-11-11 |
| CC-D3 | **Architecture:** local TypeScript engine (HTTP/WebSocket on 127.0.0.1 with a token) → browser UI + Electron desktop shell; Python AI worker (CUDA) for models; FFmpeg subprocess for media. The timeline is non-destructive with forward/inverse op batches. AI output is a reviewable proposal and applies as one undo step. See `01-repository-research.md` §3. | Approved by founder | 2026-11-11 |
| CC-D4 | **Every new dependency or model weight gets a licence check** against CC-D1 before it is added, recorded in `THIRD_PARTY_NOTICES` / a model catalog with source URL, licence and pinned hash. | Follows from CC-D1 | 2026-11-11 |
| CC-D5 | **Test footage stays off GitHub.** Fixture videos live on the founder's PC; only metadata (ffprobe summaries) and hand-written labels are committed. | Proposed | 2026-11-11 |
