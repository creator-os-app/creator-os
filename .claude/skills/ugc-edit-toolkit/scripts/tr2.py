#!/usr/bin/env python3
"""Chunked Whisper word timing (long takes drift ~1 s after 25 s on one pass; verified vs silencedetect). Usage: tr2.py in.mp4 out.json
Splits the audio at real pauses (silencedetect) into <= ~18 s chunks, transcribes each alone, offsets the times."""
import sys, json, subprocess, re, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
a = np.frombuffer(raw, dtype=np.float32); dur = len(a) / 16000
o = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'silencedetect=n=-35dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', o)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', o)]
mids = [(s + e) / 2 for s, e in zip(st, en)]
cuts = [0.0]; 
for m in mids:
    if m - cuts[-1] >= 12: cuts.append(m)
if dur - cuts[-1] < 4 and len(cuts) > 1: cuts.pop()
cuts.append(dur)
m = WhisperModel('small.en', device='cpu', compute_type='int8'); res = []
for c0, c1 in zip(cuts, cuts[1:]):
    segs, _ = m.transcribe(a[int(c0 * 16000):int(c1 * 16000)], word_timestamps=True, condition_on_previous_text=False)
    res += [[round(w.start + c0, 2), round(w.end + c0, 2), w.word.strip()] for s in segs for w in s.words]
json.dump(res, open(out, 'w')); print(len(res), 'words', [round(c, 1) for c in cuts])
