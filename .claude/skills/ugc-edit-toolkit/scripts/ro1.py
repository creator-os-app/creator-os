#!/usr/bin/env python3
"""Abstract Chimp Video 1 'Back to Our Roots' (Muse packet xh6p2r, Dec 7). Usage: python3 ro1.py roots <WORKDIR>
WORKDIR/src: monkey.mp4 (gag-monkey-run-and-line, 23.6 s), why.mp4 (gag-why-do-we-shirtless-pick), roots.mp4 (body joined from part0-2: video concat -an copy + per-part aresample/apad audio concat),
drive, unbox, sjump. Opening = all-fours crawl at camera (13.2-19.35, line 'Chimps don't wear shoes') -> 'So why do we?' -> body. Virtual voff: monkey 0, why 100, roots 200. NEVER price."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'; A.W = W
NAME = 'abstract-chimp-roots'; B = 200.0
OV = [('drive', 13.0, B + 23.9, B + 25.5), ('unbox', 14.5, B + 27.7, B + 30.2), ('sjump', 6.3, B + 35.9, B + 38.8), ('unbox', 12.3, B + 38.9, B + 41.4)]
def probe(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def fixwords(ws):
    out = []
    for w in ws:
        t = w[2].strip(); core = t.strip(' ,.?!'); lc = core.lower()
        if lc in ('jims', 'chimps', 'gyms', 'chips', 'james', 'jams'): t = t.replace(core, 'Chimps')
        elif lc == 'chimp': t = t.replace(core, 'Chimp')
        elif lc == 'shim': t = t.replace(core, 'Chimp')
        elif lc == 'wish': t = t.replace(core, 'wear shoes')
        elif lc == 'fission': t = t.replace(core, 'Fission')
        elif lc == '30': t = t.replace(core, 'thirty')
        out.append([w[0], w[1], t])
    for i in range(len(out) - 2):
        if out[i][2].lower().startswith('like') and out[i + 1][2].lower().startswith('your') and out[i + 2][2].lower().startswith('barefoot'): out[i + 1][2] = "you're"
    for i in range(1, len(out) - 1):   # whisper drops 'Us,' before 'we jam our feet'
        if out[i][2].lower() == 'we' and out[i + 1][2].lower().startswith('jam') and out[i - 1][2].lower().startswith('do'):
            out.insert(i, [out[i][0] - 0.66, out[i][0] - 0.42, 'Us,']); break
    for i in range(len(out) - 1):
        if out[i][2].lower().startswith('so') and out[i + 1][2].lower().startswith('flexes'): out[i][2] = 'The sole'
    return out
d = probe(S('roots')); ss = A.spans(S('roots'), [(0.0, d)], lead=0.15, pad=0.10, keep_gap=0.30); ss[0][0] = 0.0; ss[-1][1] = d + 0.75
segs = [(S('monkey'), 13.2, 19.35, 0.0), (S('why'), 0.0, 1.95, 100.0)] + [(S('roots'), a, b, B) for a, b in ss]
ov = [(S(c), cs, t0, t1, 1, 0.5) for c, cs, t0, t1 in OV]
os.makedirs(f'{W}/out', exist_ok=True); clean = f'{W}/out/{NAME}-clean-v1.mp4'; tx = f'{W}/tx/final_roots.json'
tot = G.build(clean, None, segs, ov, None, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr2.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
seq, txt = PR.make_seq(fixwords(json.load(open(tx))), f'{W}/capseq_roots', tot, {'abstract': 'Abstract', 'chimp': 'Chimp'})
with open(f'{W}/out/captions-roots-v1.txt', 'w') as f:
    for t, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {t}\n')
fn = f'{W}/out/{NAME}-v1.mp4'; G.build(fn, None, segs, ov, None, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn); print('roots total', round(tot, 2))
