import subprocess, sys, re, json
f = sys.argv[1]
def run(*a): return subprocess.run(a, capture_output=True, text=True)
print('decode errors:', run('ffmpeg', '-v', 'error', '-i', f, '-f', 'null', '-').stderr.strip() or 'none')
print(run('ffprobe', '-v', 'error', '-show_entries', 'stream=width,height,r_frame_rate,duration', '-of', 'csv=p=0', f).stdout.strip().replace('\n', ' | '))
o = run('ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr
print('LUFS', re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1], 'peak', re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
print('black:', re.findall(r'black_start:[\d.]+', run('ffmpeg', '-hide_banner', '-i', f, '-vf', 'blackdetect=d=0.1:pix_th=0.05', '-an', '-f', 'null', '-').stderr) or 'none')
s = run('ffmpeg', '-hide_banner', '-i', f, '-af', 'silencedetect=n=-32dB:d=0.3', '-f', 'null', '-').stderr
print('silence:', re.findall(r'silence_start: [\d.]+|silence_end: [\d.]+', s))
