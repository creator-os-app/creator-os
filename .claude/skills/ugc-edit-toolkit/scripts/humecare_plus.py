"""HumeCare+ "when are you done" rebuild from the raw take (raw05), 1080x1920, native captions/badges/title card.
Run from the scratchpad (needs hc/raw05.mp4, tx/hc_raw05.json). Writes out/humecare-whendone-plus-review.mp4"""
import sys, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BRAND = 'HumeCare+'
CUT = 11.27                 # final-time of the jump cut
OFF1, OFF2 = 3.70, 4.39     # raw05 time = final time + offset (before / after the cut)
DUR = 30.5
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FS = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
_f = {}
def font(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]

TITLE = (0.0, 3.1)
BADGES = [(12.70, 13.83, BRAND), (14.10, 16.17, 'A doctor builds your dose'), (16.77, 20.67, 'Fat vs. muscle, not just a number'),
          (21.33, 25.73, 'A plan to get you off it'), (27.17, 30.5, 'An actual finish line')]


def raw_t(t): return t + (OFF1 if t < CUT else OFF2)


# ---------------------------------------------------------------- captions (from raw05 words, mapped to final time)
FIXES = {'gop1': 'GLP-1', 'glp1': 'GLP-1', 'glp-1': 'GLP-1', 'glp': 'GLP', 'humecare': BRAND, 'human': BRAND, 'humancare': BRAND}
def words_final():
    R = json.load(open('tx/hc_raw05.json')); out = []
    toks = []
    for s, e, t in R: toks.append([s, e, t.strip()])
    # merge "-1" style continuation tokens
    m = []
    for s, e, t in toks:
        if t.startswith('-') and m: m[-1][1] = e; m[-1][2] += t
        else: m.append([s, e, t])
    m2 = []
    for s, e, t in m:
        if m2 and re.sub(r"[^a-z]", '', m2[-1][2].lower()) in ('gop', 'glp') and re.sub(r"[^a-z0-9]", '', t.lower()) in ('one', '1'):
            m2[-1][1] = e; m2[-1][2] = 'GLP-1' + re.sub(r"[A-Za-z0-9-]", '', t)
        else: m2.append([s, e, t])
    m = m2
    for s, e, t in m:
        # map raw time -> final time
        ft = s - OFF1 if s - OFF1 < CUT else s - OFF2
        if ft < 0.6 or ft > 29.6: continue
        out.append([ft, (e - OFF1 if e - OFF1 < CUT else e - OFF2), t])
    return out


def fix(t):
    core = re.sub(r"[.,?!]+$", '', t); tail = t[len(core):]
    key = core.lower().replace(' ', '')
    if key in FIXES:
        return FIXES[key] + ('' if FIXES[key].endswith('+') else '') + tail
    return t


def chunks(ws):
    cs = []; cur = []
    for w in ws:
        if cur and (len(cur) >= 3 or cur[-1][2][-1] in '.?!' or w[0] - cur[-1][1] > 0.5):
            cs.append(cur); cur = []
        cur.append(w)
    if cur: cs.append(cur)
    return cs


def cap_img(texts, fade):
    """texts: list of caps strings; the last fades in (fade 0..1)."""
    fnt = font(FX, 74)
    d0 = ImageDraw.Draw(Image.new('RGB', (4, 4)))
    sp = d0.textlength(' ', font=fnt); wl = [d0.textlength(t, font=fnt) for t in texts]
    total = sum(wl) + sp * (len(texts) - 1)
    sc = min(1.0, 960 / total)
    if sc < 1: fnt = font(FX, int(74 * sc)); wl = [d0.textlength(t, font=fnt) for t in texts]; sp = d0.textlength(' ', font=fnt); total = sum(wl) + sp * (len(texts) - 1)
    lay = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh)
    x = (W - total) / 2; y = 130 - fnt.size * 0.62
    for i, t in enumerate(texts):
        g = 255 if i < len(texts) - 1 else int(150 + 105 * fade)
        ds.text((x, y + 7), t, font=fnt, fill=(0, 0, 0, 150), stroke_width=11, stroke_fill=(0, 0, 0, 150))
        d.text((x, y), t, font=fnt, fill=(g, g, g, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255))
        x += wl[i] + sp
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), lay)


