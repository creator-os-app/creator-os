#!/usr/bin/env python3
"""Hair-page reels (@tristenwhitneyhair): not brand work, no script, music-driven, Cinematic captions.
Usage: python3 hairworks.py <kid|friend> <WORKDIR>
WORKDIR holds norm/{kid1..5,fr1..6}.mp4 (720x1280 upright SDR bt709, 30 fps; HDR kid takes tonemapped with
zscale+hable) and gets out/<name>.mp4 + out/bed_<reel>.wav.
Cuts land on beats of a generated 112 bpm instrumental bed (no vocals). Segment = (src, start, beats, zoom).
"""
import sys, os, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BPM = 112.0; BEAT = 60 / BPM; FPS = 30
REELS = {
 'kid': dict(out='hair-kid-cut-1204-v1.mp4', hook='FRESH CUT.', hook2='BIG SMILE.', segs=[
   # (src, start, beats-or-None, zoom, dur_s, voice)  voice=True keeps his own audio up and ducks the bed
   ('kid2', 22.25, None, 1.0, 2.7, True), ('kid3', 3.0, 3, 1.0, None, False), ('kid3', 8.2, 2, 1.0, None, False),
   ('kid3', 17.0, 3, 1.0, None, False), ('kid3', 31.2, 3, 1.0, None, False), ('kid1', 24.0, 3, 1.0, None, False),
   ('kid1', 34.0, 3, 1.0, None, False), ('kid4', 0.0, None, 1.0, 1.7, True), ('kid4', 5.55, None, 1.1, 3.3, True),
   ('kid4', 9.0, None, 1.08, 3.73, True)]),
 'friend': dict(out='hair-friend-blond-1204-v1.mp4', hook='WENT PLATINUM.', hook2=None, segs=[
   ('fr6', 21.0, 3, 1.0), ('fr5', 5.0, 3, 1.0), ('fr2', 5.2, 3, 1.0), ('fr2', 44.0, 2, 1.0), ('fr2', 54.6, 2, 1.0),
   ('fr2', 72.0, 3, 1.0), ('fr5', 70.0, 3, 1.0), ('fr5', 135.0, 3, 1.0), ('fr5', 215.0, 4, 1.0),
   ('fr1', 3.0, 3, 1.0), ('fr1', 12.5, 3, 1.0), ('fr3', 2.0, 3, 1.0), ('fr3', 19.5, 4, 1.0),
   ('fr4', 13.0, 3, 1.0), ('fr4', 22.0, 3, 1.1), ('fr6', 28.0, 4, 1.0), ('fr6', 33.0, 5, 1.0)]),
}

def bed(path, dur):
    sr = 44100; t = np.arange(int(dur * sr)) / sr; L = np.zeros_like(t); R = np.zeros_like(t)
    midi = lambda n: 440 * 2 ** ((n - 69) / 12)
    chords = [[45, 52, 57, 60], [41, 48, 55, 60], [48, 55, 60, 64], [43, 50, 55, 59]]
    bars = int(dur / (4 * BEAT)) + 2
    for b in range(bars):
        s = int(b * 4 * BEAT * sr)
        if s >= len(t): break
        n = min(int(4 * BEAT * sr), len(t) - s); tt = np.arange(n) / sr; ch = chords[b % 4]
        pad = sum(np.sin(2 * np.pi * midi(x + 12) * tt) * 0.35 + np.sin(2 * np.pi * (midi(x + 12) + 0.5) * tt) * 0.25 for x in ch)
        pad *= np.minimum(1, tt / 0.3) * np.minimum(1, (tt[-1] - tt) / 0.4) * 0.025
        L[s:s + n] += pad; R[s:s + n] += pad
        for k in range(16):  # arp 16ths
            st = s + int(k * BEAT / 4 * sr)
            if st >= len(t): break
            f = midi(ch[[1, 2, 3, 2][k % 4]] + 24); m = int(0.25 * sr); tp = np.arange(m) / sr
            p = (np.sin(2 * np.pi * f * tp) + 0.4 * np.sin(4 * np.pi * f * tp)) * np.exp(-tp * 14) * 0.035
            e = min(len(t) - st, m); pan = 0.3 + 0.4 * ((k * 7) % 5) / 4
            L[st:st + e] += p[:e] * (1 - pan); R[st:st + e] += p[:e] * pan
        for k in range(4):  # kick, bass on beat, offbeat hat
            st = s + int(k * BEAT * sr)
            if st >= len(t): break
            m = int(0.3 * sr); tp = np.arange(m) / sr
            kick = np.sin(2 * np.pi * (50 + 110 * np.exp(-tp * 30)) * tp) * np.exp(-tp * 9) * 0.5
            bs = np.sin(2 * np.pi * midi(ch[0] - 12) * tp) * np.exp(-tp * 4) * 0.22
            e = min(len(t) - st, m); L[st:st + e] += (kick + bs)[:e]; R[st:st + e] += (kick + bs)[:e]
            st2 = st + int(BEAT / 2 * sr); mh = int(0.06 * sr)
            hat = np.random.RandomState(k + b).randn(mh) * np.exp(-np.arange(mh) / sr * 90) * 0.05
            e = min(len(t) - st2, mh)
            if e > 0: L[st2:st2 + e] += hat[:e]; R[st2:st2 + e] += hat[:e]
    fo = np.minimum(1, (dur - t) / 1.4)
    st = np.stack([L * fo, R * fo], 1); st = st / max(0.01, np.abs(st).max()) * 0.8
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st * 32767).astype('<i2').tobytes())

