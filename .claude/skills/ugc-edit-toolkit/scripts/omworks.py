"""Omi videos (no captions, no music). python3 omworks.py <v1|v2|v3|v4>  needs om/<NAME>.mp4, tx/om_<NAME>.json"""
import sys, re, json, subprocess
W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def load(c):
    out=[]
    for a,b,t in json.load(open(f'tx/om_{c}.json')):
        t=t.strip()
        if out and (t.startswith('-') or t.startswith('.')): out[-1][1]=b; out[-1][2]+=t
        else: out.append([a,b,t])
    return out
def tighten(words,allw,d,gap=0.35,head=0.12,tail=0.28):
    def pe(w): i=allw.index(w); return allw[i-1][1] if i>0 else 0.0
    def ns(w): i=allw.index(w); return allw[i+1][0] if i+1<len(allw) else d
    ec=lambda w: max(w[1]+0.03,min(w[1]+tail,ns(w)-0.02,d))
    sc=lambda w: max(0.0,min(w[0]-0.02,max(w[0]-head,pe(w)+0.01)))
    iv=[];first=prev=words[0]
    for w in words[1:]:
        if w[0]-prev[1]>gap: iv.append((sc(first),ec(prev))); first=w
        prev=w
    iv.append((sc(first),ec(prev))); return iv
def find(words,phrase):
    toks=[norm(x) for x in phrase.split()]; t=[norm(x[2]) for x in words]
    for i in range(len(t)-len(toks)+1):
        if t[i:i+len(toks)]==toks: return words[i][0],words[i+len(toks)-1][1]
    raise SystemExit('phrase not found: '+phrase)
