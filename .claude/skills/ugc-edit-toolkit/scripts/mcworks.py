"""MindChuk videos (native look, big word-by-word captions). python3 mcworks.py <v1|v2|v3|v4>
needs mc/V1..V4.mp4 (talking heads), mc/THREAD.mp4, mc/FEED2.mp4 (screen recordings), tx/mc_V*.json.
HARD RULES: never write/say AI, no subscription/trial framing, no countdowns, his number never readable, no client banners.
Screen crops are chosen so the number chip, the Safari chrome and every note containing "AI"/"Claude" stay out of frame."""
import sys, re, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 720, 1280, 30
AF = 'loudnorm=I=-16:TP=-1.5:LRA=11'
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
YEL = (255, 214, 64)
def norm(w): return re.sub(r"[^a-z0-9'$]", '', w.lower())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def load(v):
    raw = [[a, b, t.strip()] for a, b, t in json.load(open(f'tx/mc_{v}.json'))]; out = []; i = 0
    while i < len(raw):
        a, b, t = raw[i]; n = norm(t); tail = re.sub(r"^[A-Za-z0-9$']+", '', t)
        if n == 'mind' and i + 1 < len(raw) and norm(raw[i+1][2]).startswith('chuck'):
            out.append([a, raw[i+1][1], 'MindChuk' + re.sub(r"^[A-Za-z0-9$']+", '', raw[i+1][2])]); i += 2; continue
        if n in ('minechuck', 'mindchuck', 'meinchuck'): t = 'MindChuk' + tail
        if t.startswith('-') or t.startswith(','):
            if out: out[-1][1] = b; out[-1][2] += t; i += 1; continue
        out.append([a, b, t]); i += 1
    return out
def tighten(words, allw, d, gap=0.5, head=0.12, tail=0.28):
    def pe(w): i = allw.index(w); return allw[i-1][1] if i > 0 else 0.0
    def ns(w): i = allw.index(w); return allw[i+1][0] if i + 1 < len(allw) else d
    ec = lambda w: max(w[1] + 0.03, min(w[1] + tail, ns(w) - 0.02, d))
    sc = lambda w: max(0.0, min(w[0] - 0.02, max(w[0] - head, pe(w) + 0.01)))
    iv = []; first = prev = words[0]
    for w in words[1:]:
        if w[0] - prev[1] > gap: iv.append((sc(first), ec(prev))); first = w
        prev = w
    iv.append((sc(first), ec(prev))); return iv
def find(words, phrase):
    toks = [norm(x) for x in phrase.split()]; t = [norm(x[2]) for x in words]
    for i in range(len(t) - len(toks) + 1):
        if t[i:i+len(toks)] == toks: return words[i][0], words[i + len(toks) - 1][1]
    raise SystemExit('phrase not found: ' + phrase)
