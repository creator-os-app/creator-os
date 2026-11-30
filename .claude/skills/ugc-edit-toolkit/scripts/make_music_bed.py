"""Generates a short original background bed (soft chords + pluck arpeggio + soft kick + hats), 92 bpm, ~31 s, stereo WAV.
Usage: python3 -I make_music_bed.py build/bed.wav
Mix under a video (voice stays untouched):
  ffmpeg -i video.mp4 -i bed.wav -filter_complex "[1:a]volume=0.20,afade=t=in:d=0.8,afade=t=out:st=<dur-1.6>:d=1.6[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k out.mp4
Always also deliver the version without music."""
import sys, wave
import numpy as np
sr = 44100; bpm = 92; beat = 60 / bpm; bars = 12; dur = bars * 4 * beat
t = np.arange(int(dur * sr)) / sr
L = np.zeros_like(t); R = np.zeros_like(t)
midi = lambda n: 440 * 2 ** ((n - 69) / 12)
chords = [[48, 55, 59, 64], [45, 52, 60, 64], [41, 48, 57, 64], [43, 50, 57, 62]]
def env(n, a, r):
    e = np.ones(n); a = int(a * sr); r = int(r * sr); e[:a] = np.linspace(0, 1, a); e[-r:] = np.linspace(1, 0, r); return e
for b in range(bars):
    ch = chords[b % 4]; s = int(b * 4 * beat * sr); n = int(4 * beat * sr)
    seg = np.zeros(n); tt = np.arange(n) / sr
    for note in ch:
        f = midi(note)
        for det in (-0.4, 0.4):
            seg += np.sin(2 * np.pi * (f + det) * tt) * 0.5 + np.sin(2 * np.pi * 2 * (f + det) * tt) * 0.12
    seg *= env(n, 0.5, 0.6) * 0.05
    L[s:s + n] += seg[:len(L[s:s + n])]; R[s:s + n] += seg[:len(R[s:s + n])]
    for k in range(8):
        note = ch[[1, 2, 3, 2, 1, 2, 3, 2][k]] + 12; f = midi(note); st = s + int(k * beat / 2 * sr); m = int(0.5 * sr)
        tp = np.arange(m) / sr; p = (np.sin(2 * np.pi * f * tp) + 0.3 * np.sin(2 * np.pi * 2 * f * tp)) * np.exp(-tp * 7) * 0.045
        e = min(len(L) - st, m); pan = 0.35 + 0.3 * np.sin(k)
        if e > 0: L[st:st + e] += p[:e] * (1 - pan); R[st:st + e] += p[:e] * pan
    for k in (0, 2):
        st = s + int(k * beat * sr); m = int(0.25 * sr); tp = np.arange(m) / sr
        kick = np.sin(2 * np.pi * (45 + 60 * np.exp(-tp * 28)) * tp) * np.exp(-tp * 14) * 0.22
        e = min(len(L) - st, m); L[st:st + e] += kick[:e]; R[st:st + e] += kick[:e]
    rng = np.random.default_rng(b)
    for k in range(1, 8, 2):
        st = s + int(k * beat / 2 * sr); m = int(0.06 * sr); tp = np.arange(m) / sr
        h = np.diff(rng.standard_normal(m + 1)) * np.exp(-tp * 55) * 0.05
        e = min(len(L) - st, m); L[st:st + e] += h[:e]; R[st:st + e] += h[:e]
mx = max(np.abs(L).max(), np.abs(R).max()); L /= mx; R /= mx
st = np.stack([L, R], 1) * 0.8
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st * 32767).astype('<i2').tobytes())
print('bed', round(dur, 1), 's ->', sys.argv[1])
