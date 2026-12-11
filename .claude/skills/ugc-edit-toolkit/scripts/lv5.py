#!/usr/bin/env python3
"""LumiMeds Video 5 Sermorelin (Dec 10, Muse post hfhc6e + Drive claude-packet-2026-12-10-lumimeds-v5-sermorelin.md): lumimeds-v5-sermorelin-v1.mp4.
Talking head (take A = joinparts of the 9 parts), on-screen title the whole video, bold white captions (black outline) that follow what he ACTUALLY says (script only supplies spelling/punctuation where the words match),
pauses tightened, clean audio (highpass 80 + two-pass -14). Style from the Canva Video 5 slide (DAHdMZLr248 page 5): title top, 2-4 word bold white phrases with dark outline.
python3 lv5.py <WORKDIR>   WORKDIR/src/take.mp4, WORKDIR/tx/take.json (tr2.py)"""
import sys, os, re, json, subprocess, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.argv = [sys.argv[0], 'x', sys.argv[1] if len(sys.argv) > 1 else '/root/lv5']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stp1 as S
W, H = 1080, 1920; WD = sys.argv[2]
FX = S.FX
TITLE = ['You can now LEGALLY', 'buy Sermorelin']; TITLE_Y = 330; CAP_Y = 1400
SCRIPT = ("Here's how you can actually get Sermorelin from a U.S. pharmacy. What you're not gonna do is go on some overseas website and order something with a research-use-only disclaimer on it. "
 "What you're not gonna do is spend hundreds of dollars at a med spa every time you want a session. And what you're not gonna do is just grab whatever you've seen on TikTok and hope that it's actually what they say it is. "
 "Because a lot of people trying to figure out Sermorelin bounce between a bunch of different sources before they land on something that actually feels legitimate. So here's what you're gonna do instead. "
 "You're gonna go to LumiMeds, and you're gonna take a 90-second quiz online. A U.S.-licensed provider is going to review it and decide if it's actually right for you. And if you're not prescribed, you get a full refund. "
 "And then it's going to show up at your door, shipped cold from a state-licensed U.S. pharmacy, with free shipping and no membership fees. The problem with those random websites is that you have no idea who's behind it, or if what's on the label is actually what's in it. "
 "LumiMeds is different because there's a licensed provider involved from the very beginning, and you can message them directly the whole time. If you've been trying to figure out how to get Sermorelin legally and legitimately, tap the link below and take the 90-second quiz.")
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower().replace('u.s.', 'us'))
# Whisper mishearings (brand terms) -> spoken word; applied before aligning
def merge_us(ws):   # Whisper splits 'U' '.S.' -> 'U.S.'
    out = []
    for w in ws:
        if out and out[-1][2] == 'U' and w[2].startswith('.S.'): out[-1] = [out[-1][0], w[1], 'U' + w[2]]
        else: out.append(list(w))
    return out
def asr_fix(ws):
    ws = merge_us(ws); out = []; i = 0
    while i < len(ws):
        s, e, x = ws[i]; n = norm(x)
        nxt = norm(ws[i + 1][2]) if i + 1 < len(ws) else ''; nn = norm(ws[i + 2][2]) if i + 2 < len(ws) else ''
        if n in ('surma', 'surmar') and nxt in ('relen', 'relin', 'rellan'): out.append([s, ws[i + 1][1], 'Sermorelin' + re.sub(r"^[\w']+", '', ws[i + 1][2])]); i += 2; continue
        if n.startswith(('cermor', 'cermer', 'sermur', 'sermor')) and n != 'sermorelin' or n in ('cermorellan', 'surmarel', 'sermorelin'): out.append([s, e, 'Sermorelin' + re.sub(r"^[\w']+", '', x)]); i += 1; continue
        if n == 'sir' and nxt == 'morell' and nn == 'in': out.append([s, ws[i + 2][1], 'Sermorelin']); i += 3; continue
        if n == 'surmarel' and nxt == 'in': out.append([s, ws[i + 1][1], 'Sermorelin']); i += 2; continue
        if n in ('lumimeds', 'lumium') and nxt in ('', 'edge') and n == 'lumium': out.append([s, ws[i + 1][1], 'LumiMeds' + re.sub(r"^[\w']+", '', ws[i + 1][2])]); i += 2; continue
        if n == 'lumimeds': out.append([s, e, 'LumiMeds' + re.sub(r"^[\w']+", '', x)]); i += 1; continue
        if n == 'spot' and out and norm(out[-1][2]) == 'med': out.append([s, e, 'spa' + re.sub(r"^[\w']+", '', x)]); i += 1; continue
        out.append([s, e, x]); i += 1
    return out
