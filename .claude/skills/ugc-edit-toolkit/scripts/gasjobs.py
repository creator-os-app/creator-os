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
    ov = [(S('pendant'), 9.0, 10.95, 11.75, 1, 0.5), (S('braceletb'), 7.5, 11.75, 12.45, 1, 0.5),
          (S('chain'), 3.5, 12.45, 13.25, 1, 0.5), (S('ring'), 5.0, 13.25, 14.0, 1, 0.5),
          (S('flat1'), 1.0, 14.0, 16.55, 1, 0.5), (S('flat2'), 6.0, 16.55, 18.5, 1, 0.5),
          (S('loadin'), 1.0, 18.5, 19.9, 1, 0.5), (S('loadin'), 21.0, 19.9, 20.9, 1, 0.5), (S('tree'), 2.8, 20.9, 22.3, 1, 0.5)]
    return G.build(f'{W}/out/gasper-video5-girlfriend-v1.mp4', S('v5'), [(0.0, 23.14)], ov, caps, [(PILL, 16.6, 23.14)], W), caps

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
    out = f'{W}/out/gasper-video4-boyfriend-v2.mp4'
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

if __name__ == '__main__':
    tot, caps = {'v5': v5, 'v4': v4, 'faceless': faceless}[sys.argv[1]]()
    print(sys.argv[1], round(tot, 2), 's')
    for c in caps or []: print(f'{c[1]:6.2f}-{c[2]:6.2f}  {c[0]}')
