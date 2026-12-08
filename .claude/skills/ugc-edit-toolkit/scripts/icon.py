#!/usr/bin/env python3
"""Streaks app-icon pop (Muse addenda #m2ae37 + #dhnim5): on every spoken 'Streaks' that lands on a FACE segment, show the app icon top-right for ~1.2 s,
same size/position in all videos, clean fade pop, nothing over the screen-recording beats. Usage: icon.py <in.mp4> <final_vN.json> <captions-vN.txt> <out.mp4> [icon_t.png]
Word times come from the transcript of the clean render (same timeline as the captioned render). Audio is stream-copied."""
import sys, json, re, subprocess
vin, tj, capf, vout = sys.argv[1:5]; icon = sys.argv[5] if len(sys.argv) > 5 else '/root/st/src/icon_t.png'
SIZE, X, Y, HOLD, FADE = 230, 1080 - 230 - 56, 190, 1.2, 0.10
win = []
for l in open(capf):
    if l.startswith('screen'): win = [tuple(map(float, m)) for m in re.findall(r'([\d.]+)-([\d.]+)', l.split(':', 1)[1])]
ts = []
for a, b, w in json.load(open(tj)):
    if ('streak' in w.lower() or w.lower().startswith('freak')) and not any(x - 0.05 <= (a + b) / 2 <= y + 0.05 for x, y in win): ts.append(max(0.0, a - 0.05))
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vin], capture_output=True, text=True).stdout)
print('icon at', [round(t, 2) for t in ts], 'screen windows', win)
if not ts: sys.exit('no Streaks mention on a face segment')
fc = f'[1:v]format=rgba,scale={SIZE}:-1,split={len(ts)}' + ''.join(f'[i{k}]' for k in range(len(ts))) + ';'
last = '0:v'
for k, t in enumerate(ts):
    fc += f'[i{k}]fade=t=in:st={t:.3f}:d={FADE}:alpha=1,fade=t=out:st={t + HOLD - FADE:.3f}:d={FADE}:alpha=1[f{k}];[{last}][f{k}]overlay={X}:{Y}:eof_action=pass[o{k}];'; last = f'o{k}'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vin, '-loop', '1', '-framerate', '30', '-t', f'{dur:.3f}', '-i', icon, '-filter_complex', fc.rstrip(';'), '-map', f'[{last}]', '-map', '0:a',
  '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', '-movflags', '+faststart', vout], check=True)
