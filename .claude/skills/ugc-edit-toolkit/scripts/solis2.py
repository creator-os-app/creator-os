import sys, os, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '.')
import solis, promocut as P
W, H, FPS = 720, 1280, 30
B = 'sxb/'
# (t0, t1, clip, start-in-clip, crop-y or None)   phone recordings are 720x1566: crop 1280 rows from y=150 (drops status bar + toolbar)
INS = {
 'solisrx-a-qmax': [(17.2, 20.2, 'homeqmax', 20.0, 185), (21.4, 24.4, 'door', 4.4, None), (26.6, 29.4, 'couch', 11.0, None)],
 'solisrx-b-platform': [(15.0, 18.0, 'homeqmax', 20.0, 185), (26.0, 29.0, 'door', 4.4, None)],
}
def run(name):
    comb = f'build/{name}_comb.mp4'; words = json.load(open(f'build/{name}_words.json'))
    ins = INS[name]; cmd = ['ffmpeg', '-v', 'error', '-y', '-i', comb]; fc = []; cur = '[0:v]'
    for k, (a, b, clip, cs, cy) in enumerate(ins, 1):
        cmd += ['-i', f'{B}{clip}.mp4']
        crop = f'crop=720:1230:0:{cy},' if cy is not None else ''
        fc.append(f'[{k}:v]trim=start={cs}:duration={b - a},setpts=PTS-STARTPTS+{a}/TB,fps={FPS},{crop}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[b{k}]')
        fc.append(f"{cur}[b{k}]overlay=enable='between(t,{a},{b})':eof_action=pass[o{k}]"); cur = f'[o{k}]'
    out2 = f'build/{name}_bro.mp4'
    r = subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', cur, '-map', '0:a', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out2], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1000:]); raise SystemExit
    clean = f'out/{name}-broll-clean.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out2, '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', clean])
    cs_ = P.chunks(words); cap = f'out/{name}-broll-review.mp4'
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', out2, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', out2, '-map', '0:v', '-map', '1:a',
                           '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', cap], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        for j, ch in enumerate(cs_):
            s0 = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs_): en = min(en, cs_[j + 1][0][0])
            if s0 <= t < en:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0)
                fr = Image.alpha_composite(fr, P.caption_img(ch, act, P.CAP_Y_HEAD)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); print(cap, n)
if __name__ == '__main__':
    run(sys.argv[1])
