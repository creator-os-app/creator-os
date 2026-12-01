"""PromoCut revisions. Run with cwd = the old PromoCut work dir (pc/, tx/, build/logo_raw.png). python3 pcfix.py <dr2|dr1> out.mp4"""
import sys
sys.path.insert(0,'/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import promocut as P
_orig=P.clean
P.clean=lambda t: t if t=='do,' else _orig(t)       # brand note: "whatever you do, do not" needs its comma
if sys.argv[1]=='dr2': P.render(P.CFG[3],sys.argv[2])
if sys.argv[1]=='dr1':
    S1=P.S1; seg=P.seg
    # brand note (Megan Lee, 0:10): show the full creation pipeline sped up: dropping in clips -> prompt -> creation -> finished video
    P.CFG[1]['segs']=[seg(2.3,5.3,S1,6.0,20.0), seg(5.3,7.3,S1,22.0,33.0), seg(7.3,11.1,S1,34.0,51.0), seg(11.1,14.8,S1,52.0,55.7)]
    P.render(P.CFG[1],sys.argv[2])
