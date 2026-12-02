"""Oraku revisions: his round-1 talking head (exact words) + new Seedance 2.5 screen recording + new generated clip. House Premium captions.
python3 okworks.py <barber|walk>   needs ok/a/TH2.mp4 TH4.mp4, CH_REC/CH_CLIP, WK_REC/WK_CLIP, tx/ok_TH*.json"""
import sys, re, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import promocut as P
P.YEL = (255, 201, 51)                      # House Premium: active word gold #FFC933
W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def norm(w): return re.sub(r"[^a-z0-9'$]", '', w.lower())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def load(th):
    raw = [[a, b, t.strip()] for a, b, t in json.load(open(f'tx/ok_{th}.json'))]; out = []
    for a, b, t in raw:
        n = norm(t)
        if t.startswith('.') and out: out[-1][1] = b; out[-1][2] += t; continue          # ".com." joins "oraku"
        if n in ('oracu', 'oracoo', 'oraco', 'orako', 'oracku'): t = 'Oraku' + re.sub(r"^[A-Za-z]+", '', t)
        out.append([a, b, t])
    for i in range(len(out) - 1):                  # "Oraku at Oraku .com": the second one is the web address
        if out[i+1][2].startswith('.com') and norm(out[i][2]).startswith('oraku'): out[i][2] = 'oraku' + out[i][2][5:]
    for w in out:
        if w[2].lower().startswith('oraku') and out.index(w) > 0 and norm(out[out.index(w)-1][2]) == 'at' and not w[2].startswith('oraku'): w[2] = 'oraku' + w[2][5:]
    return out
def tighten(words, allw, d, gap=0.35, head=0.12, tail=0.28):
    def pe(w): i = allw.index(w); return allw[i-1][1] if i > 0 else 0.0
    def ns(w): i = allw.index(w); return allw[i+1][0] if i + 1 < len(allw) else d
    ec = lambda w: max(w[1] + 0.03, min(w[1] + tail, ns(w) - 0.02, d)); sc = lambda w: max(0.0, min(w[0] - 0.02, max(w[0] - head, pe(w) + 0.01)))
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
SCR = 'crop=720:1280:0:150'                           # phone screen recording 720x1566 -> 9:16 page area (no status bar / Safari bar)
V = {
 'barber': dict(th='TH2', out='oraku-r2-barber-revision', clip='ok/a/CH_CLIP.mp4', pill1=('Salon promo.', 'Zero filming'), pill_word='One sentence', pills=[('never picked up', 'No camera')],
   ins=[('typed in one sentence', -0.1, 1.2, 'ok/a/CH_REC.mp4', 2.3, 1.0), ('so i typed in one sentence', 1.0, 3.9, 'ok/a/CH_REC.mp4', 8.8, 0.82), ('this is what it made', -0.05, 3.0, 'ok/a/CH_CLIP.mp4', 1.0, 1.0, 'clip')]),
 'walk': dict(th='TH4', out='oraku-r2-walk-revision', clip='ok/a/WK_CLIP.mp4', pill1=('Is it actually fast?', None), pill_word='One sentence', pills=[('just described it', 'No filming, no editing')],
   ins=[('typed one sentence', -0.1, 1.9, 'ok/a/WK_REC.mp4', 9.0, 1.0), ('a man walking his', 0.0, 2.3, 'ok/a/WK_REC.mp4', 8.0, 1.0), ('hit generate and', 0.0, 3.0, 'ok/a/WK_REC.mp4', 13.0, 1.6), ('the video existed', -0.15, 2.0, 'ok/a/WK_CLIP.mp4', 1.0, 1.0, 'clip')]),
}
_d0 = ImageDraw.Draw(Image.new('RGB', (4, 4)))
def pill_img(l1, l2=None, dark=False, size=30):
    f1 = ImageFont.truetype(FX, size); f2 = ImageFont.truetype(FB, int(size * 0.72)); w = int(max(_d0.textlength(l1, font=f1), _d0.textlength(l2 or '', font=f2))) + 48
    h = int(size * 1.25 + (size * 0.95 if l2 else 0)) + 30; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(16, 16, 16, 235) if dark else (255, 255, 255, 245)); col = (255, 255, 255) if dark else (14, 14, 14)
    d.text((24, 12), l1, font=f1, fill=col + (255,))
    if l2: d.text((24, 12 + size * 1.25), l2, font=f2, fill=(255, 255, 255, 230) if dark else (80, 80, 80, 255))
    return im
