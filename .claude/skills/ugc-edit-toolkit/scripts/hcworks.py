"""HumeCare December batch: talking head + Clean Minimal captions, brand text always "HumeCare+" (spoken name stays HumeCare), no product, no title, no music.
python3 hcworks.py <v1|v2|v3> take.mp4 outname"""
import sys, re, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '.')
import lmworks as L
W, H, FPS = 720, 1280, 30
BRAND = 'HumeCare+'
def clean_words(raw):
    out = []; i = 0
    while i < len(raw):
        a, b, t = raw[i]; core = re.sub(r"[^A-Za-z]", '', t).lower(); tail = re.sub(r"^[A-Za-z]+", '', t)
        nxt = raw[i+1] if i + 1 < len(raw) else None; ncore = re.sub(r"[^A-Za-z]", '', nxt[2]).lower() if nxt else ''
        if core in ('hume', 'human', 'cume', 'humes', 'hue', 'huma') and ncore == 'care': out.append([a, nxt[1], BRAND + re.sub(r"^[A-Za-z]+", '', nxt[2])]); i += 2; continue
        if core in ('humecare', 'humeare', 'humancare', 'humecares', 'humare'): out.append([a, b, BRAND + tail]); i += 1; continue
        if core == 'glp' and nxt and nxt[2].startswith('-'): out.append([a, nxt[1], 'GLP' + nxt[2]]); i += 2; continue
        if t.startswith('-') and out: out[-1][1] = b; out[-1][2] += t; i += 1; continue
        if re.sub(r'[^0-9]', '', t) == '500': t = '$500'
        if re.sub(r'[^0-9]', '', t) == '24' and nxt and ncore == 'seven': out.append([a, nxt[1], '24/7']); i += 2; continue
        out.append([a, b, t]); i += 1
    return out
def build(key, take, outname):
    raw = json.load(open(f'tx/hc2_{key}.json')); words = clean_words(raw); d = L.dur(take)
    segs = L.tighten(words, words, d); s_, e_ = segs[-1]; segs[-1] = (s_, min(d, words[-1][1] + 0.55))
    for i in range(1, len(segs)):
        a, b = segs[i-1], segs[i]
        if b[0] < a[1]: m = (a[1] + b[0]) / 2; segs[i-1] = (a[0], m); segs[i] = (m, b[1])
    fc = []; lab = ''; ow = []; off = 0.0
    for k, (s, e) in enumerate(segs):
        fl = 0.15 if k == len(segs) - 1 else 0.012
        fc.append(f'[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v{k}]')
        fc.append(f'[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e-s-fl,0):.3f}:d={fl}[a{k}]')
        lab += f'[v{k}][a{k}]'
        for a, b, t in words:
            if a >= s - 0.03 and b <= e + 0.06: ow.append([a - s + off, b - s + off, t])
        off += e - s
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v0][a0];[v0]tpad=stop_mode=clone:stop_duration=0.4[v];[a0]apad=pad_dur=0.4,{L.AF}[a]')
    base = f'build/hc2_{key}.mp4'; total = off + 0.4
    r = subprocess.run(['ffmpeg','-v','error','-y','-i',take,'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-t',f'{total:.2f}','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k',base],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit
    cs = L.phrases(ow); out = f'out/{outname}.mp4'
    rd = subprocess.Popen(['ffmpeg','-v','error','-i',base,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',base,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.25
            if j + 1 < len(cs): en = min(en, cs[j+1][0][0])
            if s0 <= t < en: lay, y = L.cap_layer(ch, t - s0); fr.alpha_composite(lay, (0, y)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); json.dump(ow, open(f'build/hc2_{key}_words.json', 'w')); print(out, round(n / FPS, 1), 's; cuts', len(segs) - 1); print(' '.join(t for a, b, t in ow))
if __name__ == '__main__': build(*sys.argv[1:4])
