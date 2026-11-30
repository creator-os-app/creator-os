import os as _os, glob as _glob
UPLOADS_DIR = _os.environ.get('UGC_UPLOADS') or (sorted(_glob.glob('/root/.claude/uploads/*/'))[-1] if _glob.glob('/root/.claude/uploads/*/') else '')
import sys, os, json, glob, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '.')
from trk_lib import ncc, gray

UP = UPLOADS_DIR
N = 'notion_media/'
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
HOOK = {10: (43, 877, 311, 1122), 11: (21, 849, 379, 1149), 12: (14, 392, 492, 1192),
        13: (0, 200, 603, 1233), 14: (0, 84, 663, 1261), 15: (0, 0, 699, 1274), 16: (0, 0, 719, 1279)}
FIXW = {'apop': 'APOB', 'apob': 'APOB', 'apoB': 'APOB'}


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print('CMD FAIL', ' '.join(cmd)[:200], r.stderr[-800:])
    return r


def frame_at(src, t, out):
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.4f}', '-i', src, '-frames:v', '1', out])
    return out


def rmask(w, h, r):
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    return m


# ---------------------------------------------------------------- growth transition
def ridge_bottom(o):
    g = o[:, 60:260].mean(axis=1)
    best = (-1e9, None)
    for y in range(1050, 1268):
        r = g[y:y + 3].mean() - 0.5 * (g[y - 8:y - 4].mean() + g[y + 5:y + 9].mean())
        if r > best[0]:
            best = (r, y)
    return best[1]


def find_growth(src, ta, tb):
    """time of the first growth frame (table index 10) = first frame whose PiP bottom edge ~1120."""
    d = 'build/_gs'
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ta:.4f}', '-t', f'{tb - ta:.4f}', '-i', src, '-vf', 'fps=30', d + '/f_%03d.png'])
    fs = sorted(glob.glob(d + '/f_*.png'))
    prev = None
    for i, f in enumerate(fs):
        o = np.array(Image.open(f).convert('L'), dtype=float)
        y = ridge_bottom(o)
        if y is not None and 1112 <= y <= 1130 and (prev is None or prev < 1112):
            return ta + i / 30.0
        prev = y
    return None


def find_shrink(src, ta, tb):
    d = 'build/_gs'
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ta:.4f}', '-t', f'{tb - ta:.4f}', '-i', src, '-vf', 'fps=30', d + '/f_%03d.png'])
    fs = sorted(glob.glob(d + '/f_*.png'))
    ys = [ridge_bottom(np.array(Image.open(f).convert('L'), dtype=float)) for f in fs]
    for i in range(len(ys) - 1):
        if ys[i] and ys[i + 1] and 1112 <= ys[i] <= 1130 and 1098 <= ys[i + 1] <= 1111:
            return ta + i / 30.0
    return None


def make_shrink(src, ts10, outdir):
    shutil.rmtree(outdir, ignore_errors=True); os.makedirs(outdir)
    t0 = ts10 - 6 / 30.0
    for i, k in enumerate(range(16, 9, -1)):
        p = frame_at(src, t0 + i / 30.0, outdir + '/_o.png')
        o = Image.open(p).convert('RGB'); m = Image.new('L', (720, 1280), 0)
        ImageDraw.Draw(m).rounded_rectangle(HOOK[k], radius=22, fill=255)
        rgba = o.convert('RGBA'); rgba.putalpha(m); rgba.save(f'{outdir}/g_{i + 1:03d}.png')
    os.remove(outdir + '/_o.png')


def make_growth(src, tg, outdir):
    shutil.rmtree(outdir, ignore_errors=True); os.makedirs(outdir)
    for k in range(10, 17):
        t = tg + (k - 10) / 30.0
        p = frame_at(src, t, outdir + '/_o.png')
        o = Image.open(p).convert('RGB')
        r = HOOK[k]
        m = Image.new('L', (720, 1280), 0)
        ImageDraw.Draw(m).rounded_rectangle(r, radius=22, fill=255)
        rgba = o.convert('RGBA'); rgba.putalpha(m)
        rgba.save(f'{outdir}/g_{k - 9:03d}.png')
    os.remove(outdir + '/_o.png')


