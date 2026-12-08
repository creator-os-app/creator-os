"""altRx GLP-1 batch (Muse packet claude-packet-2026-12-08-altrx-glp1.md): 6 talking takes, 720x1280 full-range HEVC -> 1080x1920.
python3 ax2.py <name|all> [--logo path.png]   work dir /root/ax2: src/<name>.mp4, tx/<name>.json (tr2.py), out/
Hook card ~2 s (white rounded rect, bold black), real altRx logo top right whole video (inset 45 px right / 30 px down at 1080 wide), House Premium captions,
highpass 80 + two-pass loudnorm -14. WITHOUT --logo only builds out/prep-<name>.mp4 (NOT a deliverable): packet forbids a text/recreated logo."""
import sys, os, re, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import premium, gasworks
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
HOOK = {'bad-influence': 'Not trying to be a bad influence', 'nostalgia': 'In 2016, nobody was talking about GLP-1s',
        'worth-every-penny': '3 things worth every penny', 'double-standard': 'The double standard is crazy',
        'the-leak': "Here's the leak nobody tells you", 'no-insurance': "No insurance? That's the whole point"}
def fixwords(raw):
    """Whisper brand fixes: AltRx (any mangle), GLP-1, $1,000."""
    w = [[a, b, t.strip()] for a, b, t in raw]; out = []; i = 0
    isb = lambda t: re.sub(r'[^a-z]', '', t.lower()) in ('ultarx', 'multirx', 'altarex', 'altarx', 'altrx')
    while i < len(w):
        a, b, t = w[i]; core = re.sub(r'[^A-Za-z]', '', t).lower(); p = re.search(r'[.,?!]+$', t); p = p.group(0) if p else ''
        if core == 'alt' and i + 1 < len(w) and w[i + 1][2].startswith('-'):
            j = i + 1; e = b; last = t
            while j < len(w) and w[j][2].startswith('-'):
                e = w[j][1]; last = w[j][2]; j += 1
                if re.search(r'[.,?!]$', last): break
            out.append([a, e, 'AltRx' + (last[-1] if re.search(r'[.,?!]$', last) else '')]); i = j; continue
        if isb(t): out.append([a, b, 'AltRx' + p]); i += 1; continue
        if core == 'gop' and i + 1 < len(w) and re.sub(r'\W', '', w[i + 1][2].lower()) == 'one': out.append([a, w[i + 1][1], 'GLP-1']); i += 2; continue
        if core == 'glp' and i + 1 < len(w) and w[i + 1][2].startswith('-'):
            n = w[i + 1][2]; out.append([a, w[i + 1][1], 'GLP' + n]); i += 2; continue
        if t.startswith('$1') and t[1:] == '1' and i + 1 < len(w) and w[i + 1][2].startswith(','): out.append([a, w[i + 1][1], '$1' + w[i + 1][2].replace(' ', '')]); i += 2; continue
        out.append([a, b, t]); i += 1
    return out
def hook_png(text, path):
    W = 1080; f = ImageFont.truetype(FX, 84); d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); lines = []; cur = ''
    for w in text.split():
        if d0.textlength((cur + ' ' + w).strip(), font=f) > 880 and cur: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur); lh = 104; h = len(lines) * lh + 56; pw = int(max(d0.textlength(l, font=f) for l in lines)) + 90
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle(((W - pw) // 2, 0, (W + pw) // 2, h - 1), 40, fill=(255, 255, 255, 255))
    for i, l in enumerate(lines): d.text(((W - d0.textlength(l, font=f)) / 2, 26 + i * lh - 4), l, font=f, fill=(0, 0, 0, 255))
    im.save(path); return h
def build(name, logo=None):
    src = f'src/{name}.mp4'; raw = json.load(open(f'tx/{name}.json')); words = fixwords(raw)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    s = max(0.0, words[0][0] - 0.10); e = min(d, words[-1][1] + 0.30); hold = max(0.0, 0.85 - (d - words[-1][1]) + 0.0)  # tail >= 0.75 s after last word incl. fade
    tail_pad = max(0.0, (words[-1][1] + 0.85) - d)
    total = round((e - s + tail_pad) * 30) / 30; os.makedirs('out', exist_ok=True); os.makedirs('build', exist_ok=True)
    base = f'build/{name}_base.mp4'
    fc = (f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos:in_range=pc:out_range=tv,fps=30,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration={tail_pad:.3f}[v];"
          f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,highpass=f=80,apad=pad_dur={tail_pad:.3f},afade=t=out:st={total-0.15:.3f}:d=0.15[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', f'{total:.3f}', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', base], check=True)
    gasworks.loudnorm_2pass(base, -14.0)
    fw = [[a - s, b - s, t] for a, b, t in words]
    seq, txt = premium.make_seq(fw, f'build/{name}_cap', total, {}); open(f'build/captions-{name}.txt', 'w').write('\n'.join(t for t, _, _ in txt) + '\n')
    hp = f'build/{name}_hook.png'; hook_png(HOOK[name], hp)
    out = f'out/altrx-glp1-{name}-v1.mp4' if logo else f'out/prep-{name}.mp4'
    ins = ['-i', base, '-framerate', '30', '-i', f'build/{name}_cap/%05d.png', '-loop', '1', '-t', f'{total:.3f}', '-i', hp]
    flt = f"[0:v][1:v]overlay=0:{premium.BAND_Y}:shortest=1[a1];[a1][2:v]overlay=0:150:enable='lt(t,2.0)'[a2]"
    if logo:
        ins += ['-i', logo]; flt += ";[3:v]scale=-1:150[lg];[a2][lg]overlay=W-w-45:30[v]"   # logo height 150 px at 1080 wide (matches prior AltRx builds ~100 px at 720 x1.5)
    else: flt += ';[a2]null[v]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', flt, '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-t', f'{total:.3f}', '-movflags', '+faststart', out], check=True)
    print(name, round(total, 2), 's ->', out); return out
if __name__ == '__main__':
    a = sys.argv[1:]; lg = a[a.index('--logo') + 1] if '--logo' in a else None
    for n in (list(HOOK) if a[0] == 'all' else [a[0]]): build(n, lg)
