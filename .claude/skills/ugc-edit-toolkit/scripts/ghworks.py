"""Groom Here / TrimPod 3.0 builder (Dec 3 takes, Muse packet h2o32e). python3 ghworks.py <v1|v2|v3|v4|v5> <proof|render>
Work dir holds in/groom-here-1203-take-XX.mp4 (HEVC 720x1280 full-range) and tx/tXX.json (faster-whisper words).
Spec = list of lines: (audio take, t0, t1, video override or None, kind). Lines are cut at pauses > 0.4 s; an override line plays
its visual continuously from (take, start) under the audio (hook over glide footage, silent glide under a voice line).
Captions: Brand Match = uppercase heavy sans, white, black outline, active word in the highlight color (HEX is a placeholder
until the brand color is verified), ~30% up from the bottom, face/voice lines only. Audio chain: highpass 80 + loudnorm only."""
import sys, re, json, subprocess, os
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import promocut as P
P.YEL = (207, 82, 42)  # Groom Here brand orange #CF522A (sampled from site screenshot)      # PLACEHOLDER highlight until Groom Here's primary color is verified
W, H, FPS = 720, 1280, 30
IN = 'in/groom-here-1203-take-{}.mp4'
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
def norm(w): return re.sub(r"[^a-z0-9'$]", '', w.lower())
def words_of(k):
    raw = json.load(open(f'tx/t{k}.json')); out = []; i = 0
    while i < len(raw):
        a, b, t = raw[i]; t = t.strip(); n = norm(t)
        n1 = norm(raw[i+1][2]) if i + 1 < len(raw) else ''; n2 = raw[i+1][2].strip() if i + 1 < len(raw) else ''
        if n in ('trimpod', 'trimpot', 'trimpods') and n1 == '3':            # Trimpod 3 .0 -> TrimPod 3.0
            j = i + 2; tail = ''
            if j < len(raw) and raw[j][2].strip().startswith('.0'): tail = raw[j][2].strip()[2:]; b = raw[j][1]; j += 1
            out.append([a, b, 'TrimPod 3.0' + tail]); i = j; continue
        if n == 'trim' and n1 == 'pod': out.append([a, raw[i+1][1], 'TrimPod' + re.sub(r'^[A-Za-z]+', '', n2)]); i += 2; continue
        if n == 'trimpod': t = 'TrimPod' + re.sub(r'^[A-Za-z]+', '', t)
        if n == 'bed' and out and norm(out[-1][2]) == 'brillo': t = 'pad' + re.sub(r'^[A-Za-z]+', '', t)   # ASR "Brillo bed" -> pad (Muse + other takes)
        if n == 'skin' and n1 == 'safe':                                        # Muse QC: SkinSafe is one word
            out.append([a, raw[i+1][1], 'SkinSafe' + re.sub(r'^[A-Za-z]+', '', n2)]); i += 2; continue
        if k == '16' and n == 'shape': t = 'shave' + re.sub(r'^[A-Za-z]+', '', t)   # Muse QC: hook says shave (ASR heard shape)
        if k == '29' and n == '10': t = 'Ten' + re.sub(r'^[0-9]+', '', t)
        if k == '29' and n == 'to' and out and norm(out[-1][2]) == 'seconds': t = 'a' + re.sub(r'^[A-Za-z]+', '', t)
        if k == '29' and n == 'sigh': t = 'side' + re.sub(r'^[A-Za-z]+', '', t)
        if k == '23' and n == 'with' and 39 < a < 40: t = 'But' + re.sub(r'^[A-Za-z]+', '', t)   # Muse ear-check pass #np7te6
        if k == '23' and n == 'it' and 41 < a < 41.3: i += 1; continue   # Muse decodes: 'But the TrimPod gets back there' (no 'it')
        if n == 'bombs': t = 'bumps' + re.sub(r'^[A-Za-z]+', '', t)
        if n == 'here' and out and norm(out[-1][2]) == 'groom': t = 'Here' + re.sub(r'^[A-Za-z]+', '', t)
        if n == 'groom': t = 'Groom' + re.sub(r'^[A-Za-z]+', '', t)
        if n == 'brillo': t = 'Brillo' + re.sub(r'^[A-Za-z]+', '', t)
        if t.startswith('.') and out: out[-1][1] = b; out[-1][2] += t; i += 1; continue
        out.append([a, b, t]); i += 1
    return out
