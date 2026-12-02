"""Journey update (Premium lane, super poppy): his talking head + word-pop captions + punch-ins + TRYBE logo pop + earnings overlay on the money line.
python3 juworks.py   needs ju/HEAD.mp4, ju/EARN.mp4 (720x1566 TRYBE home), ju/LOGO.jpg, tx/ju_HEAD.json -> out/ugc-journey-update-v1.mp4"""
import sys, re, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
FK = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
YEL = (255, 214, 64); GRN = (64, 255, 150)
def norm(w): return re.sub(r"[^a-z0-9'$]", '', w.lower())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def load():
    raw = [[a, b, t.strip()] for a, b, t in json.load(open('tx/ju_HEAD.json'))]; out = []
    for a, b, t in raw:
        if t.startswith(',') and out: out[-1][1] = b; out[-1][2] += t; continue      # "$7" + ",000"
        if norm(t) == 'ball': t = 'Follow'                                           # ASR: "Follow along"
        out.append([a, b, t])
    return out
def tighten(words, allw, d, gap=0.40, head=0.12, tail=0.28):
    def pe(w): i = allw.index(w); return allw[i-1][1] if i > 0 else 0.0
    def ns(w): i = allw.index(w); return allw[i+1][0] if i + 1 < len(allw) else d
    ec = lambda w: max(w[1] + 0.03, min(w[1] + tail, ns(w) - 0.02, d))
    sc = lambda w: max(0.0, min(w[0] - 0.02, max(w[0] - head, pe(w) + 0.01)))
    iv = []; first = prev = words[0]
    for w in words[1:]:
        if w[0] - prev[1] > gap: iv.append((sc(first), ec(prev))); first = w
        prev = w
    iv.append((sc(first), ec(prev))); return iv
def build_base(out):
    allw = load(); d = dur('ju/HEAD.mp4'); segs = tighten(allw, allw, d)
    s_, e_ = segs[-1]; segs[-1] = (s_, d)
    for i in range(1, len(segs)):
        a, b = segs[i-1], segs[i]
        if b[0] < a[1]: m = (a[1] + b[0]) / 2; segs[i-1] = (a[0], m); segs[i] = (m, b[1])
    fc = []; lab = ''; words = []; off = 0.0; HOLD = 0.6
    for k, (s, e) in enumerate(segs):
        fl = 0.15 if k == len(segs) - 1 else 0.012
        fc.append(f'[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v{k}]')
        fc.append(f'[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e-s-fl,0):.3f}:d={fl}[a{k}]')
        lab += f'[v{k}][a{k}]'
        for a, b, t in allw:
            if a >= s - 0.03 and b <= e + 0.06: words.append([a - s + off, b - s + off, t])
        off += e - s
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v0][a0];[v0]tpad=stop_mode=clone:stop_duration={HOLD}[v];[a0]apad=pad_dur={HOLD},{AF}[a]')
    r = subprocess.run(['ffmpeg','-v','error','-y','-i','ju/HEAD.mp4','-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',out],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit
    return words, off + HOLD
def find(words, phrase):
    toks = [norm(x) for x in phrase.split()]; t = [norm(x[2]) for x in words]
    for i in range(len(t) - len(toks) + 1):
        if t[i:i+len(toks)] == toks: return words[i][0], words[i + len(toks) - 1][1]
    raise SystemExit('phrase not found: ' + phrase)
def ease_back(x):
    c1 = 1.9; c3 = c1 + 1; x = min(max(x, 0), 1); return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
_fc = {}
def font(s):
    s = int(s)
    if s not in _fc: _fc[s] = ImageFont.truetype(FK, s)
    return _fc[s]
_d0 = ImageDraw.Draw(Image.new('RGB', (4, 4)))
def word_img(text, size, col):
    f = font(size); tw = int(_d0.textlength(text, font=f)) + 40; th = int(size * 1.5)
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((20, size * 0.18 + 8), text, font=f, fill=(0, 0, 0, 150), stroke_width=int(size * 0.14), stroke_fill=(0, 0, 0, 150))
    d.text((20, size * 0.18), text, font=f, fill=col + (255,), stroke_width=int(size * 0.12), stroke_fill=(0, 0, 0, 255))
    return im, tw - 40
MONEY = {'$7000'}
def chunks(ws):
    cs = []; cur = []
    for w in ws:
        if norm(w[2]) in MONEY:                       # the money word gets a chunk of its own, centred and huge
            if cur: cs.append(cur)
            cs.append([w]); cur = []; continue
        if cur and (len(cur) >= 3 or cur[-1][2][-1] in '.?!,' or w[0] - cur[-1][1] > 0.35): cs.append(cur); cur = []
        cur.append(w)
    if cur: cs.append(cur)
    return cs
def caption(chunk, t, cy):
    texts = [w[2].upper().rstrip('.,!?') for w in chunk]
    size = 104
    while True:
        wl = [_d0.textlength(x, font=font(size * (1.25 if norm(x.lower()) in MONEY else 1))) for x in texts]; sp = size * 0.28
        tot = sum(wl) + sp * (len(texts) - 1)
        if tot <= 560 or size <= 56: break
        size -= 4
    lay = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); x = (W - tot) / 2
    for i, (w, x_) in enumerate(zip(chunk, texts)):
        age = t - w[0]
        if age < 0: x += wl[i] + sp; continue
        money = norm(x_.lower()) in MONEY
        sz = size * (1.25 if money else 1)
        active = (i == len(chunk) - 1 or t < chunk[i + 1][0])
        col = GRN if money else (YEL if active else (255, 255, 255))
        pop = 0.55 + 0.45 * ease_back(age / 0.20) if age < 0.20 else 1.0
        if money and age < 0.45: pop *= 1 + 0.30 * math.exp(-age / 0.16)            # the money word hits hardest
        im, iw = word_img(x_, sz, col)
        if abs(pop - 1) > 0.01:
            im = im.resize((max(1, int(im.width * pop)), max(1, int(im.height * pop))), Image.BICUBIC)
        cxw = x + wl[i] / 2
        lay.alpha_composite(im, (int(cxw - im.width / 2), int(165 - im.height / 2))); x += wl[i] + sp
    return lay, cy - 165
