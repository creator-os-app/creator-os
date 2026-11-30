"""Public Locomotion spec videos. python3 plworks.py <key>. Needs pl/<NAME>.mp4, tx/pl_<NAME>.json."""
import sys, os, re, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import promocut as P
W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def load(clip):
    raw=[[a,b,t.strip()] for a,b,t in json.load(open(f'tx/pl_{clip}.json'))]; out=[]
    for i,(a,b,t) in enumerate(raw):
        n=norm(t); tail=re.sub(r"^[A-Za-z0-9']+",'',t)
        nxt=norm(raw[i+1][2]) if i+1<len(raw) else ''; prv=norm(raw[i-1][2]) if i>0 else ''
        if n in('arc','ark'): t='Arc'+tail
        elif n=='steel': t='still'+tail
        elif n=='locomotion': t='Locomotion'+tail
        elif n=='public' and nxt=='locomotion': t='Public'+tail
        out.append([a,b,t])
    return out
def tighten(words,allw,d,gap=0.30,head=0.12,tail=0.28):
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
def build_base(parts,out):
    segs=[]; 
    for clip,lo,hi in parts:
        allw=load(clip); d=dur(f'pl/{clip}.mp4'); ws=[w for w in allw if w[0]>=lo-0.01 and w[1]<=hi+0.05]
        for s,e in tighten(ws,allw,d): segs.append((clip,s,e))
    lc,lo_,lhi=parts[-1]; lw=[w for w in load(lc) if w[0]>=lo_-0.01 and w[1]<=lhi+0.05][-1]
    segs[-1]=(segs[-1][0],segs[-1][1],min(dur(f'pl/{lc}.mp4'),lw[1]+0.75))    # let the closing word ring out
    fixed=[list(segs[0])]
    for c,a,b in segs[1:]:
        pc,pa,pb=fixed[-1]
        if c==pc and a<pb: mid=(a+pb)/2; fixed[-1][2]=mid; a=mid
        fixed.append([c,a,b])
    segs=[tuple(x) for x in fixed]
    clips=sorted({c for c,_,_ in segs}); idx={c:i for i,c in enumerate(clips)}
    cmd=['ffmpeg','-v','error','-y']
    for c in clips: cmd+=['-i',f'pl/{c}.mp4']
    fc=[];lab='';words=[];off=0.0; WS={c:load(c) for c in clips}
    for k,(c,s,e) in enumerate(segs):
        i=idx[c]
        fc.append(f'[{i}:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,format=yuv420p[v{k}]')
        fc.append(f'[{i}:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e-s-(0.15 if k==len(segs)-1 else 0.012),0):.3f}:d={0.15 if k==len(segs)-1 else 0.012}[a{k}]')
        lab+=f'[v{k}][a{k}]'
        for a,b,t in WS[c]:
            if a>=s-0.03 and b<=e+0.06 and any(lo-0.01<=a and b<=hi+0.05 for cc,lo,hi in parts if cc==c): words.append([a-s+off,b-s+off,t])
        off+=e-s
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v][a0];[a0]{AF}[a]')
    r=subprocess.run(cmd+['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',out],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit
    return words,off
# (phrase, pre, length, clip, ss) ; ss None -> auto feet window of the clip
V={
 'zipper':dict(out='public-locomotion-zipper-v1-review',parts=[('SPEC_Zipper',0,99)],cues=[
   ('behind a barber chair',-0.3,2.0,'BC1',1.0),("I don't have time",0.0,1.6,'SF1',2.0),('Wide toe box',0.0,1.7,'HSC1',1.5)]),
 'hoursix':dict(out='public-locomotion-hoursix-v1-review',parts=[('SPEC_HourSix',0,99)],cues=[
   ('concrete 10 hours a day',-0.2,2.0,'SF1',2.0),('by hour six',-0.1,2.0,'SF4',2.0),('last client was',-0.3,1.8,'BC2',1.5),
   ('12 millimeters underneath',0.0,2.4,'SC2',2.2),('it zips on',-0.1,1.7,'VHOOK1',16.0)]),
 'inseconds':dict(out='public-locomotion-on-in-seconds-v1-review',parts=[('BODY3V2',0,99),('FLEX2',0,99)],cues=[
   ('slide my shoe on',-0.2,2.8,'VHOOK1',14.0),('zip it up',0.0,2.0,'VHOOK1',20.0),('I pop it on',-0.2,2.6,'VHOOK1',30.0)]),
 'twelvemm':dict(out='public-locomotion-12mm-v1-review',parts=[('BODY2V2',0,99),('BODY4V1',0,99),('BODY1V1',0,99),('SHOOK3',0,99)],cues=[
   ('floor would start winning',-0.3,2.0,'SF2',2.0),('killing me',-0.2,1.8,'SF3',2.0)]),
 'tapout':dict(out='public-locomotion-tap-out-v1-review',parts=[('CLOSE3',0,99),('CLOSE4',0,99),('BODY2V1',0,99),('SHOOK3',0,99)],cues=[
   ('hour 6',-0.2,2.0,'SF4',2.0),('killing me',-0.2,1.8,'SF1',2.0),('absolute game changer',-0.3,2.0,'HSC2',1.5)]),
}
def render(key):
    cfg=V[key]; base=f'build/pl_{key}.mp4'; words,total=build_base(cfg['parts'],base)
    cues=[]
    for ph,pre,ln,clip,ss in cfg['cues']:
        try: a,b=find(words,ph)
        except SystemExit as e: print('SKIP cue',ph); continue
        t0=max(0.3,a+pre); cues.append(dict(t0=t0,t1=min(t0+ln,total-0.8),clip=clip,ss=ss))
    cues.sort(key=lambda x:x['t0'])
    for i in range(1,len(cues)): cues[i-1]['t1']=min(cues[i-1]['t1'],cues[i]['t0']-0.05)
    print(key,'dur',round(total,1),[(round(c['t0'],1),round(c['t1'],1),c['clip']) for c in cues])
    cs=P.chunks(words)
    rd=subprocess.Popen(['ffmpeg','-v','error','-i',base,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    outp=f"out/{cfg['out']}.mp4"
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',base,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','19','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',outp],stdin=subprocess.PIPE)
    vids={};n=0
    while True:
        b=rd.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        t=n/FPS; fr=Image.fromarray(np.frombuffer(b,np.uint8).reshape(H,W,3).copy())
        cur=next((i for i,x in enumerate(cues) if x['t0']<=t<x['t1']),None)
        if cur is not None:
            x=cues[cur]
            if cur not in vids: vids[cur]=subprocess.Popen(['ffmpeg','-v','error','-ss',f"{x['ss']:.2f}",'-t',f"{x['t1']-x['t0']+0.3:.2f}",'-i',f"pl/{x['clip']}.mp4",'-vf',f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
            vb=vids[cur].stdout.read(W*H*3)
            if len(vb)==W*H*3: fr=Image.fromarray(np.frombuffer(vb,np.uint8).reshape(H,W,3).copy())
        frame=fr.convert('RGBA')
        for j,ch in enumerate(cs):
            s0=ch[0][0]; en=ch[-1][1]+0.18
            if j+1<len(cs): en=min(en,cs[j+1][0][0])
            if s0<=t<en:
                act=max([q for q,w in enumerate(ch) if w[0]<=t],default=0)
                frame=Image.alpha_composite(frame,P.caption_img(ch,act,P.CAP_Y_HEAD)); break
        wr.stdin.write(frame.convert('RGB').tobytes()); n+=1
    wr.stdin.close(); wr.wait()
    for v in vids.values():
        try: v.stdout.close(); v.terminate()
        except Exception: pass
    json.dump(words,open(f'build/pl_{key}_words.json','w')); print(outp,n,'frames',round(n/FPS,1),'s')
if __name__=='__main__': render(sys.argv[1])
