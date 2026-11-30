import sys, os, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '.')
import promocut as P

W, H, FPS = 720, 1280, 30
CFG = {
    1: dict(take='mu/m1.mp4', tx='tx/m1.json', kind='green', drop_after=24.05, fix={}),
    2: dict(take='mu/m2.mp4', tx='tx/m2.json', kind='orange', drop_after=99, fix={'planning': 'planting'}),
    3: dict(take='mu/m3.mp4', tx='tx/m3.json', kind='orange', drop_after=99, fix={'planning': 'planting'}),
}


def small_frames(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={FPS},scale=72:128', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 128, 72, 3).astype(int)


def pack_area(a, kind):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if kind == 'green':
        m = (g > r + 30) & (g > b + 40) & (g > 110)
    else:
        m = (r > 215) & (g > 90) & (g < 160) & (b < 70)
    return m.mean(axis=(1, 2))


def best_window(area, secs=1.0, skip_end=2.0):
    n = int(secs * FPS); best = (-1, 0)
    k = np.convolve(area, np.ones(n), 'valid') / n
    for i in range(len(k)):
        if i / FPS > len(area) / FPS - skip_end: break
        if k[i] > best[0]: best = (k[i], i)
    return best[1] / FPS, best[0]


def render(i, out):
    cfg = CFG[i]
    words = []
    for s, e, t in json.load(open(cfg['tx'])):
        if s >= cfg['drop_after']: continue
        t = cfg['fix'].get(t.strip(), t)
        if t.strip().lower().startswith('munchies'):
            t = 'Munchies' + t.strip()[8:]
        words.append([s, e, t])
    sm = small_frames(cfg['take'])
    area = pack_area(sm, cfg['kind'])
    first = [k for k, v in enumerate(area) if v > 0.03]
    c0, score = best_window(area)
    print('pack first seen', round(first[0] / FPS, 2) if first else None, 'cutaway from', round(c0, 2), 'score', round(score, 3))
    cs = P.chunks(words)
    # sentence-based punch-ins (alternate sentences)
    sents = []; st = None
    for k, (s, e, t) in enumerate(words):
        if st is None: st = s
        if t[-1] in '.?!' or k == len(words) - 1:
            sents.append((st, e)); st = None
    zooms = [(a, b) for j, (a, b) in enumerate(sents) if j % 2 == 1]
    CUT = 1.0
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', cfg['take'], '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    cu = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{c0:.3f}', '-t', f'{CUT:.3f}', '-i', cfg['take'], '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', cfg['take'], '-map', '0:v', '-map', '1:a', '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '16',
                           '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS
        base = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
        if t < CUT:
            cb = cu.stdout.read(W * H * 3)
            if len(cb) == W * H * 3:
                base = Image.fromarray(np.frombuffer(cb, np.uint8).reshape(H, W, 3).copy())
                z = 1.0 + 0.08 * (t / CUT)       # slow push-in on the product
                w2, h2 = W / z, H / z
                base = base.crop((int((W - w2) / 2), int((H - h2) / 2), int((W + w2) / 2), int((H + h2) / 2))).resize((W, H), Image.BICUBIC)
        elif any(a <= t < bb for a, bb in zooms):
            z = 1.14; w2, h2 = W / z, H / z
            y0 = int(min(max(470 - h2 / 2, 0), H - h2))
            base = base.crop((int((W - w2) / 2), y0, int((W + w2) / 2), int(y0 + h2))).resize((W, H), Image.BICUBIC)
        frame = base.convert('RGBA')
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs): en = min(en, cs[j + 1][0][0])
            if s0 <= t < en:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0)
                frame = Image.alpha_composite(frame, P.caption_img(ch, act, P.CAP_Y_HEAD)); break
        wr.stdin.write(frame.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); cu.terminate()
    print(out, n, 'frames')


if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    render(int(sys.argv[1]), sys.argv[2])