def render(key):
    c = V[key]; th = f"ok/a/{c['th']}.mp4"; allw = load(c['th']); d = dur(th); segs = tighten(allw, allw, d)
    s_, e_ = segs[-1]; segs[-1] = (s_, min(d, allw[-1][1] + 0.5))
    for i in range(1, len(segs)):
        a, b = segs[i-1], segs[i]
        if b[0] < a[1]: m = (a[1] + b[0]) / 2; segs[i-1] = (a[0], m); segs[i] = (m, b[1])
    fc = []; lab = ''; words = []; off = 0.0
    for k, (s, e) in enumerate(segs):
        fl = 0.15 if k == len(segs) - 1 else 0.012
        fc.append(f'[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v{k}]')
        fc.append(f'[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e-s-fl,0):.3f}:d={fl}[a{k}]')
        lab += f'[v{k}][a{k}]'
        for a, b, t in allw:
            if a >= s - 0.03 and b <= e + 0.06: words.append([a - s + off, b - s + off, t])
        off += e - s
    EXT = 1.5
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v0][a0];[v0]tpad=stop_mode=clone:stop_duration={EXT}[v];[a0]apad=pad_dur={EXT},{AF}[a]')
    base = f'build/ok_{key}.mp4'; total = off + EXT
    r = subprocess.run(['ffmpeg','-v','error','-y','-i',th,'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-t',f'{total:.2f}','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',base],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit
    ins = []; t_prev = 0
    for it in c['ins']:
        ph, o, ln, src, ss, sp = it[:6]; kind = it[6] if len(it) > 6 else 'scr'; a = find(words, ph)[0] + o; a = max(a, t_prev if kind == 'scr' else 0.2)
        ins.append((a, min(a + ln, total - EXT + 0.1), src, ss, sp, kind)); t_prev = ins[-1][1]
    ins.append((off + 0.05, total - 0.02, c['clip'], 6.0 if key == 'barber' else 4.0, 1.0, 'clip'))          # end beat: the finished clip behind the web address
    print(key, 'dur', round(total, 1), 'inserts', [(round(a, 1), round(b, 1), s.split('/')[-1], k) for a, b, s, _, _, k in ins])
    cmd = ['ffmpeg','-v','error','-y','-i',base]; fcs = []; cur = '[0:v]'
    for k, (a, b, src, ss, sp, kind) in enumerate(ins, 1):
        need = (b - a + 0.3) * sp; cmd += ['-ss', f'{ss}', '-t', f'{need:.2f}', '-i', src]
        crop = SCR if kind == 'scr' else 'scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280'
        fcs.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{sp}+{a}/TB,fps={FPS},scale=720:-2:in_range=pc:out_range=tv,{crop},setsar=1,format=yuv420p[i{k}]" if kind == 'scr' else f"[{k}:v]setpts=(PTS-STARTPTS)/{sp}+{a}/TB,fps={FPS},{crop},setsar=1,format=yuv420p[i{k}]")
        fcs.append(f"{cur}[i{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[o{k}]"); cur = f'[o{k}]'
    tmp = f'build/ok_{key}_ins.mp4'
    r = subprocess.run(cmd + ['-filter_complex', ';'.join(fcs), '-map', cur, '-map', '0:a', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', tmp], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1200:]); raise SystemExit
    scr = [(a, b) for a, b, s, _, _, k in ins if k == 'scr']; s0 = min(a for a, b in scr); s1 = max(b for a, b in scr)
    P1 = pill_img(*c['pill1']); PW = pill_img(c['pill_word'], dark=True); PEND = pill_img('oraku.com', dark=True, size=34)
    clos = find(words, 'go try')[0]
    mid = [(find(words, ph)[0] - 0.1, min(find(words, ph)[1] + 0.9, clos - 0.25), pill_img(txt, dark=True)) for ph, txt in c['pills']]
    cs = P.chunks(words); out = f"out/{c['out']}.mp4"
    rd = subprocess.Popen(['ffmpeg','-v','error','-i',tmp,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',tmp,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        if t < min(s0 - 0.3, 4.5): fr.alpha_composite(P1, (24, 60))
        elif s0 <= t < s1: fr.alpha_composite(PW, ((W - PW.width) // 2, 60))
        for a_, b_, im in mid:
            if a_ <= t < b_: fr.alpha_composite(im, ((W - im.width) // 2, 60)); break
        if t >= clos - 0.1: fr.alpha_composite(PEND, ((W - PEND.width) // 2, 60))
        for j, ch in enumerate(cs):
            s0_ = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs): en = min(en, cs[j+1][0][0])
            if s0_ <= t < en and t < off + 0.1:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0); fr = Image.alpha_composite(fr, P.caption_img(ch, act, 880)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); json.dump(words, open(f'build/ok_{key}_words.json', 'w')); print(out, round(n / FPS, 1), 's')
if __name__ == '__main__': render(sys.argv[1])
