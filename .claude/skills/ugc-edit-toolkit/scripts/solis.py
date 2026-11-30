import sys, os, re, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '.')
import promocut as P
P.YEL = (255, 255, 255)          # plain white captions (no highlight colour)

W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
SX = 'sx/'


def fix_words(words):
    # merge hyphen continuation tokens: "face" "-to" "-face" -> "face-to-face"
    mw = []
    for s, e, t in words:
        t = t.strip()
        if t.startswith('-') and mw: mw[-1] = [mw[-1][0], e, mw[-1][2] + t]
        else: mw.append([s, e, t])
    out = []; i = 0
    while i < len(mw):
        s, e, t = mw[i]; core = re.sub(r'[^A-Za-z-]', '', t).lower(); punct = re.sub(r'^[A-Za-z0-9\'-]+', '', t)
        nxt = mw[i + 1] if i + 1 < len(mw) else None
        if core in ('solus', 'solace', 'solis') and nxt and re.sub(r'[^A-Za-z]', '', nxt[2]).lower() == 'rx':
            out.append([s, nxt[1], 'SOLISRX' + re.sub(r'^[A-Za-z]+', '', nxt[2])]); i += 2; continue
        if core in ('solusrx', 'solacerx', 'solisrx'):
            out.append([s, e, 'SOLISRX' + punct]); i += 1; continue
        if re.fullmatch(r'q-?max', core):
            out.append([s, e, 'QMAX' + punct]); i += 1; continue
        if core == 'directile':
            out.append([s, e, 'Erectile' + punct]); i += 1; continue
        out.append([s, e, t]); i += 1
    return out


def dur(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout)


def build(name, parts, outdir='out'):
    """parts: list of (clip name, trim_end_seconds or None)."""
    os.makedirs(outdir, exist_ok=True); os.makedirs('build', exist_ok=True)
    words = []; off = 0.0; inputs = []; fc = []; labels = ''
    for k, (cn, trim) in enumerate(parts):
        w = fix_words(json.load(open(f'tx/sx_{cn}.json')))
        if trim is not None: w = [x for x in w if x[1] <= trim + 0.05]
        d = trim if trim is not None else dur(f'{SX}{cn}.mp4')
        words += [[s + off, e + off, t] for s, e, t in w]
        inputs += (['-t', f'{d:.3f}', '-i', f'{SX}{cn}.mp4'])
        fc.append(f'[{k}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{k}]')
        fc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo[a{k}]')
        labels += f'[v{k}][a{k}]'; off += d
    fc.append(f'{labels}concat=n={len(parts)}:v=1:a=1[v][a0]')
    fc.append(f'[a0]{AF}[a]')
    comb = f'build/{name}_comb.mp4'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                        '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', comb], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1200:]); raise SystemExit
    total = dur(comb); print(name, 'combined', round(total, 2), 's, words', len(words))
    # clean version (no captions, text or music)
    clean = f'{outdir}/{name}-clean.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', comb, '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', clean])
    # captioned version
    cs = P.chunks(words)
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', comb, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    cap = f'{outdir}/{name}-review.mp4'
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', comb,
                           '-map', '0:v', '-map', '1:a', '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
                           '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', cap], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS
        frame = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs): en = min(en, cs[j + 1][0][0])
            if s0 <= t < en:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0)
                frame = Image.alpha_composite(frame, P.caption_img(ch, act, P.CAP_Y_HEAD)); break
        wr.stdin.write(frame.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait()
    json.dump(words, open(f'build/{name}_words.json', 'w'))
    print(cap, n, 'frames')
    return words


def hook_pick(cands, main):
    def fr(path, t):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', path, '-frames:v', '1', '-vf', 'scale=36:64,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).astype(float)
    m0 = fr(f'{SX}{main}.mp4', 0.0); best = None
    for c in cands:
        last = max(0, dur(f'{SX}{c}.mp4') - 0.1)
        d = np.abs(fr(f'{SX}{c}.mp4', last) - m0).mean(); print('hook', c, 'last-frame diff vs main start', round(d, 1))
        if best is None or d < best[0]: best = (d, c)
    return best[1]


if __name__ == '__main__':
    which = sys.argv[1]
    if which == 'A':
        build('solisrx-a-qmax', [('cutai-3', None)])
    elif which == 'B0':
        build('solisrx-b-platform', [('extra-1', None)])
    else:
        hook = hook_pick(['extra-5', 'extra-8'], 'extra-1')
        hw = json.load(open(f'tx/sx_{hook}.json')); hend = hw[-1][1] + 0.25
        print('using hook', hook, 'trim', round(hend, 2))
        build('solisrx-b-platform', [(hook, hend), ('extra-1', None)])
