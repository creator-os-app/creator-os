import os as _os, glob as _glob
UPLOADS_DIR = _os.environ.get('UGC_UPLOADS') or (sorted(_glob.glob('/root/.claude/uploads/*/'))[-1] if _glob.glob('/root/.claude/uploads/*/') else '')
import sys, os, re, json, glob, difflib, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 720, 1280, 30
U = UPLOADS_DIR
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
if not os.path.exists(FX): FX = FB
BLUE = (52, 156, 255)

KEYS = set('protocol week sleep recovery changes tighter elastic doing composition fat joints muscles muscle energy hair thicker '
           'younger research injuries market never imported labs coa public tested third biological wild sleeping again aches skin '
           'tones body steadier timeline strength'.split())

CFG = {
    1: dict(ref=glob.glob(U + '*Script_1_Final*')[0], rtx='tx/ref1.json',
            cut=[(5.67, 8.8), (10.67, 13.5)],
            warm=[], pink=[22.37, 22.73, 29.37, 29.73, 36.87, 37.23], wash=[],
            zoom=[(1.9, 3.5)],
            card=(37.27, "Want the research behind the timeline?", "It's below")),
    2: dict(ref=glob.glob(U + '*Script_2_Final*')[0], rtx='tx/ref2.json',
            cut=[(6.87, 11.03), (19.87, 24.55)],
            warm=[], pink=[], wash=[],
            zoom=[],
            card=(30.67, "Want the longevity research?", "Start below")),
}


def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower())


def build_map(refw, takew, rdur, tdur):
    rn = [norm(x[2]) for x in refw]; tn = [norm(x[2]) for x in takew]
    sm = difflib.SequenceMatcher(None, rn, tn, autojunk=False)
    xs, ys = [0.0], [0.0]
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            x, y = refw[a + k][0], takew[b + k][0]
            if x > xs[-1] + 1e-3 and y > ys[-1] + 1e-3: xs.append(x); ys.append(y)
    # tail: shift by last offset
    xs.append(rdur); ys.append(max(ys[-1] + 0.05, tdur))
    f = lambda t: float(np.interp(t, xs, ys))
    f.inv = lambda t: float(np.interp(t, ys, xs))
    return f


# ------------------------------------------------------------------ image helpers
def boxblur(img, r): return img.filter(ImageFilter.BoxBlur(r))


def inpaint_captions(fr):
    """fr: HxWx3 uint8 cutaway frame from the reference. Removes burned-in captions + corner watermark."""
    im = Image.fromarray(fr)
    g = np.array(im.convert('L'), dtype=np.int16)
    gb = np.array(boxblur(im.convert('L'), 12), dtype=np.int16)
    th = g - gb
    a = fr.astype(np.int16)
    bluish = (a[..., 2] > 225) & (a[..., 0] < 95) & (a[..., 1] > 110) & (a[..., 1] < 200)
    m = ((th > 38) & (g > 175)) | (bluish & (th > 12))
    band = np.zeros_like(m); band[560:900, 20:700] = True
    m &= band
    fr = fr.copy(); fr[1205:, 560:] = fr[1205:, 480:560][:, ::-1][:, :160].repeat(2, axis=1)[:, :160] if False else np.concatenate([fr[1205:, 480:560][:, ::-1], fr[1205:, 480:560]], axis=1)[:, :160]
    if m.sum() < 5: return fr
    mi = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(9))
    mm = np.array(mi) > 0
    ok = (~mm).astype('uint8') * 255
    okI = Image.fromarray(ok)
    chans = []
    den = np.array(boxblur(okI, 10), dtype=np.float32) / 255.0
    for c in range(3):
        ch = Image.fromarray((fr[..., c].astype(np.float32) * (ok / 255.0)).astype('uint8'))
        num = np.array(boxblur(ch, 10), dtype=np.float32) / 255.0 * 255.0
        chans.append(num / np.maximum(den, 0.02))
    fill = np.stack(chans, axis=2).clip(0, 255)
    out = np.where(mm[..., None], fill, fr.astype(np.float32))
    return out.astype(np.uint8)


def read_ref(ref, a, b):
    n = int(round((b - a) * FPS))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.4f}', '-i', ref, '-vf', f'fps={FPS},scale={W}:{H}',
                          '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    out = []
    for x in arr:
        x = x.copy()
        x[1205:, 560:] = np.concatenate([x[1205:, 480:560][:, ::-1], x[1205:, 480:560]], axis=1)[:, :160]
        out.append(x)
    return out


