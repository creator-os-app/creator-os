#!/usr/bin/env python3
"""Streaks Rayquaza 4-pack (Dec 10, Muse packet urakl5 + Drive claude-packet-2026-12-10-streaks-rayquaza.md): streaks-rayquaza-v1.
Face take 1 (improvised opener) over the 4-pack recording; reuses st3.main (bubble, voice-only two-pass -14, small Dec 9 captions) via st4.mk.
python3 st6.py <WORKDIR>   WORKDIR/src: face.mp4 rec.mp4, WORKDIR/tx/face.json (tr2.py)
Result grid layout (SCR crop): row-1 price y~740, row-2 art ends ~1540, row-2 price ~1590, Vault/Sell ~1840 -> caption band centred y1500 (above the row-2 price)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st3, st4
st3.OVR.update({('face.mp4', 24.42): '$538', ('face.mp4', 28.66): None, ('face.mp4', 15.42): None})   # closer is exactly "Go download Streaks." ('today' cut from the audio at 28.72)
CROP = 'crop=720:720:0:160,scale=%d:%d:flags=lanczos:in_range=pc:out_range=tv' % (st3.D, st3.D)
# face pieces on RMS speech windows: opener (his 'All right,' dropped) | 'Four packs at once.' | 'Let's see what I get.' | reaction 19.0-27.4 (pauses <=0.35 s kept) | closer cut before 'today'
# screen: pack 0-4.2 (static count, 2.5x), tin + 4 flips + reveal 4.2-10.9 at 1.26x, grid with Vault/Sell visible from rec 10.8; result lands at F 7.0 (before 'Let's see what I get' ends)
st4.mk('rayquaza-v2', [('face.mp4', 4.50, 9.00), ('face.mp4', 11.25, 12.85), ('face.mp4', 15.85, 16.95), ('face.mp4', 18.95, 27.40), ('face.mp4', 27.78, 28.665)],
       'rec.mp4', anim=(4.2, 10.9), result=(10.9, 21.8), t_res=7.0, pack=(0.0, 4.2), t_tap=1.7)
st3.BY = 260; st3.CAP_C = 1500; st3.TAIL = 1.0   # v2: closer was clipped mid 'Streaks' (cut at 28.72 sat inside the next word); end at the Streaks/today dip 28.665, longer tail
if __name__ == '__main__':
    st3.FACE_WIDE = CROP
    st3.main('streaks-rayquaza-v2', sys.argv[1])
