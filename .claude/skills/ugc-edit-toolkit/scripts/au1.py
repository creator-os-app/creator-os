#!/usr/bin/env python3
"""AURELIUS Health Group (TRYBE) x3 talking-take videos with website-scroll B-roll + logo pill top right. Muse packet tqyv2h (Dec 8).
Usage: python3 au1.py <v1|v2|v3> <WORKDIR>      WORKDIR/src: t1 t2 t3 (takes, 720x1280), scrollc (website scroll pre-cropped to page content 664x1180, y=216), pill.png (logo on cream pill + shadow)
Take is tight-cut whole (pauses trimmed from silencedetect), B-roll cut in UNDER his voice on the line it proves (overlay times in TAKE time, cs = scroll time),
House Premium captions on FACE segments only (the site's own text fills the B-roll beats), logo pill on every frame (post pass), clean audio chain only (-14 LUFS).
Lessons applied: cut/overlay edges from the audio (Whisper first-word times can be early), tail = natural take + held last frame (B-roll covers it where possible)."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'; A.W = W
TAIL = 0.75
# take duration, out name, B-roll overlays (t0, t1, cs) in take time
CFG = {
 'v1': dict(take='t1', dur=25.71, name='aurelius-v1-trust-v1', ov=[(9.05, 11.30, 2.0), (13.55, 15.10, 7.85), (16.70, 20.75, 24.0), (22.30, 23.80, 26.0), (24.95, 99, 0.8)]),
 'v2': dict(take='t2', dur=22.54, name='aurelius-v2-everything-right-v1', ov=[(14.10, 17.15, 6.3), (17.30, 19.40, 29.0), (21.75, 99, 1.0)]),
 'v3': dict(take='t3', dur=22.97, name='aurelius-v3-supplement-stack-v1', ov=[(13.80, 15.60, 6.4), (16.00, 18.45, 24.3), (18.45, 20.60, 7.2), (22.10, 99, 1.0)]),
}
FIXW = {'aurelius': 'Aurelius', 'whether': 'whether', 'weather': 'whether', 'legit': 'LegitScript', 'script': '', 'nad': 'NAD+', 'plus': ''}
FIXV = {'v1': {'links': "link's", 'peptide': 'peptide'}}
PHR = {'v3': [(['i', 'still', 'licensed'], ['I', 'asked', 'a', 'licensed'])], 'v1': [(['legit', 'script', 'certified'], ['LegitScript', 'certified,']), (['u', 's', 'licensed'], ['US', 'licensed'])], 'v3b': []}
v = sys.argv[1]; C = CFG[v]; face = S(C['take']); dur = C['dur']; end = dur + TAIL
sp = A.spans(face, [(0.0, dur)], lead=0.04, pad=0.10, keep_gap=0.30); sp[0][0] = 0.0; sp[-1][1] = end
segs = [(face, a, b, 0.0) for a, b in sp]
ov = [(S('scrollc'), cs, t0, min(t1, end), 1, 0.5) for t0, t1, cs in C['ov']]
maps = []; t = 0.0
for path, a, b, voff in segs:
    d = round((b - a) * 30) / 30; maps.append((a + voff, b + voff, t, d)); t += d
def fin(ts):   # take time -> final time; a time inside a cut pause maps to the START of the next kept span
    for a, b, f0, d in maps:
        if a <= ts <= b: return f0 + (ts - a)
    nxt = [m for m in maps if m[0] > ts]
    return nxt[0][2] if nxt else t
screen_win = [(fin(t0), fin(min(t1, end))) for t0, t1, cs in C['ov']]
os.makedirs(f'{W}/out', exist_ok=True); NAME = C['name']; clean = f'{W}/out/{NAME}-nologo-clean.mp4'; tx = f'{W}/tx/final_{v}.json'
tot = G.build(clean, None, segs, ov, None, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr2.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
ws = json.load(open(tx))
for pat, rep in PHR.get(v, []):
    i = 0
    while i + len(pat) <= len(ws):
        if [x[2].strip(' ,.?!').lower() for x in ws[i:i + len(pat)]] == pat:
            a0, b0 = ws[i][0], ws[i + len(pat) - 1][1]
            ws[i:i + len(pat)] = [[a0 + (b0 - a0) * k / len(rep), a0 + (b0 - a0) * (k + 1) / len(rep), r] for k, r in enumerate(rep)]
        i += 1
fx = {**FIXW, **FIXV.get(v, {})}; fixed = []
for w in ws:
    tt = w[2].strip(); core = tt.strip(' ,.?!$').lower()
    if core in fx:
        if fx[core] == '': continue
        tt = tt.replace(tt.strip(' ,.?!'), fx[core])
    fixed.append([w[0], w[1], tt])
json.dump(fixed, open(f'{W}/tx/fixed_{v}.json', 'w'))
out = [w for w in fixed if not any(a - 0.02 <= (w[0] + w[1]) / 2 <= b + 0.02 for a, b in screen_win)]   # B-roll beats stay caption-free
seq, txt = PR.make_seq(out, f'{W}/capseq_{v}', tot, {})
with open(f'{W}/out/captions-{v}.txt', 'w') as f:
    for tx_, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {tx_}\n')
    f.write('B-roll (caption-free) windows: ' + ', '.join(f'{a:.2f}-{b:.2f}' for a, b in screen_win) + '\n')
fn = f'{W}/out/{NAME}-nologo.mp4'; G.build(fn, None, segs, ov, None, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn)
# logo pill, every frame, top right (same size/position on all three)
for src, dst in ((fn, f'{W}/fin/{NAME}.mp4'), (clean, f'{W}/fin/{NAME}-clean.mp4')):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', f'{W}/src/pill.png', '-filter_complex', '[0:v][1:v]overlay=820:144[o]', '-map', '[o]', '-map', '0:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', '-movflags', '+faststart', dst], check=True)
print(v, 'total', round(tot, 2), 'B-roll', [(round(a, 2), round(b, 2)) for a, b in screen_win])
