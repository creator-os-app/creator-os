import sys;sys.path.insert(0,'.')
from engine import *
cfg={'name':'apob2','src':'0ecfc4bc-apob2','tx':'tx/v2.json','face':'frames/v5_face.png',
 'full':[
  {'t0':0.2,'t1':3.0,'clip':N+'video2.mp4','cs':0.0,'shrink':(0.0,0.5),'capfix':{'-still':'still'},'stickers':[(1.95,2.95,2.6)]},
  {'t0':10.5,'t1':13.4,'clip':N+'video2.mp4','cs':5.0,'fade_in':0.17,'growth':(13.0,13.55),'capfix':{'-still':'still'},'stickers':[(11.7,13.3,12.5)]}],
 'phone':[
  {'t0':3.0,'t1':5.5,'clip':N+'video3.mp4','cs':0.0,'capfix':{'-still':'still'}},
  {'t0':5.5,'t1':8.0,'clip':N+'video2.mp4','cs':2.0,'capfix':{'-still':'still'}},
  {'t0':8.0,'t1':10.5,'clip':N+'video4.mp4','cs':0.0,'capfix':{'-still':'still'}}]}
build(cfg)