def logo_img():
    im = Image.open('ju/LOGO.jpg').convert('RGB'); g = np.asarray(im.convert('L')); ys, xs = np.where(g < 235)
    im = im.crop((xs.min() + 4, ys.min() + 4, xs.max() - 4, ys.max() - 4)); s = min(im.size); im = im.crop((0, 0, s, s))
    m = Image.new('L', (s * 3, s * 3), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s * 3 - 1, s * 3 - 1), int(s * 3 * 0.225), fill=255); m = m.resize((s, s), Image.LANCZOS)
    out = im.convert('RGBA'); out.putalpha(m); return out
def earn_frames(ss, n, hold_from):
    """n frames of the earnings home (top section cropped: header + earnings card), played from ss then frozen"""
    raw = subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(n / FPS + 0.2),'-i','ju/EARN.mp4','-vf',f'fps={FPS},scale=720:-2:in_range=pc:out_range=tv,crop=720:560:0:110','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 560, 720, 3); return fr
def render():
    base = 'build/ju_base.mp4'; words, total = build_base(base)
    cs = chunks(words)
    m0 = find(words, "I've made over")[0]; barber = find(words, "I'm a barber")[0]
    mb0 = m0 - 0.15; mb1 = barber - 0.05          # money beat window (earnings overlay)
    print('total', round(total, 1), 'money beat', round(mb0, 2), round(mb1, 2))
    keys = [(find(words, p)[0], k) for p, k in [('$7,000', 0.18), ("I'm a barber", 0.10), ('about a hundred followers', 0.10), ("Brands don't pay me", 0.10), ('they pay me to film', 0.10), ('I started in October', 0.10), ("I'm nobody special", 0.12), ('Follow along', 0.10), ('Quick update', 0.08)]]
    LOGO = logo_img(); nE = int((mb1 - mb0) * FPS) + 3
    ef = earn_frames(3.3, nE, 1.7)
    rd = subprocess.Popen(['ffmpeg','-v','error','-i',base,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    out = 'out/ugc-journey-update-v1.mp4'
    wr = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',base,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; img = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
        z = 1.0 + 0.05 * (t / total)                                           # slow push-in all video
        for tk, k in keys:
            if t >= tk: z += k * math.exp(-(t - tk) / 0.20) if t - tk < 1.0 else 0   # punch-in on each beat, decays
        z = min(z, 1.28)
        w2, h2 = W / z, H / z; x0 = (W - w2) / 2; y0 = min(max(470 - h2 / 2, 0), H - h2)
        face = img.crop((int(x0), int(y0), int(x0 + w2), int(y0 + h2))).resize((W, H), Image.BICUBIC)
        frame = face.convert('RGBA'); on_card = mb0 <= t < mb1
        if on_card:
            a = (t - mb0)
            bg = face.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.42)).convert('RGBA'); frame = bg
            pp = ease_back(min(a / 0.28, 1)); sc_ = 0.6 + 0.4 * pp                   # card pops in
            e = Image.fromarray(ef[min(int(a * FPS), len(ef) - 1, 46)]).convert('RGBA')
            cw = int(660 * sc_); ch = int(cw * 560 / 720); e = e.resize((cw, ch), Image.LANCZOS)
            mask = Image.new('L', e.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, e.width - 1, e.height - 1), 36, fill=255); e.putalpha(mask)
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cx, cy_ = (W - cw) // 2, 330 + (500 - ch) // 2
            ImageDraw.Draw(sh).rounded_rectangle((cx, cy_ + 14, cx + cw, cy_ + ch + 14), 36, fill=(0, 0, 0, 170)); frame = Image.alpha_composite(frame, sh.filter(ImageFilter.GaussianBlur(18)))
            frame.alpha_composite(e, (cx, cy_))
        # TRYBE logo pop on the money line (overshoot), parks above the card
        if mb0 - 0.05 <= t < mb1 + 0.1:
            la = t - (mb0 - 0.05); sp_ = 0.4 + 0.6 * ease_back(min(la / 0.30, 1)); ls = int(190 * sp_)
            lg = LOGO.resize((ls, ls), Image.LANCZOS); lx = (W - ls) // 2; ly = 130 + (190 - ls) // 2
            shl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(shl).rounded_rectangle((lx, ly + 10, lx + ls, ly + ls + 10), int(ls * 0.225), fill=(0, 0, 0, 170))
            frame = Image.alpha_composite(frame, shl.filter(ImageFilter.GaussianBlur(10))); frame.alpha_composite(lg, (lx, ly))
        for j, ch_ in enumerate(cs):
            s0 = ch_[0][0]; en = ch_[-1][1] + 0.2
            if j + 1 < len(cs): en = min(en, cs[j + 1][0][0])
            if s0 <= t < en:
                lay, y = caption(ch_, t, 1000 if on_card else 905); frame.alpha_composite(lay, (0, y)); break
        wr.stdin.write(frame.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); json.dump(words, open('build/ju_words.json', 'w')); print(out, n, 'frames', round(n / FPS, 1), 's')
if __name__ == '__main__': render()
