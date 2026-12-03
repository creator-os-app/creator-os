# Round-2 PromoCut builder (talking head + app card + App Store end card). Output now scaled to 1080x1920 (Dec 3).
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 720, 1280, 30
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
YEL = (255, 214, 64)
CW, CH = 510, 1040          # app card size
CX, CY = (W - CW) // 2, 36   # card position
CAP_Y_CARD = 1178
CAP_Y_HEAD = 850

_f = {}
def font(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]

def rmask(w, h, r, ss=3):
    m = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)

# ---------------------------------------------------------------- assets
def make_logo(size):
    raw = Image.open('build/logo_raw.png').convert('RGB').crop((5, 5, 347, 347)).resize((size, size), Image.LANCZOS)
    m = rmask(size, size, int(size * 0.225))
    out = raw.convert('RGBA'); out.putalpha(m)
    return out

CARD_MASK = rmask(CW, CH, 34)
def shadow_layer():
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh); d.rounded_rectangle((CX, CY + 10, CX + CW, CY + CH + 10), 34, fill=(0, 0, 0, 150))
    return sh.filter(ImageFilter.GaussianBlur(14))
SHADOW = shadow_layer()

# ---------------------------------------------------------------- captions
def chunks(words):
    ws = []
    for s, e, t in words:
        t = t.strip()
        if not t: continue
        ws.append([s, e, t])
    cs = []; cur = []
    for w in ws:
        if cur and (len(cur) >= 3 or cur[-1][2][-1] in '.?!' or w[0] - cur[-1][1] > 0.35):
            cs.append(cur); cur = []
        cur.append(w)
    if cur: cs.append(cur)
    return cs

def clean(t): return t.rstrip('.,!?;:') if len(t) > 1 else t

def caption_img(words, active, cy):
    fnt = font(FX, 58)
    d0 = ImageDraw.Draw(Image.new('RGB', (4, 4)))
    texts = [clean(w[2]) for w in words]
    sp = d0.textlength(' ', font=fnt)
    wl = [d0.textlength(t, font=fnt) for t in texts]
    total = sum(wl) + sp * (len(texts) - 1)
    sc = 1.0
    if total > 640: sc = 640 / total
    if sc < 1:
        fnt = font(FX, int(58 * sc)); wl = [d0.textlength(t, font=fnt) for t in texts]; sp = d0.textlength(' ', font=fnt)
        total = sum(wl) + sp * (len(texts) - 1)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh)
    x = (W - total) / 2; y = cy - fnt.size * 0.6
    for i, t in enumerate(texts):
        col = YEL if i == active else (255, 255, 255)
        ds.text((x, y + 5), t, font=fnt, fill=(0, 0, 0, 170), stroke_width=5, stroke_fill=(0, 0, 0, 170))
        d.text((x, y), t, font=fnt, fill=col + (255,), stroke_width=4, stroke_fill=(0, 0, 0, 255))
        x += wl[i] + sp
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    return Image.alpha_composite(sh, lay)

# ---------------------------------------------------------------- end card
def end_card(logo_big):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # soft dark gradient under panel for contrast
    g = np.zeros((H, W, 4), np.uint8)
    ramp = np.clip((np.arange(H) - 700) / 300.0, 0, 1) ** 1.5 * 150
    g[..., 3] = ramp[:, None].astype(np.uint8)
    lay = Image.alpha_composite(lay, Image.fromarray(g))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    ix, iy = (W - logo_big.width) // 2, 770
    sd.rounded_rectangle((ix, iy + 8, ix + logo_big.width, iy + logo_big.height + 8), int(logo_big.width * 0.225), fill=(0, 0, 0, 160))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(12)))
    lay.alpha_composite(logo_big, (ix, iy))
    d = ImageDraw.Draw(lay)
    f1 = font(FX, 56); t1 = 'PromoCut'; d.text(((W - d.textlength(t1, font=f1)) / 2, iy + logo_big.height + 22), t1, font=f1, fill=(255, 255, 255, 255))
    f2 = font(FB, 33); t2 = 'Download on the App Store'
    pw = d.textlength(t2, font=f2) + 64; px = (W - pw) / 2; py = iy + logo_big.height + 108
    d.rounded_rectangle((px, py, px + pw, py + 62), 31, fill=(255, 255, 255, 255))
    d.text((px + 32, py + 12), t2, font=f2, fill=(15, 15, 15, 255))
    f3 = font(FB, 30); t3 = 'Try it free today'
    d.text(((W - d.textlength(t3, font=f3)) / 2, py + 84), t3, font=f3, fill=(255, 255, 255, 235))
    return lay

def pop(layer, p, cy):
    if p >= 1: return layer
    s = 0.9 + 0.1 * p
    im = layer.resize((int(W * s), int(H * s)), Image.BICUBIC)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.paste(im, (int(W / 2 - W / 2 * s), int(cy - cy * s)), im)
    a = out.split()[3].point(lambda v: int(v * min(1, p * 1.5))); out.putalpha(a)
    return out