# (audio take, t0, t1, visual override (take, start) or None)
SPEC = {
 'v1': [('03', 0.0, 3.1, ('24', 19.0)),
        ('25', 9.2, 13.0, None), ('25', 16.4, 24.0, None), ('25', 31.8, 36.0, None), ('25', 49.0, 55.9, None),
        ('31', 5.4, 11.3, None)],
 'v2': [('32', 60.1, 63.0, ('21', 46.0)),
        ('21', 1.9, 9.3, None), ('22', 2.5, 12.3, None), ('27', 2.2, 8.0, None),
        ('31', 16.0, 20.9, None)],
 'v3': [('32', 67.1, 70.3, ('23', 62.0)),
        ('23', 1.5, 5.4, None), ('23', 39.5, 41.9, None), ('23', 123.3, 128.9, None), ('23', 130.1, 133.0, None),
        ('31', 22.1, 26.2, None), ('31', 39.5, 42.3, None)],
 'v4': [('16', 0.0, 2.3, ('19', 40.0)),
        ('19', 4.3, 10.1, None),
        ('28', 1.4, 4.0, ('19', 280.0)), ('28', 5.5, 7.0, ('19', 296.0)),
        ('36', 7.5, 10.2, ('19', 291.0))],
 'v5': [('12', 0.0, 3.9, ('30', 0.5)),
        ('29', 9.3, 15.0, None), ('29', 127.0, 136.0, None),
        ('31', 49.1, 57.0, None)],
}
ZOOM = {'v4': {0: 1.45, 1: 1.45, 2: 1.3, 3: 1.45, 4: 1.45, 5: 1.45, 6: 1.45}}   # V4 (Tristen, Dec 4): punch in, anchored bottom-centre, so the frame starts at the waistband (legs + underwear)
SWAP = {'v2': (17.62, 20.82, '22', 14.9)}   # V2 v3 (Muse aoqtub): picture-only swap of final 17.3-20.5 s with take 22's silent glide
PATCH = {'v4': [('glides', ('19', 101.8))]}   # V4: device glide on the hairy leg under 'but this glides in minutes'
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def pieces(key):
    out = []                       # each: dict(take, s, e, vtake, vs, words(local abs times))
    spec = SPEC[key]
    for li, (k, t0, t1, ov) in enumerate(spec):
        allw = words_of(k); d = dur(IN.format(k)); ws = [w for w in allw if w[0] >= t0 - 0.05 and w[0] < t1]
        last_line = li == len(spec) - 1
        groups = [[ws[0]]]
        for w in ws[1:]:
            if w[0] - groups[-1][-1][1] > 0.4: groups.append([w])
            else: groups[-1].append(w)
        vcur = ov[1] if ov else None
        for gi, g in enumerate(groups):
            idx0 = allw.index(g[0]); idx1 = allw.index(g[-1])
            prev_end = allw[idx0 - 1][1] if idx0 > 0 else 0.0; next_start = allw[idx1 + 1][0] if idx1 + 1 < len(allw) else d
            s = max(0.0, g[0][0] - 0.12, prev_end + 0.02) if g[0][0] - 0.12 < prev_end else max(0.0, g[0][0] - 0.12)
            tail = 0.8 if (last_line and gi == len(groups) - 1) else 0.3
            e = min(d, g[-1][1] + tail, next_start - 0.02 if next_start - 0.02 > g[-1][1] + 0.05 else g[-1][1] + 0.05)
            p = dict(take=k, s=s, e=e, words=g)
            if ov: p['vtake'] = ov[0]; p['vs'] = vcur; vcur += e - s
            for wd, (pt, ps_) in PATCH.get(key, []):                      # revision round (Muse w83ku9): picture-only swap on one piece
                if any(w[2].lower().strip('.,') == wd for w in g): p['vtake'] = pt; p['vs'] = ps_
            out.append(p)
    return out
