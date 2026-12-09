#!/usr/bin/env python3
"""PromoCut "home videos" builder (Muse packet nl3lw6, Dec 8): face take (voice continuous, picture-only cutaways to the phone screen recording as a rounded card),
then the FINISHED app export plays full-bleed with its own sound (bear-logo outro trimmed), then the closing "Download..." line as voiceover over the App Store card (no face).
Captions House Premium on face segments only; hook text card top for ~3 s. Voice: highpass 80 + two-pass loudnorm -14 (export sound matched to -14 the same way).
Usage: python3 pc4.py <one-sentence|confession> <WORKDIR>   WORKDIR/src (see JOBS), tx/<take>.json (tr2.py), logo.jpg; writes WORKDIR/fin/promocut-<job>-v1.mp4"""
import sys, os, json, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pc3 as P, premium
W, H, FPS = P.W, P.H, 30
CROP = 'crop=720:1470:0:96'   # recording 720x1566 -> exact card aspect, status bar / home indicator dropped, never stretched
def run(c): subprocess.run(c, check=True)
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def ln2(inp, out, target=-14.0):
    """audio-only two-pass loudnorm after highpass 80"""
    pre = 'highpass=f=80,'
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', inp, '-vn', '-af', pre + f'loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', o, re.S).group(0))
    f = pre + f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    run(['ffmpeg', '-v', 'error', '-y', '-i', inp, '-vn', '-af', f, '-ar', '48000', '-ac', '2', out])
