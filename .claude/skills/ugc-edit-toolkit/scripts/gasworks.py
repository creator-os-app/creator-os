#!/usr/bin/env python3
"""Generic talking-head + silent B-roll builder (Gasper Co, Gaspari Anavite). One ffmpeg graph per output.
Python API: build(out, talk_src, talk_segs, overlays, captions, pills, work, music=None)
  talk_segs : [(start, end), ...] source seconds, concatenated (picture + voice)
  overlays  : [(src_path, clip_start, src_t0, src_t1, zoom, crop_y)] picture-only windows given in TALK SOURCE time
              (mapped to final time through talk_segs); the voice keeps playing underneath
  captions  : [(text, src_t0, src_t1)] (None = no captions). Clean Minimal: sentence case, white, soft shadow, ~30% up
  pills     : [(text_lines, src_t0, src_t1)] small price/legal cards under the captions (None = none)
Sources are 720x1280 full-range (yuvj): scaled in_range=pc -> tv, then 1080x1920 lanczos. Voice: highpass 80 + loudnorm -14.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FONT_R = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'

def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def cap_png(path, text, y_center=1344, size=66, font=FONT, maxw=900, pill=False):
    img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(font, size); lines = wrap(d, text, f, maxw); lh = int(size * 1.22)
    y0 = y_center - lh * len(lines) / 2
    if pill:
        w = max(d.textlength(l, font=f) for l in lines) + 70; h = lh * len(lines) + 40
        d.rounded_rectangle(((1080 - w) / 2, y0 - 20, (1080 + w) / 2, y0 - 20 + h), 28, fill=(0, 0, 0, 150))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for i, l in enumerate(lines):
        x = (1080 - d.textlength(l, font=f)) / 2
        sd.text((x, y0 + i * lh + 3), l, font=f, fill=(0, 0, 0, 215)); d.text((x, y0 + i * lh), l, font=f, fill=(255, 255, 255, 255))
    sh = sh.filter(ImageFilter.GaussianBlur(6)); img = Image.alpha_composite(sh, img)
    box = img.getchannel('A').getbbox() or (0, 0, 1080, 2); y0b = max(0, box[1] - 4) & ~1; y1b = min(1920, box[3] + 4)
    y1b = y0b + ((y1b - y0b + 1) & ~1); img.crop((0, y0b, 1080, y1b)).save(path); return y0b

def build(out, talk_src, talk_segs, overlays, captions, pills, work, tail_fade=0.35, clip_end_pad=0.0, cap_final=False, capseq=None, afx=None):
    os.makedirs(f'{work}/tmp', exist_ok=True)
    fps = 30
    # final timeline (frame-quantised)
    maps = []; t = 0.0; srcs = []
    for sg in talk_segs:  # (a, b) from talk_src, or (path, a, b, voff): times elsewhere (captions/overlays) are VIRTUAL = voff + source time
        if len(sg) == 2: path, a, b, voff = talk_src, sg[0], sg[1], 0.0
        else: path, a, b, voff = sg
        d = round((b - a) * fps) / fps; maps.append((a + voff, b + voff, t, d)); srcs.append((path, a)); t += d
    total = t
    def fin(ts):  # source time -> final time (clamped into the nearest kept segment)
        best = None
        for a, b, f0, d in maps:  # containment first: segments with a virtual offset are NOT in time order
            if a <= ts <= b: return f0 + (ts - a)
        for a, b, f0, d in maps:
            if ts < a and best is None: return f0
        return total if best is None and ts > maps[-1][1] else (best or 0)
    def fin_s(ts):  # overlay START: a time shared by two kept segments (cut + inserted lead-in) belongs to the LATER segment (half-open), so the overlay starts on its first frame
        for a, b, f0, d in maps:
            if a <= ts < b: return f0 + (ts - a)
        return fin(ts)
    ins, fc = [], []
    for i, (a, b, f0, d) in enumerate(maps):  # inputs 0..n-1 carry the AUDIO of each kept span
        ins += ['-ss', f'{srcs[i][1]:.3f}', '-t', f'{d:.3f}', '-i', srcs[i][0]]
        fc.append(f'[{i}:a]highpass=f=80,{(afx or {}).get(srcs[i][0], "")}aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[ta{i}]')
    n = len(maps)
    fc.append(''.join(f'[ta{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1,apad=whole_dur={total:.3f},loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st={total-tail_fade:.3f}:d={tail_fade}[aout]')
    # VIDEO: frame-exact pieces on one 30 fps grid. B-roll windows are cut in as their own pieces straight from the native clip
    # (no fps resampling, no overlay timing) so motion stays 1:1; talking-head pieces fill the rest.
    seg_f = [(round(m[2] * 30), round(m[3] * 30)) for m in maps]          # (start frame, n frames) per kept span
    T = seg_f[-1][0] + seg_f[-1][1]
    ovw = []
    for (src, cs, t0, t1, zoom, cy) in overlays:
        k0 = round(fin_s(t0) * 30); k1 = min(T, round(fin(t1) * 30)); ovw.append((k0, k1, src, cs, zoom, cy))
    cuts = sorted({0, T} | {x for sf in seg_f for x in (sf[0], sf[0] + sf[1])} | {x for w in ovw for x in (w[0], w[1])})
    pieces = []
    for p, q in zip(cuts, cuts[1:]):
        if q <= p: continue
        w = next((w for w in ovw if w[0] <= p < w[1]), None)
        if w: pieces.append(('b', w[2], w[3] + (p - w[0]) / 30, q - p, w[4], w[5]))
        else:
            si = next(i for i, sf in enumerate(seg_f) if sf[0] <= p < sf[0] + sf[1])
            pieces.append(('t', srcs[si][0], srcs[si][1] + (p - seg_f[si][0]) / 30, q - p, 1, 0.5))
    k = n; vp = []
    for j, (kind, src, st, nf, zoom, cy) in enumerate(pieces):
        ins += ['-ss', f'{st:.4f}', '-t', f'{nf / 30 + 0.25:.3f}', '-i', src]
        if kind == 'b':
            z = f'crop=iw/{zoom}:ih/{zoom}:(iw-iw/{zoom})/2:(ih-ih/{zoom})*{cy},' if zoom != 1 else ''
            fc.append(f'[{k}:v]scale=in_range=pc:out_range=tv,{z}scale=1080:1920:flags=lanczos,unsharp=5:5:1.0:5:5:0.0,setsar=1,tpad=stop=45:stop_mode=clone,trim=end_frame={nf},setpts=N/(30*TB)[p{j}]')
        else:
            fc.append(f'[{k}:v]scale=in_range=pc:out_range=tv,scale=1080:1920:flags=lanczos,setsar=1,fps=30,tpad=stop=45:stop_mode=clone,trim=end_frame={nf},setpts=N/(30*TB)[p{j}]')
        vp.append(f'[p{j}]'); k += 1
    fc.append(''.join(vp) + f'concat=n={len(vp)}:v=1:a=0,setpts=N/(30*TB)[v0]')
    cur = 'v0'
    def add_png(items, size, font, y, pill, tag):
        nonlocal cur, k
        for j, it in enumerate(items):
            txt, t0, t1 = it[:3]; yy = it[3] if len(it) > 3 else y; sz = it[4] if len(it) > 4 else size
            p = f'{work}/tmp/{tag}{j}.png'; yo = cap_png(p, txt, yy, sz, font, 940 if not pill else 860, pill)
            f0, f1 = (t0, t1) if (cap_final and tag == 'cap') else ((total + t0, total) if t0 < 0 else (fin(t0), fin(t1)))  # t0 < 0: last |t0| seconds
            ins.extend(['-framerate', '30', '-loop', '1', '-t', f'{f1 + 0.1:.3f}', '-i', p])
            fc.append(f'[{k}:v]format=rgba[c{tag}{j}]')
            fc.append(f'[{cur}][c{tag}{j}]overlay=0:{yo}:enable=\'between(t,{f0:.3f},{f1:.3f})\'[cv{tag}{j}]')
            cur = f'cv{tag}{j}'; k += 1
    if captions: add_png(captions, 74, FONT, 1344, False, 'cap')
    if capseq:  # House Premium: per-frame RGBA sequence (dir with %05d.png, y offset) on the FINAL clock
        ins.extend(['-framerate', '30', '-i', f'{capseq[0]}/%05d.png']); fc.append(f'[{k}:v]format=rgba[cseq]')
        fc.append(f'[{cur}][cseq]overlay=0:{capseq[1]}:eof_action=pass[cvseq]'); cur = 'cvseq'; k += 1
    if pills: add_png(pills, 40, FONT_R, 1560, True, 'pill')
    fc.append(f'[{cur}]format=yuv420p[vout]')
    cmd = ['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
           '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{total:.3f}', out]
    subprocess.run(cmd, check=True)
    return total

def phrases(words, fix=None, maxw=6):
    """words [[s,e,w]] -> [(text, s, e)] split on punctuation or maxw words; sentence case kept from the transcript."""
    fix = fix or {}; out = []; cur = []
    for s, e, w in words:
        if cur and s - cur[-1][1] > 0.6:  # pause / cut: never run a caption across a gap
            out.append((' '.join(x[2] for x in cur), cur[0][0], cur[-1][1])); cur = []
        w = w.strip(); core = w.strip(' ,.?!')
        if core.lower() in fix: w = w.replace(core, fix[core.lower()])
        cur.append((s, e, w))
        if w[-1] in ',.?!' or len(cur) >= maxw:
            out.append((' '.join(x[2] for x in cur), cur[0][0], cur[-1][1])); cur = []
    if cur: out.append((' '.join(x[2] for x in cur), cur[0][0], cur[-1][1]))
    merged = []  # no orphan one-word cards: fold into the previous card when the pause is short
    for t, a, b in out:
        if merged and len(t.split()) == 1 and a - merged[-1][2] < 0.35 and len(merged[-1][0].split()) <= 7 and merged[-1][0][-1] not in '.?!':
            merged[-1] = (merged[-1][0] + ' ' + t, merged[-1][1], b)
        else: merged.append((t, a, b))
    for i, (t, a, b) in enumerate(merged):  # every card readable: >= 0.6 s unless the next card starts sooner
        nxt = merged[i + 1][1] - 0.03 if i + 1 < len(merged) else a + 0.6
        merged[i] = (t.replace(' -', '-'), a, max(b, min(a + 0.6, nxt)))
    return merged


def loudnorm_2pass(path, target=-14.0, tp=-1.5, lra=11.0):
    """Measure, then apply loudnorm linearly so the file lands on target (single-pass lands ~0.9 LU low). Video stream copied."""
    import json, re
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-vn', '-af', f'loudnorm=I={target}:TP={tp}:LRA={lra}:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', o, re.S).group(0))
    f = (f"loudnorm=I={target}:TP={tp}:LRA={lra}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
         f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    tmp = path + '.ln.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-map', '0:v', '-map', '0:a', '-c:v', 'copy', '-af', f, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, path)
