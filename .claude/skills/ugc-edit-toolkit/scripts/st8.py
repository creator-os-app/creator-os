#!/usr/bin/env python3
"""Streaks Charizard Delta Species (Dec 10, Muse post wquw1r + Drive claude-packet-2026-12-10-streaks-charizard-delta.md): streaks-charizard-delta-v1.
PSA 9 Charizard (Delta Species) $6,960 result. Face take = joinparts of part0+part1 (40.6 s); recording 19.7 s with notification banners at rec 7.8-9.25 and 14.4-15.7 (cut around them).
python3 st8.py <WORKDIR>   WORKDIR/src: face.mp4 rec.mp4, WORKDIR/tx/face.json (tr2.py)
Result slab layout (SCR crop): PSA label y~220-390 (MINT 9 at x 720-810), price ~1380, name ~1545, buttons ~1780 -> bubble BY=400 (below the label), captions centred y1270."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st3
from st3 import Q
st3.OVR.update({('face.mp4', 6.32): "that's", ('face.mp4', 5.84): None, ('face.mp4', 24.04): 'dollars.', ('face.mp4', 36.84): None, ('face.mp4', 38.10): None})
st3.EXTRA['face.mp4'] = [[37.85, 38.30, 'Guys,'], [39.00, 39.22, 'go']]   # Whisper put 'guys'/'go' at 36.84/38.10 (real 37.85/39.0)
CROP = 'crop=720:720:0:160,scale=%d:%d:flags=lanczos:in_range=pc:out_range=tv' % (st3.D, st3.D)
# face pieces on RMS runs: explainer 'You open real card packs on your phone,' + 'that's Streaks' (the 'card shipped to your door' line dropped, ~1.9 s: it pushed the result past 8 s)
# | hook 'Legendary Charizard Pack, whatever comes out of this box, I'm keeping it.' | 'Delta Species Charizard, PSA 9, six thousand nine hundred and sixty dollars' (pauses tightened)
# | 'Oh my god' + hand-on-face beat (cut to 1.2 s) | 'I just pulled this from a phone app.' | 'Guys, go download Streaks.'  ('This is crazy' dropped for the 20 s limit)
FACE = [(2.85, 4.85), (6.28, 7.35), (8.62, 12.25), (17.48, 19.45), (19.58, 20.80), (21.38, 22.65), (22.88, 24.92), (27.42, 28.60), (29.45, 30.65), (32.42, 34.02), (37.72, 38.38), (38.88, 40.20)]
face = [('face.mp4', Q(a), Q(a) + Q(b - a)) for a, b in FACE]; ftot = sum(b - a for _, a, b in face)
T_RES = Q(6.7)       # result lands (rec 7.35) while the hook finishes; before the 8 s limit
# screen: pack 0-1.9 (1x), box + teaser cards 1.9-7.35 (1.14x), result confetti 7.35-7.78, [banner 7.8-9.25 cut], result 9.3-14.4, [banner 14.4-15.7 cut], result 15.75-17.6, then frozen last clean frame
screen = [(0.0, 1.9, 1.9), (1.9, 7.35, T_RES - 1.9), (7.35, 7.78, 0.43), (9.3, 14.4, 5.1), (15.75, 17.6, 1.85)]
hold = max(ftot - T_RES - (0.43 + 5.1 + 1.85), 0.2)
st3.CFG['streaks-charizard-delta-v1'] = dict(rec='rec.mp4', face=face, screen=screen, hold=hold, caps=True, suffix='', nocap=())
# NOTE: Whisper put 'PSA' at 19.26 (real ~19.7, after the cut at 19.45-19.58): patch tx/face.json start 19.26 -> 19.70 or it shows in two pieces
st3.BY = 400; st3.CAP_C = 1270; st3.TAIL = 0.5
if __name__ == '__main__':
    st3.FACE_WIDE = CROP
    st3.main('streaks-charizard-delta-v1', sys.argv[1])
