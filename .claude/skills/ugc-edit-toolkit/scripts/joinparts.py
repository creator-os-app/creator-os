#!/usr/bin/env python3
"""Join split lossless HEVC parts (Muse's *-partN.mp4) WITHOUT -c copy: parts start on edit-list-hidden pre-roll frames, so a copy concat has decode errors and video ~0.1 s longer per part than audio.
Decode each part, trim its video to its own audio duration, concat filter, re-encode once.   python3 joinparts.py out.mp4 part0.mp4 part1.mp4 ..."""
import sys, subprocess
def dur(p, s):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries', 'stream=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.split()
    return float(r[0]) if r else None
out, parts = sys.argv[1], sys.argv[2:]
if len(parts) == 1: parts = parts * 1
cmd = ['ffmpeg', '-v', 'error', '-y']; fc = []; lab = ''; has_a = dur(parts[0], 'a') is not None
for i, p in enumerate(parts):
    cmd += ['-i', p]; ad = dur(p, 'a') if has_a else dur(p, 'v')
    fc.append(f'[{i}:v]fps=30,trim=0:{ad:.4f},setpts=PTS-STARTPTS[v{i}]'); lab += f'[v{i}]'
    if has_a: fc.append(f'[{i}:a]aresample=48000,asetpts=PTS-STARTPTS[a{i}]'); lab += f'[a{i}]'
fc.append(f'{lab}concat=n={len(parts)}:v=1:a={1 if has_a else 0}[v]' + ('[a]' if has_a else ''))
m = ['-map', '[v]'] + (['-map', '[a]', '-c:a', 'aac', '-b:a', '256k'] if has_a else [])
subprocess.run(cmd + ['-filter_complex', ';'.join(fc)] + m + ['-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)
print(out, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip())