# ------------------------------------------------------------------ captions
_font = {}
def font(path, size):
    k = (path, size)
    if k not in _font: _font[k] = ImageFont.truetype(path, size)
    return _font[k]


def text_layer(lines):
    """lines: list of (text, fontpath, size, color, dy). returns RGBA layer WxH with shadow."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh)
    for text, fp, size, col, cy in lines:
        f = font(fp, size)
        tw = d.textlength(text, font=f)
        while tw > 620 and size > 30:
            size -= 4; f = font(fp, size); tw = d.textlength(text, font=f)
        x = (W - tw) / 2
        y = cy - size * 0.55
        ds.text((x, y + 4), text, font=f, fill=(0, 0, 0, 150), stroke_width=2, stroke_fill=(0, 0, 0, 150))
        d.text((x, y), text, font=f, fill=col + (255,), stroke_width=(3 if col == BLUE else 0), stroke_fill=(255, 255, 255, 0))
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    return Image.alpha_composite(sh, lay)


def caption_events(words):
    mw = []
    for s_, e_, t_ in words:
        if t_.strip().startswith('-') and mw: mw[-1] = [mw[-1][0], e_, mw[-1][2] + t_.strip()]
        else: mw.append([s_, e_, t_])
    words = mw
    ev = []; pre = []; key = None; post = []; prev_end = -9; prev_txt = ''
    cur_start = None
    chunk = []
    def flush_state(): pass
    for i, (s, e, t) in enumerate(words):
        wt = t.strip(); n = norm(wt)
        if not n: continue
        gap = s - prev_end
        if prev_txt and (prev_txt[-1] in '.?!,' or gap > 0.35 or len(pre) + len(post) >= 3 or (key and len(post) >= 2 and n not in KEYS)):
            pre, key, post = [], None, []
        prev_end = e; prev_txt = wt
        if n in KEYS and not (n in ('week',) and key and key != 'WEEK'):
            if key is None: key = wt.upper().rstrip('.,?!')
            else: key = key + ' ' + wt.upper().rstrip('.,?!')
            if len(key.split()) > 2: key = ' '.join(key.split()[-2:])
        else:
            (pre if key is None else post).append(wt.rstrip('.,?!'))
        nxt = words[i + 1][0] if i + 1 < len(words) else e + 0.3
        end = min(max(nxt, s + 0.08), e + 0.45)
        ev.append((s, end, ' '.join(pre[-2:]), key, ' '.join(post[-3:])))
    return ev


_cap_cache = {}
def caption_layer(pre, key, post):
    k = (pre, key, post)
    if k in _cap_cache: return _cap_cache[k]
    lines = []
    if key:
        c = int(H * 0.605)
        lines.append((key, FX, 78 if len(key) < 11 else 64, BLUE, c))
        if pre: lines.append((pre, FB, 40, (255, 255, 255), c - 62))
        if post: lines.append((post, FB, 36, (255, 255, 255), c + 56))
    else:
        c = int(H * 0.655)
        lines.append((pre or post, FB, 44, (255, 255, 255), c))
    lay = text_layer(lines); _cap_cache[k] = lay
    return lay


# ------------------------------------------------------------------ end card
def rrect(draw, box, r, fill): draw.rounded_rectangle(box, radius=r, fill=fill)


def card_layer(line1, line2):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f1 = font(FB, 30)
    words = line1.split(); lines = [''];
    for w in words:
        t = (lines[-1] + ' ' + w).strip()
        if d.textlength(t, font=f1) > 400 and lines[-1]: lines.append(w)
        else: lines[-1] = t
    bh = 34 + 40 * len(lines)
    bx0, bx1 = 110, 610; by0 = 690
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((bx0, by0 + 6, bx1, by0 + bh + 6), 26, fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(8)); lay = Image.alpha_composite(lay, sh); d = ImageDraw.Draw(lay)
    rrect(d, (bx0, by0, bx1, by0 + bh), 26, (255, 255, 255, 255))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f1); d.text(((W - tw) / 2, by0 + 20 + 40 * i), ln, font=f1, fill=(20, 20, 20, 255))
    f2 = font(FB, 28); t2 = line2; tw2 = d.textlength(t2, font=f2)
    pw = tw2 + 84; px0 = (W - pw) / 2; py0 = by0 + bh + 22
    rrect(d, (px0, py0, px0 + pw, py0 + 56), 18, (255, 255, 255, 255))
    d.text((px0 + 22, py0 + 11), t2, font=f2, fill=(20, 20, 20, 255))
    ax = px0 + 22 + tw2 + 14; ay = py0 + 14
    d.rounded_rectangle((ax, ay, ax + 28, ay + 28), 6, outline=(20, 20, 20, 255), width=3)
    d.line((ax + 14, ay + 6, ax + 14, ay + 20), fill=(20, 20, 20, 255), width=3)
    d.polygon([(ax + 7, ay + 15), (ax + 21, ay + 15), (ax + 14, ay + 23)], fill=(20, 20, 20, 255))
    return lay


def pop(layer, p):
    """scale-in animation p in 0..1 around centre of card region"""
    if p >= 1: return layer
    s = 0.82 + 0.18 * p
    cx, cy = W / 2, 780
    im = layer.resize((int(W * s), int(H * s)), Image.BICUBIC)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.paste(im, (int(cx - cx * s), int(cy - cy * s)), im)
    a = out.split()[3].point(lambda v: int(v * min(1, p * 1.6)))
    out.putalpha(a); return out


# ------------------------------------------------------------------ main compose
def flash_warm(img, t, t0):
    a = max(0.0, 1 - abs(t - t0) / 0.14) * 0.88
    if a <= 0: return img
    over = Image.new('RGB', (W, H), (255, 232, 170))
    return Image.blend(img, over, a)


def flash_pink(img, t, t0):
    if not (t0 - 0.001 <= t < t0 + 2 / FPS): return img
    g = np.linspace(0, 1, H)[:, None, None]
    c1 = np.array([252, 214, 224]); c2 = np.array([236, 176, 200])
    arr = (c1 * (1 - g) + c2 * g) * np.ones((H, W, 3))
    return Image.fromarray(arr.astype('uint8'))


def wash(img, t, t0):
    a = max(0.0, 1 - abs(t - t0) / 0.16) * 0.6
    if a <= 0: return img
    return Image.blend(img, Image.new('RGB', (W, H), (250, 170, 220)), a)


def render(script, take, out):
    cfg = CFG[script]
    refw = json.load(open(cfg['rtx'])); takew = json.load(open(f'tx/l{take:02d}.json'))
    tpath = f'lumi/c{take:02d}.mp4'
    tdur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', tpath], capture_output=True, text=True).stdout)
    rdur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', cfg['ref']], capture_output=True, text=True).stdout)
    f = build_map(refw, takew, rdur, tdur)
    segs = [(f(a), f(b), a, b) for a, b in cfg['cut']]
    warm = [f(t) for t in cfg['warm']]; pink = [f(t) for t in cfg['pink']]; washes = [f(t) for t in cfg['wash']]
    zooms = [(f(a), f(b)) for a, b in cfg['zoom']]
    card_t = f(cfg['card'][0]); card_img = card_layer(cfg['card'][1], cfg['card'][2])
    evs = caption_events(takew)
    print('map', [(round(a, 2), round(b, 2)) for a, b, _, _ in segs], 'card', round(card_t, 2), 'caps', len(evs))
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', tpath, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', tpath, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    cache = {}
    i = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = i / FPS
        img = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
        for z0, z1 in zooms:
            if z0 <= t < z1:
                s = 1.28; im2 = img.resize((int(W * s), int(H * s)), Image.BICUBIC)
                ox = (im2.width - W) // 2; oy = int((im2.height - H) * 0.22)
                img = im2.crop((ox, oy, ox + W, oy + H))
        for si, (fa, fb, ra, rb) in enumerate(segs):
            if fa <= t < fb:
                if si not in cache:
                    for k in list(cache): del cache[k]
                    cache[si] = read_ref(cfg['ref'], ra, rb)
                frames = cache[si]
                k = int(round((f.inv(t) - ra) * FPS))
                img = Image.fromarray(frames[min(max(k, 0), len(frames) - 1)])
        for w0 in warm: img = flash_warm(img, t, w0)
        for p0 in pink: img = flash_pink(img, t, p0)
        for w0 in washes: img = wash(img, t, w0)
        rgba = img.convert('RGBA')
        for (s, e, pre, key, post) in evs:
            if s <= t < e and t < card_t + 0.0 and not any(p0 - 0.001 <= t < p0 + 2 / FPS for p0 in pink) and not any(fa <= t < fb for fa, fb, _, _ in segs):
                rgba = Image.alpha_composite(rgba, caption_layer(pre, key, post)); break
        if t >= card_t:
            p = min(1.0, (t - card_t) / 0.15)
            rgba = Image.alpha_composite(rgba, pop(card_img, p))
        wr.stdin.write(rgba.convert('RGB').tobytes())
        i += 1
    wr.stdin.close(); wr.wait(); print(out, i, 'frames')


if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    script, take = int(sys.argv[1]), int(sys.argv[2])
    render(script, take, sys.argv[3])
