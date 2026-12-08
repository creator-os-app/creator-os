#!/usr/bin/env python3
"""PRIMALS silent bonus video (Muse packet vxru0d): 5 reasons text cards over B-roll + original synthesized upbeat loop (commercial-safe, no samples).
Usage: python3 pr_silent.py <WORKDIR>   (needs src/{boxc2,boxopen,cheek,silent,mac}.mp4 and pr1.py title_png)"""
import sys, os, subprocess, wave
sys.argv = [sys.argv[0], 'x', sys.argv[1], 'caps']          # pr1 reads argv[2] as WORKDIR
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, gasworks as G
from PIL import Image, ImageDraw, ImageFont
import premium as PR
W = sys.argv[2]; S = lambda n: f'{W}/src/{n}.mp4'
def title_png(path, text, y_center=420, size=84, font=None, maxw=900, pill=False):
    f = ImageFont.truetype(PR.FX, size); img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lines, cur = [], ''
    for wd in text.split():
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur); lh = int(size * 1.15); y0 = y_center - lh * len(lines) / 2
    for i, l in enumerate(lines): d.text(((1080 - d.textlength(l, font=f)) / 2, y0 + i * lh), l, font=f, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255))
    box = img.getchannel('A').getbbox(); y0b = max(0, box[1] - 4) & ~1; y1b = min(1920, box[3] + 4); y1b = y0b + ((y1b - y0b + 1) & ~1)
    img.crop((0, y0b, 1080, y1b)).save(path); return y0b
G.cap_png = title_png
import os as _os
PRV = _os.environ.get('PRV', '1')   # '1' = Dec 7 build; '2' = Lauryn Dec 8 fixes (EMF card -> 30x less electric field, hormones card deleted); '2alt' = v2 + title count changed to 4 reasons
CARDS = [('5 reasons you should switch to this electric toothbrush', 'boxc2', 0.0, 3.6),
         ('1. ZERO microplastics. Protects from 2.3M microplastics/year', 'boxopen', 0.5, 3.8),
         ('2. Low-EMF engineered, 19x less electric field', 'cheek', 0.4, 3.6),
         ('3. Battery lasts up to 365 days', 'boxc2', 1.2, 3.2),
         ('4. Removes 10x more plaque than a manual toothbrush', 'mac', 10.0, 3.8),
         ('5. Protects your hormones, no BPA or toxic glue', 'boxopen', 7.0, 4.0)]
if PRV != '1':
    CARDS[2] = ('2. Low-EMF engineered, 30x less electric field', 'cheek', 0.4, 3.6); CARDS.pop()
    if PRV == '2alt': CARDS[0] = ('4 reasons you should switch to this electric toothbrush',) + CARDS[0][1:]
t = 0.0; ov, caps = [], []
for txt, clip, cs, d in CARDS:
    ov.append((S(clip), cs, t, t + d, 1, 0.5)); caps.append((txt, t + 0.05, t + d - 0.05, 420, 84 if len(txt) < 40 else 76)); t += d
total = t
# music: 120 bpm, kick + hat + bass + pad, original synth
sr = 44100; n = int((total + 1) * sr); x = np.zeros(n); beat = 0.5
def env(L, a=0.005, r=0.2): e = np.ones(L); k = int(a * sr); e[:k] = np.linspace(0, 1, k); e *= np.exp(-np.linspace(0, 1, L) / r * 3); return e
def add(sig, at):
    i = int(at * sr); x[i:i + len(sig)] += sig[:max(0, n - i)] if i < n else 0
tt = np.arange(int(0.25 * sr)) / sr
kick = np.sin(2 * np.pi * (50 + 110 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
chords = [[261.6, 329.6, 392.0], [196.0, 246.9, 392.0], [220.0, 261.6, 329.6], [174.6, 261.6, 349.2]]; roots = [65.4, 49.0, 55.0, 43.7]
for b in range(int((total + 1) / beat)):
    at = b * beat; add(kick * 0.9, at) if b % 1 == 0 else None
    hat = np.random.RandomState(b).randn(int(0.05 * sr)) * np.exp(-np.arange(int(0.05 * sr)) / sr * 90); add(hat * 0.12, at + beat / 2)
    if b % 4 == 2: add(np.random.RandomState(b + 99).randn(int(0.12 * sr)) * np.exp(-np.arange(int(0.12 * sr)) / sr * 35) * 0.25, at)
    bar = (b // 4) % 4; L = int(beat * sr); tb = np.arange(L) / sr
    add(np.sign(np.sin(2 * np.pi * roots[bar] * 2 * tb)) * 0.18 * env(L, 0.005, 0.5), at + beat / 2 if b % 2 else at)
for bar in range(int((total + 1) / 2) + 1):
    L = int(2.0 * sr); tb = np.arange(L) / sr; pad = sum(np.sin(2 * np.pi * f * tb) + 0.4 * np.sin(2 * np.pi * 2 * f * tb) for f in chords[bar % 4]) * 0.05
    add(pad * np.minimum(1, tb / 0.05) * np.minimum(1, (2.0 - tb) / 0.2), bar * 2.0)
x = x[:int(total * sr)]; x *= np.minimum(1, (len(x) - np.arange(len(x))) / (0.8 * sr)); x = x / np.abs(x).max() * 0.8
with wave.open(f'{W}/tmp/music.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype(np.int16).tobytes())
base = f'{W}/out/_silent_base.mp4'
G.build(base, None, [(S('mac'), 0.0, total, 0.0)], ov, caps, [], W, tail_fade=0.01, afx={S('mac'): 'volume=0,'})
fn = f'{W}/out/primals-silent-5-reasons-v1.mp4' if PRV == '1' else f'{W}/out/primals-silent-5-reasons-v2.mp4' if PRV == '2' else f'{W}/out/primals-silent-4-reasons-v2.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-i', f'{W}/tmp/music.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', fn], check=True)
os.remove(base); print('silent total', round(total, 2))
