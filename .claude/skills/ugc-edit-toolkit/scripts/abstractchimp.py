"""Abstract Chimp (Fission) videos: S1 with 3 hooks, S2 direct-response cut; v1 = his footage only, v2 = + website product B-roll.
Run from the work dir (needs ac/t1..t8.mp4, tx/ac_t*.json, site/media/*).  python3 abstractchimp.py <name> <v1|v2>"""
import sys, os, re, json, subprocess
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import promocut as P

W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
M = 'site/media/'


def norm(w): return re.sub(r"[^a-z0-9'$]", '', w.lower())


def load_words(clip):
    raw = [[a, b, t.strip()] for a, b, t in json.load(open(f'tx/ac_t{clip}.json'))]
    out = []; i = 0
    while i < len(raw):
        a, b, t = raw[i]; n = norm(t); n1 = norm(raw[i + 1][2]) if i + 1 < len(raw) else ''; n2 = norm(raw[i + 2][2]) if i + 2 < len(raw) else ''
        tail = re.sub(r"^[A-Za-z0-9$'-]+", '', t)
        if n == 'abstract' and n1 in ('gym', 'chimp'):                      # "Abstract Gym" -> Abstract Chimp
            out.append([a, raw[i + 1][1], 'Abstract Chimp' + re.sub(r"^[A-Za-z0-9$'-]+", '', raw[i + 1][2])]); i += 2; continue
        if n == 'abstract' and n1 == 'to' and n2 in ('gym', 'chimp'):
            out.append([a, raw[i + 2][1], 'Abstract Chimp' + re.sub(r"^[A-Za-z0-9$'-]+", '', raw[i + 2][2])]); i += 3; continue
        if n == 'fission': t = 'Fission' + tail
        if n == 'than' and i + 1 < len(raw) and norm(raw[i + 1][2]) == 'your': t = 'then' + tail
        if n.isdigit() and n1 in ('hour', 'hours') and n == '10' and clip == 6: pass
        out.append([a, b, t]); i += 1
    # hook 6: "then it worked" -> "then I worked"
    if clip == 6:
        for k in range(len(out) - 1):
            if norm(out[k][2]) == 'it' and norm(out[k + 1][2]) == 'worked': out[k][2] = 'I'
    if clip == 2 and out and norm(out[-1][2]) == 'change': out[-1][2] = 'changer.'
    return out


def sentences(words):
    ss = []; cur = []
    for w in words:
        cur.append(w)
        if w[2][-1] in '.?!': ss.append(cur); cur = []
    if cur: ss.append(cur)
    return ss


def tighten(words, gap=0.30, head=0.07, tail=0.10):
    """-> list of (start,end) keep intervals in clip time, cutting pauses longer than gap"""
    iv = []; s = max(0, words[0][0] - head); prev = words[0]
    for w in words[1:]:
        if w[0] - prev[1] > gap: iv.append((s, prev[1] + tail)); s = w[0] - head
        prev = w
    iv.append((s, prev[1] + tail)); return iv


def plan(name):
    """returns segments [(clip, s, e)], fx dict"""
    hook = {'hookA-skeptic': 6, 'hookB-sidebyside': 7, 'hookC-prison': 4}
    segs = []
    if name.startswith('s1'):
        hc = hook[name[3:]]; w = load_words(hc); segs.append((hc, 0.0, w[-1][1] + 0.12))
        for s, e in tighten(load_words(3)): segs.append((3, s, e))
        demo = {3: [(6.0, 17.5)]}
    else:
        w = load_words(2); ss = sentences(w); drop = {2, 4, 13, 15}
        keep = [x for i, x in enumerate(ss) if i not in drop]
        flat = [x for s in keep for x in s]
        # tighten per kept sentence so removed sentences become cuts
        for s in keep:
            for a, b in tighten(s): segs.append((2, a, b))
        demo = {2: [(21.5, 36.0)]}
    return segs, demo


def build_base(name, out):
    segs, demo = plan(name)
    # never replay source audio at a join: where the next segment starts before the previous one ended, move the cut to the middle
    fixed = [list(segs[0])]
    for c, a, b in segs[1:]:
        pc, pa, pb = fixed[-1]
        if c == pc and a < pb:
            mid = (a + pb) / 2; fixed[-1][2] = mid; a = mid
        fixed.append([c, a, b])
    segs = [tuple(x) for x in fixed]
    clips = sorted({c for c, _, _ in segs}); idx = {c: i for i, c in enumerate(clips)}
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for c in clips: cmd += ['-i', f'ac/t{c}.mp4']
    fc = []; lab = ''; words = []; off = 0.0; dmap = []
    # word lists per clip
    W_ = {c: load_words(c) for c in clips}
    for k, (c, s, e) in enumerate(segs):
        i = idx[c]
        fc.append(f'[{i}:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H},fps={FPS},setsar=1[v{k}]')
        fc.append(f'[{i}:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.012,afade=t=out:st={max(e - s - 0.012, 0):.3f}:d=0.012[a{k}]')
        lab += f'[v{k}][a{k}]'
        for a, b, t in W_[c]:
            if a >= s - 0.03 and b <= e + 0.06: words.append([a - s + off, b - s + off, t])
        for (da, db) in demo.get(c, []):
            lo, hi = max(da, s), min(db, e)
            if hi > lo: dmap.append((lo - s + off, hi - s + off))
        off += e - s
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v][a0];[a0]{AF}[a]')
    r = subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', out], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit
    return words, dmap, off, segs


