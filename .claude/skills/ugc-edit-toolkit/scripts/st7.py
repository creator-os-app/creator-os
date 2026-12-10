#!/usr/bin/env python3
"""Streaks Rayquaza 4-pack, TAKE 2 (Dec 10, Muse post zgfkau): streaks-rayquaza-v3. Same recording/format as st6.py (v1/v2 = take 1).
Take 2: 'You open real card packs on your phone, the cards ship to your door, that's Streaks.' | 'Four packs, one shot.' | [stakes line 'Whatever's in here decides my day' dropped for the 8 s rule] |
'Rayquaza EX, $328,' | '538 total from four packs.' 'I didn't expect to pull this from a phone app.' | closer cut at the Streaks/today dip (26.13).
python3 st7.py <WORKDIR>   WORKDIR/src: face2.mp4 rec.mp4, WORKDIR/tx/face2.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st3, st4
st3.OVR.update({('face2.mp4', 7.04): "that's", ('face2.mp4', 26.10): None, ('face2.mp4', 18.64): None})
st3.EXTRA['face2.mp4'] = [[19.55, 20.35, '$538']]   # Whisper put '538' at 18.64 (real ~19.55)
CROP = 'crop=720:720:0:160,scale=%d:%d:flags=lanczos:in_range=pc:out_range=tv' % (st3.D, st3.D)
st4.mk('rayquaza-v3', [('face2.mp4', 3.62, 8.20), ('face2.mp4', 9.32, 10.88), ('face2.mp4', 13.52, 16.20), ('face2.mp4', 19.47, 24.75), ('face2.mp4', 25.22, 26.13)],
       'rec.mp4', anim=(4.2, 10.9), result=(10.9, 21.8), t_res=6.0, pack=(0.0, 4.2), t_tap=1.5)
st3.BY = 260; st3.CAP_C = 1500; st3.TAIL = 1.0
if __name__ == '__main__':
    st3.FACE_WIDE = CROP
    st3.main('streaks-rayquaza-v3', sys.argv[1])
