#!/usr/bin/env python3
"""LumiMeds Video 2 "$39 a month" car video (Muse packet f5bj97, Dec 9): talking head in a car, reply-to-comment box at the top, Clean Minimal captions (sentence case, white,
soft shadow, phrase pops in as one unit, ~30% up), no music, clean audio (highpass 80 + two-pass -14), the long sip pause cut to a ~1.5 s beat that still shows the sip.
python3 lm9.py <t1|t2> <WORKDIR>   WORKDIR/src/<t>c.mp4 (clean joined master, see skill notes), WORKDIR/tx/<t>c.json (tr2.py)"""
import sys, os, re, json, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pc4
W, H, FPS = 1080, 1920, 30
FM = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
# per take: sip clip (source s,e), pre-speech clip before the next line (s,e), the word index of the line after the sip gap is found by time
TAKES = {'t1': dict(gap_after=36.92, next_line=46.05, sip=(42.8, 43.7), pre=(45.5, None), comment_until=11.1),
         't2': dict(gap_after=32.31, next_line=37.82, sip=(35.3, 36.2), pre=(37.3, None), comment_until=9.64)}

def fixwords(w):
    out = []
    for a, b, t in w:
        t = t.strip(); core = re.sub(r"[^A-Za-z0-9]", '', t).lower()
        if out and re.match(r'^[-,.]\d', t) and (t[0] != '.' or out[-1][2][-1:].isdigit()): out[-1][1] = b; out[-1][2] += t; continue      # "$1" ",600" ; "GLP" "-1"
        if out and t.startswith('.') and out[-1][2].rstrip(',.').lower() == 'u': out[-1][1] = b; out[-1][2] = 'U.S.' + re.sub(r'^[.A-Za-z]+', '', t); continue
        if out and re.sub(r'[^a-z]', '', out[-1][2].lower()) == 'glp' and core in ('one', '1'): out[-1][1] = b; out[-1][2] = 'GLP-1' + re.sub(r'^[A-Za-z0-9]+', '', t); continue
        if out and out[-1][2][-1:] in '.?!' and out[-1][2] != 'U.S.' and t[:1].islower(): t = t[0].upper() + t[1:]
        if core in ('glpone', 'glp1', 'glpl'): t = 'GLP-1' + re.sub(r"^[A-Za-z0-9]+", '', t)
        if core == 'glp' and not out: pass
        if core == 'lumimeds': t = re.sub(r'(?i)lumimeds', 'LumiMeds', t)
        out.append([a, b, t])
    for o in out:
        o[2] = re.sub(r'GLP\s*-?\s*1', 'GLP-1', o[2]); o[2] = o[2].replace('24-7', '24/7').replace('GLP-1-1', 'GLP-1')
    low = [re.sub(r'[^a-z\']', '', o[2].lower()) for o in out]      # punctuation Whisper left out: "You don't say, what a deal. You ask, what's wrong with it?"
    for i in range(len(out) - 9):
        if low[i:i + 4] == ["don't", 'say', 'what', 'a'] and low[i + 4] == 'deal' and low[i + 5:i + 7] == ['you', 'ask']:
            out[i + 1][2] += ',' if out[i + 1][2][-1:] != ',' else ''; out[i + 4][2] += '.' if out[i + 4][2][-1:] not in '.?!' else ''
            j = i + 7
            while j < len(out) and low[j] != 'it': j += 1
            if j < len(out) and out[j][2][-1:] not in '.?!': out[j][2] += '?'
    for i in range(1, len(out)):
        if out[i - 1][2][-1:] in '.?!' and out[i - 1][2] != 'U.S.' and out[i][2][:1].islower(): out[i][2] = out[i][2][0].upper() + out[i][2][1:]
    return out

def build_segs(words, cfg, dur):
    segs = []; cur = max(words[0][0] - 0.2, 0.0)
    for i in range(len(words) - 1):
        p, n = words[i][1], words[i + 1][0]
        if abs(p - cfg['gap_after']) < 0.3 and n - p > 3:      # the sip pause: line end, sip clip, a beat of lowered-bottle, next line
            segs.append((cur, p + 0.22)); segs.append(cfg['sip']); cur = cfg['pre'][0]
        elif n - p > 0.7: segs.append((cur, p + 0.25)); cur = n - 0.15           # light tighten only
    segs.append((cur, min(dur, words[-1][1] + 0.6)))
    return segs

def rrect(d, box, r, fill):
    d.rounded_rectangle(box, r, fill=fill)

