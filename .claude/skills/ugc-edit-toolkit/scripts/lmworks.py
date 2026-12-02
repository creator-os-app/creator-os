"""LumiMeds Roster (Clean Minimal captions + title text, like the sample). python3 lmworks.py <v1..v7> <take.mp4>
- aligns Whisper words to the brand script (lm/scripts.json) so medical terms are spelled right; reports every place the take differs from the script
- title text top-centre for the whole video; Clean Minimal captions (sentence case, white, soft shadow, whole phrase pops in as one unit) ~30% up from bottom
- tight cut (pauses > 0.35 s), voice highpass 80 + loudnorm; optional music bed lm/music.* (same music/SFX as the sample: ask Muse for the track)"""
import sys, re, json, difflib, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
FS = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; FM = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
def norm(w): return re.sub(r"[^a-z0-9+']", '', w.lower())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def transcribe(path):
    import numpy as _n
    from faster_whisper import WhisperModel
    raw = subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    m = WhisperModel('small.en', device='cpu', compute_type='int8'); segs, _ = m.transcribe(_n.frombuffer(raw, _n.float32), word_timestamps=True, beam_size=5)
    out = []
    for s in segs:
        for w in s.words: out.append([round(w.start, 2), round(w.end, 2), w.word.strip()])
    return out
NUMW = {'one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9','ten':'10','twenty':'20','thirty':'30'}
def fix_asr(w):
    out = []; i = 0
    while i < len(w):
        a, b, t = w[i]; core = re.sub(r"[^A-Za-z]", '', t).lower(); tail = re.sub(r"^[A-Za-z']+", '', t)
        if core in ('ters', 'turs', 'ter', 'tears', 'terz', 'tirs', 'tirzs', 'tiers'): t = 'Tirz' + tail
        elif core in ('cerme', 'serm', 'sirm', 'cerm', 'cirm', 'sherm'): t = 'Serm' + tail
        elif core == 'tours': t = 'Tirz' + tail
        elif core == 'mind' and i + 1 < len(w) and re.sub(r'[^A-Za-z]', '', w[i+1][2]).lower() == 'her': out.append([a, w[i+1][1], 'Reminder' + re.sub(r'^[A-Za-z]+', '', w[i+1][2])]); i += 2; continue
        elif core == 'abbots': t = 'habits' + tail
        elif t.startswith('.') and out and out[-1][2][-1:].isdigit(): out[-1][1] = b; out[-1][2] += t; i += 1; continue
        elif core == 'nad' and i + 1 < len(w) and re.sub(r"[^A-Za-z]", '', w[i+1][2]).lower() == 'plus':
            out.append([a, w[i+1][1], 'NAD+' + re.sub(r"^[A-Za-z]+", '', w[i+1][2])]); i += 2; continue
        elif t.startswith('-') and out: out[-1][1] = b; out[-1][2] += t; i += 1; continue
        out.append([a, b, t]); i += 1
    return out
def _same(x, y):
    nx, ny = norm(x), norm(y)
    if nx == ny or NUMW.get(nx) == ny or NUMW.get(ny) == nx: return True
    if (nx, ny) in (('skill', 'scale'), ('tirz', 'serm')): return True   # Muse verified these takes against the script word for word; ASR mis-hears
    return difflib.SequenceMatcher(None, nx, ny).ratio() >= 0.7
def align(asr, script):
    """replace ASR spellings by the script's where they line up; return words + list of differences"""
    st = script.split(); a = [norm(w[2]) for w in asr]; b = [norm(x) for x in st]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False); out = []; diffs = []
    for op, i0, i1, j0, j1 in sm.get_opcodes():
        if op == 'equal':
            for k in range(i1 - i0): out.append([asr[i0 + k][0], asr[i0 + k][1], st[j0 + k]])
        elif op == 'replace':
            n_a, n_b = i1 - i0, j1 - j0
            if n_a == n_b:
                for k in range(n_a):
                    if _same(asr[i0 + k][2], st[j0 + k]): out.append([asr[i0 + k][0], asr[i0 + k][1], st[j0 + k]])       # same word, script spelling
                    else: out.append(asr[i0 + k]); diffs.append(('said', asr[i0 + k][2], 'script', st[j0 + k], round(asr[i0 + k][0], 1)))   # he said something else: keep his
            else:   # lengths differ: keep what he said (ASR), flag it
                for k in range(n_a): out.append(asr[i0 + k])
                diffs.append(('said', ' '.join(w[2] for w in asr[i0:i1]), 'script', ' '.join(st[j0:j1]), round(asr[i0][0], 1)))
        elif op == 'delete':
            for k in range(i1 - i0): out.append(asr[i0 + k])
            diffs.append(('said (not in script)', ' '.join(w[2] for w in asr[i0:i1]), '', '', round(asr[i0][0], 1)))
        elif op == 'insert': diffs.append(('script words not heard', '', 'script', ' '.join(st[j0:j1]), None))
    return out, diffs
