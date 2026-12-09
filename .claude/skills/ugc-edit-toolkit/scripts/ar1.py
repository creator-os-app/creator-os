"""AutoReel Winner 1 builder ("I didn't film this... AI did.").
Usage (work dir holds src/t2.mp4 house.mp4 step1-3.mp4, tx/t2.json from tr2.py):  python3 ar1.py out.mp4
Face = Take 2 joined master. Cutaways full-screen under the voice: house (line 1, lines 4-5), step1/2/3 (line 3).
Brand style: white label hook with word drop, clean white-on-black-pill captions (3 words max), no outlines/shadows.
Audio: voice only, highpass 80 + two-pass loudnorm -14. Whisper times are +-0.3 s off, so LINE_SHIFT anchors them to RMS onsets."""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
if not os.path.exists(FX): FX = FB
OUT = sys.argv[1]
os.makedirs('build', exist_ok=True)

# pieces: (S0, S1, kind, src-start, src-len or None for 1x)
P = [(4.30, 5.55, 'face'), (5.55, 9.00, 'house', 0.0, None), (9.00, 14.15, 'face'), (15.55, 15.90, 'face'),
     (15.90, 17.30, 'step1', 0.4, 3.2), (17.30, 18.40, 'step2', 0.3, 2.0), (18.40, 21.55, 'step3', 0.0, 3.1),
     (21.55, 32.85, 'house', 0.0, None), (33.35, 37.10, 'face')]
SRC = {'face': 'src/t2.mp4', 'house': 'src/house.mp4', 'step1': 'src/step1.mp4', 'step2': 'src/step2.mp4', 'step3': 'src/step3.mp4'}

def S2T(s):
    t = 0.0
    for p in P:
        if p[0] <= s <= p[1]: return t + s - p[0]
        t += p[1] - p[0]
    return None
TOT = sum(p[1] - p[0] for p in P)

# ---- words (whisper) with fixes + per-line anchor shifts
w = json.load(open('tx/t2.json'))
FIX = {'listening': 'listing', 'AIVid': 'AI VID', 'Now,': 'Now,'}
def shift(s, x):
    if x == 'I' and 14 < s < 15.5: return 15.85
    if s < 13.9: return s + 0.30
    if 20.9 < s < 23: return s + 0.35 if s < 21.5 else s + 0.12
    if s > 33: return s - 0.30
    return s
words = []
for s, e, x in w:
    x = FIX.get(x, x)
    s2 = shift(s, x); words.append([s2, x])
words = [v for v in words if S2T(v[0]) is not None]
# chunks of <=3 words, break on punctuation
chunks, cur = [], []
BRK = {('picked', 17), ('and', 18), ('three', 18), ('Ten', 21), ('Now,', 29), ('Comment', 33), ('every', 29)}
for s, x in words:
    if cur and (x, int(s)) in BRK or (cur and s - cur[-1][0] > 0.9):
        chunks.append(cur); cur = []
    cur.append((s, x))
    if len(cur) == 3 or x[-1] in '.?!,':
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
caps = []
for i, c in enumerate(chunks):
    t0 = S2T(c[0][0])
    nxt = S2T(chunks[i + 1][0][0]) if i + 1 < len(chunks) else None
    t1 = nxt if nxt is not None and nxt - t0 < 1.6 else t0 + 0.25 * len(c) + 0.3
    caps.append((t0, min(t1, TOT), ' '.join(x for _, x in c).replace(',', '').replace('.', '').replace('?', '?')))

