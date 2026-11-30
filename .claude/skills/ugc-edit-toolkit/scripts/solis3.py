import sys, os, re, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '.')
import solis, promocut as P

W, H, FPS = 720, 1280, 30
SX, SB = 'sx/', 'sxb/'
AF = solis.AF
CARD_W, CARD_H, CARD_X, CARD_Y = 500, 896, 110, 120


def dur(p): return solis.dur(p)


def find(words, phrase):
    toks = phrase.lower().split(); t = [re.sub(r"[^a-z0-9']", '', x[2].lower()) for x in words]
    for i in range(len(t) - len(toks) + 1):
        if t[i:i + len(toks)] == toks: return words[i][0], words[i + len(toks) - 1][1]
    raise SystemExit(f'phrase not found: {phrase}')


def make_comb(name, parts):
    """parts: (clip, start, end) from sx/; returns combined path, words list."""
    inputs = []; fc = []; lab = ''; words = []; off = 0.0
    for k, (cn, s, e) in enumerate(parts):
        if e is None: e = dur(f'{SX}{cn}.mp4')
        w = [x for x in solis.fix_words(json.load(open(f'tx/sx_{cn}.json'))) if x[0] >= s - 0.02 and x[1] <= e + 0.05]
        words += [[a - s + off, b - s + off, t] for a, b, t in w]
        inputs += ['-ss', f'{s:.3f}', '-t', f'{e - s:.3f}', '-i', f'{SX}{cn}.mp4']
        fc.append(f'[{k}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{k}]')
        fc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo[a{k}]')
        lab += f'[v{k}][a{k}]'; off += e - s
    fc.append(f'{lab}concat=n={len(parts)}:v=1:a=1[v][a0]'); fc.append(f'[a0]{AF}[a]')
    out = f'build/{name}_c3.mp4'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '10',
                        '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', out], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit
    return out, words


def overlay_inserts(src, ins, out):
    """ins: list of dicts {t0,t1,clip,ss,kind: 'card'|'full'|'freeze', crop_y?}"""
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src]; fc = []; cur = '[0:v]'
    for k, it in enumerate(ins, 1):
        a, b = it['t0'], it['t1']; cmd += ['-i', f"{SB}{it['clip']}.mp4"]
        if it['kind'] == 'full':
            fc.append(f"[{k}:v]trim=start={it['ss']}:duration={b - a},setpts=PTS-STARTPTS+{a}/TB,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[ins{k}]")
            fc.append(f"{cur}[ins{k}]overlay=enable='between(t,{a},{b})':eof_action=pass[o{k}]")
        else:
            if it['kind'] == 'freeze':
                trim = f"trim=start={it['ss']}:end={it['ss'] + 0.04},setpts=PTS-STARTPTS,fps={FPS},tpad=stop_mode=clone:stop_duration={b - a + 0.1}"
            else:
                trim = f"trim=start={it['ss']}:duration={b - a + 0.1},setpts=PTS-STARTPTS,fps={FPS}"
            R = 40
            alpha = f"if(gt(abs(X-W/2),W/2-{R})*gt(abs(Y-H/2),H/2-{R})*gt(hypot(abs(X-W/2)-(W/2-{R}),abs(Y-H/2)-(H/2-{R})),{R}),0,255)"
            fc.append(f"[{k}:v]{trim},crop=720:1290:0:110,scale={CARD_W}:{CARD_H},format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{alpha}',setpts=PTS+{a}/TB[card{k}]")
            fc.append(f"{cur}split[s{k}a][s{k}b]")
            fc.append(f"[s{k}b]scale=180:320,boxblur=5:2,scale={W}:{H},eq=brightness=-0.32[bg{k}]")
            fc.append(f"[bg{k}][card{k}]overlay={CARD_X}:{CARD_Y}:eof_action=pass[cmp{k}]")
            fc.append(f"[s{k}a][cmp{k}]overlay=enable='between(t,{a},{b})'[o{k}]")
        cur = f'[o{k}]'
    r = subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', cur, '-map', '0:a', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit


def finish(name, src, words):
    clean = f'out/{name}-clean.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', clean])
    cs = P.chunks(words); cap = f'out/{name}-review.mp4'
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a',
                           '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', cap], stdin=subprocess.PIPE)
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
                fr = Image.alpha_composite(fr, P.caption_img(ch, act, P.CAP_Y_HEAD)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait()
    print(cap, n, 'frames', round(n / FPS, 1), 's')


def plan(video, words):
    t = lambda p: find(words, p)
    if video == 'A':
        n0 = t('makes it normal')[0]; h = t('from home')[0]; d = t('delivered discreetly')[0]; c = t('putting this off')[0]
        return [dict(t0=n0 - 0.2, t1=n0 + 2.3, clip='homeqmax', ss=0.4, kind='card'),
                dict(t0=h - 0.6, t1=h + 2.4, clip='homeqmax', ss=21.5, kind='card'),
                dict(t0=d - 0.2, t1=d + 2.8, clip='door', ss=4.4, kind='full'),
                dict(t0=c - 1.0, t1=c + 1.8, clip='couch', ss=11.0, kind='full')]
    wh = t("that's solisrx")[0] if False else t("where solisrx")[0]; pl = t('online healthcare platform')[0]
    po = t('potential treatment options')[0]; d = t('delivered discreetly')[0]
    return [dict(t0=wh - 0.1, t1=wh + 1.9, clip='homeqmax', ss=0.4, kind='card'),
            dict(t0=pl - 0.2, t1=pl + 2.6, clip='homeqmax', ss=21.5, kind='card'),
            dict(t0=po - 0.2, t1=po + 2.4, clip='homeqmax', ss=27.0, kind='freeze'),
            dict(t0=d - 0.2, t1=d + 2.8, clip='door', ss=4.4, kind='full')]


VARS = {
    'solisrx-a-qmax-hook1': ('A', [('cutai-3', 0.0, None)]),
    'solisrx-a-qmax-hook2': ('A', [('cutai-1', 1.45, 4.85), ('cutai-3', 0.0, None)]),
    'solisrx-a-qmax-hook3': ('A', [('cutai-1', 4.75, 7.3), ('cutai-3', 0.0, None)]),
    'solisrx-b-platform-hook1': ('B', [('extra-1', 0.0, None)]),
    'solisrx-b-platform-hook2': ('B', [('extra-3', 0.0, 4.5), ('extra-1', 0.0, None)]),
    'solisrx-b-platform-hook3': ('B', [('extra-5', 0.0, 2.95), ('extra-1', 0.0, None)]),
}

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True); os.makedirs('build', exist_ok=True)
    name = sys.argv[1]; video, parts = VARS[name]
    comb, words = make_comb(name, parts)
    ins = plan(video, words); print(name, [(round(i['t0'], 1), round(i['t1'], 1), i['clip'], i['kind']) for i in ins])
    bro = f'build/{name}_bro3.mp4'; overlay_inserts(comb, ins, bro)
    json.dump(words, open(f'build/{name}_w3.json', 'w'))
    finish(name + '-broll', bro, words)