def render(key, mode):
    os.makedirs('build', exist_ok=True); os.makedirs('out', exist_ok=True)
    ps = pieces(key); files = []; allwords = []; off = 0.0
    for i, p in enumerate(ps):
        f = f'build/gh_{key}_{i:02d}.mp4'; ln = p['e'] - p['s']
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{p['s']:.3f}", '-t', f'{ln:.3f}', '-i', IN.format(p['take'])]
        if 'vtake' in p: cmd += ['-ss', f"{p['vs']:.3f}", '-t', f'{ln:.3f}', '-i', IN.format(p['vtake'])]; vi = 1
        else: vi = 0
        fl = 0.15 if i == len(ps) - 1 else 0.012
        z = ZOOM.get(key, {}).get(i, 1.0); zc = '' if z == 1.0 else f",crop={int(W / z) // 2 * 2}:{int(H / z) // 2 * 2}:{(W - int(W / z) // 2 * 2) // 2}:{H - int(H / z) // 2 * 2},scale={W}:{H}:flags=lanczos"
        cmd += ['-filter_complex', f"[{vi}:v]scale={W}:{H}:in_range=pc:out_range=tv{zc},fps={FPS},setsar=1,format=yuv420p[v];[0:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(ln - fl, 0):.3f}:d={fl}[a]",
                '-map', '[v]', '-map', '[a]', '-t', f'{ln:.3f}', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', f]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode: print(r.stderr[-600:]); raise SystemExit
        files.append(f)
        for a, b, t in p['words']: allwords.append([a - p['s'] + off, b - p['s'] + off, t.upper()])
        off += ln
    open(f'build/gh_{key}_list.txt', 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in files))
    base = f'build/gh_{key}_base.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'build/gh_{key}_list.txt', '-c', 'copy', base], check=True)
    if key in SWAP:
        a, b, st, ss = SWAP[key]; sw = f'build/gh_{key}_swap.mp4'
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-ss', f'{ss}', '-t', f'{b - a + 0.2:.3f}', '-i', IN.format(st), '-filter_complex',
            f"[1:v]scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p,setpts=PTS-STARTPTS+{a}/TB[i];[0:v][i]overlay=enable='between(t,{a},{b})':eof_action=pass[v]",
            '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', sw], capture_output=True, text=True)
        if r.returncode: print(r.stderr[-600:]); raise SystemExit
        base = sw
    total = dur(base); cs = P.chunks(allwords); json.dump(allwords, open(f'build/gh_{key}_words.json', 'w'))
    with open(f'build/gh_{key}_captions.txt', 'w') as fh:
        for ch in cs: fh.write(f"{ch[0][0]:5.2f}-{ch[-1][1]:5.2f}  " + ' '.join(w[2] for w in ch) + '\n')
    print(key, 'total', round(total, 1), 's,', len(ps), 'pieces'); print(open(f'build/gh_{key}_captions.txt').read())
    if mode == 'proof':
        # caption-less base is enough for the contact sheet; captions are verified from the text list + a few rendered frames
        pass
    NAMES = {'v1': 'neckline', 'v2': 'chest-v6', 'v3': 'back', 'v4': 'legs-v6', 'v5': 'stomach'}
    out = f'out/groom-here-1203-{key}-{NAMES[key]}.mp4'
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', base, '-map', '0:v', '-map', '1:a',
                           '-vf', 'scale=1080:1920:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                           '-af', AF, '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA')
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.18
            if j + 1 < len(cs): en = min(en, cs[j + 1][0][0])
            if s0 <= t < en:
                act = max([q for q, w in enumerate(ch) if w[0] <= t], default=0); fr = Image.alpha_composite(fr, P.caption_img(ch, act, 880)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); print(out, round(n / FPS, 1), 's')
if __name__ == '__main__': render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'render')