# ---------------------------------------------------------------- sticker
def label(mask):
    """tiny connected-component labelling on a downsampled bool mask; returns largest component mask (full res)."""
    f = 4
    h, w = mask.shape
    sm = mask[:h // f * f, :w // f * f].reshape(h // f, f, w // f, f).any(axis=(1, 3))
    lab = np.zeros(sm.shape, int); n = 0
    sizes = {}
    for y, x in zip(*np.nonzero(sm)):
        if lab[y, x]: continue
        n += 1; st = [(y, x)]; lab[y, x] = n; c = 0
        while st:
            cy, cx = st.pop(); c += 1
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < sm.shape[0] and 0 <= nx < sm.shape[1] and sm[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = n; st.append((ny, nx))
        sizes[n] = c
    if not sizes: return mask
    best = max(sizes, key=sizes.get)
    big = np.kron((lab == best).astype(np.uint8), np.ones((f, f), np.uint8)).astype(bool)
    out = np.zeros_like(mask); out[:big.shape[0], :big.shape[1]] = big
    return out & mask | out


def make_sticker(src, t, name, y0=40, y1=200):
    p = frame_at(src, t, f'build/{name}_f.png')
    im = Image.open(p).convert('RGB'); a = np.array(im)
    reg = np.zeros(a.shape[:2], bool); reg[y0:y1] = a[y0:y1].min(axis=2) > 212
    m = Image.fromarray((reg * 255).astype('uint8')).filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.MinFilter(41))
    m = m.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))
    mm = label(np.array(m) > 0)
    ys, xs = np.nonzero(mm)
    if len(xs) < 500: return None
    pts = np.stack([xs, ys], 1).astype(float); c = pts.mean(0)
    u, s, vt = np.linalg.svd(pts - c, full_matrices=False)
    ax = vt[0]
    if ax[0] < 0: ax = -ax
    ang = np.degrees(np.arctan2(ax[1], ax[0]))
    ay = np.array([-ax[1], ax[0]])
    pu = (pts - c) @ ax; pv = (pts - c) @ ay
    lu0, lu1 = np.percentile(pu, [0.2, 99.8]); lv0, lv1 = np.percentile(pv, [0.2, 99.8])
    Lu = int(lu1 - lu0) - 6; Lv = int(lv1 - lv0) - 6
    rr = Image.new('L', (Lu, Lv), 0)
    ImageDraw.Draw(rr).rounded_rectangle((0, 0, Lu - 1, Lv - 1), radius=int(Lv * 0.32), fill=255)
    rot = rr.rotate(-ang, expand=True, resample=Image.BICUBIC)
    cu = c + ax * ((lu0 + lu1) / 2) + ay * ((lv0 + lv1) / 2)  # centre of the rect in image coords
    canvas = Image.new('L', (720, 1280), 0)
    canvas.paste(rot, (int(cu[0] - rot.width / 2), int(cu[1] - rot.height / 2)))
    alpha = canvas.filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.convert('RGBA'); rgba.putalpha(alpha)
    bb = alpha.getbbox()
    box = (max(bb[0] - 4, 0), max(bb[1] - 4, 0), min(bb[2] + 4, 720), min(bb[3] + 4, 1280))
    out = rgba.crop(box); path = f'build/{name}.png'; out.save(path)
    return path, box[0], box[1]


# ---------------------------------------------------------------- captions
def fixw(t):
    t = t.strip()
    core = t.rstrip('.,?!')
    core = FIXW.get(core, core)
    return core


def cap_events(words, a, b, extra_fix=None):
    ws = []
    for s, e, t in words:
        if a <= s < b:
            ws.append((s, e, (extra_fix or {}).get(t.strip(), t.strip())))
    gs = []; cur = []
    for w in ws:
        if cur and (len(cur) >= 3 or cur[-1][2][-1] in '.,?!' or w[0] - cur[-1][1] > 0.35):
            gs.append(cur); cur = []
        cur.append(w)
    if cur: gs.append(cur)
    ev = []
    for gi, g in enumerate(gs):
        nxt = gs[gi + 1][0][0] if gi + 1 < len(gs) else None
        for i, w in enumerate(g):
            text = ' '.join(fixw(x[2]) for x in g[:i + 1])
            s = w[0]
            e = g[i + 1][0] if i + 1 < len(g) else (min(w[1] + 0.3, nxt) if nxt else w[1] + 0.3)
            if e > s + 0.02: ev.append((s, min(e, b), text))
    return ev