# ---------------------------------------------------------------- segments
def start_reader(seg):
    t0, t1, src, ss, se = seg['t0'], seg['t1'], seg['src'], seg['ss'], seg['se']
    n = int(round((t1 - t0) * FPS)); k = (t1 - t0) / (se - ss)
    vf = f'crop=720:1470:0:96,setpts=(PTS-STARTPTS)*{k:.5f},fps={FPS},scale={CW}:{CH}'
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-t', f'{se - ss:.3f}', '-i', src, '-vf', vf, '-frames:v', str(n),
                             '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)

def render(cfg, out):
    take = cfg['take']; words = json.load(open(cfg['tx']))
    segs = cfg['segs']; cta = cfg['cta']
    logo_s = make_logo(66); logo_b = make_logo(190)
    card = end_card(logo_b)
    cs = chunks(words)
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', take, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', take, '-map', '0:v', '-map', '1:a', '-vf', 'scale=1080:1920:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                           '-af', 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    readers = {}; i = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = i / FPS
        base = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
        cur = None; card_on = False
        for si, sg in enumerate(segs):
            if sg['t0'] <= t < sg['t1']: cur = si
        if cur is not None:
            sg = segs[cur]
            if cur not in readers: readers[cur] = start_reader(sg)
            fb = readers[cur].stdout.read(CW * CH * 3)
            small = base.resize((72, 128), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC)
            bg = Image.fromarray((np.asarray(small).astype(np.float32) * 0.38).astype(np.uint8)).convert('RGBA')
            if len(fb) == CW * CH * 3:
                ap = Image.fromarray(np.frombuffer(fb, np.uint8).reshape(CH, CW, 3).copy())
                k = int(round((t - sg['t0']) * FPS))
                s = 1.0
                if k < 4: s = 0.94 + 0.015 * k
                if s != 1.0:
                    ap = ap.resize((int(CW * s), int(CH * s)), Image.LANCZOS)
                    m = rmask(ap.width, ap.height, 34)
                    px, py = CX + (CW - ap.width) // 2, CY + (CH - ap.height) // 2
                else:
                    m = CARD_MASK; px, py = CX, CY
                bg = Image.alpha_composite(bg, SHADOW)
                bg.paste(ap, (px, py), m)
            bg.alpha_composite(logo_s, (24, 24))
            frame = bg
            cy = CAP_Y_CARD; card_on = True
        else:
            frame = base.convert('RGBA'); cy = CAP_Y_HEAD
        if t >= cta:
            p = min(1.0, (t - cta) / 0.18)
            dim = Image.new('RGBA', (W, H), (0, 0, 0, int(225 * p)))
            frame = Image.alpha_composite(frame, dim)
            frame = Image.alpha_composite(frame, pop(card, p, 900))
        else:
            for j, ch in enumerate(cs):
                st = ch[0][0]; en = ch[-1][1] + 0.18
                if j + 1 < len(cs): en = min(en, cs[j + 1][0][0])
                if st <= t < en and not card_on:
                    act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0)
                    frame = Image.alpha_composite(frame, caption_img(ch, act, cy)); break
        wr.stdin.write(frame.convert('RGB').tobytes()); i += 1
    wr.stdin.close(); wr.wait()
    for r in readers.values():
        try: r.stdout.close(); r.terminate()
        except Exception: pass
    print(out, i, 'frames')

def seg(t0, t1, src, ss, se): return dict(t0=t0, t1=t1, src=src, ss=ss, se=se)
S1, S2, S3, S4 = 'pc/S1u.mp4', 'pc/S2u.mp4', 'pc/S3u.mp4', 'pc/S4u.mp4'
# screen recordings are matched by CONTENT (Muse's file names are scrambled): S4 = Thanksgiving, S2 = vacations, S1 ("01-thanksgiving") = haircut transformations, S3 = haircut showcase
CFG = {
 'thanksgiving': dict(take='pc/F1.mp4', tx='tx/F1w.json', cta=23.0, segs=[seg(4.9, 14.2, S4, 3.0, 19.0), seg(14.4, 18.5, S4, 33.0, 46.0), seg(18.7, 20.2, S4, 51.0, 66.0), seg(20.2, 22.9, S4, 93.0, 108.0)]),
 'vacations':    dict(take='pc/F2.mp4', tx='tx/F2w.json', cta=20.7, segs=[seg(4.3, 13.6, S2, 3.0, 36.0), seg(13.8, 16.0, S2, 48.0, 58.0), seg(16.1, 17.4, S2, 63.0, 78.0), seg(17.5, 20.6, S2, 96.0, 120.0)]),
 'transformations': dict(take='pc/F3.mp4', tx='tx/F3w.json', cta=17.1, segs=[seg(3.9, 10.3, S1, 3.0, 33.0), seg(10.5, 13.8, S1, 42.0, 57.0), seg(14.1, 15.0, S1, 70.0, 76.0), seg(15.0, 17.0, S1, 93.0, 100.0)]),
 'showcase':     dict(take='pc/F4.mp4', tx='tx/F4w.json', cta=19.1, segs=[seg(3.1, 10.2, S3, 3.0, 30.0), seg(10.3, 13.9, S3, 36.0, 50.0), seg(14.2, 15.3, S3, 60.0, 68.0), seg(15.4, 19.0, S3, 78.0, 100.0)]),
}
if __name__ == '__main__':
    os.makedirs('out', exist_ok=True); render(CFG[sys.argv[1]], sys.argv[2])
