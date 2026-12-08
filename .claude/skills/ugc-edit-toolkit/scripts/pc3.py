#!/usr/bin/env python3
"""PromoCut (TRYBE) native builder, 1080x1920 (Dec 8 revisions, Muse packet geit7e). Same look as the Dec 1 batch / promocut.py scaled x1.5:
talking head full frame with word captions (current word yellow), app cutaways as a rounded card over a blurred dark copy of him with the CUT logo top-left, App Store end card.
Voice = the whole take, continuous; cutaways are picture-only so cuts never touch the audio. Face captions always; picker-grid cutaways (no text of their own) captioned below the card; typing/finished-video cutaways caption-free.
End card pops exactly on the spoken 'Download' (RMS onset) over a blurred dark app frame (NO face at the end). Audio: highpass 80 + two-pass loudnorm -14 (G.loudnorm_2pass).
Usage: python3 pc3.py <job> <WORKDIR>   WORKDIR/src: take + screen recording + logo.jpg; tx/<job>.json = words (tr2.py)."""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G
K = 1.5; W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
YEL = (255, 214, 64)
CW, CH = int(510 * K) // 2 * 2, int(1040 * K); CX, CY = (W - CW) // 2, int(36 * K)
CAP_Y_CARD, CAP_Y_HEAD = int(1178 * K), int(850 * K)
TAIL = 0.75
_f = {}
def font(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]
def rmask(w, h, r, ss=3):
    m = Image.new('L', (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=r * ss, fill=255); return m.resize((w, h), Image.LANCZOS)
def make_logo(path, size):
    raw = Image.open(path).convert('RGB').crop((21, 11, 369, 359)).resize((size, size), Image.LANCZOS)
    out = raw.convert('RGBA'); out.putalpha(rmask(size, size, int(size * 0.225))); return out
CARD_MASK = rmask(CW, CH, int(34 * K))
def shadow_layer():
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX, CY + 15, CX + CW, CY + CH + 15), int(34 * K), fill=(0, 0, 0, 150))
    return sh.filter(ImageFilter.GaussianBlur(21))
SHADOW = shadow_layer()
def chunks(words):
    ws = [[s, e, t.strip()] for s, e, t in words if t.strip()]; cs = []; cur = []
    for w in ws:
        if cur and (len(cur) >= 3 or cur[-1][2][-1] in '.?!' or w[0] - cur[-1][1] > 0.35): cs.append(cur); cur = []
        cur.append(w)
    if cur: cs.append(cur)
    return cs
def clean(t): return t.rstrip('.,!?;:') if len(t) > 1 else t
def caption_img(words, active, cy):
    fnt = font(FX, int(58 * K)); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); texts = [clean(w[2]) for w in words]
    sp = d0.textlength(' ', font=fnt); wl = [d0.textlength(t, font=fnt) for t in texts]; total = sum(wl) + sp * (len(texts) - 1)
    if total > 640 * K:
        fnt = font(FX, int(58 * K * 640 * K / total)); wl = [d0.textlength(t, font=fnt) for t in texts]; sp = d0.textlength(' ', font=fnt); total = sum(wl) + sp * (len(texts) - 1)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh)
    x = (W - total) / 2; y = cy - fnt.size * 0.6
    for i, t in enumerate(texts):
        col = YEL if i == active else (255, 255, 255)
        ds.text((x, y + 7), t, font=fnt, fill=(0, 0, 0, 170), stroke_width=int(5 * K), stroke_fill=(0, 0, 0, 170))
        d.text((x, y), t, font=fnt, fill=col + (255,), stroke_width=int(4 * K), stroke_fill=(0, 0, 0, 255)); x += wl[i] + sp
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), lay)
def end_card(logo_big):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    ix, iy = (W - logo_big.width) // 2, int(770 * K)
    sd.rounded_rectangle((ix, iy + 12, ix + logo_big.width, iy + logo_big.height + 12), int(logo_big.width * 0.225), fill=(0, 0, 0, 160))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(18))); lay.alpha_composite(logo_big, (ix, iy)); d = ImageDraw.Draw(lay)
    f1 = font(FX, int(56 * K)); t1 = 'PromoCut'; d.text(((W - d.textlength(t1, font=f1)) / 2, iy + logo_big.height + int(22 * K)), t1, font=f1, fill=(255, 255, 255, 255))
    f2 = font(FB, int(33 * K)); t2 = 'Download on the App Store'; pw = d.textlength(t2, font=f2) + 64 * K; px = (W - pw) / 2; py = iy + logo_big.height + int(108 * K)
    d.rounded_rectangle((px, py, px + pw, py + 62 * K), int(31 * K), fill=(255, 255, 255, 255)); d.text((px + 32 * K, py + 12 * K), t2, font=f2, fill=(15, 15, 15, 255))
    f3 = font(FB, int(30 * K)); t3 = 'Try it free today'; d.text(((W - d.textlength(t3, font=f3)) / 2, py + 84 * K), t3, font=f3, fill=(255, 255, 255, 235))
    return lay
