#!/usr/bin/env python3
"""Abstract Chimp Video 1 'Back to Our Roots' (Muse packet xh6p2r, Dec 7). Usage: python3 ro1.py roots <WORKDIR>
WORKDIR/src: monkey.mp4 (gag-monkey-run-and-line, 23.6 s), why.mp4 (gag-why-do-we-shirtless-pick), roots.mp4 (body joined from part0-2: video concat -an copy + per-part aresample/apad audio concat),
drive, unbox, sjump. Opening = all-fours crawl at camera (13.2-20.1, line 'Chimps don't wear shoes') -> 'So why do we?' -> body. Virtual voff: monkey 0, why 100, roots 200. NEVER price."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'; A.W = W
NAME = 'abstract-chimp-roots'; B = 200.0
VER = os.environ.get('VER', 'v5'); STYLE = os.environ.get('STYLE', 'a')
# v5-v7 (Tristen: every shot must stay >= 1.5-2 s, no half-second face flashes; v6/'b' is his favourite). One face moment (25.9-27.4, the brand-name line) in the product section.
# a: product section wall to wall on-foot + product shots.  b: a + shoe earlier (box opening on 'narrow little boxes', legs in shoes on 'arch, toes, bends').  c: more variety with porch bits, still >= 1.7 s per shot.
if STYLE == 'a':
    OV = [('drive', 13.0, 23.9, 25.9), ('unbox', 19.0, 27.4, 29.6), ('box', 5.8, 29.6, 32.9), ('unbox', 14.0, 32.9, 35.3), ('sjump', 5.5, 35.3, 38.8), ('strut1', 2.0, 38.8, 41.4)]
elif STYLE == 'b':
    OV = [('unbox', 3.2, 11.4, 13.6), ('box', 7.0, 20.2, 23.9), ('drive', 13.0, 23.9, 25.9), ('unbox', 19.0, 27.4, 29.6), ('box', 5.8, 29.6, 32.9), ('unbox', 14.0, 32.9, 35.3), ('sjump', 5.5, 35.3, 38.8), ('strut1', 2.0, 38.8, 41.4)]
elif STYLE == 'd':   # = b without the outdoor gravel-path (driveway) clip; face stays on the body take there (Tristen's request via Muse, Dec 7)
    OV = [('unbox', 3.2, 11.4, 13.6), ('box', 7.0, 20.2, 23.9), ('unbox', 19.0, 27.4, 29.6), ('box', 5.8, 29.6, 32.9), ('unbox', 14.0, 32.9, 35.3), ('sjump', 5.5, 35.3, 38.8), ('strut1', 2.0, 38.8, 41.4)]
elif STYLE == 'e':   # = c (Tristen's favourite, v7) with the outdoor gravel-path clip replaced by the shoe on his foot (legs clip)
    OV = [('box', 10.0, 23.9, 25.9), ('unbox', 19.0, 27.4, 29.2), ('sbit', 3.0, 29.2, 31.0), ('box', 5.9, 31.0, 32.9), ('kick', 4.5, 32.9, 34.9), ('box', 3.9, 34.9, 36.6), ('sjump', 5.9, 36.6, 38.8), ('unbox', 21.5, 38.8, 41.4)]
else:
    OV = [('drive', 13.0, 23.9, 25.9), ('unbox', 19.0, 27.4, 29.2), ('sbit', 3.0, 29.2, 31.0), ('box', 5.9, 31.0, 32.9), ('kick', 4.5, 32.9, 34.9), ('box', 3.9, 34.9, 36.6), ('sjump', 5.9, 36.6, 38.8), ('unbox', 21.5, 38.8, 41.4)]
OV = [(c, cs, B + t0, B + t1) for c, cs, t0, t1 in OV]
def probe(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
SCRIPT = ("Chimps don't wear shoes. So why do we? Think about it. Chimps share almost all of our DNA. Same feet, basically. They spend their entire lives barefoot, gripping, climbing, toes spread out, doing what toes are supposed to do. "
 "Us, we jam our feet into narrow little boxes before we can even walk, and then we wonder why our feet are wrecked by thirty. We didn't evolve in shoes, we evolved barefoot. Everything about your foot, the arch, the toes, the way it bends, was built to touch the ground. "
 "These are the Fission from Abstract Chimp. Wide toe box, so your toes spread like they're meant to. Zero drop, so you stand flat like you're barefoot. The sole flexes with your foot instead of locking it in place. It's not going backwards, it's getting back to our roots. Link's right there, your feet already know what to do.")
def repunct(out):
    # whisper sometimes returns no punctuation/case: lay the verified script's punctuation onto matching words (difflib on normalised words)
    import difflib, re
    norm = lambda x: re.sub(r"[^a-z0-9']", '', x.lower())
    sw = SCRIPT.split(); a = [norm(x) for x in sw]; b = [norm(x[2]) for x in out]
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1): out[j1 + k][2] = sw[i1 + k]
    return out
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
    out = repunct(out)
    for i in range(len(out) - 2):
        if out[i][2].lower().startswith('like') and out[i + 1][2].lower().startswith('your') and out[i + 2][2].lower().startswith('barefoot'): out[i + 1][2] = "you're"
    for i in range(1, len(out) - 1):   # whisper drops 'Us,' before 'we jam our feet'
        if out[i][2].lower() == 'we' and out[i + 1][2].lower().startswith('jam') and out[i - 1][2].lower().startswith('do'):
            out.insert(i, [out[i][0] - 0.66, out[i][0] - 0.42, 'Us,']); break
    for i in range(len(out) - 1):
        if out[i][2].lower().startswith('so') and out[i + 1][2].lower().startswith('flexes'): out[i][2] = 'The sole'
    return out
d = probe(S('roots')); ss = A.spans(S('roots'), [(0.0, d)], lead=0.15, pad=0.10, keep_gap=0.30); ss[0][0] = 0.0; ss[-1][1] = d + 0.75
segs = [(S('monkey'), 13.2, 20.1, 0.0), (S('why'), 0.0, 2.2, 100.0)] + [(S('roots'), a, b, B) for a, b in ss]
ov = [(S(c), cs, t0, t1, 1, 0.5) for c, cs, t0, t1 in OV]
os.makedirs(f'{W}/out', exist_ok=True); clean = f'{W}/out/{NAME}-clean-{VER}.mp4'; tx = f'{W}/tx/final_roots.json'
tot = G.build(clean, None, segs, ov, None, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr2.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
seq, txt = PR.make_seq(fixwords(json.load(open(tx))), f'{W}/capseq_roots', tot, {'abstract': 'Abstract', 'chimp': 'Chimp'})
with open(f'{W}/out/captions-roots-{VER}.txt', 'w') as f:
    for t, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {t}\n')
fn = f'{W}/out/{NAME}-{VER}.mp4'; G.build(fn, None, segs, ov, None, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn); print('roots total', round(tot, 2))
