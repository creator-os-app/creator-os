#!/usr/bin/env python3
"""Gasper Co gift round (Dec 6): video5 girlfriend/wife, video4 boyfriend POV, faceless offer cut.
Usage: python3 gasjobs.py <v5|v4|faceless> <WORKDIR>   (WORKDIR/src/*.mp4 = the Drive takes, tx/v4.json tx/v5.json)
NOTE the Drive names broll-solo-chain / broll-solo-bracelet-beaded are swapped vs. content: chain.mp4 = wrist bracelet,
braceletb.mp4 = neck chain. Banned in any text: discount, limited, free gift; no gem names. Price only in the pill caption."""
import sys, json, subprocess, os
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G

W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'
FIX = {'gasper': 'Gasper'}
PILL = 'any 4 pieces $139, mix necklaces, chains, bracelets and rings, Travel Box included'

def words(k, drop=(), retime=None):
    w = json.load(open(f'{W}/tx/{k}.json'))
    return [[a, b, t] for a, b, t in w if not any(x0 <= a < x1 for x0, x1 in drop)]

def v5():
    w = words('v5'); caps = G.phrases(w, FIX, 6)
    ov = [(S('flat1'), 2.0, 10.75, 11.65, 1, 0.5), (S('braceletb'), 7.5, 11.65, 12.40, 1, 0.5),  # each rundown piece starts with its own caption (10.80/11.70/12.44/13.12)
          (S('chain'), 3.5, 12.40, 13.10, 1, 0.5), (S('ring'), 5.0, 13.10, 14.0, 1, 0.5),
          (S('flat1'), 1.0, 14.0, 16.55, 1, 0.5), (S('flat2'), 6.0, 16.55, 18.5, 1, 0.5),
          (S('loadin'), 1.0, 18.5, 19.9, 1, 0.5), (S('loadin'), 21.0, 19.9, 20.9, 1, 0.5), (S('tree'), 2.8, 20.9, 22.3, 1, 0.5)]
    return G.build(f'{W}/out/gasper-video5-girlfriend-v5.mp4', S('v5'), [(0.0, 23.14)], ov, caps, [(PILL, 16.6, 23.14)], W), caps

def v4():
    w = json.load(open(f'{W}/tx/v4.json'))
    w = [[a, b, t] for a, b, t in w]
    for x in w:  # whisper put "one" inside a 2.9 s silence; the voice (and his finger) come back at ~27.6
        if x[2].strip() == 'one': x[0], x[1] = 27.6, 27.85
    segs = [(3.5, 8.1), (8.93, 15.15), (15.88, 24.95), (27.5, 30.0), (30.55, 33.05), (33.62, 35.25), (35.45, 36.95)]
    keep = [x for x in w if any(a - 0.05 <= x[0] <= b for a, b in segs)]
    caps = G.phrases(keep, FIX, 6)
    ov = [(S('braceoff'), 2.5, 17.3, 20.6, 1, 0.5),
          (S('pendant'), 9.0, 21.05, 21.75, 1, 0.5), (S('braceletb'), 7.5, 21.75, 22.35, 1, 0.5),
          (S('chain'), 3.5, 22.35, 22.95, 1, 0.5), (S('ring'), 5.0, 22.95, 23.7, 1, 0.5),
          (S('flat2'), 6.0, 23.7, 24.95, 1, 0.5), (S('loadin'), 3.0, 27.5, 35.25, 1, 0.5)]
    out = f'{W}/out/gasper-video4-boyfriend-v3.mp4'
    tot = G.build(out, S('v4'), segs, ov, caps, [(PILL, 27.5, 36.95)], W); G.loudnorm_2pass(out)
    return tot, caps

def faceless():
    sys.path.insert(0, os.path.dirname(__file__)); import hairworks
    clips = [('flat1', 2.0, 1.8), ('pendant', 12.2, 1.5), ('ring', 5.0, 1.5), ('braceoff', 2.5, 1.5), ('loadin', 3.0, 1.4), ('tree', 3.0, 1.5)]
    total = sum(c[2] for c in clips)
    hairworks.bed(f'{W}/tmp/gas_bed.wav', total + 1)
    G.cap_png(f'{W}/tmp/hook.png', 'any 4 pieces $139, Travel Box included', 1500, 54, G.FONT, 880, True)
    ins, fc = [], []
    for i, (k, ss, d) in enumerate(clips):
        ins += ['-ss', f'{ss}', '-t', f'{d}', '-i', S(k)]
        fc.append(f'[{i}:v]scale=in_range=pc:out_range=tv,scale=1080:1920:flags=lanczos,setsar=1,fps=30,setpts=PTS-STARTPTS[v{i}]')
    n = len(clips)
    fc.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[b]')
    ins += ['-framerate', '30', '-loop', '1', '-t', f'{total}', '-i', f'{W}/tmp/hook.png', '-i', f'{W}/tmp/gas_bed.wav']
    fc.append(f'[{n}:v]format=rgba[h]'); fc.append('[b][h]overlay=0:0,format=yuv420p[vout]')
    fc.append(f'[{n+1}:a]loudnorm=I=-14:TP=-1.5:LRA=7,afade=t=out:st={total-0.8:.2f}:d=0.8[a]')
    out = f'{W}/out/gasper-faceless-v1.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17',
                    '-preset', 'medium', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-t', f'{total}', out], check=True)
    return total, None