def cap_png(path, lines):
    img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Light.otf', 76)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); d = ImageDraw.Draw(img)
    y = 1330
    for ln in lines:
        w = sum(d.textlength(c, font=f) + 14 for c in ln) - 14; x = (1080 - w) / 2
        for c in ln:
            sd.text((x, y), c, font=f, fill=(0, 0, 0, 200)); d.text((x, y), c, font=f, fill=(255, 255, 255, 255)); x += d.textlength(c, font=f) + 14
        y += 100
    sh = sh.filter(ImageFilter.GaussianBlur(10)); img = Image.alpha_composite(sh, img)
    img.save(path)

def build(reel, W):
    R = REELS[reel]; segs = R['segs']; os.makedirs(f'{W}/out', exist_ok=True); os.makedirs(f'{W}/tmp', exist_ok=True)
    t = 0.0; cuts = []
    voice = []; tail = 0.0 if reel == 'kid' else 0.9
    for sg in segs:
        src, ss, nb, z = sg[:4]; dur = sg[4] if len(sg) > 4 else None; v = sg[5] if len(sg) > 5 else False
        a = round(t * FPS)
        t += dur if dur else nb * BEAT
        b = round(t * FPS); cuts.append((src, ss, (b - a) / FPS, z))
        if v: voice.append((a / FPS, b / FPS))
    total = sum(c[2] for c in cuts) + tail
    if tail: cuts[-1] = (cuts[-1][0], cuts[-1][1], cuts[-1][2] + tail, cuts[-1][3])
    vmap = [any(abs(c0 - sum(x[2] for x in cuts[:k])) < 0.05 for c0, _ in voice) for k in range(len(cuts))]
    ins = []; fc = []
    for i, (src, ss, d, z) in enumerate(cuts):
        ins += ['-ss', f'{ss:.3f}', '-t', f'{d:.3f}', '-i', f'{W}/norm/{src}.mp4']
        zz = z
        crop = f'crop=iw/{zz}:ih/{zz}:(iw-iw/{zz})/2:ih-ih/{zz}-(ih*0.04),' if zz != 1.0 else ''
        fc.append(f'[{i}:v]{crop}scale=1080:1920:flags=lanczos,setsar=1,fps=30,setpts=PTS-STARTPTS[v{i}]')
    n = len(cuts)
    fc.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[base]')
    hook = [R['hook']] + ([R['hook2']] if R['hook2'] else [])
    cap_png(f'{W}/tmp/{reel}_cap.png', hook)
    ins += ['-loop', '1', '-t', f'{total:.3f}', '-i', f'{W}/tmp/{reel}_cap.png']
    fc.append(f'[{n}:v]format=rgba,fade=t=in:st=0.25:d=0.35:alpha=1,fade=t=out:st=2.6:d=0.4:alpha=1[cap]')
    fc.append('[base][cap]overlay=0:0:enable=\'between(t,0,3.1)\',format=yuv420p[vout]')
    bp = f'{W}/out/bed_{reel}.wav'; bed(bp, total + 1)
    ins += ['-i', bp]
    if reel == 'kid':  # his own audio: full on voice segments, low under music elsewhere; bed ducks under voice
        for i in range(n):
            fc.append(f'[{i}:a]highpass=f=80,volume={1.0 if vmap[i] else 0.0},aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[a{i}]')
        fc.append(''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1[raw]')
        duck = '*'.join(f'(1-0.75*between(t,{a-0.1:.2f},{b+0.1:.2f}))' for a, b in voice)
        fc.append(f"[{n+1}:a]volume='{duck}':eval=frame[bedd]")
        fc.append(f'[raw][bedd]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st={total-0.5:.3f}:d=0.5[a]')
    else:
        fc.append(f'[{n+1}:a]loudnorm=I=-14:TP=-1.5:LRA=7,afade=t=out:st={total-1.4:.3f}:d=1.4[a]')
    out = f'{W}/out/{R["out"]}'
    cmd = ['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[a]',
           '-c:v', 'libx264', '-crf', '17', '-preset medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{total:.3f}', out]
    cmd = [c for x in cmd for c in x.split(' ')] if False else [c if c != '-preset medium' else c for c in cmd]
    i = cmd.index('-preset medium'); cmd[i:i + 1] = ['-preset', 'medium']
    subprocess.run(cmd, check=True)
    print(out, f'{total:.2f}s', 'cuts:', [(c[0], c[1], round(c[2], 2)) for c in cuts])

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
