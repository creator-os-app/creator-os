#!/usr/bin/env python3
"""Gaspari Anavite Set A / Set B (Dec 6 takes). Usage: python3 anajobs.py <A|B> <WORKDIR> [clean|cap|both]
WORKDIR/src: hook2 hook3 bodyA bodyB pour bag2 cabpoint ; WORKDIR/tx/*.json. Virtual time: hook = source time, body = 1000 + source time.
Spans are the speech inside hand-picked windows with silences > 0.3 s (-35 dB) cut out (0.10 s padding, gaps < 0.45 s kept).
Rules: 'Paid partnership with Gaspari Nutrition' pill in the LAST 5 SECONDS only (Tristen); NO music; NO watermark; never describe pills by look; cabinet shot stays ZOOMED OUT (no punch-in, Tristen)."""
import sys, json, subprocess, re, os
sys.path.insert(0, os.path.dirname(__file__))
import gasworks as G

VER = os.environ.get('VER', 'v5'); W = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else 'both'; S = lambda n: f'{W}/src/{n}.mp4'
FIX = {'anovite': 'Anavite', 'antivite': 'Anavite', 'anavite': 'Anavite'}
BV = 1000.0

def silences(path):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=noise=-35dB:d=0.3', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', o)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', o)]
    dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', o).group(1)) * 3600 + float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', o).group(2)) * 60 + float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', o).group(3))
    if len(st) > len(en): en.append(dur)
    return list(zip(st, en)), dur

def spans(path, windows, pad=0.10, lead=0.40, keep_gap=0.45):
    sil, dur = silences(path); out = []
    for w0, w1 in windows:
        cur = w0
        for s, e in sorted(sil):
            if e <= w0 or s >= w1: continue
            if s > cur: out.append([max(w0, cur - lead), min(w1, s + pad)])
            cur = max(cur, e)
        if cur < w1: out.append([max(w0, cur - lead), w1])
    out = [x for x in out if x[1] - x[0] > 0.25]; mg = []
    for a, b in out:
        if mg and a - mg[-1][1] < keep_gap: mg[-1][1] = max(mg[-1][1], b)
        else: mg.append([a, b])
    return mg

def words(k, voff):
    return [[a + voff, b + voff, t] for a, b, t in json.load(open(f'{W}/tx/{k}.json'))]

def build_set(name, hook, hook_win, body, body_win, overlays, tail_end):
    hs = spans(S(hook), [hook_win]); bs = spans(S(body), body_win); bs[-1][1] = body_win[-1][1]  # natural tail after the closing line
    segs = [(S(hook), a, b, 0.0) for a, b in hs] + [(S(body), a, b, BV) for a, b in bs]
    ws = words(hook, 0.0) + words(body, BV)
    inside = lambda x: any(a - 0.05 <= x[0] <= b for _, a, b, v in [(0, s[1] + s[3], s[2] + s[3], 0) for s in segs])
    first, last = segs[0][1] + segs[0][3], segs[-1][2] + segs[-1][3]
    pill = [('Paid partnership with Gaspari Nutrition', -5.0, 0, 330, 36)]  # Tristen (Dec 6): pill in the LAST 5 SECONDS only
    clean = f'{W}/out/gaspari-anavite-set{name}-clean-{VER}.mp4'
    tot = G.build(clean, None, segs, overlays, None, pill, W, tail_fade=0.45); G.loudnorm_2pass(clean)
    # captions come from a transcript of the FINISHED audio (word times already on the final clock, repeats visible)
    tx = f'{W}/tx/final_{name}.json'
    subprocess.run(['python3', '-I', os.path.join(os.path.dirname(__file__), 'tr.py'), clean, tx], check=True, env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
    fw = json.load(open(tx)); caps = G.phrases(fw, FIX, 6)
    res = [(os.path.basename(clean), tot)]
    if MODE != 'clean':
        fn = f'gaspari-anavite-set{name}-{VER}.mp4'
        tot = G.build(f'{W}/out/{fn}', None, segs, overlays, caps, pill, W, tail_fade=0.45, cap_final=True); G.loudnorm_2pass(f'{W}/out/{fn}'); res.append((fn, tot))
    return res, caps, segs

SETS = {
 'A': dict(hook='hook3', hook_win=(1.7, 4.2), body='bodyA', body_win=[(4.25, 15.25), (29.2, 34.6), (56.57, 66.0), (80.55, 85.75), (86.22, 90.4)],
           ov=[(S('pour'), 3.0, BV + 7.3, BV + 15.2, 1, 0.5), (S('bag2'), 0.9, BV + 80.4, BV + 83.0, 1, 0.5)]),
 'B': dict(hook='hook2', hook_win=(1.8, 5.6), body='bodyB', body_win=[(5.2, 11.0), (20.95, 33.5), (47.0, 50.8), (55.4, 59.5), (59.6, 64.4)],
           ov=[(S('cabpoint'), 2.8, BV + 6.4, BV + 8.3, 1, 0.5), (S('pour'), 3.0, BV + 47.1, BV + 50.8, 1, 0.5), (S('bag2'), 0.9, BV + 55.9, BV + 58.6, 1, 0.5)]),
}
if __name__ == '__main__':
    c = SETS[sys.argv[1]]
    res, caps, segs = build_set(sys.argv[1], c['hook'], c['hook_win'], c['body'], c['body_win'], c['ov'], None)
    for fn, t in res: print(fn, round(t, 2), 's')
    print('segments:', [(os.path.basename(s[0]), round(s[1], 2), round(s[2], 2)) for s in segs])
    for t, a, b in caps: print(f'{a:8.2f}-{b:8.2f}  {t}')