# screen sources: (file, crop filter)   all output 720x1280
SRC = {
 'TSCROLL': ('mc/THREAD.mp4', 'crop=720:1266:0:300,scale=720:1280'),                    # thread scroll: number chip (y~150) cropped away
 'TTYPE':   ('mc/THREAD.mp4', 'crop=720:1156:0:410,pad=720:1280:0:62:black'),           # typing: number chip + the "AI" bubble above y=410 cropped away
 'FEED':    ('mc/FEED2.mp4',  'crop=720:1190:0:250,scale=720:1280'),                    # feed: Safari chrome + the salon-client iMessage banner zone (y<~235) removed
}
# windows verified AI-free by aidet.py (template match on the "#reels study AI trends" notes): THREAD 4.2-11.4 (typing, crop y>=410), 15.4-21.0 (scroll, crop y>=300);
# FEED2 10.8-18.1 (feed scroll), 26.0-29.8 (#INSTAGRAM filter), 47.4-49.9 (#BRAINSTORM), 53.4-55.7 (#GIFT). The #REELS filter and the end of the thread contain the AI notes: never used.
V = {
 'v1': dict(clip='V1', out='mindchuk-v1-forgetting-loop-v1', ins=[
    ('ideas deadlines reminders', -0.1, 2.5, 'TSCROLL', 16.0, 1.0), ('watch this', -0.1, 3.0, 'TTYPE', 4.2, 2.4), ("it's in my feed", 0.3, 3.0, 'FEED', 11.0, 1.0)]),
 'v2': dict(clip='V2', out='mindchuk-v2-graveyard-v1', ins=[
    ('scrolled mine once', -0.3, 6.2, 'TSCROLL', 14.2, 1.0), ('lands in a feed', -0.1, 2.3, 'FEED', 11.2, 1.0), ('tag it and then', -0.1, 1.9, 'FEED', 26.4, 1.0)]),
 'v3': dict(clip='V3', out='mindchuk-v3-saved-reels-v1', ins=[
    ('texted them straight', 0.0, 2.4, 'TTYPE', 4.2, 3.0), ('i tap one tag', -0.2, 2.6, 'FEED', 42.4, 1.0)]),
 'v4': dict(clip='V4', out='mindchuk-v4-my-system-v1', ins=[
    ('i text everything', 0.0, 2.2, 'TSCROLL', 17.5, 1.0), ('it all lands in', 0.0, 1.6, 'FEED', 11.0, 1.0), ('instagram tag that reminds', 0.0, 3.7, 'FEED', 26.0, 1.0),
    ('reels tag', -0.1, 2.0, 'FEED', 42.6, 1.0), ('brainstorm ways to grow', -0.1, 1.9, 'FEED', 47.4, 1.0), ("gift my wife's", -0.1, 1.6, 'FEED', 53.6, 1.0), ('even my grocery list', 0.0, 1.8, 'FEED', 12.6, 1.0)]),
}
ALLOW_OWN_NOTES = True   # Tristen (Dec 1): his own notes/messages stay in, including the 'study AI trends' ones in his thread and feed; set False to keep them out
# guard (off while ALLOW_OWN_NOTES): no frame of an insert may show a "study AI trends" note (brand: never write AI) -- source file, y-range kept by the crop
_AIJ = {'TSCROLL': ('build/ai_THREAD.json', 300, 1566), 'TTYPE': ('build/ai_THREAD.json', 410, 1566), 'FEED': ('build/ai_FEED2.json', 190, 1440)}
def ai_guard(sk, ss, need):
    f, ylo, yhi = _AIJ[sk]; d = json.load(open(f)); bad = []
    for t, sc, y, x in d:
        if sc > 0.65 and ss - 0.4 <= t <= ss + need + 0.4 and y + 34 >= ylo - 34 and y <= yhi + 34: bad.append(t)
    return bad
_d0 = ImageDraw.Draw(Image.new('RGB', (4, 4)))
def chunks(ws):
    cs = []; cur = []
    for w in ws:
        if cur and (len(cur) >= 3 or cur[-1][2][-1] in '.?!,' or w[0] - cur[-1][1] > 0.4): cs.append(cur); cur = []
        cur.append(w)
    if cur: cs.append(cur)
    return cs