def comment_layer():
    """white reply-to-comment card, TikTok-style, with a small tail, text + flushed-face emoji"""
    f = ImageFont.truetype(FM, 42); fe = ImageFont.truetype(EMO, 109); txt = 'Too expensive. I can buy it for $39 a month '
    d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); tw = d0.textlength(txt, font=f); ew = 46
    pad = 34; bw = int(tw + ew + 2 * pad); bh = 108; im = Image.new('RGBA', (bw + 80, bh + 80), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 46, 40 + bw, 46 + bh), 40, fill=(0, 0, 0, 90)); sh = sh.filter(ImageFilter.GaussianBlur(10))
    im = Image.alpha_composite(im, sh); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, 40 + bw, 40 + bh), 40, fill=(255, 255, 255, 255)); d.polygon([(40 + 70, 40 + bh - 4), (40 + 120, 40 + bh - 4), (40 + 60, 40 + bh + 30)], fill=(255, 255, 255, 255))
    d.text((40 + pad, 40 + bh // 2 - 26), txt, font=f, fill=(20, 20, 20, 255))
    em = Image.new('RGBA', (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(em).text((0, 0), '\U0001F633', font=fe, embedded_color=True)
    em = em.crop(em.getbbox()).resize((ew, ew), Image.LANCZOS); im.alpha_composite(em, (int(40 + pad + tw), 40 + bh // 2 - ew // 2))
    return im

def cap_layer(text, age, cy=1344):
    f = ImageFont.truetype(FM, 62); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); lines = []; cur = ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d0.textlength(t, font=f) > 900 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur); lh = 84; lay = Image.new('RGBA', (W, lh * len(lines) + 40), (0, 0, 0, 0)); sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh); y = 20
    for l in lines:
        x = (W - d0.textlength(l, font=f)) / 2; ds.text((x, y + 4), l, font=f, fill=(0, 0, 0, 190), stroke_width=5, stroke_fill=(0, 0, 0, 190)); d.text((x, y), l, font=f, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 200)); y += lh
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), lay); a = min(1.0, age / 0.12); out.putalpha(out.split()[3].point(lambda v: int(v * a)))
    return out, cy - out.height // 2

def phrases(words):
    cs = []; cur = []
    for w in words:
        if cur and (len(cur) >= 7 or (cur[-1][2][-1] in '.?!' and cur[-1][2] != 'U.S.') or (cur[-1][2][-1] == ',' and len(cur) >= 4) or w[0] - cur[-1][1] > 0.4): cs.append(cur); cur = []
        cur.append(w)
    if cur: cs.append(cur)
    return cs

def main(job, wd):
    cfg = TAKES[job]; src = f'{wd}/src/{job}c.mp4'; B = f'{wd}/build'; os.makedirs(B, exist_ok=True); os.makedirs(f'{wd}/fin', exist_ok=True)
    words = fixwords(json.load(open(f'{wd}/tx/{job}c.json'))); dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    segs = build_segs(words, cfg, dur); print('segments', [(round(a, 2), round(b, 2)) for a, b in segs])
    fc = []; lab = ''; ow = []; off = 0.0
    for k, (s, e) in enumerate(segs):
        fl = 0.15 if k == len(segs) - 1 else 0.012
        fc.append(f'[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,fps={FPS}[v{k}]')
        fc.append(f'[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e - s - fl, 0):.3f}:d={fl}[a{k}]'); lab += f'[v{k}][a{k}]'
        for a, b, t in words:
            if a >= s - 0.03 and a < e - 0.02: ow.append([a - s + off, min(b - s + off, off + e - s), t])
        off += e - s
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v][a]'); total = off
    base = f'{B}/lm9_{job}_base.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', base], check=True)
    # comment time on the final clock: until the end of the first sentence of line 1 (+0.4)
    c_end = next((w[1] for w in ow if w[0] >= 0 and w[1] and re.search(r'doctor', w[2])), 9.0) + 0.5
    ov = f'{B}/lm9_{job}_ov'; shutil.rmtree(ov, ignore_errors=True); os.makedirs(ov); n = int(total * FPS) + 1
    clay = comment_layer(); cc = phrases(ow); blank = Image.new('RGBA', (W, H), (0, 0, 0, 0)); blank.save(f'{ov}/blank.png'); cache = {}
    for fr in range(n):
        t = fr / FPS; key = None; frame = None
        ch = next((c for c in cc if c[0][0] - 0.03 <= t < max(c[-1][1] + 0.08, min(c[-1][1] + 0.3, (cc[cc.index(c) + 1][0][0] - 0.02) if cc.index(c) + 1 < len(cc) else 1e9))), None)
        ca = None
        if t < c_end + 0.3:
            s_ = min(1.0, 0.88 + 0.12 * min(1, t / 0.22)) if t < 0.22 else 1.0; al = min(1.0, t / 0.18) * (1.0 if t < c_end else max(0.0, 1 - (t - c_end) / 0.3)); ca = (round(s_, 2), round(al, 2))
        ck = (ch[0][0] if ch else None, min(1.0, (t - ch[0][0]) / 0.12) if ch else None, ca)
        if ck not in cache:
            fr_im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            if ca:
                im = clay.copy(); im = im.resize((int(im.width * ca[0]), int(im.height * ca[0])), Image.LANCZOS); a = im.split()[3].point(lambda v: int(v * ca[1])); im.putalpha(a)
                fr_im.alpha_composite(im, ((W - im.width) // 2, 170 + (clay.height - im.height) // 2))
            if ch:
                lay, y = cap_layer(' '.join(w[2] for w in ch), t - ch[0][0]); fr_im.alpha_composite(lay, (0, y))
            p = f'{ov}/u{len(cache)}.png'; fr_im.save(p); cache[ck] = p
        os.link(cache[ck], f'{ov}/{fr + 1:05d}.png')
    # audio: highpass 80 + two-pass -14
    wav = f'{B}/lm9_{job}_v.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-vn', '-ac', '2', wav], check=True); wn = f'{B}/lm9_{job}_vn.wav'; pc4.ln2(wav, wn)
    out = f'{wd}/fin/lumimeds-car39-{"take1" if job == "t1" else "take2"}-v1.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-framerate', str(FPS), '-i', f'{ov}/%05d.png', '-i', wn, '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v]', '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', f'{total:.3f}', '-movflags', '+faststart', out], check=True)
    print(' | '.join(' '.join(w[2] for w in c) for c in cc)); print(out, round(total, 2), 's')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
