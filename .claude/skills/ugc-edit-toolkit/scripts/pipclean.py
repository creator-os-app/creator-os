import subprocess, numpy as np, sys, os
W, H = 238, 318
def box(a, r):
    k = 2 * r + 1
    p = np.pad(a, ((r, r), (r, r), (0, 0)), mode='edge')
    c = np.cumsum(np.cumsum(np.pad(p, ((1, 0), (1, 0), (0, 0))), 0), 1)
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)
def dil(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out
def clean(fr):
    a = fr.astype(np.float32)
    mx = a.max(axis=2); mn = a.min(axis=2)
    white = (mn > 190) & (mx - mn < 55)
    pink = (a[..., 0] > 190) & (a[..., 1] < 140) & (a[..., 2] > 80) & (a[..., 0] - a[..., 1] > 80)
    m = (white | pink)
    reg = np.zeros_like(m); reg[38:112, 110:] = True
    m &= reg
    if m.sum() < 4: return fr
    m = dil(m, 3)
    ok = (~m).astype(np.float32)[..., None]
    num = box(a * ok, 9); den = box(ok, 9)
    fill = num / np.maximum(den, 1e-3)
    for _ in range(2):
        fill2 = box(np.where(m[..., None], fill, a), 5)
        fill = np.where(m[..., None], fill2, fill)
    out = np.where(m[..., None], fill, a)
    return out.clip(0, 255).astype(np.uint8)
def run(src, dst):
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps=30,crop={W}:{H}:27:787', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        wr.stdin.write(clean(fr).tobytes()); n += 1
    wr.stdin.close(); wr.wait(); print(dst, n, 'frames')
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