KEEP_SCRIPT = {'going to': 'gonna', 'some': 'something', 'US license': 'U.S.-licensed', 'U.S. License': 'U.S.-licensed', 'U.S. license': 'U.S.-licensed', "it's": "what's", 'in': 'legally and', 'win': 'want'}   # near-sound / dropped syllables / Muse-confirmed 'what's on the label'
def align(asr):
    sw = SCRIPT.split(); a = [norm(w[2]) for w in asr]; b = [norm(w) for w in sw]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False); out = []; diffs = []
    for tag, i0, i1, j0, j1 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i1 - i0): out.append([asr[i0 + k][0], asr[i0 + k][1], sw[j0 + k]])
        else:
            at = ' '.join(w[2] for w in asr[i0:i1]); st = ' '.join(sw[j0:j1])
            if tag == 'replace' and (norm(at.replace(' ', '')) == norm(st.replace(' ', '')) or at in KEEP_SCRIPT):   # same words, only spelling/hyphenation/near-sound: use the script's form on the ASR timing
                toks = KEEP_SCRIPT.get(at, st).split(); s0, e0 = asr[i0][0], asr[i1 - 1][1]
                for k, tk in enumerate(toks): out.append([s0 + (e0 - s0) * k / len(toks), s0 + (e0 - s0) * (k + 1) / len(toks), tk])
                diffs.append(('script-form', at, ' '.join(toks))); continue
            for k in range(i0, i1): out.append(list(asr[k]))
            if tag != 'insert': diffs.append((tag + ' (his words kept)', at, st))
    return out, diffs
def clean_case(ws):   # sentence caps after ./?/!  (script punctuation is kept where words matched); lowercase stray capitals Whisper put without a stop
    for i in range(1, len(ws)):
        p = ws[i - 1][2]
        if p[-1:] in '.?!' and p != 'U.S.' and ws[i][2][:1].islower(): ws[i][2] = ws[i][2][0].upper() + ws[i][2][1:]
    return ws
def chunks(ws):
    cs = []; cur = []
    for w in ws:
        if cur and (len(cur) >= 4 or (cur[-1][2][-1:] in '.?!,' and cur[-1][2] != 'U.S.') or w[0] - cur[-1][1] > 0.35): cs.append(cur); cur = []
        cur.append(w)
    if cur: cs.append(cur)
    # merge a 1-word chunk into its neighbour when no punctuation/pause separates them and it stays <=4 words
    out = []
    for c in cs:
        if out and len(c) == 1 and len(out[-1]) < 4 and out[-1][-1][2][-1:] not in '.?!,' and c[0][0] - out[-1][-1][1] < 0.35: out[-1] += c
        else: out.append(c)
    return out
