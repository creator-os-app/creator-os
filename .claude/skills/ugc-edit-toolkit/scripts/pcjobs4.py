#!/usr/bin/env python3
"""PromoCut home videos (Muse packet nl3lw6). python3 pcjobs4.py <one-sentence|confession> <WORKDIR>
WORKDIR/src: narr2.mp4 conf.mp4 (face takes), ireland.mp4 spain.mp4 (joined screen recordings, concat -c copy, no overlaps), exp_ireland.mp4 exp_spain.mp4 (finished app exports), logo.jpg.
NB: the packet's file names are swapped vs content: promocut-ireland-export.mp4 = SPAIN video (market/flamenco), promocut-ireland-export-b.mp4 = IRELAND video (owl/alpaca). Each video uses the export matching its screen recording."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pc4
job, wd = sys.argv[1], sys.argv[2]
A = lambda i, t0, t1, pieces: dict(kind='A', id=i, t0=t0, t1=t1, pieces=pieces)
F = lambda t0, t1: dict(kind='F', t0=t0, t1=t1)
CFG = {
 'one-sentence': dict(take='narr2.mp4', rec='ireland.mp4', export='exp_ireland.mp4', exp_end=32.7, cutA=20.56, cutB=20.66, voice_end=22.98,
   hook='ONE SENTENCE DID MY WHOLE EDIT', emoji='\U0001F92F',
   segs=[F(0.0, 4.0), A('a1', 4.0, 5.54, [(10.0, 15.0, 0.8), (18.2, 19.5, 0.74)]), A('a2', 5.54, 10.9, [(24.6, 25.1, 0.5), (25.1, 27.3, 4.86)]),
         A('a3', 10.9, 13.9, [(29.0, 44.0, 3.0)]), A('a4', 13.9, 16.4, [(44.0, 51.0, 2.5)]), A('a5', 16.4, 20.56, [(51.0, 52.6, 1.6), (52.9, 55.5, 2.56)])]),
 'confession': dict(take='conf.mp4', rec='spain.mp4', export='exp_spain.mp4', exp_end=31.0, cutA=14.32, cutB=14.35, voice_end=16.61,
   hook='I OWE EVERY EDITING APP AN APOLOGY', emoji='\U0001F605',
   segs=[F(0.0, 6.9), A('b1', 6.9, 9.4, [(12.0, 17.6, 1.8), (18.6, 19.9, 0.7)]), A('b2', 9.4, 11.5, [(44.0, 56.0, 2.1)]), A('b3', 11.5, 13.3, [(58.0, 62.3, 1.8)]), F(13.3, 14.32)]),
}
pc4.build(job, CFG[job], wd)
