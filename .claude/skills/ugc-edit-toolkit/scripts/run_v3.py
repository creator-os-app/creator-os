import sys;sys.path.insert(0,'.')
from engine import *
cfg={'name':'apob3','src':'47bce2ee-apob3','tx':'tx/v3.json','face':'frames/v5_face.png',
 'avatars':[(6.2,10.2)],
 'full':[
  {'t0':0.2,'t1':3.8,'clip':N+'video1.mp4','cs':0.0,'shrink':(0.0,0.5),'growth':(3.4,3.75),'stickers':[(1.25,2.7,1.8)]},
  {'t0':16.3,'t1':21.0,'clip':N+'video5.mp4','cs':0.0,'fade_in':0.17,'growth':(20.4,20.95),'stickers':[(18.5,20.6,19.1)]}],
 'phone':[{'t0':10.2,'t1':13.9,'clip':N+'video2.mp4','cs':1.0},{'t0':13.9,'t1':16.3,'clip':N+'video4.mp4','cs':0.0,'fade_out':0.25}]}
build(cfg)
