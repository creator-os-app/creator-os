import sys;sys.path.insert(0,'.')
from engine import *
cfg={'name':'apob1','src':'77e14cb1-apob1','tx':'tx/v1.json','face':'frames/v5_face.png',
 'avatars':[(4.6,11.5)],
 'full':[
  {'t0':0.2,'t1':2.3,'clip':N+'video1.mp4','cs':0.0,'shrink':(0.0,0.5),'growth':(1.9,2.25)},
  {'t0':14.2,'t1':17.6,'clip':N+'video2.mp4','cs':1.0,'growth':(17.1,17.5),'stickers':[(15.5,17.2,16.1)]}],
 'phone':[{'t0':11.63,'t1':14.25,'clip':N+'video3.mp4','cs':0.3,'fade_out':0.25,
   'caps':[(11.63,12.0,'Gym'),(12.0,12.75,'Coffee'),(12.75,13.0,'Coffee Beach'),(13.0,13.25,'same'),(13.25,13.5,'girl'),(13.5,13.7,'every'),(13.7,14.2,'every time')]}]}
build(cfg)
