"""House Premium caption sequence: heavy uppercase sans, white, thick black outline, ACTIVE word gold #FFC933, 1-2 lines, lower third.
make_seq(words_final_clock, outdir, total, fix) -> (outdir, y). words = [[s,e,w]] on the final clock (tr.py of the finished clean audio)."""
import os, re, shutil
from PIL import Image, ImageDraw, ImageFont
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
import os as _os
GOLD = tuple(int(_os.environ["HILITE"][i:i+2], 16) for i in (0, 2, 4)) if _os.environ.get("HILITE") else (255, 201, 51); BAND_Y, BAND_H = 1160, 400

def cards(words, fix, maxw=3):
    out, cur = [], []
    for s, e, w in words:
        w = w.strip(); core = w.strip(' ,.?!')
        if core.lower() in fix: w = w.replace(core, fix[core.lower()])
        w = w.replace(' -', '-')
        if w.startswith('-') and (cur or out): tgt = cur[-1] if cur else out[-1][-1]; tgt[2] += w.upper(); tgt[1] = e; continue   # "Omega" "-3" -> OMEGA-3, "pre" "-sorted"
        if core.lower() == 'pre' and cur is not None: pass
        if cur and s - cur[-1][1] > 0.5: out.append(cur); cur = []
        cur.append([s, e, w.upper()])
        if w[-1] in ',.?!' or len(cur) >= maxw: out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def render_card(card, active, size=92):
    f = ImageFont.truetype(FX, size); im = Image.new('RGBA', (1080, BAND_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    toks = [(w[2], i == active) for i, w in enumerate(card)]
    lines, cur = [], []
    for t in toks:
        trial = ' '.join(x[0] for x in cur + [t])
        if cur and d.textlength(trial, font=f) > 960: lines.append(cur); cur = [t]
        else: cur.append(t)
    lines.append(cur); lh = int(size * 1.15); y = (BAND_H - lh * len(lines)) // 2
    sp = d.textlength(' ', font=f)
    for ln in lines:
        wtot = sum(d.textlength(t, font=f) for t, _ in ln) + sp * (len(ln) - 1); x = (1080 - wtot) / 2
        for t, act in ln:
            d.text((x, y), t, font=f, fill=GOLD if act else (255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0)); x += d.textlength(t, font=f) + sp
        y += lh
    return im

def make_seq(words, outdir, total, fix, maxw=3, blank_wins=()):   # blank_wins: (a, b) final-time windows forced caption-free (cards otherwise linger up to 0.35 s past their last word)
    shutil.rmtree(outdir, ignore_errors=True); os.makedirs(outdir); cs = cards(words, fix, maxw); n = int(total * 30) + 2
    blank = f'{outdir}/blank.png'; Image.new('RGBA', (1080, BAND_H), (0, 0, 0, 0)).save(blank); cache = {}; txt = []
    for ci, c in enumerate(cs): txt.append((' '.join(w[2] for w in c), c[0][0], c[-1][1]))
    for fr in range(n):
        t = fr / 30; key = None
        for ci, c in enumerate(cs):
            end = c[-1][1] + 0.12 if ci + 1 >= len(cs) else max(c[-1][1] + 0.05, min(cs[ci + 1][0][0] - 0.02, c[-1][1] + 0.35))
            if c[0][0] - 0.03 <= t < end:
                a = max([i for i, w in enumerate(c) if w[0] - 0.03 <= t] or [0]); key = (ci, a); break
        src = blank
        if key and any(a - 0.02 <= t < b for a, b in blank_wins): key = None
        if key:
            if key not in cache: p = f'{outdir}/u{key[0]}_{key[1]}.png'; render_card(cs[key[0]], key[1]).save(p); cache[key] = p
            src = cache[key]
        os.link(src, f'{outdir}/{fr + 1:05d}.png')
    return (outdir, BAND_Y), txt