def cap_png(txt, path):
    f = ImageFont.truetype(FX, 66); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); lines = []; cur = ''
    for w in txt.split():
        t = (cur + ' ' + w).strip()
        if d0.textlength(t, font=f) > 940 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur); lh = 84; im = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 100 - lh * len(lines) // 2 + lh // 2
    for l in lines:
        d.text((W // 2, y + 5), l, font=f, fill=(0, 0, 0, 150), anchor='mm', stroke_width=11, stroke_fill=(0, 0, 0, 150))
        d.text((W // 2, y), l, font=f, fill=(255, 255, 255, 255), anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 255)); d.text((W // 2, y), l, font=f, fill=(255, 255, 255, 255), anchor='mm'); y += lh
    im.save(path)
def title_png(path):
    f = ImageFont.truetype(FX, 78); im = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 70
    for l in TITLE:
        d.text((W // 2, y + 5), l, font=f, fill=(0, 0, 0, 150), anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0, 150))
        d.text((W // 2, y), l, font=f, fill=(255, 255, 255, 255), anchor='mm', stroke_width=10, stroke_fill=(0, 0, 0, 255)); d.text((W // 2, y), l, font=f, fill=(255, 255, 255, 255), anchor='mm'); y += 100
    im.save(path)
def trim_head(src, segs, pad=0.10):   # Whisper's first word is often early: start the first segment just before the real voice onset (20 ms RMS jumps >=18 dB over the head floor and passes -32 dB)
    a0 = segs[0][0]; r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a0:.3f}', '-t', '4', '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(r, dtype='<f4'); n = 320; db = np.array([20 * np.log10(np.sqrt((x[i:i + n] ** 2).mean()) + 1e-9) for i in range(0, len(x) - n, n)])
    on = next((i for i in range(len(db) - 3) if db[i] > -32 and db[i + 1:i + 4].min() > -40), None)
    if on is None: return segs
    new = a0 + on * 0.02 - pad; print('head trim', round(a0, 2), '->', round(new, 2)); segs = [list(g) for g in segs]; segs[0][0] = max(a0, new); return [tuple(g) for g in segs]
def main():
    src = f'{WD}/src/take.mp4'; B = f'{WD}/build'; os.makedirs(B, exist_ok=True); os.makedirs(f'{WD}/fin', exist_ok=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    asr = asr_fix([list(w) for w in json.load(open(f'{WD}/tx/take.json'))]); words, diffs = align(asr); words = clean_case(words)
    for d in diffs: print('DIFF', d)
    env = S.envelope(src); segs = S.segments(words, env, dur, tail=0.6, gap=0.55); segs = trim_head(src, segs); M = S.Map(segs); D = M.D
    print('segments', len(segs), 'D', round(D, 2))
    cs = chunks(words); cdir = f'{B}/caps'; os.makedirs(cdir, exist_ok=True); S_cap = []
    blank = f'{cdir}/blank.png'; Image.new('RGBA', (W, 200), (0, 0, 0, 0)).save(blank); lines = []; t = 0.0
    for i, c in enumerate(cs):
        a = M(c[0][0]); nxt = M(cs[i + 1][0][0]) if i + 1 < len(cs) else D; b = min(nxt, max(M(c[-1][1]) + 0.12, a + 0.3)) if nxt - M(c[-1][1]) > 0.12 else nxt
        a = max(a, t)
        if b - a < 0.05: continue
        if a > t + 1e-3: lines += [f"file '{blank}'", f'duration {a - t:.3f}']
        p = f'{cdir}/c{i}.png'; cap_png(' '.join(w[2] for w in c), p); lines += [f"file '{p}'", f'duration {b - a:.3f}']; t = b
    lines += [f"file '{blank}'", f'duration {max(D - t, 0.05) + 0.5:.3f}', f"file '{blank}'"]; open(f'{cdir}/caps.txt', 'w').write('\n'.join(lines))
    print(' | '.join(' '.join(w[2] for w in c) for c in cs))
    title_png(f'{B}/title.png'); n = len(segs)
    fc = [f'[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,fps=30[v{i}]' for i, (a, b) in enumerate(segs)]
    fc.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,format=yuv420p[base]')
    fc.append(f"[1:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1[ti]"); fc.append(f"[base][ti]overlay=0:{TITLE_Y - 130}:eof_action=repeat[b1]")
    fc.append(f"[2:v]fps=30,format=rgba[cp]"); fc.append(f"[b1][cp]overlay=0:{CAP_Y - 100}:eof_action=pass[outv]")
    vs = f'{B}/v5_v.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-loop', '1', '-framerate', '30', '-t', f'{D:.2f}', '-i', f'{B}/title.png', '-f', 'concat', '-safe', '0', '-i', f'{cdir}/caps.txt', '-filter_complex', ';'.join(fc), '-map', '[outv]', '-t', f'{D:.3f}', '-r', '30',
                    '-c:v', 'libx264', '-crf', '22', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', vs], check=True)
    af = ';'.join(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(b - a - 0.008, 0):.3f}:d=0.008[a{i}]' for i, (a, b) in enumerate(segs)) + ';' + ''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1,highpass=f=80[aout]'
    fin = f'{WD}/fin/' + os.environ.get('OUT', 'lumimeds-v5-sermorelin-v1.mp4'); vd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vs], capture_output=True, text=True).stdout)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', vs, '-filter_complex', af, '-map', '1:v', '-map', '[aout]', '-c:v', 'copy', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-t', f'{vd:.3f}', fin], check=True)
    S.loudnorm_2pass(fin, target=-13.7, tp=-1.8); print(fin, round(vd, 2), 's')
main()