def cap_img(ch, act, cy):
    texts = [w[2].upper().rstrip('.,?!;:') if len(w[2]) > 1 else w[2].upper() for w in ch]
    fs = 78; f = ImageFont.truetype(FX, fs)
    def meas(f): return [_d0.textlength(t, font=f) for t in texts], _d0.textlength(' ', font=f)
    wl, sp = meas(f); tot = sum(wl) + sp * (len(texts) - 1)
    while tot > 650 and fs > 36: fs -= 2; f = ImageFont.truetype(FX, fs); wl, sp = meas(f); tot = sum(wl) + sp * (len(texts) - 1)
    lay = Image.new('RGBA', (W, 220), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh)
    x = (W - tot) / 2; y = 110 - fs * 0.6
    for i, t in enumerate(texts):
        col = YEL if i == act else (255, 255, 255)
        ds.text((x, y + 5), t, font=f, fill=(0, 0, 0, 170), stroke_width=9, stroke_fill=(0, 0, 0, 170))
        d.text((x, y), t, font=f, fill=col + (255,), stroke_width=7, stroke_fill=(0, 0, 0, 255)); x += wl[i] + sp
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), lay), cy - 110
def render(key):
    c = V[key]; clip = c['clip']; allw = load(clip); d = dur(f'mc/{clip}.mp4')
    segs = tighten(allw, allw, d); s_, e_ = segs[-1]; segs[-1] = (s_, min(d, allw[-1][1] + 0.6))
    for i in range(1, len(segs)):
        a, b = segs[i-1], segs[i]
        if b[0] < a[1]: m = (a[1] + b[0]) / 2; segs[i-1] = (a[0], m); segs[i] = (m, b[1])
    fc = []; lab = ''; words = []; off = 0.0
    for k, (s, e) in enumerate(segs):
        fl = 0.12 if k == len(segs) - 1 else 0.012
        fc.append(f'[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v{k}]')
        fc.append(f'[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e-s-fl,0):.3f}:d={fl}[a{k}]')
        lab += f'[v{k}][a{k}]'
        for a, b, t in allw:
            if a >= s - 0.03 and b <= e + 0.06: words.append([a - s + off, b - s + off, t])
        off += e - s
    hold = 0.6
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v0][a0];[v0]tpad=stop_mode=clone:stop_duration={hold}[v];[a0]apad=pad_dur={hold},{AF}[a]')
    base = f'build/mc_{key}_base.mp4'; total = off + hold
    r = subprocess.run(['ffmpeg','-v','error','-y','-i',f'mc/{clip}.mp4','-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-t',f'{total:.3f}','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',base],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1000:]); raise SystemExit
    ins = []
    for ph, off_, ln, sk, ss, sp in c['ins']:
        a = find(words, ph)[0] + off_; ins.append((max(a, 0.3), min(a + ln, total - 0.1), sk, ss, sp))
    for i in range(1, len(ins)):
        if ins[i][0] < ins[i-1][1]: print('WARN overlap', ins[i-1], ins[i])
    print(key, 'dur', round(total, 1), 'inserts', [(round(a, 1), round(b, 1), sk) for a, b, sk, _, _ in ins])
    cmd = ['ffmpeg','-v','error','-y','-i',base]; fc = []; cur = '[0:v]'
    for k, (a, b, sk, ss, sp) in enumerate(ins, 1):
        f_, crop = SRC[sk]; need = (b - a + 0.3) * sp
        bad = [] if ALLOW_OWN_NOTES else ai_guard(sk, ss, need)
        if bad: print('AI NOTE VISIBLE in', sk, ss, 'at source t', bad[:5]); raise SystemExit(1)
        cmd += ['-ss', f'{ss}', '-t', f'{need:.2f}', '-i', f_]
        fc.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{sp}+{a}/TB,fps={FPS},scale=720:-2:in_range=pc:out_range=tv,{crop},setsar=1,format=yuv420p[i{k}]")
        fc.append(f"{cur}[i{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[o{k}]"); cur = f'[o{k}]'
    tmp = f'build/mc_{key}_ins.mp4'
    r = subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', cur, '-map', '0:a', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', tmp], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1200:]); raise SystemExit
    cs = chunks(words); out = f"out/{c['out']}.mp4"
    rd = subprocess.Popen(['ffmpeg','-v','error','-i',tmp,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',tmp,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        on_screen = any(a <= t < b_ for a, b_, *_ in ins)
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs): en = min(en, cs[j+1][0][0])
            if s0 <= t < en:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0)
                im, y = cap_img(ch, act, 1120 if on_screen else 880); fr.alpha_composite(im, (0, y)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); json.dump(words, open(f'build/mc_{key}_words.json', 'w')); print(out, n, 'frames')
if __name__ == '__main__': render(sys.argv[1])
