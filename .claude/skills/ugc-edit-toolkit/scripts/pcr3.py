"""PromoCut small-business REDO (Dec 3, Muse packet os1ag3): Set A (Money Button) + Set B (STOP Doing That).
python3 pcr3.py <seta|setb> out.mp4   (run from the work dir with in/take_a.mp4, in/take_b.mp4, tx/raw_a.json, tx/raw_b.json,
pc/S3u.mp4 = upscaled haircut-showcase screen recording, build/logo_raw.png)
Face segments get Brand Match captions (white, active word yellow); app overlays are voiceover with NO captions; the App Store card
lands on the spoken 'Download PromoCut' and stays to the end."""
import sys, json
sys.path.insert(0, '/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import pcr2
from pcr2 import seg
S3 = 'pc/S3u.mp4'
def words(k):
    w = json.load(open(f'tx/raw_{k}.json')); out = []
    for a, b, t in w:
        t = t.strip()
        if t.lower() == '-up': t = 'up'
        if t.lower().startswith('promocut'): t = 'PromoCut' + t[8:]
        out.append([a, b, t])
    if k == 'b':
        for x in out:
            if x[2].lower() == 'the' and x[0] > 14.9 and x[0] < 15.0: x[2] = 'I'   # ASR "The post between clients" -> script "I post" (flagged: verify by ear)
    json.dump(out, open(f'tx/w_{k}.json', 'w')); return f'tx/w_{k}.json'
# overlay source S3u (720x1566 upscaled recording): picker 3-10, prompt typed 44-52 (A) / 42-54 (B), polaroid creation 58-70, finished video 84-88
CFG = {
 'seta': dict(take='in/take_a.mp4', cta=25.64, segs=[seg(11.76, 13.1, S3, 3.0, 10.0), seg(13.1, 14.3, S3, 44.0, 52.0), seg(14.3, 15.6, S3, 58.0, 70.0), seg(15.6, 18.1, S3, 84.0, 88.0)]),
 'setb': dict(take='in/take_b.mp4', cta=23.72, segs=[seg(6.92, 8.3, S3, 3.0, 10.0), seg(8.3, 10.9, S3, 42.0, 54.0), seg(10.9, 12.4, S3, 58.0, 70.0), seg(12.4, 14.9, S3, 84.0, 88.0)]),
}
if __name__ == '__main__':
    k = {'seta': 'a', 'setb': 'b'}[sys.argv[1]]; c = dict(CFG[sys.argv[1]]); c['tx'] = words(k)
    pcr2.render(c, sys.argv[2])
