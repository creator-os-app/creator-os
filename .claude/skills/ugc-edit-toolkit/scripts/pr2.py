#!/usr/bin/env python3
"""PRIMALS v2 (Lauryn Dec 8 revision: NO frame may show the black electric toothbrush; B-roll covers, audio/captions unchanged). Same pipeline as pr1.py (v1 below) but overlays are re-specified in FINAL time; Whisper transcript is REUSED from tx/final_<vid>.json so captions stay identical. Usage: python3 pr2.py <s2h1|s2h2> <WORKDIR>.
PRIMALS v1 builder (Dec 7, Muse packet vxru0d). Usage: python3 pr1.py <s1h1|s1h2|s1h3|s2h1|s2h2|s2h3> <WORKDIR> [render|caps]
hook take (own on-screen text) + tight-cut body with B-roll inserts; House Premium captions from a Whisper pass of the finished clean audio.
NOTE: Drive file NAMES for the B-roll do not match their content (boxc1=blue plastic electric head, mirror=clear plastic bristles, boxopen=horse-bristle macro,
boxc2=green box reveal, cheek=PRIMALS info card, count7=motor at jaw, old=gums, mac=wide brushing at mirror): always check frames."""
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
FIX = {'primals': 'Primals', 'sulfous': 'softest', '1000': 'a thousand'}
HOOKS = {'s1h1': ('STANDARD', '4 THINGS NOBODY TELLS YOU'), 's1h2': ('x', 'FIRST PLACE, BETTER HABITS'), 's1h3': ('x', 'WHAT ARE YOUR BRISTLES MADE OF?'),
         's2h1': ('x', '7 REASONS I THREW IT OUT'), 's2h2': ('x', 'UP TO 2.3 MILLION MICROPLASTICS'), 's2h3': ('x', 'JUST FOUND OUT YOURS IS PLASTIC?')}
OV = {  # (clip, clip start, body source t0, t1) -- times from tr2.py (chunked whisper on the CLEAN joined body)
 's1b': [('boxc1', 0.4, 2.6, 5.4), ('mirror', 0.5, 10.2, 13.0), ('old', 0.3, 19.0, 22.3), ('boxc2', 0.0, 25.5, 27.4), ('boxopen', 0.2, 27.4, 31.0), ('mac', 3.0, 35.7, 38.0), ('cheek', 0.5, 38.3, 40.1)],
 's2b': [('boxc1', 0.4, 3.3, 5.8), ('mirror', 0.5, 8.8, 11.0), ('count7', 3.0, 15.6, 17.9), ('cheek', 0.4, 19.3, 22.5), ('boxopen', 0.2, 29.0, 32.5), ('mac', 10.5, 43.2, 45.5)]}
def probe(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def main(vid):
    body = vid[:2] + 'b'; hook = vid; hd = probe(S(hook)); bd = probe(S(body))
    bs = A.spans(S(body), [(0.0, bd)], lead=0.15, pad=0.10, keep_gap=0.30); bs[-1][1] = bd + 1.5  # source ends on the last word: hold the last frame 0.75 s so the tail is >= 0.8 s after it (video tpad clones, audio apad)
    segs = [(S(hook), 0.0, hd, 0.0)] + [(S(body), a, b, BV) for a, b in bs]
    maps = []; t = 0.0
    for p, a, b, vo in segs:
        d = round((b - a) * 30) / 30; maps.append((a + vo, b + vo, t, d)); t += d
    def fin(x):
        for a, b, f0, d in maps:
            if a <= x <= b: return f0 + x - a
        nx = [m for m in maps if m[0] > x]; return nx[0][2] if nx else t
    def inv(f):
        for a, b, f0, d in maps:
            if f0 <= f < f0 + d - 1e-6: return a + (f - f0)
        return maps[-1][1]
    base = round(fin(BV + 3.3) - 6.07, 2)   # hook length offset vs s2h1 (the body is identical): final-time plan below is written for s2h1 and shifted
    # black-brush spans in s2h1 final time (10 fps scrub): 8.4-10.5 (held to camera, then raised in hand), 13.95-16.3 (hands), 17.9-21.3 (hands + jaw beat = count7 overlay). Clean face windows kept: 16.4-17.87 and later (scrubbed)
    NEW = [('boxc1', 0.4, 6.07, 9.27), ('mirror', 0.5, 9.27, 13.77), ('boxc1', 4.0, 13.77, 16.4), ('boxopen', 2.0, 17.87, 22.07)]
    KEEP = [o for o in OV[body] if o[0] in ('cheek', 'boxopen', 'mac')]
    ov = [(S(c), cs, BV + t0, BV + t1, 1, 0.5) for c, cs, t0, t1 in KEEP]
    ov = [(S(c), cs, inv(round((f0 + base) * 30) / 30), inv(round((f1 + base) * 30) / 30), 1, 0.5) for c, cs, f0, f1 in NEW] + ov
    print('final-time overlays', [(o[0].split('/')[-1], round(fin(o[2]), 2), round(fin(o[3]), 2)) for o in ov])
    hooktxt = [(HOOKS[hook][1], 0.0, hd - 0.05, 330, 92)]
    os.makedirs(f'{W}/out', exist_ok=True)
    clean = f'{W}/out/primals-script{vid[1]}-hook{vid[3]}-v2-clean.mp4'; tx = f'{W}/tx/final_{vid}.json'
    if MODE == 'caps': tot = probe(clean)
    else:
        tot = G.build(clean, None, segs, ov, hooktxt, [], W, tail_fade=0.4); G.loudnorm_2pass(clean)
        assert os.path.exists(tx), 'v2 reuses the v1 transcript (tx/final_<vid>.json) so captions stay identical'
    m = []
    for w in json.load(open(tx)):  # whisper splits numbers
        t = w[2].strip()
        if m and (t.startswith('.') or t.startswith(',')) and m[-1][2].strip()[-1:].isdigit(): m[-1] = [m[-1][0], w[1], m[-1][2].strip() + t]
        else: m.append(w)
    seq, txt = PR.make_seq(m, f'{W}/capseq_{vid}', tot, FIX)
    with open(f'{W}/out/captions-{vid}-v2.txt', 'w') as f:
        for t, a, b in txt: f.write(f'{a:7.2f}-{b:7.2f}  {t}\n')
    fn = f'{W}/out/primals-script{vid[1]}-hook{vid[3]}-v2.mp4'
    G.build(fn, None, segs, ov, hooktxt, [], W, tail_fade=0.4, capseq=seq); G.loudnorm_2pass(fn)
    print(vid, 'total', round(tot, 2))
main(sys.argv[1])
