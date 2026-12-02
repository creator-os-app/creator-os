"""Oraku round 3 (action batch). python3 ok3works.py <mc|bx|pl|car>
his talking head (exact words) + Seedance 2.5 generation recording + finished clip, House Premium captions.
Rules: Oraku only in his spoken closing (no on-screen pills/text with the name), no padding/stretching, clip audio kept low under his voice."""
import sys, re, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import promocut as P
P.YEL = (255, 201, 51)
W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
def norm(w): return re.sub(r"[^a-z0-9'$]", '', w.lower())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def load(k):
    raw = [[a, b, t.strip()] for a, b, t in json.load(open(f'tx/okb_{k}.json'))]; out = []; i = 0
    while i < len(raw):
        a, b, t = raw[i]; n = norm(t); n1 = norm(raw[i+1][2]) if i + 1 < len(raw) else ''; tail = re.sub(r"^[A-Za-z0-9']+", '', t)
        if n in ('seed', 'sea') and n1 == 'dance': out.append([a, raw[i+1][1], 'Seedance' + re.sub(r"^[A-Za-z0-9']+", '', raw[i+1][2])]); i += 2; continue
        if t.startswith('.') and out and not t.startswith('.com'): out[-1][1] = b; out[-1][2] += t; i += 1; continue
        if t.startswith('.com') and out: out[-1][1] = b; out[-1][2] += t; i += 1; continue
        if n in ('oracu', 'oracoo', 'orakoo', 'oraco', 'orako', 'oracku'): t = 'Oraku' + tail
        out.append([a, b, t]); i += 1
    for j in range(1, len(out)):                    # second "Oraku" is the web address: oraku.com
        if out[j][2].lower().startswith('oraku') and '.com' in out[j][2]: out[j][2] = 'oraku' + out[j][2][5:]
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
SCR = 'crop=720:1280:0:150'
# (start phrase, start offset, end phrase, end offset, source, source start, speed, kind)
V = {
 'mc': dict(out='oraku-r3-motorcycle-review', rec='ok/b/REC_mc.mp4', clip='ok/b/CLIP_mc.mp4', ins=[
    ('a rider', -0.05, 'golden hour', 0.1, 'clip', 0.0, 1.0),
    ('i typed one prompt', -0.1, 'prompt', 0.25, 'rec', 8.4, 1.0), ('picked', -0.1, 'seedance 2.5', 0.1, 'rec', 11.5, 1.0),
    ('and it tracked', -0.05, 'generated', 0.2, 'clip', 2.8, 1.0)]),
 'bx': dict(out='oraku-r3-boxing-review', rec='ok/b/REC_bx.mp4', clip='ok/b/CLIP_bx.mp4', ins=[
    ('i wrote one prompt', -0.1, 'light', 0.25, 'rec', 5.2, 1.0),
    ('built the entire scene', -0.7, 'scene', 0.0, 'rec', 11.5, 2.0),
    ('and it looks like', -0.05, 'right now', 0.1, 'clip', 0.2, 1.0)]),
 'pl': dict(out='oraku-r3-pool-review', rec='ok/b/REC_pl.mp4', clip='ok/b/CLIP_pl.mp4', ins=[
    ('a resort dive', -0.05, 'the air', 0.15, 'clip', 0.0, 1.0),
    ('i described it', -0.1, 'phone', 0.25, 'rec', 5.2, 1.0),
    ('and it nailed', -0.05, 'all of it', 0.1, 'clip', 4.6, 1.0)]),
 'car': dict(out='oraku-r3-car-review', rec='ok/b/REC_car.mp4', clip='ok/b/CLIP_car.mp4', ins=[
    ('vintage muscle car', -0.05, 'intersection', 0.2, 'clip', 0.0, 1.0),
    ('one prompt', -0.1, 'seedance 2.5', 0.3, 'rec', 7.9, 1.0),
    ('and it shot', -0.05, 'commercial', 0.15, 'clip', 5.0, 1.0)]),
}
def render(key):
    c = V[key]; th = f'ok/b/TH_{key}.mp4'; allw = load(key); d = dur(th); segs = tighten(allw, allw, d)
    s_, e_ = segs[-1]; segs[-1] = (s_, min(d, allw[-1][1] + 0.4))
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
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v][a0];[a0]{AF}[a]')
    base = f'build/ok3_{key}.mp4'; total = off
    r = subprocess.run(['ffmpeg','-v','error','-y','-i',th,'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',base],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit
    ins = []
    for sp_, so, ep_, eo, kind, ss, spd in c['ins']:
        a = find(words, sp_)[0] + so; b = find(words, ep_)[1] + eo; ins.append((max(a, 0.2), min(b, total - 0.05), c['rec'] if kind == 'rec' else c['clip'], ss, spd, kind))
    print(key, 'dur', round(total, 1), 'inserts', [(round(a, 1), round(b, 1), k) for a, b, s, _, _, k in ins])
    cmd = ['ffmpeg','-v','error','-y','-i',base]; fcs = []; cur = '[0:v]'; ach = []
    for k, (a, b, src, ss, spd, kind) in enumerate(ins, 1):
        need = (b - a + 0.3) * spd; cmd += ['-ss', f'{ss}', '-t', f'{need:.2f}', '-i', src]
        if kind == 'rec': fcs.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{spd}+{a}/TB,fps={FPS},scale=720:-2:in_range=pc:out_range=tv,{SCR},setsar=1,format=yuv420p[i{k}]")
        else:
            fcs.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{spd}+{a}/TB,fps={FPS},scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,format=yuv420p[i{k}]")
            fcs.append(f"[{k}:a]atrim=0:{b - a:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume=0.14,afade=t=out:st={max(b - a - 0.25, 0):.3f}:d=0.25,adelay={int(a * 1000)}|{int(a * 1000)}[ca{k}]"); ach.append(f'[ca{k}]')
        fcs.append(f"{cur}[i{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[o{k}]"); cur = f'[o{k}]'
    if ach: fcs.append(f"[0:a]{''.join(ach)}amix=inputs={len(ach) + 1}:duration=first:normalize=0[am]"); amap = '[am]'
    else: amap = '0:a'
    tmp = f'build/ok3_{key}_ins.mp4'
    r = subprocess.run(cmd + ['-filter_complex', ';'.join(fcs), '-map', cur, '-map', amap, '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', tmp], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1200:]); raise SystemExit
    cs = P.chunks(words); out = f"out/{c['out']}.mp4"
    rd = subprocess.Popen(['ffmpeg','-v','error','-i',tmp,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',tmp,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs): en = min(en, cs[j+1][0][0])
            if s0 <= t < en:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0); fr = Image.alpha_composite(fr, P.caption_img(ch, act, 880)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); json.dump(words, open(f'build/ok3_{key}_words.json', 'w')); print(out, round(n / FPS, 1), 's')
if __name__ == '__main__': render(sys.argv[1])