def xmas_bed(path, dur):
    """Original generated festive bed (NOT a licensed track, no existing carol melody): sleigh bells + celesta + warm pad, 116 bpm, C major."""
    import numpy as np, wave
    sr = 44100; bpm = 116; beat = 60 / bpm; n = int((dur + 0.5) * sr); L = np.zeros(n); R = np.zeros(n)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[48, 55, 64], [45, 52, 60], [41, 48, 57], [43, 50, 59]]  # C Am F G
    rng = np.random.default_rng(7)
    def add(x, st, pan=0.5):
        e = min(len(x), n - st)
        if e > 0: L[st:st + e] += x[:e] * (1 - pan); R[st:st + e] += x[:e] * pan
    bar = 4 * beat; nb = int(dur / bar) + 2
    for b in range(nb):
        ch = chords[b % 4]; st = int(b * bar * sr); m = int(bar * sr); tt = np.arange(m) / sr
        pad = sum(np.sin(2 * np.pi * midi(x) * tt) + 0.3 * np.sin(2 * np.pi * 2 * midi(x) * tt) for x in ch) * 0.035
        e = np.minimum(1, tt / 0.4) * np.minimum(1, (bar - tt) / 0.5); add(pad * e, st)
        arp = [ch[0] + 24, ch[1] + 24, ch[2] + 12 + 12, ch[1] + 24, ch[2] + 24, ch[1] + 24, ch[0] + 24, ch[1] + 24]
        for k, note in enumerate(arp):  # celesta-ish bell tones on 8ths
            s0 = st + int(k * beat / 2 * sr); mm = int(0.9 * sr); tp = np.arange(mm) / sr; f = midi(note)
            tone = (np.sin(2 * np.pi * f * tp) + 0.4 * np.sin(2 * np.pi * 2.76 * f * tp) * np.exp(-tp * 12) + 0.25 * np.sin(2 * np.pi * 4 * f * tp)) * np.exp(-tp * 4.5) * 0.07
            add(tone, s0, 0.35 + 0.3 * ((k % 3) / 2))
        for k in range(16):  # sleigh bells on 16ths, accent on beats
            s0 = st + int(k * beat / 4 * sr); mm = int(0.12 * sr); tp = np.arange(mm) / sr
            bell = rng.standard_normal(mm) * np.exp(-tp * 38); bell = bell - np.convolve(bell, np.ones(8) / 8, 'same')
            bell = bell * (0.05 if k % 4 == 0 else 0.028); add(bell, s0, 0.65 if k % 2 else 0.4)
        for k in (0, 2):  # soft kick
            s0 = st + int(k * beat * sr); mm = int(0.22 * sr); tp = np.arange(mm) / sr
            add(np.sin(2 * np.pi * (50 + 90 * np.exp(-tp * 30)) * tp) * np.exp(-tp * 14) * 0.22, s0)
    st = np.stack([L, R], 1); st = st / max(1e-9, np.abs(st).max()) * 0.8
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st * 32767).astype('<i2').tobytes())

def faceless2():
    # v2 per Tristen via Muse #aq514r/#knq220/#y9339z: top question hook all video, price ONLY over the box-in-tree shot, Christmas bed,
    # pendant-on-chest clip removed (dandruff on shirt). No clean pendant clip exists (all pendant takes are on the black shirt, pendant-off-focus shows his face),
    # so that beat is the wrist-bracelet close-up (chain.mp4 @3.5).
    clips = [('flat1', 2.0, 1.8), ('chain', 3.5, 1.5), ('ring', 5.0, 1.5), ('braceoff', 2.5, 1.5), ('loadin', 3.0, 1.4), ('tree', 3.0, 2.0)]
    total = sum(c[2] for c in clips); tree0 = total - clips[-1][2]
    xmas_bed(f'{W}/tmp/xmas_bed.wav', total + 1)
    ty = G.cap_png(f'{W}/tmp/top2.png', 'Looking for his perfect holiday gift?', 330, 56, G.FONT, 1000, True)
    py = G.cap_png(f'{W}/tmp/price2.png', 'any 4 pieces $139, Travel Box included', 1500, 54, G.FONT, 880, True)
    ins, fc = [], []
    for i, (k, ss, d) in enumerate(clips):
        ins += ['-ss', f'{ss}', '-t', f'{d}', '-i', S(k)]
        fc.append(f'[{i}:v]scale=in_range=pc:out_range=tv,scale=1080:1920:flags=lanczos,unsharp=5:5:1.0:5:5:0.0,setsar=1,setpts=N/(30*TB)[v{i}]')
    n = len(clips)
    fc.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[b]')
    ins += ['-framerate', '30', '-loop', '1', '-t', f'{total}', '-i', f'{W}/tmp/top2.png', '-framerate', '30', '-loop', '1', '-t', f'{total}', '-i', f'{W}/tmp/price2.png', '-i', f'{W}/tmp/xmas_bed.wav']
    fc.append(f'[{n}:v]format=rgba[t]'); fc.append(f'[{n+1}:v]format=rgba[p]')
    fc.append(f"[b][t]overlay=0:{ty}[b2];[b2][p]overlay=0:{py}:enable='gte(t,{tree0:.2f})',format=yuv420p[vout]")
    fc.append(f'[{n+2}:a]loudnorm=I=-14:TP=-1.5:LRA=7,afade=t=out:st={total-0.8:.2f}:d=0.8[a]')
    out = f'{W}/out/gasper-faceless-v3.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17',
                    '-preset', 'medium', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-t', f'{total}', out], check=True)
    G.loudnorm_2pass(out)
    return total, None

if __name__ == '__main__':
    tot, caps = {'v5': v5, 'v4': v4, 'faceless': faceless, 'faceless2': faceless2}[sys.argv[1]]()
    print(sys.argv[1], round(tot, 2), 's')
    for c in caps or []: print(f'{c[1]:6.2f}-{c[2]:6.2f}  {c[0]}')
