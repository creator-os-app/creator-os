"""find frames where a "study AI trends" note is visible (template NCC). python3 aidet.py  -> build/ai_<src>.json  [(t, score, y)]"""
import subprocess, json, numpy as np
from PIL import Image
def gray(path, t=None):
    cmd = ['ffmpeg','-v','error','-y'] + (['-ss', str(t)] if t is not None else []) + ['-i', path, '-frames:v', '1', '-vf', 'format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout; return np.frombuffer(raw, np.uint8).reshape(1566, 720).astype(np.float32)
def make_tpl(src, t, box):
    g = gray(src, t); x0, y0, x1, y1 = box; return g[y0:y1, x0:x1].copy()
def ncc(img, tpl):
    th, tw = tpl.shape; H, W = img.shape
    t = tpl - tpl.mean(); tn = np.sqrt((t ** 2).sum())
    s = (int(2 ** np.ceil(np.log2(H + th))), int(2 ** np.ceil(np.log2(W + tw))))
    img64 = img.astype(np.float64); F = np.fft.rfft2(img64, s); T = np.fft.rfft2(t.astype(np.float64), s)
    corr = np.fft.irfft2(F * np.conj(T), s)[:H - th + 1, :W - tw + 1]
    img = img.astype(np.float64); ii = np.pad(img.cumsum(0).cumsum(1), ((1, 0), (1, 0))); i2 = np.pad((img ** 2).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    def box(a): return a[th:, tw:] - a[:-th, tw:] - a[th:, :-tw] + a[:-th, :-tw]
    n = th * tw; sm = box(ii); sq = box(i2); var = np.maximum(sq - sm ** 2 / n, 1e-3)
    r = corr / (tn * np.sqrt(var)); return r
def scan(path, tpl, t0, t1, step=0.1):
    out = []
    raw = subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(t1-t0),'-i',path,'-vf',f'fps={1/step},format=gray','-f','rawvideo','-'],capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1566, 720).astype(np.float32)
    for i, g in enumerate(fr):
        r = ncc(g, tpl); y, x = np.unravel_index(np.argmax(r), r.shape); out.append((round(t0 + i * step, 2), round(float(r[y, x]), 3), int(y), int(x)))
    return out
if __name__ == '__main__':
    ft = make_tpl('mc/FEED2.mp4', 43.5, (60, 808, 285, 842)); tt = make_tpl('mc/THREAD.mp4', 26.6, (308, 836, 545, 870))
    # self-check
    print('self feed', scan('mc/FEED2.mp4', ft, 43.4, 43.6)[:1], 'self thread', scan('mc/THREAD.mp4', tt, 26.5, 26.7)[:1])
    json.dump(scan('mc/FEED2.mp4', ft, 0, 58.8), open('build/ai_FEED2.json', 'w'))
    json.dump(scan('mc/THREAD.mp4', tt, 0, 28.2), open('build/ai_THREAD.json', 'w'))
    for n in ['FEED2', 'THREAD']:
        d = json.load(open(f'build/ai_{n}.json')); hit = [(t, s, y) for t, s, y, x in d if s > 0.55]
        print(n, 'frames', len(d), 'hits>0.55', len(hit)); 
        # intervals
        iv = []; 
        for t, s, y in hit:
            if iv and t - iv[-1][1] <= 0.25: iv[-1][1] = t; iv[-1][2] = (min(iv[-1][2][0], y), max(iv[-1][2][1], y))
            else: iv.append([t, t, (y, y)])
        print(' AI-visible intervals (t0,t1,(ymin,ymax)):', [(a, b, yr) for a, b, yr in iv])
