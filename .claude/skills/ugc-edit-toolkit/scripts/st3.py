#!/usr/bin/env python3
"""Streaks floating-head videos (Muse packet dfnj06, Dec 8): app screen recording full-frame + Tristen's face in a circular corner bubble (same size/position in every video),
his voice is the whole track (highpass 80 + two-pass -14), NO burned captions. Cuts: face/voice pieces from the take (gaps trimmed), screen pieces retimed so the tap lands as the opener ends,
reveal ~8 s, value line over the result screen, closer over the result tail (frozen last result frame), tail 0.75 s.
python3 st3.py <v1|v2> <WORKDIR>   WORKDIR/src: rec_tight.mp4 face1.mp4 face2.mp4 closer.mp4"""
import sys, os, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pc4
W, H, FPS = 1080, 1920, 30
D = 340; BX, BY = W - D - 44, 190         # bubble: diameter 340, top-right, same in both videos
SCR = 'crop=720:1280:0:143,scale=1080:1920:flags=lanczos:in_range=pc:out_range=tv'
FACE = 'crop=520:520:100:150,scale=%d:%d:flags=lanczos:in_range=pc:out_range=tv' % (D, D)
FACE_WIDE = 'crop=640:640:40:120,scale=%d:%d:flags=lanczos:in_range=pc:out_range=tv' % (D, D)   # rev2 Pokemon: zoomed out so the whole head + beard shows
TAIL = 0.75
CAP_C, CAP_H = 1280, 110      # caption band: centred in the gap between the card bottom (~y1260) and the price (~y1340); Muse/Tristen Dec 9: 2/3 size, never over price, name line or buttons
FIXW = {'streak': 'Streaks', 'streaks': 'Streaks', 'umbrian': 'Umbreon', 'mu': 'Mew', 'ex7820': 'ex $78.20'}
OVR = {('faceU.mp4', 4.38): "is a", ('faceU.mp4', 4.78): 'dud,'}   # Tristen-confirmed wording where Whisper heard it wrong: 'If this Christmas pack is a dud'
EXTRA = {'faceU.mp4': [[3.37, 3.50, 'If']]}   # words Whisper dropped (audio has them: speech onset 3.37 s)
CFG = {
 # face pieces (src, a, b); screen pieces (rec_a, rec_b, out_dur) (out durations sum = face total); hold = frozen last screen frame for the closer
 'v1': dict(rec='rec_tight.mp4', face=[('face1.mp4', 3.30, 8.85), ('face1.mp4', 10.75, 18.15), ('face1.mp4', 22.37, 24.10)],
            screen=[(4.0, 6.9, 5.55), (6.9, 12.5, 2.6), (12.4, 16.6, 4.8)], hold=1.73),
 'v2': dict(rec='rec_tight.mp4', face=[('face2.mp4', 4.06, 14.80), ('closer.mp4', 2.68, 4.42)],
            screen=[(5.0, 6.9, 4.6), (6.9, 12.2, 1.6), (12.2, 16.4, 4.55)], hold=1.74),
}

# ---- Pokemon pulls (Muse packets xwqheb/rculez/z2d1lg/rde1uh): face take = 3 opener variants + reaction + closer; one recording per pull
Q = lambda x: round(x * FPS) / FPS
POKE_JOBS = set()
POKE = {
 'pikachu': dict(face='faceP.mp4', rec='recP.mp4', openers=[(3.5, 7.25), (8.35, 10.95), (11.85, 14.55)], gap=(14.6, 2.3), react=[(16.9, 21.05), (23.25, 25.9)], closer=(28.6, 30.4),
                 pack=(2.0, 3.7), anim=(3.7, 10.3), result=(10.3, 16.0)),
 'mew': dict(face='faceM.mp4', rec='recM.mp4', openers=[(3.95, 8.3), (11.6, 15.5), (17.1, 20.15)], gap=(8.45, 2.5), react=[(20.8, 23.1), (25.2, 28.55)], closer=(29.15, 30.75),
              pack=(0.0, 1.5), anim=(1.5, 7.6), result=(7.6, 14.3)),
 'umbreon': dict(face='faceU.mp4', rec='recU.mp4', openers=[(3.4, 6.65), (8.4, 12.3), (15.4, 17.85)], gap=(12.5, 2.5), react=[(18.7, 23.45)], closer=(27.7, 29.3),
                  pack=(9.0, 11.2), anim=(11.2, 18.7), result=(18.7, 26.0)),
}
for _k, _v in POKE.items():
    for _i, (_a, _b) in enumerate(_v['openers'], 1):
        lo = Q(_b + 0.15 - (_a - 0.1)); g0, gd = _v['gap']; gd = Q(gd)
        react = [(a, a + Q(b - a)) for a, b in _v['react']]; lr = sum(b - a for a, b in react); ca, cb = _v['closer']; lc = Q(cb - ca)
        rs, re_ = _v['result']
        POKE_JOBS.add(f'streaks-{_k}-v{_i}')
        CFG[f'streaks-{_k}-v{_i}'] = dict(rec=_v['rec'], face=[(_v['face'], Q(_a - 0.1), Q(_a - 0.1) + lo), (_v['face'], g0, g0 + gd)] + [(_v['face'], a, b) for a, b in react] + [(_v['face'], ca, ca + lc)],
            screen=[(_v['pack'][0], _v['pack'][1], lo), (_v['anim'][0], _v['anim'][1], gd), (rs, min(re_, rs + lr * 1.2), lr)], hold=lc)