def pill(txt, path, size=66):
    f = ImageFont.truetype(FB, size)
    d = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    b = d.textbbox((0, 0), txt, font=f); tw, th = b[2] - b[0], b[3] - b[1]
    px, py = 38, 22
    im = Image.new('RGBA', (tw + 2 * px, th + 2 * py + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=30, fill=(0, 0, 0, 170))
    d.text((px - b[0], py - b[1] + 4), txt, font=f, fill=(255, 255, 255, 255))
    im.save(path)
    return im.size

# hook: white label, black bold text, two lines, word drop
HOOK = [('I', 0), ('DIDN\'T', 0), ('FILM', 1), ('THIS', 1)]
hf = ImageFont.truetype(FX, 112)
d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
lines = ['I DIDN\'T', 'FILM THIS']
lw = [d0.textlength(l, font=hf) for l in lines]
BW, BH = int(max(lw) + 110), 2 * 128 + 70
BX, BY = (W - BW) // 2, 330
box = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ImageDraw.Draw(box).rounded_rectangle((0, 0, BW - 1, BH - 1), radius=26, fill=(255, 255, 255, 255)); box.save('build/hook_box.png')
wordpos = []
for li, l in enumerate(lines):
    x = (BW - lw[li]) / 2
    for wd in l.split(' '):
        ww = d0.textlength(wd, font=hf); wordpos.append((wd, BX + x, BY + 35 + li * 128, ww)); x += ww + d0.textlength(' ', font=hf)
for i, (wd, x, y, ww) in enumerate(wordpos):
    im = Image.new('RGBA', (int(ww) + 8, 150), (0, 0, 0, 0)); ImageDraw.Draw(im).text((4, 0), wd, font=hf, fill=(10, 10, 10, 255)); im.save(f'build/hw{i}.png')

# ---- video
inputs, fc, labels = [], [], []
nin = 0
for i, p in enumerate(P):
    kind = p[2]; dur = p[1] - p[0]
    if kind == 'face':
        inputs += ['-i', SRC[kind]]
        fc.append(f'[{nin}:v]trim={p[0]}:{p[1]},setpts=PTS-STARTPTS,fps=30[v{i}]')
    else:
        ss, ln = p[3], p[4]
        inputs += ['-i', SRC[kind]]
        if ln is None: fc.append(f'[{nin}:v]trim={ss}:{ss + dur},setpts=PTS-STARTPTS,fps=30,scale={W}:{H}[v{i}]')
        else: fc.append(f'[{nin}:v]trim={ss}:{ss + ln},setpts=(PTS-STARTPTS)*{dur / ln:.5f},fps=30,scale={W}:{H}[v{i}]')
    nin += 1; labels.append(f'[v{i}]')
fc.append(''.join(labels) + f'concat=n={len(P)}:v=1:a=0[base]')
cur = 'base'
t_hook0, t_hook1 = 0.0, S2T(9.0)
inputs += ['-i', 'build/hook_box.png']; fc.append(f"[{cur}][{nin}:v]overlay={BX}:{BY}:enable='between(t,{t_hook0},{t_hook1})'[o0]"); cur = 'o0'; nin += 1
# word drop timed to speech: I DIDN'T FILM THIS lands with the spoken words
S_WORD = [t_hook0 + 0.05, t_hook0 + 0.22, t_hook0 + 0.45, t_hook0 + 0.65]
for i, (wd, x, y, ww) in enumerate(wordpos):
    t0 = S_WORD[i]
    inputs += ['-i', f'build/hw{i}.png']
    fc.append(f"[{cur}][{nin}:v]overlay=x={x:.0f}:y='{y:.0f}-90*pow(max(0,1-(t-{t0:.2f})/0.18),2)':enable='between(t,{t0:.2f},{t_hook1})'[h{i}]")
    cur = f'h{i}'; nin += 1
for i, (t0, t1, txt) in enumerate(caps):
    pw, ph = pill(txt, f'build/cap{i}.png')
    inputs += ['-i', f'build/cap{i}.png']
    fc.append(f"[{cur}][{nin}:v]overlay={(W - pw) // 2}:{1290 - ph // 2}:enable='between(t,{t0:.2f},{t1:.2f})'[c{i}]")
    cur = f'c{i}'; nin += 1
open('build/fc.txt', 'w').write(';\n'.join(fc))

# ---- audio: voice only, cut at the same S ranges
af = []
for i, p in enumerate(P):
    af.append(f'[0:a]atrim={p[0]}:{p[1]},asetpts=PTS-STARTPTS,aresample=48000[a{i}]')
af.append(''.join(f'[a{i}]' for i in range(len(P))) + f'concat=n={len(P)}:v=0:a=1,highpass=f=80[araw]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'src/t2.mp4', '-filter_complex', ';'.join(af), '-map', '[araw]', '-ar', '48000', 'build/a_raw.wav'], check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'build/a_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/a_raw.wav', '-af', ln, '-ar', '48000', 'build/a_ln.wav'], check=True)

subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-i', 'build/a_ln.wav', '-filter_complex_script', 'build/fc.txt', '-map', f'[{cur}]', '-map', f'{nin}:a',
               '-t', f'{TOT:.3f}', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
print('total', round(TOT, 2), 'caps', len(caps))
for c in caps: print(f'{c[0]:.2f}-{c[1]:.2f} {c[2]}')