def build(parts,out):
    segs=[]   # (clip,s,e,kind)
    for clip,lo,hi,kind in parts:
        d=dur(f'om/{clip}.mp4')
        if kind=='raw': segs.append([clip,lo,min(hi,d),'raw']); continue
        allw=load(clip); ws=[w for w in allw if w[0]>=lo-0.01 and w[1]<=hi+0.05]
        for s,e in tighten(ws,allw,d): segs.append([clip,s,e,'talk'])
    # last talking segment: let the final word ring out
    last=[i for i,s in enumerate(segs) if s[3]=='talk'][-1]
    lw=[w for w in load(segs[last][0]) if w[1]<=parts[-1][2]+0.05][-1]
    segs[last][2]=min(dur(f'om/{segs[last][0]}.mp4'),lw[1]+0.6)
    for i in range(1,len(segs)):               # never replay audio at a join
        a,b=segs[i-1],segs[i]
        if a[0]==b[0] and b[1]<a[2]: m=(b[1]+a[2])/2; a[2]=m; b[1]=m
    clips=sorted({s[0] for s in segs}); idx={c:i for i,c in enumerate(clips)}
    cmd=['ffmpeg','-v','error','-y']
    for c in clips: cmd+=['-i',f'om/{c}.mp4']
    fc=[];lab='';words=[];off=0.0;n=len(segs)
    for k,(c,s,e,kind) in enumerate(segs):
        i=idx[c]; fl=0.12 if k==n-1 else 0.012
        fc.append(f'[{i}:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v{k}]')
        fc.append(f'[{i}:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e-s-fl,0):.3f}:d={fl}[a{k}]')
        lab+=f'[v{k}][a{k}]'
        if True:
            for a,b,t in load(c):
                if a>=s-0.03 and b<=e+0.06: words.append([a-s+off,b-s+off,t])
        off+=e-s
    fc.append(f'{lab}concat=n={n}:v=1:a=1[v][a0];[a0]{AF}[a]')
    r=subprocess.run(cmd+['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',out],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit
    return words,off,segs
def app_inserts(src,ins,out,appsrc='APP1'):
    cmd=['ffmpeg','-v','error','-y','-i',src]; fc=[]; cur='[0:v]'
    for k,(a,b,ss,*rest) in enumerate(ins,1):
        sv=rest[0] if rest else appsrc
        cmd+=['-ss',f'{ss}','-t',f'{b-a+0.2:.2f}','-i',f'om/{sv}.mp4']
        crop=(f'crop={W}:{H}:0:{45 if sv=="BDAYF" else 70}') if sv!='CHAIR' else 'null'
        fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{a}/TB,fps={FPS},scale={W}:-2:in_range=pc:out_range=tv,{crop},scale={W}:{H},setsar=1,format=yuv420p[i{k}]")
        fc.append(f"{cur}[i{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[o{k}]"); cur=f'[o{k}]'
    r=subprocess.run(cmd+['-filter_complex',';'.join(fc),'-map',cur,'-map','0:a','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy',out],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit
V={'v1':dict(out='omi-v1-redo-final',parts=[('V1',0,99,'talk')],app=[('Pulls out the important',-0.1,'read later',0.3,21.8)]),
   'v2':dict(out='omi-v2-chair-final',parts=[('V2',0,11.2,'talk'),('CHAIR',14.55,25.7,'raw'),('V2',11.25,99,'talk')],app=[]),
   'v3':dict(out='omi-v3-barber-final',parts=[('V3a',0,99,'talk')],app=[('the app gives me',-0.15,'the whole summary',0.35,21.8)]),
   'v3r':dict(out='omi-v3-barber-rev2',hook='v3',pill='press it once to capture',parts=[('V3a',0,16.05,'talk'),('PK_REC',4.15,5.8,'talk'),('V3a',17.85,21.62,'talk'),('PK_ASK',5.25,9.2,'talk'),('V3a',23.8,25.7,'talk'),('V3a',27.35,99,'talk')],app=[('the app gives me',-0.15,'the whole summary',0.35,21.8)]),
   'v2r':dict(out='omi-v2-chair-rev2',hook='v2',pill=None,hold=2.5,parts=[('V2',0,11.2,'talk'),('CHAIR',14.55,25.7,'raw'),('V2',11.25,12.95,'talk'),('PK_CLOSE',1.3,99,'talk')],app=[('link below',-0.15,None,0,2.5)],appsrc='BDAY2'),
   'v2s':dict(out='omi-v2-chair-rev4',hook='v2',pill=None,zoomsegs=[1],parts=[('V2',0,12.95,'talk'),('PK_CLOSE',1.3,99,'talk')],app=[('now i just say it out loud',-0.05,None,0,14.8,'CHAIR',2.26),('midshift',-0.05,'^no',0.12,17.0)],appsrc='BDAYF'),
   'v4':dict(out='omi-v4-30ideas-final',parts=[('V4',0,99,'talk')],app=[("it's all waiting in the",-0.2,'organized',0.2,8.0)])}
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
FI='/usr/share/fonts/opentype/inter/Inter-Black.otf'; FB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; FSM='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
_d0=ImageDraw.Draw(Image.new('RGB',(4,4)))
def chunks(ws):
    cs=[];cur=[]
    for w in ws:
        if cur and (len(cur)>=3 or cur[-1][2][-1] in '.?!,' or w[0]-cur[-1][1]>0.5): cs.append(cur); cur=[]
        cur.append(w)
    if cur: cs.append(cur)
    return cs
def cap_img(ch,cy=830):
    txt=' '.join(w[2].upper().rstrip(',') if w is not ch[-1] else w[2].upper().rstrip(',.') for w in ch)
    fs=62; f=ImageFont.truetype(FI,fs)
    while _d0.textlength(txt,font=f)>640 and fs>34: fs-=2; f=ImageFont.truetype(FI,fs)
    im=Image.new('RGBA',(W,200),(0,0,0,0)); d=ImageDraw.Draw(im); tw=_d0.textlength(txt,font=f)
    d.text(((W-tw)/2,100-fs*0.62+5),txt,font=f,fill=(0,0,0,140),stroke_width=9,stroke_fill=(0,0,0,140))
    d.text(((W-tw)/2,100-fs*0.62),txt,font=f,fill=(255,255,255,255),stroke_width=7,stroke_fill=(0,0,0,255)); return im,cy-100
def hook_img(l1,l2):
    f1=ImageFont.truetype(FB,38); f2=ImageFont.truetype(FSM,27); w=int(max(_d0.textlength(l1,font=f1),_d0.textlength(l2,font=f2)))+56; h=104
    im=Image.new('RGBA',(w+20,h+20),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((10,14,w+10,h+14),22,fill=(0,0,0,80)); im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(6)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((10,10,w+10,h+10),22,fill=(255,255,255,255))
    d.text((38,22),l1,font=f1,fill=(14,14,14,255)); d.text((38,66),l2,font=f2,fill=(60,60,60,255)); return im
def pill_img(text):
    f=ImageFont.truetype(FB,34); tw=int(_d0.textlength(text,font=f)); w,h=tw+56,64
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=(12,12,12,235)); d.text((28,12),text,font=f,fill=(255,255,255,255)); return im
HOOKS={'v1':('Barbers hear everything','and forget half of it'),'v2':('30 ideas a day','and I lose most of them'),'v3':('Your barber forgets','half of what you tell him'),'v4':('I get 30 ideas a day','I used to lose every one')}
PILLS={'v1':'press once to capture','v3':'press it once to capture','v4':'press once to capture'}
def render(key):
    c=V[key]; base=f'build/om_{key}.mp4'; words,total,segs=build(c['parts'],base)
    if c.get('hold'):
        ext=f'build/om_{key}_ext.mp4'; hd=c['hold']
        r=subprocess.run(['ffmpeg','-v','error','-y','-i',base,'-filter_complex',f'[0:v]tpad=stop_mode=clone:stop_duration={hd}[v];[0:a]apad=pad_dur={hd}[a]','-map','[v]','-map','[a]','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k',ext],capture_output=True,text=True)
        if r.returncode: print(r.stderr[-800:]); raise SystemExit
        base=ext; total+=hd
    ins=[]
    for p0,o0,p1,o1,ss,*rest in c['app']:
        a=find(words,p0)[0]+o0
        if rest and rest[0]=='CHAIR': ins.append((max(a,0.5),a+rest[1],ss,'CHAIR')); continue
        b=total if p1 is None else (find(words,p1[1:])[0]+o1 if p1.startswith('^') else min(find(words,p1)[1]+o1,total-0.6)); ins.append((max(a,0.5),b,ss))
    print(key,'dur',round(total,1),'segs',[(s[0],round(s[1],1),round(s[2],1)) for s in segs],'app',[(round(a,1),round(b,1)) for a,b,*_ in ins])
    tmp=f'build/om_{key}_ins.mp4'; src=base
    if ins: app_inserts(base,ins,tmp,c.get('appsrc','APP1')); src=tmp
    out=f"out/{c['out']}.mp4"
    zw=[]; cum=0.0
    for i_,sg in enumerate(segs):
        d_=sg[2]-sg[1]
        if i_ in c.get('zoomsegs',[]): zw.append((cum,cum+d_))
        cum+=d_
    cs=chunks(words); hk_=c.get('hook',key); HK=hook_img(*HOOKS[hk_]); t_is=find(words,'this is omi')[0]; PL=[(t_is-0.05,t_is+1.8,pill_img('This is Omi'))]
    pk_=c['pill'] if 'pill' in c else PILLS.get(key)
    if pk_: a_,b_=find(words,pk_); PL.append((a_-0.1,b_+0.5,pill_img('Press once to capture')))
    rd=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',src,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
    n=0
    while True:
        b=rd.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        t=n/FPS; fr=Image.fromarray(np.frombuffer(b,np.uint8).reshape(H,W,3).copy()).convert('RGBA')
        if any(a_<=t<b_ for a_,b_ in zw):
            z=1.09; w2,h2=W/z,H/z; y0=min(max(560-h2/2,0),H-h2); fr=fr.convert('RGB').crop((int((W-w2)/2),int(y0),int((W+w2)/2),int(y0+h2))).resize((W,H),Image.BICUBIC).convert('RGBA')
        if t<3.5: fr.alpha_composite(HK,(50,80))
        for a_,b_,im in PL:
            if a_<=t<b_: fr.alpha_composite(im,((W-im.width)//2,90)); break
        for j,ch in enumerate(cs):
            s0=ch[0][0]; en=ch[-1][1]+0.2
            if j+1<len(cs): en=min(en,cs[j+1][0][0])
            if s0<=t<en:
                im,y=cap_img(ch); fr.alpha_composite(im,(0,y)); break
        wr.stdin.write(fr.convert('RGB').tobytes()); n+=1
    wr.stdin.close(); wr.wait()
    json.dump(words,open(f'build/om_{key}_words.json','w')); print(out)
if __name__=='__main__': render(sys.argv[1])
