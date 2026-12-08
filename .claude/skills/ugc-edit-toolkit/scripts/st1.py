#!/usr/bin/env python3
"""STREAKS (TRYBE) pack-opening videos, Muse packet xxsopa + addenda (Dec 7-8). Usage: python3 st1.py <v1|v2|v3> <WORKDIR>
WORKDIR/src: face1 (joined PART1/2: video concat -an copy + per-part audio aresample/apad concat), face2, face3, desk, rec2c/rec3c/rec5c (screen recordings 720x1566 pre-cropped to 720x1280, y=143).
Structure: face hook (tight cut) [+ desk insert] -> screen lead-in (pack open + rip, rec's own audio) -> reaction: reveal frame lands on the first reaction word, screen held over the stated value, then face -> CTA.
Captions: House Premium, FACE segments only (screen beats run clean). Clean audio chain only. NEVER imply prop cards came from the app; values stated = values on screen."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'; A.W = W
# per video: face src, out name, ordered parts. ('f', a, b) face window (pauses cut); ('s', rec, a, b) screen lead-in from rec's own audio; overlays: (src, cs, t0, t1) in FACE take time
CFG = {
 'v1': dict(face='face1', name='streaks-v1-dark-charizard', end=50.75,
   parts=[('f', 2.7, 4.75), ('f', 17.45, 19.75), ('f', 20.0, 23.7), ('s', 'rec2c', 32.5, 36.5), ('f', 34.25, 38.55), ('f', 38.85, 40.75), ('f', 42.3, 50.75)],
   ov=[('desk', 0.0, 17.55, 19.7, False), ('rec2c', 36.5, 34.25, 38.55, True)]),
 'v2': dict(face='face2', name='streaks-v2-bulova', end=32.85,
   parts=[('f', 4.1, 11.85), ('s', 'rec5c', 10.7, 15.1), ('f', 18.55, 22.4), ('f', 23.8, 25.6), ('f', 28.3, 32.85)],
   ov=[('rec5c', 15.1, 18.55, 22.4, True)]),
 'v3': dict(face='face3', name='streaks-v3-pikachu', end=33.15,
   parts=[('f', 3.5, 11.4), ('s', 'rec3c', 21.0, 25.4), ('f', 17.25, 20.5), ('f', 21.1, 22.4), ('f', 25.9, 33.15)],
   ov=[('rec3c', 25.4, 17.25, 20.5, True)]),
}
FIXW = {'beulova': 'Bulova', '8950?': '$89.50', 'streaks': 'Streaks'}
v = sys.argv[1]; C = CFG[v]; face = S(C['face'])
segs = []; VOFF = 100.0; leadin = []
for p in C['parts']:
    if p[0] == 'f':
        sp = A.spans(face, [(p[1], p[2])], lead=0.04, pad=0.10, keep_gap=0.30)
        sp[0][0] = p[1]; sp[-1][1] = p[2]
        segs += [(face, a, b, 0.0) for a, b in sp]
    else:
        leadin.append(len(segs)); segs.append((S(p[1]), p[2], p[3], VOFF))
ov = [(S(c), cs, t0, t1, 1, 0.5) for c, cs, t0, t1, scr in C['ov']]
# final-time maps (same rounding as gasworks.build) so screen beats can be kept caption-free
maps = []; t = 0.0
for path, a, b, voff in segs:
    d = round((b - a) * 30) / 30; maps.append((a + voff, b + voff, t, d)); t += d
def fin(ts):
    best = None
    for a, b, f0, d in maps:
        if a <= ts <= b: return f0 + (ts - a)
        if ts < a and best is None: return f0
    return t if best is None and ts > maps[-1][1] else (best or 0)
screen_win = [(maps[i][2], maps[i][2] + maps[i][3]) for i in leadin] + [(fin(t0), fin(t1)) for c, cs, t0, t1, scr in C['ov'] if scr]
os.makedirs(f'{W}/out', exist_ok=True); NAME = C['name']; clean = f'{W}/out/{NAME}-clean.mp4'; tx = f'{W}/tx/final_{v}.json'
tot = G.build(clean, None, segs, ov, None, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr2.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
ws = json.load(open(tx)); out = []
for w in ws:
    mid = (w[0] + w[1]) / 2
    if any(a - 0.02 <= mid <= b + 0.02 for a, b in screen_win): continue     # screen beats stay caption-free
    tt = w[2].strip(); core = tt.strip(' ,.?!$').lower()
    if core in FIXW: tt = tt.replace(tt.strip(' ,.?!'), FIXW[core])
    out.append([w[0], w[1], tt])
seq, txt = PR.make_seq(out, f'{W}/capseq_{v}', tot, {'streaks': 'Streaks'})
with open(f'{W}/out/captions-{v}.txt', 'w') as f:
    for tx_, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {tx_}\n')
    f.write('screen (caption-free) windows: ' + ', '.join(f'{a:.2f}-{b:.2f}' for a, b in screen_win) + '\n')
fn = f'{W}/out/{NAME}.mp4'; G.build(fn, None, segs, ov, None, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn); print(v, 'total', round(tot, 2), 'screen', [(round(a, 2), round(b, 2)) for a, b in screen_win])
