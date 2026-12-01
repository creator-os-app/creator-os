"""Earth Wave round 2: his tight cuts as the spine + B-roll inserts + captions. python3 ewworks.py <barber|ingredients>
needs ew/CUT1.mp4 CUT2.mp4 (spines), ew/STY1 STY2 CLOSE TOPJAR LABEL (inserts), tx/ew_CUT1.json CUT2.json"""
import sys, re, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import promocut as P
W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
CAP_Y = 880          # ~30% up from the bottom
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower())
def load(spine):
    raw = [[a, b, t.strip()] for a, b, t in json.load(open(f'tx/ew_{spine}.json'))]; out = []
    for a, b, t in raw:
        if out and t.startswith('-'): out[-1][1] = b; out[-1][2] += t; continue
        n = norm(t)
        if n.startswith('earthwave'): t = 'Earth Wave' + t[len('Earthwave'):]
        if n == 'holds': t = 'hold'
        out.append([a, b, t])
    return out
def find(words, phrase):
    toks = [norm(x) for x in phrase.split()]; t = [norm(x[2]) for x in words]
    for i in range(len(t) - len(toks) + 1):
        if t[i:i + len(toks)] == toks: return words[i][0], words[i + len(toks) - 1][1]
    raise SystemExit('phrase not found: ' + phrase)
V = {
 'barber': dict(spine='CUT1', tail=('RAWB',62.35,1.0), out='earth-wave-barber-v1', ins=[
    ('put on my own', 0.0, 1.3, 'STY1', 26.0), ('restyle it hours later', 0.0, 3.0, 'STY1', 30.0),
    ('matte natural finish', 0.1, 2.0, 'STY2', 62.0), ('90 days in one jar', -0.05, 2.3, 'TOPJAR', 2.0)]),
 'ingredients': dict(spine='CUT2', tail=('CLOSE',20.48,0.78), out='earth-wave-ingredients-v1', ins=[
    ('grassfed beef tallow', -0.1, 3.3, 'LABEL', 0.5), ('tiny scoop warm', -0.05, 0.9, 'STY1', 14.2),
    ('warm it up', 0.0, 0.9, 'STY1', 20.0), ("then you're done", 0.0, 0.9, 'STY1', 24.5),
    ('check out earthwave', 0.0, 2.9, 'CLOSE', 18.4)]),
}
def render(key):
    c = V[key]; sp = f"ew/{c['spine']}.mp4"; words = load(c['spine'])
    tl, ts, tn = c['tail']
    d0 = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', sp], capture_output=True, text=True).stdout)
    d = d0 + tn
    base = f'build/ew_{key}_base.mp4'
    # his cuts end the instant the last word does: let the natural end of the take play out (same take, continues from where the cut stops)
    f0 = f'[0:v]scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v0];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];'
    f1 = f'[1:v]scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v1];[1:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st={max(tn-0.25,0):.2f}:d=0.25[a1];'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sp, '-ss', f'{ts}', '-t', f'{tn}', '-i', f'ew/{tl}.mp4', '-filter_complex', f0 + f1 + f'[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a2];[a2]{AF}[a]',
                        '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', base], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit
    ins = []
    for ph, off, ln, clip, ss in c['ins']:
        a = find(words, ph)[0] + off; ins.append((max(a, 0.2), min(a + ln, d - 0.05), clip, ss))
    print(key, 'dur', round(d, 1), 'inserts', [(round(a, 1), round(b, 1), cl) for a, b, cl, _ in ins])
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', base]; fc = []; cur = '[0:v]'
    for k, (a, b, clip, ss) in enumerate(ins, 1):
        cmd += ['-ss', f'{ss}', '-t', f'{b - a + 0.2:.2f}', '-i', f'ew/{clip}.mp4']
        fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{a}/TB,fps={FPS},scale={W}:{H}:in_range=pc:out_range=tv,setsar=1,format=yuv420p[i{k}]")
        fc.append(f"{cur}[i{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[o{k}]"); cur = f'[o{k}]'
    tmp = f'build/ew_{key}_ins.mp4'
    r = subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', cur, '-map', '0:a', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', tmp], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1000:]); raise SystemExit
    cs = P.chunks(words); out = f"out/{c['out']}.mp4"
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', tmp, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', tmp, '-map', '0:v', '-map', '1:a',
                           '-vf', 'scale=1080:1920:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs): en = min(en, cs[j + 1][0][0])
            if s0 <= t < en:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0)
                fr = Image.alpha_composite(fr, P.caption_img(ch, act, CAP_Y)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); json.dump(words, open(f'build/ew_{key}_words.json', 'w')); print(out, n, 'frames')
if __name__ == '__main__': render(sys.argv[1])
