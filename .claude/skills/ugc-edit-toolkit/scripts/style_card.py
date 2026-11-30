#!/usr/bin/env python3
"""Style card: measure how a reference video is paced and coloured BEFORE matching it, and compare an edit against it AFTER.

  python3 style_card.py reference.mp4 [--out DIR] [--words words.json] [--vs mine.mp4]

Measures (all from pixels/audio, nothing is guessed about content):
  length, size, fps, loudness (LUFS) · cuts: count, cuts/min, shot-length mean/median/shortest/longest, time of first cut ·
  motion energy · colour: 5 dominant colours, brightness, contrast, saturation · flashes: brightness spikes that snap back
  (white/yellow flashes, washes: Tristen bans these unless a brief asks) · speech (if --words word-timing json): words/min, hook delay.
Writes DIR/style_card.md and DIR/sheet.jpg (one frame per shot). With --vs, also prints reference vs yours side by side with a verdict.
Needs ffmpeg/ffprobe, numpy, Pillow. Honest limits: it cannot tell captions fonts, zoom moves or what is on screen: look at sheet.jpg."""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

FPS, W, H = 15, 90, 160


def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    j = json.loads(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,r_frame_rate', '-of', 'json', path]).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    n, d = (v['r_frame_rate'].split('/') + ['1'])[:2]
    r = sh(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128', '-f', 'null', '-']).stderr
    m = re.findall(r'I:\s+(-?\d+\.\d+) LUFS', r)
    return dict(duration=float(j['format']['duration']), w=int(v['width']), h=int(v['height']), fps=round(float(n) / max(float(d), 1), 2),
                has_audio=any(s['codec_type'] == 'audio' for s in j['streams']), lufs=float(m[-1]) if m else None)


def frames(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def kmeans(px, k=5, it=12):
    rng = np.random.default_rng(0); c = px[rng.choice(len(px), k, replace=False)].astype(float)
    for _ in range(it):
        lab = np.argmin(((px[:, None, :] - c[None]) ** 2).sum(-1), axis=1)
        for i in range(k):
            if (lab == i).any(): c[i] = px[lab == i].mean(0)
    return c, np.bincount(lab, minlength=k) / len(lab)


def analyse(path, words=None):
    p = probe(path); fr = frames(path); n = len(fr); g = fr.mean(axis=3)
    d = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
    med = float(np.median(d)); mad = float(np.median(np.abs(d - med))) or 1.0
    thr = max(18.0, med + 8 * mad * 1.4826)
    cuts = []
    for i in range(len(d)):
        if d[i] > thr and d[i] >= d[max(0, i - 1)] and d[i] >= d[min(len(d) - 1, i + 1)]:
            if not cuts or i - cuts[-1] > 3: cuts.append(i)
    ct = [(i + 1) / FPS for i in cuts]; bounds = [0.0] + ct + [n / FPS]
    shots = [b - a for a, b in zip(bounds[:-1], bounds[1:]) if b - a > 0.05]
    br = g.mean(axis=(1, 2))
    flashes = []
    for i in range(4, n - 6):
        base = np.median(br[i - 4:i - 1]); after = br[i + 3:i + 6].mean()
        if abs(br[i] - base) > 28 and abs(after - base) < 14 and (not flashes or (i - flashes[-1]) / FPS > 0.4): flashes.append(i)
    sat = (fr.max(3).astype(float) - fr.min(3)) / np.maximum(fr.max(3), 1)
    sub = fr[::6, ::3, ::3].reshape(-1, 3).astype(float)
    sub = sub[np.random.default_rng(1).choice(len(sub), min(20000, len(sub)), replace=False)]
    cen, share = kmeans(sub); order = np.argsort(-share)
    pal = [('#%02x%02x%02x' % tuple(int(x) for x in cen[i]), float(share[i])) for i in order]
    s = dict(path=path, **p, n_frames=n, cuts=len(ct), cut_times=ct, cuts_per_min=len(ct) / p['duration'] * 60,
             shot_mean=float(np.mean(shots)), shot_median=float(np.median(shots)), shot_min=float(min(shots)), shot_max=float(max(shots)),
             first_cut=ct[0] if ct else None, motion=float(np.mean(np.minimum(d, thr))), brightness=float(br.mean()), contrast=float(g.std(axis=(1, 2)).mean()),
             saturation=float(sat.mean()), palette=pal, flashes=[(i / FPS) for i in flashes], shots=shots, bounds=bounds)
    if words:
        w = json.load(open(words)); sp = w[-1][1] - w[0][0]
        s.update(wpm=len(w) / max(sp, 1) * 60, hook_delay=w[0][0], words=len(w))
    s['_frames'] = fr
    return s


def sheet(s, out):
    fr = s['_frames']; idx = [min(int(b * FPS) + 1, len(fr) - 1) for b in s['bounds'][:-1]][:36]
    cols = 9; rows = (len(idx) + cols - 1) // cols; tw, th = 120, 213
    im = Image.new('RGB', (cols * tw, rows * th), 'black'); d = ImageDraw.Draw(im)
    for k, i in enumerate(idx):
        t = Image.fromarray(fr[i]).resize((tw, th)); im.paste(t, ((k % cols) * tw, (k // cols) * th)); d.text(((k % cols) * tw + 3, (k // cols) * th + 3), f'{i / FPS:.1f}s', fill=(255, 255, 0))
    im.save(out, quality=85)


def card(s, name):
    f = lambda v, nd=1: 'n/a' if v is None else f'{v:.{nd}f}'
    L = [f'# Style card: {name}', '', '## Basics', f"- {s['w']}x{s['h']}, {f(s['duration'])} s, {s['fps']} fps, audio {'yes' if s['has_audio'] else 'NO'}, loudness {f(s['lufs'])} LUFS",
         '', '## Rhythm', f"- {s['cuts']} cuts = **{f(s['cuts_per_min'])} cuts/min**; shot length mean {f(s['shot_mean'])} s, median {f(s['shot_median'])} s, shortest {f(s['shot_min'])} s, longest {f(s['shot_max'])} s",
         f"- first cut at {f(s['first_cut'])} s (hook speed); motion energy {f(s['motion'])}", '',
         '## Colour', f"- brightness {f(s['brightness'],0)}/255, contrast {f(s['contrast'],0)}, saturation {f(s['saturation']*100,0)}%",
         '- dominant colours: ' + ', '.join(f"{h} ({p*100:.0f}%)" for h, p in s['palette']), '',
         '## Flashes / washes (brightness spikes that snap back)', f"- {len(s['flashes'])} found" + (': at ' + ', '.join(f'{t:.1f}s' for t in s['flashes'][:12]) if s['flashes'] else ' (none)')]
    if 'wpm' in s: L += ['', '## Speech', f"- {f(s['wpm'],0)} words/min, {s['words']} words, first word at {f(s['hook_delay'])} s"]
    L += ['', '## To match this', f"- aim for about one cut every {f(s['shot_median'])}-{f(s['shot_mean'])} s; open with a cut/graphic by {f(s['first_cut'])} s",
          f"- keep brightness near {f(s['brightness'],0)} and loudness near {f(s['lufs'])} LUFS", '- see sheet.jpg for what each shot looks like (this tool cannot see fonts, captions or zoom moves)']
    return '\n'.join(L) + '\n'


def compare(a, b):
    rows = [('length s', 'duration', 1), ('cuts/min', 'cuts_per_min', 1), ('median shot s', 'shot_median', 2), ('first cut s', 'first_cut', 1), ('brightness', 'brightness', 0),
            ('saturation %', 'saturation', 0), ('LUFS', 'lufs', 1), ('flashes', None, 0)]
    out = [f"{'':16}{'reference':>12}{'yours':>12}"]
    for lab, k, nd in rows:
        va = len(a['flashes']) if k is None else a[k]; vb = len(b['flashes']) if k is None else b[k]
        if k == 'saturation': va, vb = (va or 0) * 100, (vb or 0) * 100
        fmt = lambda v: 'n/a' if v is None else f'{v:.{nd}f}'
        out.append(f'{lab:16}{fmt(va):>12}{fmt(vb):>12}')
    notes = []
    if abs(a['cuts_per_min'] - b['cuts_per_min']) > 0.3 * max(a['cuts_per_min'], 1): notes.append(f"pacing differs: reference {a['cuts_per_min']:.0f} cuts/min vs yours {b['cuts_per_min']:.0f}")
    if len(b['flashes']) > len(a['flashes']): notes.append(f"yours has MORE flashes ({len(b['flashes'])} vs {len(a['flashes'])}): check at " + ', '.join(f'{t:.1f}s' for t in b['flashes'][:8]))
    if abs(a['brightness'] - b['brightness']) > 20: notes.append(f"brightness differs: reference {a['brightness']:.0f} vs yours {b['brightness']:.0f} (yours is {'darker' if b['brightness'] < a['brightness'] else 'brighter'})")
    if a['lufs'] is not None and b['lufs'] is not None and abs(a['lufs'] - b['lufs']) > 3: notes.append(f"loudness differs by {abs(a['lufs'] - b['lufs']):.1f} LUFS")
    out.append('verdict: ' + ('; '.join(notes) if notes else 'close on pacing, brightness, loudness and flashes (still look at the sheets)'))
    return '\n'.join(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--out'); ap.add_argument('--words'); ap.add_argument('--vs')
    a = ap.parse_args(); name = os.path.splitext(os.path.basename(a.video))[0]; out = a.out or f'style_card_{name[:30]}'
    os.makedirs(out, exist_ok=True)
    s = analyse(a.video, a.words); open(f'{out}/style_card.md', 'w').write(card(s, name)); sheet(s, f'{out}/sheet.jpg')
    print(card(s, name)); print(f'-> {out}/style_card.md, {out}/sheet.jpg')
    if a.vs:
        t = analyse(a.vs); sheet(t, f'{out}/sheet_vs.jpg'); print('\n=== reference vs yours ===\n' + compare(s, t))