def find(words, phrase):
    toks = [norm(x) for x in phrase.split()]; t = [norm(x[2]) for x in words]
    for i in range(len(t) - len(toks) + 1):
        if t[i:i + len(toks)] == toks: return words[i][0], words[i + len(toks) - 1][1]
    return None


def clamp(a, b, dmap, minlen=0.7):
    for (da, db) in sorted(dmap):
        if a < db and b > da:       # overlaps a demo
            if a < da: b = min(b, da)
            else: a = max(a, db)
    return (a, b) if b - a >= minlen else None


def cues(name, words, dmap, total):
    """B-roll windows for v2: colourway photos only (no exercise video)"""
    out = []
    def add(a, b, kind, src, ss=0.0):
        r = clamp(a, b, dmap, 0.5)
        if r: out.append(dict(t0=r[0], t1=r[1], kind=kind, src=src, ss=ss))
    def seq(a, b, imgs):
        step = (b - a) / len(imgs)
        for k, im in enumerate(imgs): add(a + k * step, a + (k + 1) * step, 'img', M + im)
    C = ['black_1.jpg', 'cream_0.jpg', 'white_0.jpg']
    if name.startswith('s1'):
        g = find(words, 'all day every day'); d = find(words, 'walking my dog')
        if g and d: seq(g[0] - 0.1, d[1] + 0.15, ['black_4.jpg', 'cream_4.jpg', 'white_1.jpg', 'black_1.jpg'])
        p = find(words, 'Your feet are gonna')
        if p: seq(p[0] - 0.05, p[0] + 2.65, C)
    else:
        f = find(words, 'from Abstract Chimp')
        if f: add(f[0] - 0.4, f[1] + 0.1, 'img', M + 'black_0.jpg')
        p = find(words, 'only $85')
        if p: seq(p[0] - 0.1, p[0] + 2.3, C)
        g = find(words, 'absolute game changer')
        if g: seq(g[0] - 0.1, g[1] + 0.3, ['white_4.jpg', 'cream_1.jpg', 'black_0.jpg'])
    return out


def img_frame(path, k, n):
    im = Image.open(path).convert('RGB'); z = 0.98 + 0.08 * (k / max(n - 1, 1))
    w = int(790 * z); h = int(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    canvas = Image.new('RGB', (W, H), (255, 255, 255)); canvas.paste(im, ((W - w) // 2, (H - h) // 2 - 40)); return canvas


def render(name, ver):
    os.makedirs('build', exist_ok=True); os.makedirs('out', exist_ok=True)
    base = f'build/ac_{name}.mp4'; words, dmap, total, segs = build_base(name, base)
    ws = [[a, b, t] for a, b, t in words]; cs = P.chunks(ws)
    br = cues(name, words, dmap, total) if ver == 'v2' else []
    print(name, ver, 'duration', round(total, 1), 's; segments', len(segs), '; b-roll windows', [(round(x['t0'], 1), round(x['t1'], 1), os.path.basename(x['src'])) for x in br])
    # sentence-based punch-in on talking frames for S2 (hides jump cuts)
    sent_bounds = [(s[0][0], s[-1][1]) for s in sentences(ws)]
    zoom = [(a, b) for j, (a, b) in enumerate(sent_bounds) if j % 2 == 1] if name.startswith('s2') else []
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    outp = f'out/ac-{name}-{ver}.mp4'
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', base, '-map', '0:v', '-map', '1:a',
                           '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', outp], stdin=subprocess.PIPE)
    vids = {}; n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS
        fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
        cur = next((i for i, x in enumerate(br) if x['t0'] <= t < x['t1']), None)
        if cur is not None:
            x = br[cur]
            if x['kind'] == 'img': fr = img_frame(x['src'], int(round((t - x['t0']) * FPS)), int(round((x['t1'] - x['t0']) * FPS)))
            else:
                if cur not in vids:
                    vids[cur] = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{x['ss']:.2f}", '-t', f"{x['t1'] - x['t0'] + 0.2:.2f}", '-i', x['src'], '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
                vb = vids[cur].stdout.read(W * H * 3)
                if len(vb) == W * H * 3: fr = Image.fromarray(np.frombuffer(vb, np.uint8).reshape(H, W, 3).copy())
        elif any(a <= t < bb for a, bb in zoom):
            z = 1.12; w2, h2 = W / z, H / z; y0 = min(max(380 - h2 / 2, 0), H - h2)
            fr = fr.crop((int((W - w2) / 2), int(y0), int((W + w2) / 2), int(y0 + h2))).resize((W, H), Image.BICUBIC)
        frame = fr.convert('RGBA')
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs): en = min(en, cs[j + 1][0][0])
            if s0 <= t < en:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0)
                from PIL import Image as _I
                frame = _I.alpha_composite(frame, P.caption_img(ch, act, P.CAP_Y_HEAD)); break
        wr.stdin.write(frame.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); json.dump(words, open(f'build/ac_{name}_words.json', 'w'))
    for v in vids.values():
        try: v.stdout.close(); v.terminate()
        except Exception: pass
    print(outp, n, 'frames', round(n / FPS, 1), 's')


if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2])
