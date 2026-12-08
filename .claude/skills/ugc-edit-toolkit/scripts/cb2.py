#!/usr/bin/env python3
"""CIBO ALTERNATE HOOKS (Muse packet b3xulu, Dec 8): same pipeline as cb1.py on a composite take = new hook take + the original take from the join point (v1: hookA[0:5.74] + t1[4.62:], v2: hookB[0:3.90] + t2[4.32:]); cut/ov times shifted by the splice offset; hook gain-matched to the take before the join.
Original cb1 doc: CIBO (TRYBE, photo food-tracking app) 2 talking-take videos + his screen recording as full-screen B-roll. Muse packet tlowqm + Drive claude-packet-2026-12-08-cibo-2-videos.md (Dec 8).
Usage: python3 cb1.py <v1|v2> <WORKDIR>.  WORKDIR/src: t1 t2 (takes 720x1280), recc (screen recording joined part1+part2 by stream copy, 720x1566, cropped crop=720:1280:0:150 = exact 9:16, never stretched; rec has no audio),
res (result screen: rec 25.35 live 0.7 s then the settled frame HELD 14 s; shows Products incl. Kiwi + 459 kcal + 24g/46g/20g in ONE frame).
Structure per video: face beats -> camera framing overlay under 'take one photo' -> silent analyzing lead-in (~1.9 s, rec 19.4-21.3) -> result screen held under his voice for the whole numbers+kiwi line -> face.
Captions House Premium on FACE segments only (screen beats caption-free so the numbers stay readable). Clean audio chain only (highpass 80 + two-pass loudnorm -14). Cut points from 10 ms RMS valleys (Whisper times are early/late by 0.2-0.3 s)."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'; A.W = W
TAIL = 0.75; VOFF = 100.0
# splice: (hook, hook_keep_end, orig take, orig_join, gain_dB, shift = hook_keep_end - orig_join)
SP = {'v1': ('hookA', 5.74, 't1', 4.62, -4.5), 'v2': ('hookB', 3.90, 't2', 4.32, 0.0)}
def _sh(c, d): return dict(c, dur=round(c['dur'] + d, 2), cut=round(c['cut'] + d, 2), ov=[(n, cs, round(t0 + d, 2), round(t1 + d, 2)) if n == 'recc' else (n, cs, round(t0 + d, 2), round(t1 + d, 2)) for n, cs, t0, t1 in c['ov']])
CFG0 = {
 'v1': dict(take='tA', dur=27.28, name='cibo-v1-story-hookA', cut=9.62, ov=[('recc', 10.10, 8.85, 9.62), ('res', 0.0, 9.62, 18.50)]),
 'v2': dict(take='tB', dur=25.68, name='cibo-v2-guessing-hookB', cut=8.86, ov=[('recc', 9.55, 7.50, 8.86), ('res', 0.0, 8.86, 15.22)]),
}
CFG = {k: _sh(c, SP[k][1] - SP[k][3]) for k, c in CFG0.items()}
FIXW = {'sibo': 'Cibo', 'cibo': 'Cibo'}
FIXV = {'v2': {'they': 'I'}}
# word-time fixes (final time) where Whisper collapsed a word to ~0 s; values from 10 ms RMS of the final clean render
TFIX0 = {'v2': [(24.18, 'picture', 23.88, 24.40), (24.54, 'done', 24.45, 24.85), (24.96, 'eat', 24.95, 25.35), (25.7, 'cibo', 25.52, 26.00), (26.2, 'photo', 26.06, 26.38), (26.2, 'first', 26.38, 26.68)]}
TFIX = {k: [(round(t0 + SP[k][1] - SP[k][3], 2), key, round(na + SP[k][1] - SP[k][3], 2), round(nb + SP[k][1] - SP[k][3], 2)) for t0, key, na, nb in L] for k, L in TFIX0.items()}
v = sys.argv[1]; C = CFG[v]
hk, hend, ot, oj, gain = SP[v]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S(hk), '-i', S(ot), '-filter_complex',
  f'[0:v]trim=end={hend},setpts=PTS-STARTPTS,fps=30[v0];[1:v]trim=start={oj},setpts=PTS-STARTPTS,fps=30[v1];[v0][v1]concat=n=2:v=1:a=0[v];'
  f'[0:a]atrim=end={hend},asetpts=PTS-STARTPTS,aresample=48000,volume={gain}dB[a0];[1:a]atrim=start={oj},asetpts=PTS-STARTPTS,aresample=48000[a1];[a0][a1]concat=n=2:v=0:a=1[a]',
  '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', S(C['take'])], check=True)
face = S(C['take']); dur = C['dur']; end = dur + TAIL; cut = C['cut']
segs = []; leadin = []
sp = A.spans(face, [(0.0, cut)], lead=0.04, pad=0.10, keep_gap=0.30); sp[0][0] = 0.0; sp[-1][1] = cut
segs += [(face, a, b, 0.0) for a, b in sp]
leadin.append(len(segs)); segs.append((S('recc'), 19.4, 21.3, VOFF))
sp = A.spans(face, [(cut, dur)], lead=0.04, pad=0.10, keep_gap=0.30); sp[0][0] = cut; sp[-1][1] = end
segs += [(face, a, b, 0.0) for a, b in sp]
ov = [(S(n), cs, t0, min(t1, end), 1, 0.5) for n, cs, t0, t1 in C['ov']]
maps = []; t = 0.0
for path, a, b, voff in segs:
    d = round((b - a) * 30) / 30; maps.append((a + voff, b + voff, t, d)); t += d
def fin_s(ts):
    for a, b, f0, d in maps:
        if a <= ts < b: return f0 + (ts - a)
    return fin(ts)
def fin(ts):
    for a, b, f0, d in maps:
        if a <= ts <= b: return f0 + (ts - a)
    nxt = [m for m in maps if m[0] > ts]
    return nxt[0][2] if nxt else t
screen_win = [(maps[i][2], maps[i][2] + maps[i][3]) for i in leadin] + [(fin_s(t0), fin(min(t1, end))) for n, cs, t0, t1 in C['ov']]
os.makedirs(f'{W}/out', exist_ok=True); os.makedirs(f'{W}/fin', exist_ok=True); NAME = C['name']
clean = f'{W}/out/{NAME}-clean-v1.mp4'; assert os.path.exists(S('hookA')); tx = f'{W}/tx/final_{v}.json'
tot = G.build(clean, None, segs, ov, None, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr2.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
ws = json.load(open(tx)); fx = {**FIXW, **FIXV.get(v, {})}; fixed = []
for w in ws:
    tt = w[2].strip(); core = tt.strip(' ,.?!$').lower()
    if core in fx: tt = tt.replace(tt.strip(' ,.?!'), fx[core])
    for t0, key, na, nb in TFIX.get(v, []):
        if abs(w[0] - t0) < 0.12 and core.startswith(key): w = [na, nb, w[2]]; break
    fixed.append([w[0], w[1], tt])
json.dump(fixed, open(f'{W}/tx/fixed_{v}.json', 'w'))
out = [w for w in fixed if not any(a - 0.02 <= (w[0] + w[1]) / 2 <= b + 0.02 for a, b in screen_win)]
seq, txt = PR.make_seq(out, f'{W}/capseq_{v}', tot, {}, blank_wins=screen_win)
with open(f'{W}/out/captions-{v}.txt', 'w') as f:
    for tx_, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {tx_}\n')
    f.write('screen (caption-free) windows: ' + ', '.join(f'{a:.2f}-{b:.2f}' for a, b in screen_win) + '\n')
fn = f'{W}/out/{NAME}-v1.mp4'; G.build(fn, None, segs, ov, None, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn)
for src in (fn, clean): subprocess.run(['cp', src, f'{W}/fin/'], check=True)
print(v, 'total', round(tot, 2), 'screen', [(round(a, 2), round(b, 2)) for a, b in screen_win])
