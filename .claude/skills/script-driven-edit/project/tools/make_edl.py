#!/usr/bin/env python3
"""Turn raw talking-head takes + a script into Remotion props (an edit decision list).

usage: python3 tools/make_edl.py scripts/a_11pm.json <footage_dir> out/a_11pm.props.json

Steps:
  1. normalise every clip to 1080x1920 / 30fps / H.264 / SDR (public/footage/)
  2. transcribe each clip with word timings (cached next to the normalised clip)
  3. for each script line, find the best-matching take across all clips (later takes win ties)
  4. cut that take tight, removing internal pauses
  5. lay captions + beats (labels, demo, logos, end card) onto the output timeline
"""
import difflib, glob, hashlib, json, os, re, subprocess, sys
import numpy as np
from rapidfuzz import fuzz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = os.path.join(ROOT, 'public')
FPS = 30
PAUSE = 0.40     # gaps longer than this inside a take get cut out
PAD_IN, PAD_OUT = 0.06, 0.10
LINE_GAP = 0.0   # silence between lines (UGC ads are cut tight)
TAIL = 1.6       # hold after the final word for the end card

FIX = {'secat': 'Cekat', 'sekat': 'Cekat', 'cekat': 'Cekat', 'chekat': 'Cekat', 'kekat': 'Cekat'}


def norm(s):
    s = s.lower().replace('’', "'").replace('…', ' ')
    s = re.sub(r"(\d),(\d)", r"\1\2", s)
    s = re.sub(r"\bp\.?m\.?\b", 'pm', s)
    s = re.sub(r"[^a-z0-9%/' ]+", ' ', s)
    return s


def toks(s):
    return norm(s).split()


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_hdr(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    return out in ('arib-std-b67', 'smpte2084')


def normalise(src):
    h = hashlib.sha1((os.path.abspath(src) + str(os.path.getmtime(src))).encode()).hexdigest()[:10]
    name = f"{os.path.splitext(os.path.basename(src))[0]}_{h}.mp4"
    dst = os.path.join(PUBLIC, 'footage', name)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        vf = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p'
        if probe_hdr(src):  # iPhone HDR → SDR so colours don't look washed out
            vf = ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
                  'zscale=t=bt709:m=bt709:r=tv,' + vf)
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', vf, '-c:v', 'libx264', '-crf', '17', '-preset', 'medium',
             '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', dst])
    return dst


def transcribe(path, prompt, model):
    cache = path + '.words.json'
    if os.path.exists(cache):
        return json.load(open(cache))
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
    segs, _ = model.transcribe(audio, word_timestamps=True, initial_prompt=prompt, vad_filter=False)
    words = []
    for s in segs:
        for w in s.words:
            t = w.word.strip()
            if not t:
                continue
            # whisper emits sub-word pieces ("Cekat" ".AI", "3" ",000", "24" "/7") without a leading space: glue them on
            if words and not w.word.startswith(' ') and re.match(r"^[.,/\-%']|^[A-Za-z0-9]", t) and not w.word[:1].isupper():
                words[-1]['t'] += t; words[-1]['e'] = round(w.end, 3)
            else:
                words.append({'t': t, 's': round(w.start, 3), 'e': round(w.end, 3)})
    json.dump(words, open(cache, 'w'))
    return words


def best_take(line, clips):
    target = ' '.join(toks(line))
    n = len(toks(line))
    best = None
    for ci, c in enumerate(clips):
        W = c['words']
        nw = [' '.join(toks(w['t'])) for w in W]
        for i in range(len(W)):
            for L in range(max(1, int(n * 0.7)), int(n * 1.35) + 2):
                if i + L > len(W):
                    break
                cand = ' '.join(x for x in nw[i:i + L] if x)
                sc = fuzz.ratio(target, cand)
                if best is None or sc > best[0] + 2:
                    best = (sc, ci, i, L)
                elif abs(sc - best[0]) <= 2:
                    # a near-equal score from a LATER, separate take wins (people improve on retakes);
                    # within the same take keep the higher score so we don't shave off the first word
                    separate = ci > best[1] or (ci == best[1] and i >= best[2] + best[3])
                    if separate or sc > best[0]:
                        best = (sc, ci, i, L)
    return best


def caption_words(line, words, highlight):
    """Use the script's spelling/punctuation for words that match the transcript."""
    script = line.replace('…', '… ').split()
    a = [norm(x).strip() for x in script]
    b = [norm(w['t']).strip() for w in words]
    out = [dict(w) for w in words]
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                # only take the script's spelling when it is the same word (e.g. "cekat.ai" → "Cekat.AI")
                if tag == 'equal' or fuzz.ratio(a[i1 + k], b[j1 + k]) >= 70:
                    out[j1 + k]['t'] = script[i1 + k]
    hl = {norm(h).strip() for h in highlight}
    for w in out:
        key = norm(w['t']).strip()
        w['t'] = re.sub(r'(?i)\b(secat|sekat|chekat|kekat)\b', 'Cekat', w['t'])
        # spoken "A-Pob" is written "APOB" on screen
        w['t'] = re.sub(r'(?i)^a-?pob[,.]?$', 'APOB', w['t'])
        if key in hl or key.rstrip('%') in {x.rstrip('%') for x in hl}:
            w['hl'] = True
    return out


def find_word(words, anchor, after=0):
    a = norm(anchor).strip()
    for i, w in enumerate(words[after:], after):
        k = norm(w['t']).strip()
        if k.startswith(a) or fuzz.ratio(k, a) >= 85:
            return w
    raise SystemExit(f'anchor word "{anchor}" not found in: ' + ' '.join(x["t"] for x in words))