def hook_img(text, emoji):
    f = P.font(P.FX, 84); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); words = text.split(); lines = []; cur = ''
    for w in words:
        if d0.textlength((cur + ' ' + w).strip(), font=f) > 800 and cur: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur); lh = 104; h = len(lines) * lh + 56; wl = [d0.textlength(l, font=f) for l in lines]
    em = Image.new('RGBA', (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(em).text((0, 0), emoji, font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109), embedded_color=True)
    em = em.crop(em.getbbox()).resize((88, 88), Image.LANCZOS)
    last = wl[-1] + 18 + em.width; pw = int(max(max(wl[:-1] + [0]), last)) + 90
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle(((W - pw) // 2, 0, (W + pw) // 2, h - 1), 40, fill=(255, 255, 255, 255))
    for i, l in enumerate(lines):
        if i < len(lines) - 1: d.text(((W - wl[i]) / 2, 26 + i * lh - 4), l, font=f, fill=(0, 0, 0, 255))
        else:
            x = (W - last) / 2; d.text((x, 26 + i * lh - 4), l, font=f, fill=(0, 0, 0, 255)); im.alpha_composite(em, (int(x + wl[i] + 18), 26 + i * lh + 6))
    return im
def build(name, cfg, wd):
    S = lambda n: f'{wd}/src/{n}'; fin = f'{wd}/fin/promocut-{name}-v1.mp4'; os.makedirs(f'{wd}/fin', exist_ok=True); os.makedirs(f'{wd}/build', exist_ok=True)
    take = S(cfg['take']); cutA, cutB = cfg['cutA'], cfg['cutB']; tend = dur(take); expo = S(cfg['export']); exp_end = cfg['exp_end']
    segs = []
    for sg in cfg['segs']:
        if sg['kind'] == 'A':
            clip = f"{wd}/build/{name}_{sg['id']}.mp4"; P.mkclip(S(cfg['rec']), sg['pieces'], clip, CROP); sg = dict(sg, clip=clip)
        segs.append(sg)
    last = (tend + 0.0); end_voice = cfg['voice_end']; tail = 0.75
    lenB = end_voice - cutB + tail; total = cutA + exp_end + lenB; n = int(round(total * FPS)); tx = cutA + exp_end   # card/VO B starts here (final clock)
    # captions (House Premium): face windows only
    words = [[a, b, t] for a, b, t in P.merge_promocut(json.load(open(f'{wd}/tx/{cfg["take"][:-4]}.json')))]
    fw = [w for w in words if w[0] < cutA]
    fw += [[w[0] - cutB + tx, w[1] - cutB + tx, w[2]] for w in words if w[0] >= cutB]
    blank = [(s['t0'], s['t1']) for s in segs if s['kind'] != 'F'] + [(cutA, total)]
    seq, txt = premium.make_seq(fw, f'{wd}/build/{name}_cap', total, {}, blank_wins=blank)
    open(f'{wd}/build/captions-{name}.txt', 'w').write('\n'.join(t for t, _, _ in txt) + '\n')
    HK = hook_img(cfg['hook'], cfg['emoji']); logo_s = P.make_logo(S('logo.jpg'), int(66 * P.K)); card = P.end_card(P.make_logo(S('logo.jpg'), int(190 * P.K)))
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', take, '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos:in_range=pc:out_range=tv,format=rgb24', '-frames:v', str(int(cutA * FPS) + 2), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    xr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', expo, '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos,format=rgb24', '-frames:v', str(int(exp_end * FPS)), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    raw = f'{wd}/build/{name}_raw.mp4'
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-t', f'{total:.3f}', raw], stdin=subprocess.PIPE)
    readers = {}; lastexp = None; lastapp = None; nA = int(round(cutA * FPS)); nX = int(round(exp_end * FPS))
    blur = lambda im: Image.fromarray((np.asarray(im.resize((72, 128), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC)).astype(np.float32) * 0.38).astype(np.uint8)).convert('RGBA')
    for i in range(n):
        t = i / FPS
        if i < nA:
            b = rd.stdout.read(W * H * 3); base = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()); cur = None
            for si, sg in enumerate(segs):
                if sg['kind'] == 'A' and sg['t0'] <= t < sg['t1']: cur = si
            if cur is not None:
                sg = segs[cur]
                if cur not in readers: readers[cur] = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', sg['clip'], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
                fb = readers[cur].stdout.read(P.CW * P.CH * 3); bg = blur(base)
                if len(fb) == P.CW * P.CH * 3:
                    ap = Image.fromarray(np.frombuffer(fb, np.uint8).reshape(P.CH, P.CW, 3).copy()); lastapp = ap; k = int(round((t - sg['t0']) * FPS)); s = 1.0
                    if k < 4: s = 0.94 + 0.015 * k
                    if s != 1.0:
                        ap = ap.resize((int(P.CW * s), int(P.CH * s)), Image.LANCZOS); m = P.rmask(ap.width, ap.height, int(34 * P.K)); px, py = P.CX + (P.CW - ap.width) // 2, P.CY + (P.CH - ap.height) // 2
                    else: m = P.CARD_MASK; px, py = P.CX, P.CY
                    bg = Image.alpha_composite(bg, P.SHADOW); bg.paste(ap, (px, py), m)
                bg.alpha_composite(logo_s, (int(24 * P.K), int(24 * P.K))); frame = bg
            else: frame = base.convert('RGBA')
        elif i < nA + nX:
            b = xr.stdout.read(W * H * 3)
            if len(b) == W * H * 3: lastexp = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
            frame = lastexp.convert('RGBA')
        else:
            p = min(1.0, (t - tx) / 0.18); frame = Image.alpha_composite(blur(lastexp), P.pop(card, p, int(900 * P.K)))
        if i < nA or i >= nA + nX:
            if cfg.get('hook_s', 3.0) > t >= 0 and i < nA: frame.alpha_composite(HK, (0, 190))
            cp = Image.open(f'{wd}/build/{name}_cap/{i + 1:05d}.png')
            if cp.getbbox() is not None and i < nA: frame.alpha_composite(cp, (0, premium.BAND_Y))
        wr.stdin.write(frame.convert('RGB').tobytes())
    wr.stdin.close(); wr.wait()
    for r in list(readers.values()) + [rd, xr]:
        try: r.stdout.close(); r.terminate()
        except Exception: pass
    # audio: voice A + voice B (take, highpass+2-pass -14) around the export's own sound (also matched to -14)
    voice = f'{wd}/build/{name}_voice.wav'; run(['ffmpeg', '-v', 'error', '-y', '-i', take, '-vn', '-af', f'atrim=0:{end_voice + 0.02:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo', voice])
    vn = f'{wd}/build/{name}_voice_n.wav'; ln2(voice, vn)
    ex = f'{wd}/build/{name}_exp.wav'; run(['ffmpeg', '-v', 'error', '-y', '-i', expo, '-vn', '-af', f'atrim=0:{exp_end:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo', ex]); en = f'{wd}/build/{name}_exp_n.wav'; ln2(ex, en)
    fo = 0.15; fe = cfg.get('exp_fade', 0.2)
    fc = (f"[0:a]atrim=0:{cutA:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={cutA - 0.012:.3f}:d=0.012[a];"
          f"[1:a]afade=t=in:d=0.02,afade=t=out:st={exp_end - fe:.3f}:d={fe}[x];"
          f"[0:a]atrim={cutB:.3f}:{end_voice + 0.02:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,apad=pad_dur={tail:.3f},atrim=0:{lenB:.3f},afade=t=out:st={lenB - fo:.3f}:d={fo}[b];[a][x][b]concat=n=3:v=0:a=1[o]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', vn, '-i', en, '-filter_complex', fc, '-map', '[o]', '-c:a', 'aac', '-b:a', '256k', f'{wd}/build/{name}_audio.m4a'])
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-i', f'{wd}/build/{name}_audio.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-t', f'{total:.3f}', '-movflags', '+faststart', fin])
    print(fin, round(total, 2), 's, card at', round(tx, 3))

def build_inline(name, cfg, wd):
    """Short cut (Tristen: 'way too long'): his voice is the whole timeline, nothing inserted. The finished export plays MUTED as picture only (kind 'X', export time 0 up), card pops on the RMS onset of 'Download'."""
    S = lambda n: f'{wd}/src/{n}'; fin = f'{wd}/fin/promocut-{name}-v2.mp4'; take = S(cfg['take']); tend = dur(take); tail = 0.75; onset = cfg['onset']
    segs = []
    for sg in cfg['segs']:
        if sg['kind'] == 'A':
            clip = f"{wd}/build/{name}_{sg['id']}.mp4"; P.mkclip(S(cfg['rec']), sg['pieces'], clip, CROP); sg = dict(sg, clip=clip)
        segs.append(sg)
    total = tend + tail; n = int(round(total * FPS))
    words = P.merge_promocut(json.load(open(f'{wd}/tx/{cfg["take"][:-4]}.json')))
    blank = [(s['t0'], s['t1']) for s in segs if s['kind'] != 'F'] + [(onset, total)]
    seq, txt = premium.make_seq(words, f'{wd}/build/{name}_cap2', total, {}, blank_wins=blank); open(f'{wd}/build/captions-{name}-v2.txt', 'w').write('\n'.join(t for t, _, _ in txt) + '\n')
    HK = hook_img(cfg['hook'], cfg['emoji']); logo_s = P.make_logo(S('logo.jpg'), int(66 * P.K)); card = P.end_card(P.make_logo(S('logo.jpg'), int(190 * P.K)))
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', take, '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos:in_range=pc:out_range=tv,tpad=stop_mode=clone:stop_duration=2', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    xs = [s for s in segs if s['kind'] == 'X'][0]; nx = int(round((xs['t1'] - xs['t0']) * FPS))
    xr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', S(cfg['export']), '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos,format=rgb24', '-frames:v', str(nx), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    raw = f'{wd}/build/{name}_raw2.mp4'
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-t', f'{total:.3f}', raw], stdin=subprocess.PIPE)
    blur = lambda im: Image.fromarray((np.asarray(im.resize((72, 128), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC)).astype(np.float32) * 0.38).astype(np.uint8)).convert('RGBA')
    readers = {}; lastexp = None
    for i in range(n):
        t = i / FPS; b = rd.stdout.read(W * H * 3); base = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()); cur = None; isface = True
        for sg in segs:
            if sg['t0'] <= t < sg['t1']: cur = sg
        if t >= onset:
            p = min(1.0, (t - onset) / 0.18); frame = Image.alpha_composite(blur(lastexp), P.pop(card, p, int(900 * P.K))); isface = False
        elif cur is not None and cur['kind'] == 'X':
            b2 = xr.stdout.read(W * H * 3)
            if len(b2) == W * H * 3: lastexp = Image.fromarray(np.frombuffer(b2, np.uint8).reshape(H, W, 3).copy())
            frame = lastexp.convert('RGBA'); isface = False
        elif cur is not None and cur['kind'] == 'A':
            key = cur['id']
            if key not in readers: readers[key] = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', cur['clip'], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            fb = readers[key].stdout.read(P.CW * P.CH * 3); bg = blur(base)
            if len(fb) == P.CW * P.CH * 3:
                ap = Image.fromarray(np.frombuffer(fb, np.uint8).reshape(P.CH, P.CW, 3).copy()); k = int(round((t - cur['t0']) * FPS)); s = 1.0
                if k < 4: s = 0.94 + 0.015 * k
                if s != 1.0:
                    ap = ap.resize((int(P.CW * s), int(P.CH * s)), Image.LANCZOS); m = P.rmask(ap.width, ap.height, int(34 * P.K)); px, py = P.CX + (P.CW - ap.width) // 2, P.CY + (P.CH - ap.height) // 2
                else: m = P.CARD_MASK; px, py = P.CX, P.CY
                bg = Image.alpha_composite(bg, P.SHADOW); bg.paste(ap, (px, py), m)
            bg.alpha_composite(logo_s, (int(24 * P.K), int(24 * P.K))); frame = bg; isface = False
        else: frame = base.convert('RGBA')
        if isface:
            if t < cfg.get('hook_s', 3.0): frame.alpha_composite(HK, (0, 190))
            cp = Image.open(f'{wd}/build/{name}_cap2/{i + 1:05d}.png')
            if cp.getbbox() is not None: frame.alpha_composite(cp, (0, premium.BAND_Y))
        wr.stdin.write(frame.convert('RGB').tobytes())
    wr.stdin.close(); wr.wait()
    for r in list(readers.values()) + [rd, xr]:
        try: r.stdout.close(); r.terminate()
        except Exception: pass
    voice = f'{wd}/build/{name}_v2voice.wav'; run(['ffmpeg', '-v', 'error', '-y', '-i', take, '-vn', '-af', f'aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=2', '-t', f'{total:.3f}', voice]); vn = f'{wd}/build/{name}_v2voice_n.wav'; ln2(voice, vn)
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-i', vn, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'afade=t=out:st={total - 0.15:.3f}:d=0.15', '-c:a', 'aac', '-b:a', '256k', '-t', f'{total:.3f}', '-movflags', '+faststart', fin])
    print(fin, round(total, 2), 's, card at', onset)
