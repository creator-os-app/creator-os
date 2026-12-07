#!/usr/bin/env python3
"""Gaspari Anavite v6 fixes (Dec 7). Usage: python3 ana6.py <A|B> <WORKDIR> [proof|render]
Set A (rebuilt, deliberate cuts): hook1 -> packet-to-camera -> pour under the five-group line -> packet-to-camera (pre-sorted) -> bag take1 (water bottle bag, ONE packet) -> website close.
Set B: as v5 except bag beat = broll-bag-insert-take1 (ONE packet, water bottle bag), no backpack, no skip. House Premium captions, pill last 5 s only, no music."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else 'render'; BV = 1000.0; S = lambda n: f'{W}/src/{n}.mp4'
FIX = {'anovite': 'Anavite', 'antivite': 'Anavite', 'anavite': 'Anavite', 'multipack': 'Multi-Pack', 'multie': 'Multi', 'antibody': 'Anavite', 'antivi': 'Anavite', 'anavi': 'Anavite', 'kaspari': 'Gaspari', "kaspari's": "Gaspari's", 'gasparis': "Gaspari's", 'whole': 'full'}  # whole->full: closing line is verbatim 'See the full formula'
A.W = W
CFG = {
 'A': dict(segs=lambda: [(S('hook1'), 3.65, 8.55, 0.0)] + [(S('bodyA'), a, b, BV) for a, b in A.spans(S('bodyA'), [(3.70, 7.0), (7.2, 15.3), (29.1, 34.65), (80.4, 85.2), (85.2, 90.4)], keep_gap=0.45)],
           ov=[(S('pour'), 3.0, BV + 7.3, BV + 15.2, 1, 0.5), (S('bag1'), 1.9, BV + 80.45, BV + 84.45, 1, 0.5)]),
 'B': dict(segs=lambda: [(S('hook2'), a, b, 0.0) for a, b in A.spans(S('hook2'), [(1.8, 5.6)])] + [(S('bodyB'), a, b, BV) for a, b in A.spans(S('bodyB'), [(5.2, 11.0), (20.95, 33.5), (47.0, 50.8), (55.4, 59.5), (59.6, 64.4)])],
           ov=[(S('cabpoint'), 2.8, BV + 6.4, BV + 8.3, 1, 0.5), (S('pour'), 3.0, BV + 47.1, BV + 50.8, 1, 0.5), (S('bag1'), 1.9, BV + 55.7, BV + 59.1, 1, 0.5)]),
}
def speech_rms(path, spans_):
    import numpy as np
    out = []
    for a, b in spans_:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', path, '-ac', '1', '-ar', '16000', '-af', 'highpass=f=80', '-f', 's16le', '-'], capture_output=True).stdout
        x = np.frombuffer(r, np.int16).astype(float) / 32768; n = 800; fr = [x[i:i + n] for i in range(0, len(x) - n, n)]
        out += [float((f ** 2).mean()) for f in fr if 20 * np.log10(np.sqrt((f ** 2).mean()) + 1e-9) > -38]   # speech frames only
    return 10 * np.log10(np.mean(out) + 1e-12)

def match_filters(segs):
    # level match body to hook (bodies are quieter than the hook takes). NOTE: use the ORIGINAL body files (lossless parts joined, see skill), never the 720p-under10mb copies
    hook = [s for s in segs if s[3] == 0.0]; body = [s for s in segs if s[3] != 0.0]
    ref = speech_rms(hook[0][0], [(s[1], s[2]) for s in hook]); got = speech_rms(body[0][0], [(s[1], s[2]) for s in body]); g = ref - got
    print(f'speech rms hook {ref:.1f} dB, body {got:.1f} dB -> body gain {g:+.1f} dB')
    return {body[0][0]: f'volume={g:.2f}dB,'}

def main(name):
    c = CFG[name]; segs = c['segs']()
    if name == 'B': segs[0] = (segs[0][0], segs[0][1] + 0.28, segs[0][2], segs[0][3])  # head: speech onset ~0.12 s in
    segs[-1] = (segs[-1][0], segs[-1][1], 90.4 if name == 'A' else 64.4, segs[-1][3])  # natural tail >= 0.8 s after the last word (lesson Dec 1)
    AFX = match_filters(segs)
    pill = [('Paid partnership with Gaspari Nutrition', -5.0, 0, 330, 36)]
    os.makedirs(f'{W}/out', exist_ok=True)
    clean = f'{W}/out/gaspari-anavite-set{name}-clean-v6.mp4'; tx = f'{W}/tx/final6_{name}.json'
    if MODE == 'caps': tot = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clean], capture_output=True, text=True).stdout)
    else: tot = G.build(clean, None, segs, c['ov'], None, pill, W, tail_fade=0.45, afx=AFX); G.loudnorm_2pass(clean)
    if MODE != 'caps': subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
    fw = [w for w in json.load(open(tx)) if not (w[2].strip(' .,!').lower() in ('thank', 'you', 'thanks') and w[0] > tot - 2.5)]  # whisper invents 'Thank you' on the silent tail
    seq, txt = None, None;  seq, txt = PR.make_seq(fw, f'{W}/capseq_{name}', tot, FIX)
    with open(f'{W}/out/captions-set{name}-v6.txt', 'w') as f:
        for t, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {t}\n')
    if MODE in ('render', 'caps'):
        fn = f'{W}/out/gaspari-anavite-set{name}-v6.mp4'
        G.build(fn, None, segs, c['ov'], None, pill, W, tail_fade=0.45, capseq=seq, afx=AFX); G.loudnorm_2pass(fn)
    print('total', round(tot, 2)); print('segments', [(os.path.basename(s[0]), round(s[1], 2), round(s[2], 2)) for s in segs])
main(sys.argv[1])
