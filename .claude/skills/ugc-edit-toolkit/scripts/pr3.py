#!/usr/bin/env python3
"""PRIMALS Script 2 Hook 3 REFILM (Dec 9, Muse packet sm3gvr + Drive claude-packet-2026-12-09-primals-s2h3-refilm.md): ONE continuous talking-head take (take 2, 10 joined parts),
tight-cut on silences, hook text "JUST FOUND OUT YOURS IS PLASTIC?" over the hook line, House Premium captions from a Whisper pass of the finished clean audio, clean audio chain, >=1 s tail after the last word.
python3 pr3.py s2h3 <WORKDIR>   WORKDIR/src/t2.mp4 (joinparts.py of take2 part0..9)"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G, anajobs as A, premium as PR
W = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else 'render'; BV = 1000.0; S = lambda n: f'{W}/src/{n}.mp4'; A.W = W
from PIL import Image, ImageDraw, ImageFont
def title_png(path, text, y_center=330, size=92, font=None, maxw=900, pill=False):
    f = ImageFont.truetype(PR.FX, size); img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lines, cur = [], ''
    for wd in text.split():
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur); lh = int(size * 1.15); y0 = y_center - lh * len(lines) / 2
    for i, l in enumerate(lines): d.text(((1080 - d.textlength(l, font=f)) / 2, y0 + i * lh), l, font=f, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255))
    box = img.getchannel('A').getbbox(); y0b = max(0, box[1] - 4) & ~1; y1b = min(1920, box[3] + 4); y1b = y0b + ((y1b - y0b + 1) & ~1)
    img.crop((0, y0b, 1080, y1b)).save(path); return y0b
G.cap_png = title_png

FIX = {'primals': 'PRIMALS', 'sulfous': 'softest', '1000': 'a thousand'}
HOOK_TXT = 'JUST FOUND OUT YOURS IS PLASTIC?'; HOOK_END_SRC = 8.45   # source second where the hook line ends
def probe(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def main():
    d = probe(S('t2')); bs = A.spans(S('t2'), [(0.0, d)], lead=0.15, pad=0.10, keep_gap=0.30); bs[-1][1] = d + 0.6   # tail: Muse measured 1.2 s after the last word in the take but gasworks.build returned 0.7 s (fade-out + trim), so hold 0.6 s more (tpad clone)
    START = 2.75   # v3 (Tristen: cut the cough): the take opens with a cough at 0.30-0.85 s (head turned away), first word is at ~2.9 s
    bs = [[max(a, START), b] for a, b in bs if b > START]
    segs = [(S('t2'), a, b, 0.0) for a, b in bs]; maps = []; t = 0.0
    for p, a, b, vo in segs:
        dd = round((b - a) * 30) / 30; maps.append((a, b, t, dd)); t += dd
    def fin(x):
        for a, b, f0, dd in maps:
            if a <= x <= b: return f0 + x - a
        nx = [m for m in maps if m[0] > x]; return nx[0][2] if nx else t
    hook_end = fin(HOOK_END_SRC) + 0.15
    print('segments', len(segs), 'hook text until', round(hook_end, 2))
    hooktxt = [(HOOK_TXT, 0.0, hook_end, 330, 92)]
    os.makedirs(f'{W}/out', exist_ok=True)
    clean = f'{W}/out/primals-script2-hook3-v3-clean.mp4'; tx = f'{W}/tx/final_s2h3.json'
    if MODE == 'caps': tot = probe(clean)
    else:
        tot = G.build(clean, None, segs, [], hooktxt, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
        subprocess.run(['python3', '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tr2.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
    m = []
    for w in json.load(open(tx)):   # whisper splits numbers / hyphenated words
        t2 = w[2].strip()
        if m and (t2.startswith('.') or t2.startswith(',') or t2.startswith('-')) and (m[-1][2].strip()[-1:].isdigit() or t2.startswith('-')): m[-1] = [m[-1][0], w[1], m[-1][2].strip() + t2]
        else: m.append(w)
    for i, w in enumerate(m):   # Whisper: 'Seven reasons' -> '7', 'And seven' -> 'In 7,'
        t3 = w[2].strip()
        if t3 == 'In' and i + 1 < len(m) and m[i + 1][2].strip().startswith('7'): m[i][2] = 'And'
        elif t3.startswith('7'): m[i][2] = t3.replace('7', 'Seven' if i < 3 else 'seven')
    seq, txt = PR.make_seq(m, f'{W}/capseq_s2h3', tot, FIX)
    with open(f'{W}/out/captions-s2h3-v3.txt', 'w') as f:
        for tt, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {tt}\n')
    fn = f'{W}/out/primals-script2-hook3-v3.mp4'
    G.build(fn, None, segs, [], hooktxt, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn)
    print('s2h3 total', round(tot, 2))
main()
