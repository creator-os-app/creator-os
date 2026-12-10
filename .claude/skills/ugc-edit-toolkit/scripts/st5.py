#!/usr/bin/env python3
"""Streaks Slowpoke & Psyduck (Dec 9, Muse packet oc2zqw + Drive claude-packet-2026-12-09-streaks-slowpoke.md): ONE video, streaks-slowpoke-v3.
Face take 2 (cleaner reaction, no 'what?' ad-lib) over the 3-Emerald-pack recording; reuses st3.main (bubble, voice-only two-pass -14, small Dec 9 captions).
python3 st5.py <WORKDIR>   WORKDIR/src: faceSp2.mp4 recSp.mp4, WORKDIR/tx/faceSp2.json (tr2.py)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st3, st4
from st3 import Q, FPS
st3.OVR.update({('faceSp2.mp4', 18.88): 'and', ('faceSp2.mp4', 19.20): 'Psyduck', ('faceSp2.mp4', 27.28): 'Streaks', ('faceSp2.mp4', 16.34): 'get.', ('faceSp2.mp4', 20.72): 'art,', ('faceSp2.mp4', 24.76): 'phone.', ('faceSp2.mp4', 21.75): '$272!'})   # Whisper: "Slowpoke inside of GX"
CROP = 'crop=720:720:0:160,scale=%d:%d:flags=lanczos:in_range=pc:out_range=tv' % (st3.D, st3.D)
# pieces cut on RMS speech windows (-30 dB): L1 5.55-11.1, L2 13.15-16.55, L3 18.3-25.25, CTA 26.8-28.2; gaps trimmed to ~0.3 s
st4.mk('slowpoke-v4', [('faceSp2.mp4', 5.45, 11.30), ('faceSp2.mp4', 12.95, 16.70), ('faceSp2.mp4', 18.05, 25.40), ('faceSp2.mp4', 26.65, 28.40)],
       'recSp.mp4', anim=(2.5, 18.9), result=(19.0, 20.3), t_res=9.6, pack=(0.0, 2.5), t_tap=4.0)
# v4 (Andrew via Muse pj3btc: Slowpoke result card ON SCREEN by 8 s, nothing cut from the app, speed up instead; Tristen: "Andrew version"):
# pack screen 1.7x (explainer plays over it, tap at ~1.5 s), tin + flips rec 2.5-9.0 at 1.2x, tap/burst lead-in rec 18.3-19.0, result screen lands at F 7.5,
# its burst animation stretched 0.62x so it plays until the reaction starts (F 9.6, "Slowpoke" ~9.85); idle teaser wait (rec 9-18.3) skipped, the rest stays in.
CFGJ = st3.CFG['streaks-slowpoke-v4']
CFGJ['screen'] = [(0.0, 2.5, 1.5), (2.5, 9.0, 5.4), (18.3, 19.0, 0.6), (19.0, 20.3, 2.1)]
CFGJ['hold'] = max(sum(b - a for _, a, b in CFGJ['face']) - sum(d for _, _, d in CFGJ['screen']), 0.2)
st3.BY = 260
if __name__ == '__main__':
    st3.FACE_WIDE = CROP
    st3.main('streaks-slowpoke-v4', sys.argv[1])