# ---------------------------------------------------------------- avatars on phone prompt screens
def avatar_seq(src, t0, t1, outdir, face_img):
    shutil.rmtree(outdir, ignore_errors=True); os.makedirs(outdir + '/o')
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.4f}', '-t', f'{t1 - t0:.4f}', '-i', src, '-vf', 'fps=30', outdir + '/o/o_%03d.png'])
    ref = gray('ph/o_040.png'); ref84 = gray('ph/o_084.png')
    tp = {'face': ref[442:474, 235:267], 'blue': ref84[461:486, 233:258]}
    face = Image.open(face_img).convert('RGB').crop((160, 60, 560, 460))
    def thumb(d):
        t = face.resize((d, d), Image.LANCZOS)
        m = Image.new('L', (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
        return t, m.resize((d, d), Image.LANCZOS)
    def peaks(r, th, rad=24):
        out = []; r = r.copy()
        while True:
            y, x = np.unravel_index(np.argmax(r), r.shape)
            if r[y, x] < th: break
            out.append((x, y, r[y, x])); r[max(0, y - rad):y + rad, max(0, x - rad):x + rad] = -1
        return out
    ROI = (200, 380, 600, 780)
    files = sorted(glob.glob(outdir + '/o/o_*.png'))
    for i, f in enumerate(files, 1):
        im = Image.open(f).convert('RGB'); g = gray(f)[ROI[1]:ROI[3], ROI[0]:ROI[2]]
        hits = []
        for sc in (1.0, 1.15, 1.3):
            tpl = tp['face'] if sc == 1.0 else np.array(Image.fromarray(tp['face'].astype('uint8')).resize((int(32 * sc), int(32 * sc)), Image.LANCZOS), dtype=float)
            for x, y, s_ in peaks(ncc(g, tpl), 0.72 if sc == 1.0 else 0.8):
                if not any(abs(x + ROI[0] - hx) < 14 and abs(y + ROI[1] - hy) < 14 for hx, hy, hd in hits):
                    hits.append((x + ROI[0], y + ROI[1], int(32 * sc)))
        hits += [(x + ROI[0], y + ROI[1], 25) for x, y, s in peaks(ncc(g, tp['blue']), 0.8)]
        a_ = np.array(im).astype(int)[393:611, 403:594]
        blue = ((a_[..., 2] - a_[..., 0] > 70) & (a_[..., 2] > 150)).mean()
        if blue > 0.12:
            card = Image.open('frames/v5_face.png').convert('RGB').crop((110, 60, 600, 620)).resize((191, 218), Image.LANCZOS)
            im.paste(card, (403, 393))
        a2 = np.array(im).astype(int)
        ico = (a2[330:385, 205:270, 2] - a2[330:385, 205:270, 0] > 70) & (a2[330:385, 205:270, 2] > 150)
        if ico.sum() > 40:
            yy, xx = np.nonzero(ico); cx, cy = int(xx.mean()) + 205, int(yy.mean()) + 330
            t, m = thumb(26); im.paste(t, (cx - 13, cy - 13), m)
        for x, y, d in hits:
            t, m = thumb(d + 6); im.paste(t, (x - 3, y - 3), m)
        im.save(f'{outdir}/p_{i:03d}.png')
    return len(files)


# ---------------------------------------------------------------- build
def build(cfg):
    name = cfg['name']; src = UP + cfg['src'] + '-reel-h264.mp4'
    words = json.load(open(cfg['tx']))
    os.makedirs('build', exist_ok=True); os.makedirs('out', exist_ok=True)
    inputs = [src]; fc = []; extra_in = []   # extra_in: list of (args, label-index)
    def add_input(args):
        inputs.append(args); return len(inputs) - 1
    # masks
    rmask(238, 318, 24).save('build/pip_mask.png'); rmask(392, 734, 22).save('build/phone_mask.png')
    ipip = add_input(['-i', 'build/pip_mask.png'])
    cur = '[base0]'; n = [0]
    def nxt():
        n[0] += 1; return f'[s{n[0]}]'
    # avatar swap sequences
    for k, (a, b) in enumerate(cfg.get('avatars', [])):
        d = f'build/{name}_av{k}'; cnt = avatar_seq(src, a, b, d, cfg['face'])
        ii = add_input(['-framerate', '30', '-start_number', '1', '-i', d + '/p_%03d.png'])
        o = nxt(); fc.append(f'[{ii}:v]setpts=PTS-STARTPTS+{a}/TB,format=yuv420p[av{k}]')
        fc.append(f"{cur}[av{k}]overlay=enable='between(t,{a},{b})':eof_action=pass{o}"); cur = o
    pip_ranges = []; capsets = []; stickers = []; growths = []
    # phone result overlays
    for k, p in enumerate(cfg.get('phone', [])):
        t0, t1 = p['t0'], p['t1']; dur = t1 - t0
        ci = add_input(['-i', p['clip']])
        fo = p.get('fade_out', 0)
        f = f"trim=start={p['cs']}:duration={dur},setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration=0.25"
        if fo: f += f',fade=t=out:st={dur - fo}:d={fo}'
        f += f",scale=392:734:force_original_aspect_ratio=increase,crop=392:734,format=rgba"
        fc.append(f'[{ci}:v]{f}[pc{k}]')
        im_ = add_input(['-i', 'build/phone_mask.png'])
        fc.append(f'[{im_}:v]format=gray[phm{k}]')
        fc.append(f'[pc{k}][phm{k}]alphamerge,setpts=PTS+{t0}/TB[ph{k}]')
        o = nxt(); fc.append(f"{cur}[ph{k}]overlay=204:192:enable='between(t,{t0},{t1})':eof_action=pass{o}"); cur = o
        pip_ranges.append((t0, t1, True)); capsets.append((t0, t1, p.get('capfix'), p.get('caps')))
    # full-screen overlays
    for k, s in enumerate(cfg.get('full', [])):
        t0, t1 = s['t0'], s['t1']
        tg = None; pip_start = None
        if s.get('shrink'):
            ts10 = find_shrink(src, *s['shrink'])
            print(name, 'shrink end', ts10)
            if ts10 is None: raise SystemExit('no shrink found')
            sd = f'build/{name}_sh{k}'; make_shrink(src, ts10, sd)
            t0 = ts10 - 6 / 30.0; pip_start = ts10 - 0.5 / 30.0
            si_ = add_input(['-framerate', '30', '-start_number', '1', '-i', sd + '/g_%03d.png'])
            growths.append((si_, t0))
        if s.get('growth'):
            tg = find_growth(src, *s['growth'])
            print(name, 'growth start', tg)
            if tg is None: raise SystemExit('no growth found')
            gd = f'build/{name}_g{k}'; make_growth(src, tg, gd); t1 = tg + 6.5 / 30.0
            gi = add_input(['-framerate', '30', '-start_number', '1', '-i', gd + '/g_%03d.png'])
            growths.append((gi, tg))
        dur = t1 - t0; ci = add_input(['-i', s['clip']]); fo = s.get('fade_out', 0)
        f = f"trim=start={s['cs']}:duration={dur},setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration=0.25"
        if fo: f += f',fade=t=out:st={dur - fo}:d={fo}'
        if s.get('fade_in'): f += f",fade=t=in:st=0:d={s['fade_in']}"
        f += ',scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,format=yuv420p'
        fc.append(f'[{ci}:v]{f},setpts=PTS+{t0}/TB[fb{k}]')
        o = nxt(); fc.append(f"{cur}[fb{k}]overlay=enable='between(t,{t0},{t1})':eof_action=pass{o}"); cur = o
        pip_end = tg if tg else t1
        pip_ranges.append((pip_start if pip_start else t0, pip_end, False)); capsets.append((pip_start if pip_start else t0, pip_end, s.get('capfix'), s.get('caps')))
        for j, (ta, tb, ts) in enumerate(s.get('stickers', [])):
            r = make_sticker(src, ts, f'{name}_st{k}_{j}')
            if r: stickers.append((r, ta, tb if not tg else min(tb, tg + 2 / 30.0)))
    # PiP crop (with caption-ghost patches) from the original frames
    import pipclean
    pc_path = f'build/pip_{name}.mp4'
    pipclean.run(src, pc_path)
    ipc = add_input(['-i', pc_path])
    pre = f"[{ipc}:v]format=rgba[pc];[{ipip}:v]format=gray[pm];[pc][pm]alphamerge[pip]"
    fc.insert(0, '[0:v]null[base0]'); fc.insert(1, pre)
    anyr = '+'.join(f'between(t,{a},{b})' for a, b, w in pip_ranges)
    o = nxt(); fc.append(f"{cur}[pip]overlay=27:787:enable='{anyr}'{o}"); cur = o
    for j, ((path, x, y), ta, tb) in enumerate(stickers):
        si = add_input(['-i', path]); o = nxt()
        fc.append(f"{cur}[{si}:v]overlay={x}:{y}:enable='between(t,{ta},{tb})'{o}"); cur = o
    for gi, tg in growths:
        o = nxt(); fc.append(f"[{gi}:v]setpts=PTS-STARTPTS+{tg}/TB[gr{gi}]")
        fc.append(f"{cur}[gr{gi}]overlay=enable='between(t,{tg - 0.001},{tg + 6.5 / 30.0})':eof_action=pass{o}"); cur = o
    dts = []; ci = 0
    for a, b, fix, man in capsets:
        for s, e, text in (man if man else cap_events(words, a, b, fix)):
            tf = f'build/{name}_cap{ci}.txt'; open(tf, 'w').write(text); ci += 1
            dts.append(f"drawtext=fontfile={FONT}:textfile={tf}:fontsize=50:fontcolor=white:shadowcolor=black@0.55:shadowx=2:shadowy=3:x='if(lt(text_w,440),max(272,(w-text_w)/2),w-text_w-24)':y=860-text_h/2:enable='gte(t,{s:.3f})*lt(t,{e:.3f})'")
    fc.append(f"{cur}{','.join(dts) if dts else 'null'}[vout]")
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for a in inputs:
        cmd += (['-i', a] if isinstance(a, str) else a)
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '0:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-c:a', 'copy', f'out/{name}_blonde.mp4']
    open(f'build/{name}_cmd.txt', 'w').write(' '.join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(name, 'rc', r.returncode, r.stderr[-1500:])