def tighten(words, allw, d, gap=0.35, head=0.12, tail=0.28):
    def pe(w): i = allw.index(w); return allw[i-1][1] if i > 0 else 0.0
    def ns(w): i = allw.index(w); return allw[i+1][0] if i + 1 < len(allw) else d
    ec = lambda w: max(w[1] + 0.03, min(w[1] + tail, ns(w) - 0.02, d)); sc = lambda w: max(0.0, min(w[0] - 0.02, max(w[0] - head, pe(w) + 0.01)))
    iv = []; first = prev = words[0]
    for w in words[1:]:
        if w[0] - prev[1] > gap: iv.append((sc(first), ec(prev))); first = w
        prev = w
    iv.append((sc(first), ec(prev))); return iv
_d0 = ImageDraw.Draw(Image.new('RGB', (4, 4)))
def wrap(text, f, maxw):
    lines = []; cur = ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if _d0.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur); return lines
def title_layer(text, cy=265):
    f = ImageFont.truetype(FS, 46); lines = wrap(text, f, 600); lay = Image.new('RGBA', (W, 60 * len(lines) + 40), (0, 0, 0, 0)); sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh); y = 20
    for l in lines:
        x = (W - _d0.textlength(l, font=f)) / 2; ds.text((x, y + 3), l, font=f, fill=(0, 0, 0, 150)); d.text((x, y), l, font=f, fill=(255, 255, 255, 255)); y += 60
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), lay), cy - lay.height // 2
def phrases(words):
    cs = []; cur = []
    for w in words:
        if cur and (len(cur) >= 7 or cur[-1][2][-1] in '.?!' or (cur[-1][2][-1] == ',' and len(cur) >= 4) or w[0] - cur[-1][1] > 0.4): cs.append(cur); cur = []
        cur.append(w)
    if cur: cs.append(cur)
    return cs
def sfx_track(total, times, path):
    sr = 48000; n = int(total * sr); L = np.zeros(n); rng = np.random.default_rng(7)
    def whoosh(t0):
        m = int(0.38 * sr); tt = np.arange(m) / sr; x = rng.standard_normal(m); k = np.hanning(m)
        lp = np.convolve(x, np.ones(40) / 40, 'same') * (0.4 + 2.5 * tt / 0.38); y = lp * np.sin(np.pi * tt / 0.38) ** 2 * 0.20
        s0 = int(t0 * sr); e = min(n - s0, m)
        if e > 0: L[s0:s0 + e] += y[:e]
    def pop(t0):
        m = int(0.09 * sr); tt = np.arange(m) / sr; y = np.sin(2 * np.pi * (520 - 2200 * tt) * tt) * np.exp(-tt * 38) * 0.22
        s0 = int(t0 * sr); e = min(n - s0, m)
        if e > 0: L[s0:s0 + e] += y[:e]
    whoosh(0.12)
    for t0 in times: pop(max(t0 - 0.02, 0.4))
    import wave
    y = np.clip(L, -1, 1); st = (np.stack([y, y], 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())
def cap_layer(ch, age, cy=900):
    text = ' '.join(w[2] for w in ch); f = ImageFont.truetype(FM, 44); lines = wrap(text, f, 620)
    lay = Image.new('RGBA', (W, 70 * len(lines) + 30), (0, 0, 0, 0)); sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); ds = ImageDraw.Draw(sh); y = 14
    for l in lines:
        x = (W - _d0.textlength(l, font=f)) / 2; ds.text((x, y + 3), l, font=f, fill=(0, 0, 0, 190), stroke_width=4, stroke_fill=(0, 0, 0, 190)); d.text((x, y), l, font=f, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 200)); y += 70
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), lay)
    a = min(1.0, age / 0.12); out.putalpha(out.split()[3].point(lambda v: int(v * a)))
    return out, cy - out.height // 2
