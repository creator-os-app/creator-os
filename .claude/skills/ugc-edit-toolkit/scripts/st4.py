#!/usr/bin/env python3
"""Streaks Dec 9 batch (Muse packets tyc1k4 + hlivu6): one complete face take per build (stakes line -> value/reaction -> closer) over a screen recording.
Reuses st3.main (bubble, voice-only two-pass -14, House Premium captions at the Dec 9 size/position).
Screen map per build: pack screen (before the tap) -> reveal animation (compressed) -> result screen held under the reaction, last frame frozen.
python3 st4.py <build> <WORKDIR>      builds: orient-v1 orient-v2 pikachu-prismatic-v1 pikachu-zekrom-v1 pikachu-surging-v1 zapdos-v1 zapdos-v2
WORKDIR/src: face*.mp4 rec*.mp4, WORKDIR/tx: tr2.py json per face take"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st3
from st3 import Q, FPS
CROP = 'crop=640:640:20:170,scale=%d:%d:flags=lanczos:in_range=pc:out_range=tv' % (st3.D, st3.D)

def mk(name, face, rec, anim, result, t_res, pack=None, t_tap=None):
    """face: [(src, a, b)] contiguous pieces; t_res: face-clock second the result screen lands; pack: (a, b) before the tap (None = recording starts mid-reveal)."""
    face = [(sp, Q(a), Q(a) + Q(b - a)) for sp, a, b in face]; ftot = sum(b - a for _, a, b in face); t_res = Q(t_res)
    screen = []
    if pack: t_tap = Q(t_tap); screen.append((pack[0], pack[1], t_tap))
    else: t_tap = 0
    screen.append((anim[0], anim[1], t_res - t_tap))
    rest = ftot - t_res; d = min(result[1] - result[0], rest); screen.append((result[0], result[0] + d, d)); hold = rest - d
    st3.CFG['streaks-' + name] = dict(rec=rec, face=face, screen=screen, hold=max(hold, 0.2), caps=True, suffix='', nocap=())

st3.OVR.update({('faceOb.mp4', 9.38): None, ('faceOb.mp4', 6.98): 'An',
    ('faceOr.mp4', 2.60): None, ('faceOr.mp4', 1.96): None, ('faceOr.mp4', 7.42): 'An', ('faceOr.mp4', 14.64): None, ('faceOr.mp4', 14.98): None,
    ('facePr.mp4', 12.49): None, ('faceZk.mp4', 4.38): None, ('faceZk.mp4', 16.03): None,
    ('faceSu.mp4', 1.42): None, ('faceSu.mp4', 10.08): None,
    ('faceZ1a.mp4', 17.38): 'download', ('faceZ1a.mp4', 17.56): None})
st3.EXTRA['faceZk.mp4'] = [[19.45, 19.72, 'Go']]
# a few words the transcript lost or heard wrong are patched above (OVR value None = drop, e.g. Whisper's 'Yo,' in silent gaps); times from RMS speech windows (50 ms, -40 dB)

mk('orient-v1', [('faceOb.mp4', 2.10, 13.67)], 'recO.mp4', anim=(6.5, 13.4), result=(13.5, 19.0), t_res=4.85, pack=(3.3, 6.5), t_tap=3.15)
mk('orient-v2', [('faceOr.mp4', 2.35, 14.05), ('faceOr.mp4', 15.33, 16.78)], 'recO.mp4', anim=(6.5, 13.4), result=(13.5, 19.0), t_res=5.15, pack=(3.3, 6.5), t_tap=3.45)
mk('pikachu-prismatic-v1', [('facePr.mp4', 3.50, 11.77), ('facePr.mp4', 12.85, 17.32)], 'recPr.mp4', anim=(11.8, 17.9), result=(18.0, 23.5), t_res=4.4, pack=(8.0, 11.8), t_tap=2.7)
mk('pikachu-zekrom-v1', [('faceZk.mp4', 4.60, 14.10), ('faceZk.mp4', 15.95, 20.82)], 'recZk.mp4', anim=(9.0, 14.9), result=(15.0, 20.8), t_res=4.6, pack=(6.0, 9.0), t_tap=2.9)
mk('pikachu-surging-v1', [('faceSu.mp4', 1.70, 14.02)], 'recSu.mp4', anim=(15.7, 21.6), result=(21.8, 29.2), t_res=4.3, pack=(13.0, 15.6), t_tap=2.6)
mk('zapdos-v1', [('faceZ1a.mp4', 4.25, 18.82)], 'recZ.mp4', anim=(1.0, 6.5), result=(6.5, 15.6), t_res=3.75)
mk('zapdos-v2', [('faceZ6b.mp4', 4.50, 9.32), ('faceZ6b.mp4', 11.75, 20.87)], 'recZ.mp4', anim=(1.0, 6.5), result=(6.5, 15.6), t_res=4.85)
st3.FACE_WIDE = CROP
if __name__ == '__main__':
    st3.FACE_WIDE = CROP
    st3.main('streaks-' + sys.argv[1], sys.argv[2])
