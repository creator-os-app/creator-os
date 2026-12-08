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
if job == 'mk':   # Memory Keeper (Thanksgiving) rev2: faces captioned, screen runs caption-free, finished family video from the recording; card on the spoken "Download" (RMS onset 27.02)
    T4 = S('t4scr.mp4'); VS = S('vscr.mp4')
    segs = [F(0.0, 4.00), A(4.00, 6.95, [(T4, 5.0, 11.0, 2.95)], False, 'mA1'), F(6.95, 9.90), A(9.90, 12.00, [(VS, 29.0, 33.0, 2.10)], False, 'mA2'), F(12.00, 13.86),
            A(13.86, 18.45, [(T4, 11.5, 15.5, 1.39), (T4, 39.0, 46.4, 1.85), (T4, 73.0, 79.5, 1.35)], False, 'mA3'), A(18.45, 22.40, [(T4, 93.4, 97.35, 3.95)], False, 'mA4'),
            F(22.40, 25.00), A(25.00, 27.02, [(T4, 137.2, 139.22, 2.02)], False, 'mA5')]
    words = P.merge_promocut(json.load(open(f'{W}/tx/mk.json')))
    P.render(S('mk.mp4'), words, segs, 27.02, f'{W}/fin/promocut-memorykeeper-rev2.mp4', S('logo.jpg'), W)
if job in ('seta', 'setb'):   # Smallbiz Busy Business Owner Set A / Set B rev2 (Muse packet geit7e): hscr = haircut showcase screen recording; cuts are picture-only (voice continuous); card on the RMS onset of "Download"
    H = S('hscr.mp4')
    if job == 'seta':
        segs = [F(0.0, 4.6), A(4.6, 6.6, [(H, 12.0, 20.0, 2.0)], True, 'sA1'), A(6.6, 8.5, [(H, 86.0, 87.9, 1.9)], False, 'sA2'), F(8.5, 11.8),
                A(11.8, 14.1, [(H, 40.0, 51.5, 2.3)], False, 'sA3'), F(14.1, 15.5), A(15.5, 18.3, [(H, 80.4, 86.4, 2.8)], False, 'sA4'), F(18.3, 25.58)]
        P.render(S('seta.mp4'), P.merge_promocut(json.load(open(f'{W}/tx/seta.json'))), segs, 25.58, f'{W}/fin/promocut-smallbiz-seta-rev2.mp4', S('logo.jpg'), W)
    else:
        segs = [F(0.0, 6.9), A(6.9, 9.3, [(H, 10.0, 20.0, 2.4)], True, 'sB1'), F(9.3, 11.5), A(11.5, 15.0, [(H, 72.0, 77.0, 1.2), (H, 80.0, 86.0, 2.3)], False, 'sB2'),
                F(15.0, 17.0), A(17.0, 19.4, [(H, 97.0, 103.0, 2.4)], False, 'sB3'), F(19.4, 23.52)]
        P.render(S('setb.mp4'), P.merge_promocut(json.load(open(f'{W}/tx/setb.json'))), segs, 23.52, f'{W}/fin/promocut-smallbiz-setb-rev2.mp4', S('logo.jpg'), W)