def build(key, take):
    cfg = json.load(open('lm/scripts.json'))[key]; asr = fix_asr(transcribe(take)); words, diffs = align(asr, cfg['text'])
    d = dur(take); segs = tighten(words, words, d); s_, e_ = segs[-1]; segs[-1] = (s_, min(d, words[-1][1] + 0.6))
    for i in range(1, len(segs)):
        a, b = segs[i-1], segs[i]
        if b[0] < a[1]: m = (a[1] + b[0]) / 2; segs[i-1] = (a[0], m); segs[i] = (m, b[1])
    fc = []; lab = ''; ow = []; off = 0.0
    for k, (s, e) in enumerate(segs):
        fl = 0.15 if k == len(segs) - 1 else 0.012
        fc.append(f'[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v{k}]')
        fc.append(f'[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e-s-fl,0):.3f}:d={fl}[a{k}]')
        lab += f'[v{k}][a{k}]'
        for a, b, t in words:
            if a >= s - 0.03 and b <= e + 0.06: ow.append([a - s + off, b - s + off, t])
        off += e - s
    music = sorted(glob.glob('lm/music.*'))
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v0][a0];[v0]tpad=stop_mode=clone:stop_duration=0.6[v];[a0]apad=pad_dur=0.6,{AF}[a]')
    base = f'build/lm_{key}.mp4'; total = off + 0.6
    r = subprocess.run(['ffmpeg','-v','error','-y','-i',take,'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-t',f'{total:.2f}','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k',base],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-800:]); raise SystemExit
    cuts = []; acc = 0.0
    for (a, b) in segs[:-1]: acc += b - a; cuts.append(acc)
    sfxp = f'build/lm_{key}_sfx.wav'; sfx_track(total, cuts[:: max(1, len(cuts) // 9)], sfxp)
    audio_src = base
    if music:   # music bed under the voice (~ -24 LUFS) with the same sidechain-free simple mix
        mix = f'build/lm_{key}_mix.mp4'
        r = subprocess.run(['ffmpeg','-v','error','-y','-i',base,'-stream_loop','-1','-i',music[0],'-i',sfxp,'-filter_complex',f'[1:a]volume=0.11,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.8,afade=t=out:st={max(total-1.6,0):.2f}:d=1.6[m];[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.55[x];[0:a][m][x]amix=inputs=3:duration=first:normalize=0[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-t',f'{total:.2f}',mix],capture_output=True,text=True)
        if r.returncode: print(r.stderr[-500:]); raise SystemExit
        audio_src = mix
    tl, ty = title_layer(cfg['title']); cs = phrases(ow); out = f"out/{cfg['out']}.mp4"
    rd = subprocess.Popen(['ffmpeg','-v','error','-i',base,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',audio_src,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
    n = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).convert('RGBA'); tla = tl if t >= 0.3 else tl.copy(); (tla.putalpha(tla.split()[3].point(lambda v, a=min(1, t / 0.3): int(v * a))) if t < 0.3 else None); fr.alpha_composite(tla, (0, ty - (int(8 * (1 - min(1, t / 0.3))) if t < 0.3 else 0)))
        for j, ch in enumerate(cs):
            s0 = ch[0][0]; en = ch[-1][1] + 0.25
            if j + 1 < len(cs): en = min(en, cs[j+1][0][0])
            if s0 <= t < en: lay, y = cap_layer(ch, t - s0); fr.alpha_composite(lay, (0, y)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n += 1
    wr.stdin.close(); wr.wait(); json.dump(dict(words=ow, diffs=diffs), open(f'build/lm_{key}.json', 'w'))
    print(out, round(n / FPS, 1), 's; cuts', len(segs) - 1, '; differences from script:', len(diffs))
    for x in diffs[:25]: print('  ', x)
if __name__ == '__main__': build(sys.argv[1], sys.argv[2])
