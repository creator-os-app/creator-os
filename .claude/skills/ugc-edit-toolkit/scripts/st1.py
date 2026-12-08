#!/usr/bin/env python3
"""STREAKS (TRYBE) pack-opening videos, Muse packet xxsopa + addenda (Dec 7-8). Usage: python3 st1.py <v1..v6> <WORKDIR>
WORKDIR/src: face1 (joined PART1/2: video concat -an copy + per-part audio aresample/apad concat), face2, face3, desk, rec2c/rec3c/rec5c/rec1c/rec4c/rec6c (NOTE: Muse's rec1/rec6 labels are swapped vs the packet: rec1 = Legendary Charizard $145, rec6 = Hot This Week Charizard V $31.10) (screen recordings 720x1566 pre-cropped to 720x1280, y=143).
Structure: face hook (tight cut) [+ desk insert] -> screen lead-in (pack open + rip, rec's own audio) -> reaction: reveal frame lands on the first reaction word, screen held over the stated value, then face -> CTA.
Captions: House Premium, FACE segments only (screen beats run clean). Clean audio chain only. NEVER imply prop cards came from the app; values stated = values on screen."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'; A.W = W
# per video: face src, out name, ordered parts. ('f', a, b) face window (pauses cut); ('s', rec, a, b) screen lead-in from rec's own audio; overlays: (src, cs, t0, t1) in FACE take time
CFG = {
 'v1': dict(face='face1', name='streaks-v1-dark-charizard', end=50.75,
   parts=[('f', 2.95, 4.75), ('f', 17.45, 19.75), ('f', 20.0, 23.7), ('s', 'rec2c', 32.5, 36.5), ('f', 34.25, 38.55), ('f', 38.85, 40.75), ('f', 42.3, 50.75)],
   ov=[('desk', 0.0, 17.55, 19.7, False), ('rec2c', 36.5, 34.25, 38.55, True)]),
 'v2': dict(face='face2', name='streaks-v2-bulova', end=32.85,
   parts=[('f', 4.1, 11.85), ('s', 'rec5c', 10.7, 15.1), ('f', 18.55, 22.4), ('f', 23.8, 25.6), ('f', 28.3, 32.85)],
   ov=[('rec5c', 15.1, 18.55, 22.4, True)]),
 'v3': dict(face='face3', name='streaks-v3-pikachu', end=33.15,
   parts=[('f', 3.9, 11.4), ('s', 'rec3c', 21.0, 25.4), ('f', 17.25, 20.5), ('f', 21.1, 22.4), ('f', 25.9, 33.15)],
   ov=[('rec3c', 25.4, 17.25, 20.5, True)]),
 'v4': dict(face='face4', name='streaks-v4-charizard-v', end=32.15,
   parts=[('f', 7.4, 14.95), ('s', 'rec6c', 16.5, 20.8), ('f', 23.5, 28.4), ('f', 28.95, 32.15)],
   ov=[('rec6c', 20.8, 23.5, 26.45, True)]),
 'v5': dict(face='face5', name='streaks-v5-kenneth-cole', end=24.85,
   parts=[('f', 2.85, 8.2), ('s', 'rec4c', 7.4, 12.6), ('f', 13.55, 18.25), ('f', 18.45, 24.85)],
   ov=[('rec4c', 12.6, 13.55, 15.85, True)]),
 'v6': dict(face='face6', name='streaks-v6-legendary-charizard', end=35.95,
   parts=[('f', 3.0, 9.4), ('s', 'rec1c', 8.2, 12.4), ('f', 15.35, 19.5), ('f', 21.1, 24.15), ('f', 25.6, 26.15), ('f', 31.0, 35.95)],
   ov=[('rec1c', 12.4, 15.35, 18.65, True)]),
 # Dec 8 brand revisions (Muse packet lixjdy): v2 of Dark Charizard (clause "and it's getting shipped to add to this collection." cut) and Charizard V ("on a $20 pack." cut; $31 value stays). Boundaries checked vs word timings + RMS.
 'v1b': dict(base='v1', face='face1', name='streaks-01-dark-charizard-v2', end=50.75,
   parts=[('f', 2.95, 4.75), ('f', 17.45, 19.75), ('f', 20.0, 23.7), ('s', 'rec2c', 32.5, 36.5), ('f', 34.25, 38.55), ('f', 38.85, 40.95), ('f', 46.0, 50.75)],
   ov=[('desk', 0.0, 17.55, 19.7, False), ('rec2c', 36.5, 34.25, 38.55, True)]),
 'v4b': dict(base='v4', face='face4', name='streaks-04-charizard-v-v2', end=32.15,
   parts=[('f', 7.4, 14.95), ('s', 'rec6c', 16.5, 20.8), ('f', 23.5, 26.09), ('f', 27.30, 28.4), ('f', 28.95, 32.15)],
   ov=[('rec6c', 20.8, 23.5, 26.09, True)]),
 # Dec 8: v3 of Dark Charizard: cut starts set from real audio onsets (Whisper first-word times were 0.3-0.7 s early on face1: dead neutral-face beat before "But I just found" removed, dead air before "This is my actual desk" and before "Oh my god" removed)
 'v1c': dict(base='v1', face='face1', name='streaks-01-dark-charizard-v3', end=50.75,
   parts=[('f', 2.95, 4.75), ('f', 18.10, 19.75), ('f', 20.35, 23.7), ('s', 'rec2c', 32.5, 36.5), ('f', 34.58, 38.55), ('f', 38.85, 40.95), ('f', 46.0, 50.75)],
   ov=[('desk', 0.0, 18.10, 19.75, False), ('rec2c', 36.5, 34.58, 38.55, True)]),
 # Dec 8 pick-up swaps (Muse packet nclskw): brand rule = play-credit pulls do not ship, so the "next to this one / these slabs" lines are replaced by Tristen's pick-ups. All cut boundaries from RMS onsets (Whisper first-word times are early). v1 of Bulova clipped the spoken "$342" at 22.4: fixed here (window runs through the whole value).
 'v2b': dict(base='v2', face='face2', name='streaks-02-bulova-v2', end=32.85,
   parts=[('f', 4.28, 11.95), ('s', 'rec5c', 10.7, 15.1), ('f', 18.80, 25.78), ('p', 'pu_bulova', 2.95, 6.25), ('f', 30.22, 32.85)],
   ov=[('rec5c', 15.1, 18.80, 23.65, True)]),
 'v6b': dict(base='v6', face='face6', name='streaks-06-legendary-charizard-v2', end=35.95,
   parts=[('f', 3.44, 9.67), ('s', 'rec1c', 8.2, 12.4), ('f', 15.72, 19.80), ('p', 'pu_slabs', 3.2, 6.15), ('f', 25.30, 26.12), ('f', 31.25, 35.95)],
   ov=[('rec1c', 12.4, 15.72, 18.70, True)]),
}
FIXW = {'beulova': 'Bulova', '8950': '$89.50', 'streaks': 'Streaks', 'grated': 'graded', 'freaks': 'Streaks', 'chased': 'chasing', 'car': 'card.'}
FIXV = {'v1': {'cannot': 'I cannot', 'put': 'pull', 'shipped': 'ship', 'door': 'door.', 'streaks': 'Streaks.', 'desk': 'desk.', 'phone': 'phone.', 'collector': 'collector.'}}                                   # per-video word fixes (Whisper mishears on the clean render)
PHR = {'v3': [(['this', 'is', 'the', 'one'], ["That's", 'the', 'one'])]}  # per-video phrase fixes
v = sys.argv[1]; C = CFG[v]; face = S(C['face']); B = C.get('base', v)
segs = []; VOFF = 100.0; leadin = []
for p in C['parts']:
    if p[0] == 'f':
        sp = A.spans(face, [(p[1], p[2])], lead=0.04, pad=0.10, keep_gap=0.30)
        sp[0][0] = p[1]; sp[-1][1] = p[2]
        segs += [(face, a, b, 0.0) for a, b in sp]
    elif p[0] == 'p':       # pick-up clip (own audio + picture, captioned like a face segment), virtual offset 200
        segs.append((S(p[1]), p[2], p[3], 200.0))
    else:
        leadin.append(len(segs)); segs.append((S(p[1]), p[2], p[3], VOFF))
ov = [(S(c), cs, t0, t1, 1, 0.5) for c, cs, t0, t1, scr in C['ov']]
# final-time maps (same rounding as gasworks.build) so screen beats can be kept caption-free
maps = []; t = 0.0
for path, a, b, voff in segs:
    d = round((b - a) * 30) / 30; maps.append((a + voff, b + voff, t, d)); t += d
def fin(ts):
    for a, b, f0, d in maps:          # segments are NOT in virtual-time order (screen lead-ins sit at +100): look for containment first
        if a <= ts <= b: return f0 + (ts - a)
    return min(maps, key=lambda m: min(abs(ts - m[0]), abs(ts - m[1])))[2]
screen_win = [(maps[i][2], maps[i][2] + maps[i][3]) for i in leadin] + [(fin(t0), fin(t1)) for c, cs, t0, t1, scr in C['ov'] if scr]
os.makedirs(f'{W}/out', exist_ok=True); NAME = C['name']; clean = f'{W}/out/{NAME}-clean.mp4'; tx = f'{W}/tx/final_{v}.json'
tot = G.build(clean, None, segs, ov, None, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr2.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
ws = json.load(open(tx)); out = []
for pat, rep in PHR.get(B, []):
    i = 0
    while i + len(pat) <= len(ws):
        if [x[2].strip(' ,.?!').lower() for x in ws[i:i + len(pat)]] == pat:
            ws[i:i + len(pat)] = [[ws[i][0], ws[i + len(pat) - 1][1], r] if k == 0 else [ws[i][0], ws[i + len(pat) - 1][1], r] for k, r in enumerate(rep)]
            for k, r in enumerate(rep):   # spread timings evenly over the replaced span
                a0, b0 = ws[i][0], ws[i + len(rep) - 1][1]; ws[i + k] = [a0 + (b0 - a0) * k / len(rep), a0 + (b0 - a0) * (k + 1) / len(rep), r]
        i += 1
for w in ws:
    tt = w[2].strip(); core = tt.strip(' ,.?!$').lower(); fx = {**FIXW, **FIXV.get(B, {})}
    if core in fx: tt = tt.replace(tt.strip(' ,.?!'), fx[core]).replace('card..', 'card.').replace('..', '.')
    w[2] = tt
json.dump(ws, open(f'{W}/tx/fixed_{v}.json', 'w'))
for w in ws:
    mid = (w[0] + w[1]) / 2
    if any(a - 0.02 <= mid <= b + 0.02 for a, b in screen_win): continue     # screen beats stay caption-free
    out.append(w)
seq, txt = PR.make_seq(out, f'{W}/capseq_{v}', tot, {'streaks': 'Streaks'})
with open(f'{W}/out/captions-{v}.txt', 'w') as f:
    for tx_, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {tx_}\n')
    f.write('screen (caption-free) windows: ' + ', '.join(f'{a:.2f}-{b:.2f}' for a, b in screen_win) + '\n')
fn = f'{W}/out/{NAME}.mp4'; G.build(fn, None, segs, ov, None, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn); print(v, 'total', round(tot, 2), 'screen', [(round(a, 2), round(b, 2)) for a, b in screen_win])