def main(script_path, footage_dir, out_path):
    script = json.load(open(script_path))
    srcs = sorted(p for p in glob.glob(os.path.join(footage_dir, '*')) if re.search(r'\.(mp4|mov|m4v|webm)$', p, re.I))
    if not srcs:
        raise SystemExit(f'no video files in {footage_dir}')
    from faster_whisper import WhisperModel
    os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
    model = WhisperModel('small.en', device='cpu', compute_type='int8')
    # Prompt whisper with just the brand / proper nouns: a full-script prompt can make it hallucinate
    names = sorted({w.strip('.,!?…') for l in script['lines'] for w in l['say'].split()
                    if any(c.isupper() for c in w[1:]) or '-' in w or (w[:1].isupper() and len(w) > 3)})
    prompt = ', '.join(names) + '.'
    clips = []
    for s in srcs:
        n = normalise(s)
        clips.append({'path': n, 'rel': os.path.relpath(n, PUBLIC), 'words': transcribe(n, prompt, model)})
        print(f'  {os.path.basename(s)}: {len(clips[-1]["words"])} words', file=sys.stderr)

    out_clips, out_words, line_spans, report = [], [], [], []
    t = 0.0
    for li, line in enumerate(script['lines']):
        sc, ci, i, L = best_take(line['say'], clips)
        W = clips[ci]['words']
        take = W[i:i + L]
        report.append(f'line {li + 1}: score {sc:.0f} from {os.path.basename(srcs[ci])} @ {take[0]["s"]:.1f}s → "{" ".join(w["t"] for w in take)}"')
        # split take at long pauses
        groups, cur = [], [take[0]]
        for w in take[1:]:
            if w['s'] - cur[-1]['e'] > PAUSE:
                groups.append(cur); cur = [w]
            else:
                cur.append(w)
        groups.append(cur)
        line_start = t
        line_words = []
        for gi, g in enumerate(groups):
            prev_e = W[i - 1]['e'] if (gi == 0 and i > 0) else -1
            nxt = W[i + L]['s'] if (gi == len(groups) - 1 and i + L < len(W)) else 1e9
            a = max(g[0]['s'] - PAD_IN, (prev_e + g[0]['s']) / 2 if prev_e >= 0 else 0, 0)
            b = min(g[-1]['e'] + PAD_OUT, (g[-1]['e'] + nxt) / 2)
            last = li == len(script['lines']) - 1 and gi == len(groups) - 1
            a = round(a * FPS) / FPS; b = round(b * FPS) / FPS
            out_clips.append({'src': clips[ci]['rel'], 'from': a, 'to': b, 'at': round(t, 4)})
            for w in g:
                line_words.append({'t': w['t'], 's': round(t + w['s'] - a, 3), 'e': round(t + w['e'] - a, 3)})
            t += b - a
            if last:
                # hold on the presenter for the end card with the sound OFF, so anything said
                # after the final scripted line (e.g. an outdated CTA) is never heard
                t_end = round((b + TAIL) * FPS) / FPS
                out_clips.append({'src': clips[ci]['rel'], 'from': b, 'to': t_end, 'at': round(t, 4), 'muted': True})
                t += t_end - b
        line_words = caption_words(line['say'], line_words, line.get('highlight', []))
        out_words += line_words
        line_spans.append((line_start, t, line_words))
        t += LINE_GAP

    beats = []
    for li, line in enumerate(script['lines']):
        s0, e0, lw = line_spans[li]
        for b in line.get('beats', []):
            b = dict(b)
            at, until = b.pop('at', 'start'), b.pop('until', 'end')
            b['s'] = round(s0 if at == 'start' else find_word(lw, at)['s'] - 0.05, 3)
            if until == 'end':
                b['e'] = e0
            elif re.match(r'^next\d*$', str(until)):  # 'next' = end of next line, 'next2' = two lines on
                k = int(str(until)[4:] or 1)
                b['e'] = line_spans[min(li + k, len(line_spans) - 1)][1]
            elif isinstance(until, (int, float)) or re.match(r'^\+\d', str(until)):
                b['e'] = b['s'] + float(str(until).lstrip('+'))
            else:
                b['e'] = find_word(lw, until)['s'] - 0.05
            if b['kind'] == 'end':
                b['e'] = t
            # demo clips may start on a word: {"src":..., "line": <1-based line>, "at": "word"|"start"}
            if b['kind'] == 'demo' and b.get('clips'):
                for c in b['clips']:
                    if isinstance(c, dict) and ('line' in c or 'at' in c):
                        ln = c.pop('line', li + 1) - 1
                        ls0, _, lw2 = line_spans[ln]
                        at2 = c.pop('at', 'start')
                        c['s'] = round(ls0 if at2 == 'start' else find_word(lw2, at2)['s'] - 0.05, 3)
            b['e'] = round(b['e'], 3)
            beats.append(b)

    props = {'fps': FPS, 'duration': round(t, 3), 'clips': out_clips, 'words': out_words, 'beats': beats}
    if script.get('music'):
        props['music'] = script['music']
    if script.get('brand'):
        props['brand'] = script['brand']
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    json.dump(props, open(out_path, 'w'), indent=1, ensure_ascii=False)
    print('\n'.join(report), file=sys.stderr)
    print(f'duration {t:.1f}s, {len(out_clips)} cuts → {out_path}', file=sys.stderr)


if __name__ == '__main__':
    main(*sys.argv[1:4])
