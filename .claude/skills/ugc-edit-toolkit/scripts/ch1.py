#!/usr/bin/env python3
"""Abstract Chimp Dec 7 (Muse packet xh6p2r): Video 2 tofu + Video 3 widefeet (single talking take + B-roll). Usage: python3 ch1.py <tofu|wide> <WORKDIR>
Files: WORKDIR/src/{tofu,wide,drive,box,kick,strut1}.mp4. House Premium captions from tr2.py (chunked whisper) on the finished clean audio.
Caption fixes: Fission/Abstract Chimp, 'toe's been'->'toes have been', 'It's all flexes'->'The sole flexes', 'your barefoot'->"you're barefoot", 'linked below'->"link's below". NEVER price."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'; A.W = W
NAME = {'tofu': 'abstract-chimp-tofu', 'wide': 'abstract-chimp-widefeet'}
OV = {'tofu': [('drive', 16.2, 24.7, 26.4), ('drive', 12.6, 31.7, 33.9)],
      'wide': [('box', 0.5, 16.4, 18.4), ('kick', 3.6, 28.4, 32.0)]}
FIXW = {'fission': 'Fission', "toe's": 'toes have', 'drops': 'drop,'}
def probe(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def fixwords(ws):
    out = []
    for w in ws:
        t = w[2].strip(); core = t.strip(' ,.?!')
        if out and out[-1][2].lower().strip(' ,.') == 'your' and core.lower() == 'barefoot' and False: pass
        if core.lower() in FIXW: t = t.replace(core, FIXW[core.lower()])
        out.append([w[0], w[1], t])
    for i in range(len(out) - 1):   # 'linked right there' -> "link's right there"
        if out[i][2].lower().strip(' ,.') == 'linked' and out[i + 1][2].lower().startswith('right'): out[i][2] = "link's"
    s = ' '.join(x[2] for x in out).lower()
    for i in range(len(out) - 2):   # 'It's all flexes' -> 'The sole flexes'
        if out[i][2].lower().startswith("it's") and out[i + 1][2].lower().startswith('all') and out[i + 2][2].lower().startswith('flexes'): out[i][2] = 'The'; out[i + 1][2] = 'sole'
        if out[i][2].lower() == 'like' and out[i + 1][2].lower().startswith('your') and out[i + 2][2].lower().startswith('barefoot'): out[i + 1][2] = "you're"
    return out
def main(v):
    d = probe(S(v)); ss = A.spans(S(v), [(0.0, d)], lead=0.15, pad=0.10, keep_gap=0.30); ss[0][0] = 0.0; ss[-1][1] = d + 0.75   # hold last frame 0.75 s: tail >= 0.8 s
    segs = [(S(v), a, b, 0.0) for a, b in ss]; ov = [(S(c), cs, t0, t1, 1, 0.5) for c, cs, t0, t1 in OV[v]]
    os.makedirs(f'{W}/out', exist_ok=True); clean = f'{W}/out/{NAME[v]}-clean-v1.mp4'; tx = f'{W}/tx/final_{v}.json'
    tot = G.build(clean, None, segs, ov, None, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
    subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr2.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
    seq, txt = PR.make_seq(fixwords(json.load(open(tx))), f'{W}/capseq_{v}', tot, {'abstract': 'Abstract', 'chimp': 'Chimp'})
    with open(f'{W}/out/captions-{v}-v1.txt', 'w') as f:
        for t, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {t}\n')
    fn = f'{W}/out/{NAME[v]}-v1.mp4'; G.build(fn, None, segs, ov, None, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn); print(v, 'total', round(tot, 2), [(round(a, 2), round(b, 2)) for a, b in ss])
main(sys.argv[1])
