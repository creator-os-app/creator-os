import sys;sys.path.insert(0,'.')
from engine import *
cfg={'name':'apob5','src':'b0a75d0b-apob5','tx':'tx/v5.json','face':'frames/v5_face.png',
 'avatars':[(3.2,7.25)],
 'full':[
  {'t0':0.2,'t1':1.5,'clip':N+'video1.mp4','cs':0.0,'shrink':(0.0,0.4),'growth':(1.2,1.5),'stickers':[(0.97,1.3,1.2)]},
  {'t0':7.9,'t1':9.4,'clip':N+'video2.mp4','cs':0.0,'stickers':[(7.95,9.45,8.5)]},
  {'t0':9.4,'t1':10.4,'clip':N+'video4.mp4','cs':0.5},
  {'t0':10.4,'t1':11.7,'clip':N+'video5.mp4','cs':1.0,'growth':(11.3,11.85)}],
 'phone':[{'t0':7.25,'t1':7.9,'clip':N+'video3.mp4','cs':0.8}]}
build(cfg)