# ---------------------------------------------------------------- title card + badges
def title_img():
    lay = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, 420), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((110, 46, 889, 246), 30, fill=(0, 0, 0, 70))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(lay); d.rounded_rectangle((110, 40, 889, 240), 30, fill=(255, 255, 255, 255))
    f1 = font(FX, 49)
    for k, line in enumerate(['When are you done on your', 'GLP-1?']):
        tw = d.textlength(line, font=f1); d.text((499.5 - tw / 2, 62 + k * 58), line, font=f1, fill=(14, 14, 14, 255))
    f2 = font(FS, 33); sub = f'{BRAND} has an answer'; tw = d.textlength(sub, font=f2); d.text((499.5 - tw / 2, 190), sub, font=f2, fill=(90, 90, 90, 255))
    return lay


def badge_img(text, scale=1.0):
    f = font(FX, 49); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); tw = d0.textlength(text, font=f)
    pw, ph = int(tw + 80), 96
    lay = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, 320), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(((W - pw) / 2, 36, (W + pw) / 2, 36 + ph), ph // 2, fill=(0, 0, 0, 90))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(lay); d.rounded_rectangle(((W - pw) / 2, 30, (W + pw) / 2, 30 + ph), ph // 2, fill=(23, 20, 18, 250))
    d.text(((W - tw) / 2, 30 + ph / 2 - 33), text, font=f, fill=(244, 242, 240, 255))
    if scale != 1.0:
        w2, h2 = int(W * scale), int(320 * scale); im = lay.resize((w2, h2), Image.BICUBIC)
        out = Image.new('RGBA', (W, 320), (0, 0, 0, 0)); out.paste(im, ((W - w2) // 2, 30 + ph // 2 - int((30 + ph / 2) * scale)), im); return out
    return lay


def main(out):
    ws = words_final(); ws = [[a, b, fix(t)] for a, b, t in ws]
    cs = chunks(ws)
    ti = title_img(); bcache = {}
    # base: raw05 two segments, scaled to 1080x1920, then audio loudness-normalised
    parts = [(OFF1, CUT), (OFF2 - 0.0 + CUT - CUT, DUR - CUT)]
    vf = []
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{OFF1}', '-t', f'{CUT}', '-i', 'hc/raw05.mp4', '-ss', f'{CUT + OFF2}', '-t', f'{DUR - CUT}', '-i', 'hc/raw05.mp4',
           '-filter_complex', f'[0:v]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1[v0];[1:v]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=2[v1];'
                              f'[0:a]aresample=48000[a0];[1:a]aresample=48000,apad=pad_dur=2[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a2];[a2]atrim=0:{DUR},loudnorm=I=-13.9:TP=-1:LRA=11[a]',
           '-map', '[v]', '-map', '[a]', '-t', f'{DUR}', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', 'build/hc_base.mp4']
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'build/hc_base.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'build/hc_base.mp4', '-map', '0:v', '-map', '1:a',
                           '-c:v', 'libx264', '-crf', '21', '-maxrate', '2200k', '-bufsize', '4400k', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS
        fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        if TITLE[0] <= t < TITLE[1]: fr.alpha_composite(ti, (0, 100))
        for (a, e, text) in BADGES:
            if a <= t < e:
                k = int(round((t - a) * FPS)); sc = 1.0 if k >= 4 else 0.88 + 0.03 * k
                key = (text, sc)
                if key not in bcache: bcache[key] = badge_img(text, sc)
                fr.alpha_composite(bcache[key], (0, 110)); break
        if t >= 0.6:
            for ch in cs:
                if ch[0][0] <= t < ch[-1][1] + 0.2:
                    seen = [w for w in ch if w[0] <= t]
                    if not seen: break
                    nxt = [x for x in cs if x[0][0] > ch[-1][0]]
                    if nxt and t >= nxt[0][0][0]: break
                    fade = min(1.0, (t - seen[-1][0]) / 0.12)
                    texts = [w[2].rstrip('.,?!').upper() for w in seen]
                    fr.alpha_composite(cap_img(texts, fade), (0, 1200)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); print(out, n, 'frames', round(n / FPS, 2), 's')
    json.dump([[round(a, 2), round(b, 2), t] for a, b, t in ws], open('build/hc_words_final.json', 'w'))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'out/humecare-whendone-plus-review.mp4')