def small_card(card, active, size=60):
    from PIL import ImageFont; import premium
    toks = [(w[2], i == active) for i, w in enumerate(card)]
    while True:
        f = ImageFont.truetype(premium.FX, size); im = Image.new('RGBA', (1080, CAP_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sp = d.textlength(' ', font=f)
        wtot = sum(d.textlength(t, font=f) for t, _ in toks) + sp * (len(toks) - 1)
        if wtot <= 980 or size <= 40: break
        size -= 2
    x = (1080 - wtot) / 2; y = (CAP_H - int(size * 1.15)) // 2
    for t, act in toks:
        d.text((x, y), t, font=f, fill=premium.GOLD if act else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(t, font=f) + sp
    return im
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def main(job, wd, rev2=False):
    global FACE
    c = CFG[job]
    if job.startswith('streaks-'): FACE = c.get('facefilter', FACE_WIDE)
    caps = rev2 or c.get('caps', False)
    nocap = c.get('nocap', (1,) if job in POKE_JOBS else ())
    S = lambda n: f'{wd}/src/{n}'; B = f'{wd}/build'; os.makedirs(B, exist_ok=True)
    ftot = sum(b - a for _, a, b in c['face']); stot = sum(d for _, _, d in c['screen']) + c['hold']
    n_face = [int(round((b - a) * FPS)) for _, a, b in c['face']]
    total = (sum(n_face) / FPS) + TAIL; n = int(round(total * FPS))
    # screen clip
    inp = ['-i', S(c['rec'])]; fc = []; labs = ''
    for i, (a, b, d) in enumerate(c['screen']):
        nf = int(round(d * FPS)); fc.append(f'[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{d / (b - a):.5f},fps={FPS},trim=end_frame={nf},setpts=PTS-STARTPTS,{SCR},format=yuv420p[s{i}]'); labs += f'[s{i}]'
    last_b = c['screen'][-1][1]
    fc.append(f'[0:v]trim={last_b - 0.1}:{last_b},setpts=PTS-STARTPTS,fps={FPS},{SCR},format=yuv420p,trim=end_frame=1,loop=loop=-1:size=1,trim=end_frame={int(round((c["hold"] + TAIL) * FPS))},setpts=PTS-STARTPTS[hold]')
    fc.append(f'{labs}[hold]concat=n={len(c["screen"]) + 1}:v=1:a=0[o]')
    scr = f'{B}/{job}_screen.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', scr], check=True)
    # face bubble clip (+ frozen tail)
    fin = []; fc = []; labs = ''
    for i, ((sp, a, b), nf) in enumerate(zip(c['face'], n_face)):
        if sp not in fin: fin.append(sp)
        fc.append(f'[{fin.index(sp)}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={nf},setpts=PTS-STARTPTS,{FACE},format=yuv420p[f{i}]'); labs += f'[f{i}]'
    fc.append(f'{labs}concat=n={len(c["face"])}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL + 0.5}[o]')
    fcl = f'{B}/{job}_face.mp4'; cmd = ['ffmpeg', '-v', 'error', '-y']
    for sp in fin: cmd += ['-i', S(sp)]
    subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', fcl], check=True)
    # bubble compositing masks
    ss = 4; m = Image.new('L', (D * ss, D * ss), 0); ImageDraw.Draw(m).ellipse((0, 0, D * ss - 1, D * ss - 1), fill=255); m = m.resize((D, D), Image.LANCZOS)
    ring = Image.new('RGBA', (D + 16, D + 16), (0, 0, 0, 0)); rm = Image.new('L', ((D + 16) * ss, (D + 16) * ss), 0); ImageDraw.Draw(rm).ellipse((0, 0, (D + 16) * ss - 1, (D + 16) * ss - 1), fill=255)
    ring.paste((255, 255, 255, 255), (0, 0), rm.resize((D + 16, D + 16), Image.LANCZOS))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((BX - 8, BY - 8 + 10, BX + D + 8, BY + D + 8 + 10), fill=(0, 0, 0, 170)); sh = sh.filter(ImageFilter.GaussianBlur(14))
    rs = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', scr, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    rf = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', fcl, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    raw = f'{B}/{job}_raw.mp4'
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-frames:v', str(n), raw], stdin=subprocess.PIPE)
    last_s = last_f = None
    for i in range(n):
        b = rs.stdout.read(W * H * 3); g = rf.stdout.read(D * D * 3)
        if len(b) == W * H * 3: last_s = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
        if len(g) == D * D * 3: last_f = Image.fromarray(np.frombuffer(g, np.uint8).reshape(D, D, 3).copy())
        fr = last_s.convert('RGBA'); fr = Image.alpha_composite(fr, sh); fr.alpha_composite(ring, (BX - 8, BY - 8)); fr.paste(last_f, (BX, BY), m)
        wr.stdin.write(fr.convert('RGB').tobytes())
    wr.stdin.close(); wr.wait()
    for r in (rs, rf):
        try: r.stdout.close(); r.terminate()
        except Exception: pass
    # audio: voice pieces concat (12 ms edge fades), highpass + two-pass -14, tail pad, fade-out
    ins = []; fc = []; labs = ''
    for i, (sp, a, b) in enumerate(c['face']):
        if sp not in ins: ins.append(sp)
        d = n_face[i] / FPS; fc.append(f'[{ins.index(sp)}:a]atrim={a}:{a + d:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d - 0.012:.3f}:d=0.012[a{i}]'); labs += f'[a{i}]'
    fc.append(f'{labs}concat=n={len(c["face"])}:v=0:a=1,apad=pad_dur={TAIL}[o]')
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for sp in ins: cmd += ['-i', S(sp)]
    voice = f'{B}/{job}_voice.wav'; subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', '[o]', voice], check=True); vn = f'{B}/{job}_voice_n.wav'; pc4.ln2(voice, vn)
    out = f'{wd}/fin/{job if job.startswith("streaks-") else "streaks-invicta-" + job}{c.get("suffix", "-rev2" if rev2 else "")}.mp4'; os.makedirs(f'{wd}/fin', exist_ok=True)
    vin = ['-i', raw]; vmap = ['-map', '0:v', '-c:v', 'copy']; vf = []
    if caps:   # House Premium word captions on the final clock (tx word times mapped through the face pieces), lower third under the card
        import premium; premium.BAND_Y = CAP_C - CAP_H // 2; premium.BAND_H = CAP_H; premium.render_card = small_card
        words = []; off = 0.0
        for pi, ((sp, a, b), nf) in enumerate(zip(c['face'], n_face)):
            d = nf / FPS
            if pi in nocap: off += d; continue   # reveal gap: no speech (Whisper hallucinates 'Yo,' there)
            for ws, we, w in json.load(open(f'{wd}/tx/{os.path.splitext(sp)[0]}.json')):
                ow = OVR.get((sp, ws), w)
                if ow is None or not (ws >= a - 0.5 and ws < a + d - 0.05): continue
                if ws < a + 0.1: ws = a + 0.1; we = max(we, ws + 0.22)   # Whisper times run early on the first words of a take: clamp to the piece onset
                if ow[:1] in ',.' and len(ow) > 1 and ow[1].isdigit() and words: words[-1][2] += ow; words[-1][1] = min(off + we - a, off + d); continue   # '$1' ',450' -> '$1,450'
                words.append([off + ws - a, min(off + we - a, off + d), ow])
            for ws, we, w in EXTRA.get(sp, []):
                if a <= ws < a + d: words.append([off + ws - a, off + we - a, w])
            off += d
        words.sort(key=lambda x: x[0])
        (cd, cy), txt = premium.make_seq(words, f'{B}/{job}_caps', total, FIXW, maxw=4)
        print(' | '.join(t[0] for t in txt))
        vin = ['-i', raw, '-framerate', '30', '-i', f'{cd}/%05d.png']; vmap = ['-filter_complex', f'[0:v][1:v]overlay=0:{cy}:shortest=1[v]', '-map', '[v]', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + vin + ['-i', vn] + vmap + ['-map', f'{vin.count("-i")}:a', '-af', f'afade=t=out:st={total - 0.15:.3f}:d=0.15', '-c:a', 'aac', '-b:a', '256k', '-t', f'{total:.3f}', '-movflags', '+faststart', out], check=True)
    print(out, round(total, 2), 's')
if __name__ == '__main__':
    tag = sys.argv[3] if len(sys.argv) > 3 else None      # e.g. rev2 / rev5: captions on, output suffix -<tag>
    if tag: CFG[sys.argv[1]]['suffix'] = '-' + tag
    main(sys.argv[1], sys.argv[2], bool(tag))
