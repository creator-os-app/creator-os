import sys;sys.path.insert(0,'.')
from engine import *
cfg={'name':'apob6','src':'bf49c305-apob6','tx':'tx/v6.json','face':'frames/v5_face.png',
 'avatars':[(6.4,9.3)],
 'full':[
  {'t0':3.4,'t1':6.45,'clip':N+'video1.mp4','cs':0.0,'fade_out':0.25,'shrink':(3.3,3.7),'stickers':[(4.4,6.3,5.0)]},
  {'t0':12.55,'t1':15.9,'clip':N+'video4.mp4','cs':0.5,'growth':(15.5,15.95),'stickers':[(12.6,15.7,13.4)]}],
 'phone':[{'t0':9.3,'t1':12.5,'clip':N+'video3.mp4','cs':0.3,'fade_out':0.2}]}
build(cfg)
