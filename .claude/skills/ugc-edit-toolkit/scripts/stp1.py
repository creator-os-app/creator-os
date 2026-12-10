#!/usr/bin/env python3
"""Steppa (Ani Creator Playbook) builder: his take, silence cut, app screens/win screen as phone cards,
rounded face window, top text-hook banner, word-by-word captions, clean audio chain.
Usage: stp1.py <payouts|coffee|moneyline> [WORKDIR]   (WORKDIR holds src/ tx/ ; writes build/ fin/)"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
W, H = 1080, 1920
WD = sys.argv[2] if len(sys.argv) > 2 else '/root/sp2'
CAP_Y, CAP_H = 1625, 150
SCR_Y, SCR_W = 250, 980          # recording crop shown 980 wide from y=250
BUB = 330; BUB_X, BUB_Y = 44, 1236

def sh(*a, **k): return subprocess.run(a, check=True, **k)

# ---------- speech envelope ----------
def envelope(path, win=0.05):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); n = int(16000 * win)
    m = len(x) // n
    r = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(r)

FIX = {'stepa': 'Steppa', 'step': 'Steppa', 'steppa': 'Steppa', '17': 'Seventeen'}
def load_words(p):
    ws = [list(w) for w in json.load(open(p))]
    out = []
    for s, e, x in ws:
        x = x.strip()
        if out and x.startswith(',') and re.fullmatch(r'\d+', out[-1][2]):
            out[-1][2] += x; out[-1][1] = e; continue
        core = re.sub(r'[^\w$,\']', '', x)
        tail = re.sub(r'^[\w$,\']+', '', x)
        if core.lower() in FIX: x = FIX[core.lower()] + tail
        out.append([s, e, x])
    return out

# ---------- silence cut ----------
def segments(words, env, dur, tail=0.6, gap=0.42, thr=None, drop=()):
    if thr is None: thr = float(np.median(env[:16])) + 8.0
    ph = []; cur = [words[0]]
    for w in words[1:]:
        if w[0] - cur[-1][1] > gap: ph.append(cur); cur = [w]
        else: cur.append(w)
    ph.append(cur)
    segs = []
    for i, p in enumerate(ph):
        s, e = p[0][0], p[-1][1]
        i0 = max(int((s - 0.45) / 0.05), 0); i1 = min(int((s + 0.35) / 0.05), len(env) - 1)
        on = next((k for k in range(i0, i1 + 1) if env[k] > thr), int(s / 0.05))
        j1 = min(int((e + 0.6) / 0.05), len(env) - 1); j0 = max(int((e - 0.3) / 0.05), 0)
        off = next((k for k in range(j1, j0 - 1, -1) if env[k] > thr), int(e / 0.05))
        a = on * 0.05 - 0.12; b = off * 0.05 + 0.25
        if i == len(ph) - 1: b = min(e + tail, dur)
        a = max(a, 0)
        if segs and a < segs[-1][1]: segs[-1][1] = max(segs[-1][1], b)
        else: segs.append([a, b])
    return segs

class Map:
    def __init__(s, segs):
        s.segs = segs; s.off = []; c = 0
        for a, b in segs: s.off.append(c); c += b - a
        s.D = c
    def __call__(s, t):
        for (a, b), o in zip(s.segs, s.off):
            if t < a: return o
            if t <= b: return o + t - a
        return s.D

# ---------- images ----------
def rrect_mask(w, h, r):
    m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)

def banner_png(text, path):
    f = ImageFont.truetype(FX, 68); maxw = 900
    words = text.split(); lines = []; cur = ''
    d = ImageDraw.Draw(Image.new('L', (4, 4)))
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    lh = 84; bw = max(int(d.textlength(l, font=f)) for l in lines) + 90; bh = lh * len(lines) + 56
    im = Image.new('RGBA', (W, bh + 40), (0, 0, 0, 0))
    sh_ = Image.new('RGBA', im.size, (0, 0, 0, 0)); x0 = (W - bw) // 2
    ImageDraw.Draw(sh_).rounded_rectangle((x0, 22, x0 + bw, 22 + bh), 44, fill=(0, 0, 0, 110))
    im.alpha_composite(sh_.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).rounded_rectangle((x0, 14, x0 + bw, 14 + bh), 44, fill=(255, 255, 255, 255))
    dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        dd.text((W // 2, 14 + 28 + lh * i + lh // 2), l, font=f, fill=(12, 12, 12, 255), anchor='mm')
    im.save(path); return im.size[1]

def cap_png(txt, path):
    f = ImageFont.truetype(FX, 104)
    im = Image.new('RGBA', (W, CAP_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for dx, dy in ((0, 7), (0, 5)): d.text((W // 2 + dx, CAP_H // 2 + dy), txt, font=f, fill=(0, 0, 0, 170), anchor='mm', stroke_width=14, stroke_fill=(0, 0, 0, 170))
    d.text((W // 2, CAP_H // 2), txt, font=f, fill=(255, 255, 255, 255), anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0, 255))
    d.text((W // 2, CAP_H // 2), txt, font=f, fill=(255, 255, 255, 255), anchor='mm')
    im.save(path)

# ---------- configs ----------
# overlay: (kind, file, ss, crop(y,h) or None, on_src, off_src, bubble, hold)
CFG = {
 'payouts': dict(take='take1', hook='3 days. 7,500 steps a day. This is what Steppa paid me',
   ov=[('img', 'win.jpg', 0, None, 'W:Seventeen', 'W:Here\'s', False),
       ('rec', 'reca.mp4', 7.0, (110, 720), 'W:Here\'s', 'W:I', True, 0.6),
       ('vid', 'punky.mp4', 0.3, None, 'W:I', 'W:might', False),
       ('img', 'win.jpg', 0, None, 'W:Download', 'END', False)]),
 'coffee': dict(take='take2', hook='my coffee is free as long as I walk to get it',
   ov=[('rec', 'reca.mp4', 3.3, (60, 700), 'W:It\'s', 'W:finishers', True, 1.6),
       ('rec', 'reca.mp4', 7.0, (110, 720), 'W:finishers', 'W:Dog', True, 0.6),
       ('rec', 'hb.mp4', 0.4, (80, 700), 'W:Dog', 'W:I#2', True, 2.5),
       ('img', 'win.jpg', 0, None, 'W:Download', 'END', False)]),
 'moneyline': dict(take='take3', cut=[(26.5, 30.3)], hook='wait. nobody told me you can turn your daily walk into a challenge you can win',
   ov=[('rec', 'reca.mp4', 7.0, (110, 720), 'W:This', 'W:I\'m', True, 0.6),
       ('rec', 'hb.mp4', 0.4, (80, 700), 'W:I\'m', 'W:But', True, 2.5),
       ('rec', 'reca.mp4', 7.0, (110, 720), 'W:You', 'W:That\'s', True, 0.6),
       ('img', 'win.jpg', 0, None, 'W:Download', 'END', False)]),
}

def build(name):
    C = CFG[name]; src = f'{WD}/src'; os.makedirs(f'{WD}/build', exist_ok=True); os.makedirs(f'{WD}/fin', exist_ok=True)
    take = f'{src}/{C["take"]}.mp4'
    dur = float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', take, stdout=subprocess.PIPE).stdout)
    words = [w for w in load_words(f'{WD}/tx/{C["take"]}.json') if not any(a <= w[0] < b for a, b in C.get('cut', []))]; env = envelope(take)
    segs = segments(words, env, dur); M = Map(segs); D = M.D
    print(name, 'segments', [(round(a, 2), round(b, 2)) for a, b in segs], 'D', round(D, 2))
    def tw(tag, last=False):
        if tag == 'END': return D
        w, _, nth = tag[2:].partition('#'); nth = int(nth) if nth else 1
        ms = [x for x in words if re.sub(r'[^\w\']', '', x[2]) == re.sub(r'[^\w\']', '', w)]
        return M(ms[nth - 1][0]) if len(ms) >= nth else None
    # captions
    wd = []
    for i, (s, e, x) in enumerate(words):
        a = M(s); nxt = M(words[i + 1][0]) if i + 1 < len(words) else D
        b = min(nxt, a + 0.75) if nxt - a < 0.75 else min(M(e) + 0.15, a + 0.75)
        if b <= a: b = a + 0.12
        wd.append((a, b, re.sub(r'[.,!?;:]+$', '', x)))
    cdir = f'{WD}/build/caps_{name}'; os.makedirs(cdir, exist_ok=True)
    cap_png('', f'{cdir}/blank.png'); lines = []; t = 0.0
    for i, (a, b, x) in enumerate(wd):
        if a > t + 1e-3: lines += [f"file '{cdir}/blank.png'", f'duration {a - t:.3f}']
        p = f'{cdir}/w{i}.png'; cap_png(x, p); lines += [f"file '{p}'", f'duration {b - max(a, t):.3f}']; t = b
    lines += [f"file '{cdir}/blank.png'", f'duration {max(D - t, 0.05) + 0.5:.3f}', f"file '{cdir}/blank.png'"]
    open(f'{cdir}/caps.txt', 'w').write('\n'.join(lines))
    # hook banner
    bh = banner_png(C['hook'], f'{WD}/build/banner_{name}.png')
    # masks / bubble art
    # inputs
    inp = ['-i', take, '-f', 'concat', '-safe', '0', '-i', f'{cdir}/caps.txt', '-loop', '1', '-framerate', '30', '-t', f'{D:.2f}', '-i', f'{WD}/build/banner_{name}.png']
    # bubble art
    bs = BUB + 24; bg = Image.new('RGBA', (bs + 30, bs + 30), (0, 0, 0, 0))
    shd = Image.new('RGBA', bg.size, (0, 0, 0, 0)); ImageDraw.Draw(shd).rounded_rectangle((15, 21, 15 + bs, 21 + bs), 56, fill=(0, 0, 0, 130))
    bg.alpha_composite(shd.filter(ImageFilter.GaussianBlur(9)))
    bg.paste((255, 255, 255, 255), (15, 15), rrect_mask(bs, bs, 56)); bg.save(f'{WD}/build/bubble_bg.png')
    rrect_mask(BUB, BUB, 44).save(f'{WD}/build/bubble_mask.png')
    inp += ['-loop', '1', '-framerate', '30', '-t', f'{D:.2f}', '-i', f'{WD}/build/bubble_bg.png', '-loop', '1', '-framerate', '30', '-t', f'{D:.2f}', '-i', f'{WD}/build/bubble_mask.png']
    # base
    fc = []; n = len(segs)
    for i, (a, b) in enumerate(segs):
        fc.append(f'[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,fps=30[v{i}]')
    fc.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,scale={W}:{H}:flags=lanczos,format=yuv420p[base0]')
    fc.append('[base0]split[base][bfs]')
    fc.append(f'[bfs]crop=720:720:0:140,scale={BUB}:{BUB}[bf]')
    fc.append(f'[bf]format=rgba[bfr]')
    fc.append(f'[bfr][4:v]alphamerge[bubf]')
    cur = 'base'; k = 5; bub_ranges = []; ovs = []
    for j, (kind, f, ss, crop, on, off, bub, *rest) in enumerate(C['ov']):
        a = tw(on); b = tw(off)
        if a is None or b is None: raise SystemExit(f'anchor missing {on}/{off}')
        if off.startswith('W:') and on != off: pass
        d = max(b - a, 0.3); pl = min(rest[0], d) if rest else d
        if kind == 'img':
            inp += ['-loop', '1', '-framerate', '30', '-t', f'{d:.2f}', '-i', f'{src}/{f}']; ih = 1400
            sc = f'[{k}:v]scale=-2:{ih}:flags=lanczos,format=rgba'
            x = 'ZZ'
        elif kind == 'vid':
            inp += ['-i', f'{src}/{f}']
            sc = f'[{k}:v]trim={ss:.2f}:{ss + d:.2f},setpts=PTS-STARTPTS,fps=30,scale=788:1400:flags=lanczos,format=rgba'
        else:
            inp += ['-i', f'{src}/{f}']; cy, ch = crop
            sc = (f'[{k}:v]trim={ss:.2f}:{ss + pl:.2f},setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration={d:.2f},trim=duration={d:.3f},'
                  f'crop=720:{ch}:0:{cy},scale={SCR_W}:-2:flags=lanczos,format=rgba')
        fc.append(f'{sc}[sc{j}a]')
        # rounded corners via geq alpha from size is clumsy: use fixed-size mask generated after probing
        if kind == 'rec':
            wpx, hpx = SCR_W, int(round(ch * SCR_W / 720 / 2) * 2); y = SCR_Y
        else:
            wpx = int(round(720 * 1400 / 1280 / 2) * 2) if kind == 'vid' else None
            if kind == 'img':
                im = Image.open(f'{src}/{f}'); wpx = int(round(im.size[0] * 1400 / im.size[1] / 2) * 2); hpx = 1400
            else: wpx, hpx = 788, 1400
            y = 190 if kind == 'img' else 190
        mp = f'{WD}/build/m_{wpx}x{hpx}.png'; rrect_mask(wpx, hpx, 40).save(mp)
        inp += ['-loop', '1', '-framerate', '30', '-t', f'{d:.2f}', '-i', mp]
        fc.append(f'[sc{j}a]scale={wpx}:{hpx}[sc{j}s]')
        fc.append(f'[sc{j}s][{k + 1}:v]alphamerge[sc{j}m]')
        fc.append(f'[sc{j}m]setpts=PTS-STARTPTS+{a:.3f}/TB[sc{j}t]')
        fc.append(f'color=c=0x0c0c10:s={W}x{H}:r=30:d={D:.2f},format=yuv420p[bk{j}]')
        fc.append(f'[{cur}][bk{j}]overlay=enable=\'between(t,{a:.3f},{b:.3f})\'[o{j}a]')
        fc.append(f'[o{j}a][sc{j}t]overlay=x={(W - wpx) // 2}:y={y}:enable=\'between(t,{a:.3f},{b:.3f})\':eof_action=pass[o{j}]')
        cur = f'o{j}'; k += 2
        if bub: bub_ranges.append((a, b))
        ovs.append((kind, f, round(a, 2), round(b, 2)))
    fc = [x for x in fc if x]
    en = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in bub_ranges) or '0'
    fc.append(f"[{cur}][3:v]overlay=x={BUB_X - 27}:y={BUB_Y - 27}:enable='{en}'[bb0]")
    fc.append(f"[bb0][bubf]overlay=x={BUB_X + 0}:y={BUB_Y}:enable='{en}'[bb1]")
    fc.append(f"[bb1][2:v]overlay=x=0:y=40:enable='between(t,0,{min(5.5, D - 1):.2f})'[bb2]")
    fc.append(f"[1:v]fps=30,format=rgba[capv]")
    fc.append(f"[bb2][capv]overlay=x=0:y={CAP_Y}:eof_action=pass[outv]")
    # drop unused split outputs
    fcs = ';'.join(fc)
    fcs = re.sub(r'\[sc(\d)b\]', lambda m: m.group(0), fcs)
    out_silent = f'{WD}/build/{name}_v.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', fcs, '-map', '[outv]', '-t', f'{D:.3f}', '-r', '30', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', out_silent]
    open(f'{WD}/build/{name}_cmd.json', 'w').write(json.dumps(cmd))
    sh(*cmd)
    # audio: cut, highpass, mux, two-pass loudnorm
    af = ';'.join(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={max(b - a - 0.006, 0):.3f}:d=0.006[a{i}]' for i, (a, b) in enumerate(segs))
    af += ';' + ''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1,highpass=f=80[aout]'
    fin = f'{WD}/fin/steppa-{name}-v1.mp4'
    vd = float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out_silent, stdout=subprocess.PIPE).stdout)
    sh('ffmpeg', '-v', 'error', '-y', '-i', take, '-i', out_silent, '-filter_complex', af, '-map', '1:v', '-map', '[aout]', '-c:v', 'copy', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-t', f'{vd:.3f}', fin)
    loudnorm_2pass(fin)
    print('ovs', ovs, 'built', fin, 'D', round(D, 2))
    return fin

def loudnorm_2pass(path, target=-14.0, tp=-1.5, lra=11.0):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-vn', '-af', f'loudnorm=I={target}:TP={tp}:LRA={lra}:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', o, re.S).group(0))
    f = (f"loudnorm=I={target}:TP={tp}:LRA={lra}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
         f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    tmp = path + '.ln.mp4'
    sh('ffmpeg', '-v', 'error', '-y', '-i', path, '-map', '0:v', '-map', '0:a', '-c:v', 'copy', '-af', f, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp)
    os.replace(tmp, path)

if __name__ == '__main__':
    build(sys.argv[1])