def pop(layer, p, cy):
    if p >= 1: return layer
    s = 0.9 + 0.1 * p; im = layer.resize((int(W * s), int(H * s)), Image.BICUBIC); out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.paste(im, (int(W / 2 - W / 2 * s), int(cy - cy * s)), im)
    out.putalpha(out.split()[3].point(lambda v: int(v * min(1, p * 1.5)))); return out
def mkclip(src, pieces, out, crop):
    """pieces [(ss, se, out_dur)] or [(src, ss, se, out_dur)] -> card-size mp4 (speed = (se-ss)/out_dur), exact 30 fps"""
    inputs = []; fc = []
    for i, p in enumerate(pieces):
        sp, ss, se, d = (src,) + tuple(p) if len(p) == 3 else p
        if sp not in inputs: inputs.append(sp)
        n = int(round(d * FPS)); fc.append(f'[{inputs.index(sp)}:v]trim={ss}:{se},setpts=(PTS-STARTPTS)*{d / (se - ss):.5f},fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{crop},scale={CW}:{CH}:flags=lanczos[p{i}]')
    fc.append(''.join(f'[p{i}]' for i in range(len(pieces))) + f'concat=n={len(pieces)}:v=1:a=0[o]')
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for sp in inputs: cmd += ['-i', sp]
    subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)
def render(take, words, segs, cta, out, logo_path, wdir):
    tdur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', take], capture_output=True, text=True).stdout)
    total = tdur + TAIL; n = int(round(total * FPS)); logo_s = make_logo(logo_path, int(66 * K)); card = end_card(make_logo(logo_path, int(190 * K))); cs = chunks(words)
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', take, '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos,tpad=stop_mode=clone:stop_duration={TAIL + 0.5}', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    tmp = out.replace('.mp4', '-raw.mp4')
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', take, '-map', '0:v', '-map', '1:a',
                           '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-af', f'highpass=f=80,apad=whole_dur={total:.3f}', '-c:a', 'aac', '-b:a', '192k', '-t', f'{total:.3f}', tmp], stdin=subprocess.PIPE)
    readers = {}; lastapp = None
    for i in range(n):
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = i / FPS; base = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()); cur = None
        for si, sg in enumerate(segs):
            if sg['t0'] <= t < sg['t1'] and sg['kind'] == 'A': cur = si
        blur = lambda im: Image.fromarray((np.asarray(im.resize((72, 128), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC)).astype(np.float32) * 0.38).astype(np.uint8)).convert('RGBA')
        capok = True; cy = CAP_Y_HEAD
        if cur is not None:
            sg = segs[cur]
            if cur not in readers: readers[cur] = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', sg['clip'], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            fb = readers[cur].stdout.read(CW * CH * 3); bg = blur(base)
            if len(fb) == CW * CH * 3:
                ap = Image.fromarray(np.frombuffer(fb, np.uint8).reshape(CH, CW, 3).copy()); lastapp = ap; k = int(round((t - sg['t0']) * FPS)); s = 1.0
                if k < 4: s = 0.94 + 0.015 * k
                if s != 1.0:
                    ap = ap.resize((int(CW * s), int(CH * s)), Image.LANCZOS); m = rmask(ap.width, ap.height, int(34 * K)); px, py = CX + (CW - ap.width) // 2, CY + (CH - ap.height) // 2
                else: m = CARD_MASK; px, py = CX, CY
                bg = Image.alpha_composite(bg, SHADOW); bg.paste(ap, (px, py), m)
            bg.alpha_composite(logo_s, (int(24 * K), int(24 * K))); frame = bg; cy = CAP_Y_CARD; capok = sg.get('cap', False)
        else: frame = base.convert('RGBA')
        if t >= cta:   # end card over a blurred dark app frame, no face
            p = min(1.0, (t - cta) / 0.18); src = Image.new('RGB', (W, H), (0, 0, 0))
            if lastapp is not None: src.paste(lastapp, (CX, CY))
            frame = Image.alpha_composite(blur(src), Image.new('RGBA', (W, H), (0, 0, 0, 0)))
            frame = Image.alpha_composite(frame, pop(card, p, int(900 * K)))
        elif capok:
            for j, ch in enumerate(cs):
                st = ch[0][0]; en = ch[-1][1] + 0.18
                if j + 1 < len(cs): en = min(en, cs[j + 1][0][0])
                if st <= t < en:
                    act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0); frame = Image.alpha_composite(frame, caption_img(ch, act, cy)); break
        wr.stdin.write(frame.convert('RGB').tobytes())
    wr.stdin.close(); wr.wait()
    for r in readers.values():
        try: r.stdout.close(); r.terminate()
        except Exception: pass
    os.replace(tmp, out); G.loudnorm_2pass(out); print(out, n, 'frames', round(total, 2), 's')
def merge_promocut(ws):
    out = []; i = 0
    while i < len(ws):
        a = ws[i]
        if i + 1 < len(ws) and a[2].strip(' ,.').lower() == 'promo' and ws[i + 1][2].strip(' ,.').lower() == 'cut':
            out.append([a[0], ws[i + 1][1], 'PromoCut' + ws[i + 1][2].strip()[3:]]); i += 2
        else: out.append(a); i += 1
    return out
