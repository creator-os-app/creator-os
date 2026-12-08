#!/usr/bin/env python3
"""PromoCut Dec 8 revision jobs (Muse packet geit7e). python3 pcjobs.py <vac|seta|setb> <WORKDIR>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import pc3 as P
W = sys.argv[2]; job = sys.argv[1]; S = lambda n: f'{W}/src/{n}'
CROP = 'crop=480:980:0:64'     # recording 480x1044: drop status bar / home indicator, exact card aspect (never stretched)
def A(t0, t1, pieces, cap=False, name=None):
    clip = f'{W}/out/{name}.mp4'; P.mkclip(S('vscr.mp4'), pieces, clip, CROP); return dict(kind='A', t0=t0, t1=t1, clip=clip, cap=cap)
def F(t0, t1): return dict(kind='F', t0=t0, t1=t1)
os.makedirs(f'{W}/out', exist_ok=True)
if job == 'vac':
    # voice continuous; cutaways 1.5-3.25 s alternating with face; end card on the spoken "Download" (RMS onset 20.26)
    segs = [F(0.0, 4.20), A(4.20, 7.45, [(9.0, 15.5, 3.25)], True, 'vA1'), F(7.45, 10.40), A(10.40, 12.70, [(29.0, 34.0, 2.30)], True, 'vA2'),
            F(12.70, 14.45), A(14.45, 15.95, [(54.5, 60.0, 1.5)], False, 'vA3'), F(15.95, 17.50),
            A(17.50, 20.26, [(96.8, 98.2, 1.40), (117.9, 119.26, 1.36)], False, 'vA4')]
    words = P.merge_promocut(json.load(open(f'{W}/tx/vface.json')))
    P.render(S('vface.mp4'), words, segs, 20.26, f'{W}/fin/promocut-vacations-rev2.mp4', S('logo.jpg'), W)
