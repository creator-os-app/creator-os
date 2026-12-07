#!/usr/bin/env python3
"""Groom Here redo v3 builder (Dec 7, Muse packet k5e1zu). Usage: python3 gh3.py <legs|chest> <WORKDIR> [render|caps]
Captions: Brand Match = House Premium style with highlight #CF522A (HILITE env). Clean chain only (highpass 80 + two-pass loudnorm -14)."""
import sys, os, json, subprocess
os.environ['HILITE'] = 'CF522A'
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, premium as PR
W = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else 'render'; S = lambda n: f'{W}/src/{n}.mp4'
FIX = {'trimpod': 'TrimPod', 'trim': 'Trim', 'pod': 'Pod'}
MUTE = 'volume=0,'
CFG = {
 'legs': dict(
   segs=lambda: [(S('legs_clip1'), 4.30, 6.55, 0.0), (S('legs_clip1'), 7.30, 9.95, 0.0), (S('legs_clip2'), 4.10, 9.95, 1000.0),
                 (S('legs_calf'), 12.90, 15.80, 2000.0), (S('legs_close1'), 7.30, 14.40, 3000.0), (S('legs_close2'), 3.70, 7.46, 4000.0)],
   ov=[(S('legs_ankle'), 3.85, 7.30, 9.95, 1, 0.5), (S('legs_shower'), 6.0, 1006.84, 1009.95, 1, 0.5)],
   afx={S('legs_calf'): MUTE}),
 'chest': dict(
   segs=lambda: [(S('chest_clip1'), 3.62, 10.45, 0.0), (S('chest_clip2'), 3.75, 12.45, 1000.0), (S('chest_clip3'), 3.55, 9.50, 2000.0), (S('chest_closing'), 2.05, 7.95, 3000.0)],
   ov=[(S('chest_broll'), 15.2, 3.62, 5.45, 1, 0.5), (S('chest_broll'), 17.0, 1008.37, 1010.0, 1, 0.5)],
   afx={}),
}
def main(name):
    c = CFG[name]; segs = c['segs'](); os.makedirs(f'{W}/out', exist_ok=True)
    clean = f'{W}/out/groom-here-{name}-redo-v3-clean.mp4'; tx = f'{W}/tx/final3_{name}.json'
    if MODE == 'caps': tot = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clean], capture_output=True, text=True).stdout)
    else:
        tot = G.build(clean, None, segs, c['ov'], None, [], W, tail_fade=0.45, afx=c['afx']); G.loudnorm_2pass(clean)
        subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
    fw = json.load(open(tx)); m = []
    for w in fw:  # whisper splits '3.0' into '3' + '.0,'
        if w[2].strip(' ,.').lower() in ('70', '7d', '7-d', '7 d'): w = [w[0], w[1], '7D' + w[2].strip()[-1:] if w[2].strip()[-1:] in ',.' else '7D']  # whisper hears '7D' as '70'
        if m and m[-1][2].strip().lower() == 'skin' and w[2].strip(' ,.').lower() == 'safe': m[-1] = [m[-1][0], w[1], 'SkinSafe' + (w[2].strip()[-1] if w[2].strip()[-1] in ',.' else '')]
        elif m and m[-1][2].strip().lower() == 'trim' and w[2].strip().lower() == 'pod': m[-1] = [m[-1][0], w[1], 'TrimPod']
        elif m and w[2].startswith('.') and m[-1][2].strip().isdigit(): m[-1] = [m[-1][0], w[1], m[-1][2].strip() + w[2]]
        else: m.append(w)
    fw = m
    seq, txt = PR.make_seq(fw, f'{W}/capseq_{name}', tot, FIX)
    with open(f'{W}/out/captions-{name}-v3.txt', 'w') as f:
        for t, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {t}\n')
    fn = f'{W}/out/groom-here-{name}-redo-v3-captioned.mp4'
    G.build(fn, None, segs, c['ov'], None, [], W, tail_fade=0.45, capseq=seq, afx=c['afx']); G.loudnorm_2pass(fn)
    print('total', round(tot, 2))
main(sys.argv[1])
