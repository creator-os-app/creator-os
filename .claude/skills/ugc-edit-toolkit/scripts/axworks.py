"""altRx sermorelin videos. python3 axworks.py <v01|v02|v03|h1|h2|h3>  needs ax/<NAME>.mp4, tx/ax_<NAME>.json; writes out/altrx-sermorelin-*"""
import sys, os, re, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/creator-os/.claude/skills/ugc-edit-toolkit/scripts')
import promocut as P
W, H, FPS = 720, 1280, 30
AF = 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11'
FX = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
SERIF = next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'] if os.path.exists(p)), FX)
def norm(w): return re.sub(r"[^a-z0-9'$]", '', w.lower())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def load(clip):
    raw=[[a,b,t.strip()] for a,b,t in json.load(open(f'tx/ax_{clip}.json'))]; out=[]; i=0
    while i<len(raw):
        a,b,t=raw[i]; n=norm(t); tail=re.sub(r"^[A-Za-z0-9$']+",'',t)
        if n=='alt' and i+1<len(raw) and raw[i+1][2].startswith('-'):
            j=i+1; e=b; last=t
            while j<len(raw) and raw[j][2].startswith('-'):
                e=raw[j][1]; last=raw[j][2]; j+=1
                if re.search(r"[.,?!]$",last): break
            out.append([a,e,'altRx'+(last[-1] if re.search(r"[.,?!]$",last) else '')]); i=j; continue
        if n=='for' and i+1<len(raw) and norm(raw[i+1][2])=='scribed': out.append([a,b,'If']); i+=1; continue
        if n=='scribed': t='prescribed'+tail
        elif n=='80' and i+1<len(raw) and norm(raw[i+1][2])=='hours': t='Eight'
        elif re.match(r'(cermorell|sermorell)',n): t='sermorelin'+tail
        out.append([a,b,t]); i+=1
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
    return None
def build_base(clip,out):
    allw=load(clip); d=dur(f'ax/{clip}.mp4'); segs=tighten(allw,allw,d)
    s_,e_=segs[-1]; segs[-1]=(s_,min(d,allw[-1][1]+0.75))
    fixed=[list(segs[0])]
    for a,b in segs[1:]:
        pa,pb=fixed[-1]
        if a<pb: mid=(a+pb)/2; fixed[-1][1]=mid; a=mid
        fixed.append([a,b])
    segs=[tuple(x) for x in fixed]
    fc=[];lab='';words=[];off=0.0
    for k,(s,e) in enumerate(segs):
        fc.append(f'[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:in_range=pc:out_range=tv,fps={FPS},setsar=1,format=yuv420p[v{k}]')
        fl=0.15 if k==len(segs)-1 else 0.012
        fc.append(f'[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={max(e-s-fl,0):.3f}:d={fl}[a{k}]')
        lab+=f'[v{k}][a{k}]'
        for a,b,t in allw:
            if a>=s-0.03 and b<=e+0.06: words.append([a-s+off,b-s+off,t])
        off+=e-s
    fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v][a0];[a0]{AF}[a]')
    r=subprocess.run(['ffmpeg','-v','error','-y','-i',f'ax/{clip}.mp4','-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',out],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit
    return words,off
# ---- overlays (720x1280 canvas)
def logo(sz):
    L=Image.new('RGBA',(sz*4,sz*4),(0,0,0,0)); g=np.zeros((sz*4,sz*4,4),np.uint8)
    x=np.linspace(0,1,sz*4)[None,:,None]
    c0=np.array([175,242,190]);c1=np.array([125,170,238]); g[...,:3]=(c0*(1-x)+c1*x).astype(np.uint8); g[...,3]=255
    G=Image.fromarray(g); m=Image.new('L',G.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,sz*4-1,sz*4-1),sz*4//4.2,fill=255); G.putalpha(m)
    d=ImageDraw.Draw(G); f=ImageFont.truetype(SERIF,int(sz*4*0.30)); t='altRx'; tw=d.textlength(t,font=f)
    d.text(((sz*4-tw)/2,sz*4*0.5-f.size*0.62),t,font=f,fill=(16,18,22,255))
    return G.resize((sz,sz),Image.LANCZOS)
def pill(text,size=26,pad=(22,12),bg=(16,16,16,200),fg=(255,255,255,255),font=FB):
    f=ImageFont.truetype(font,size); d0=ImageDraw.Draw(Image.new('RGB',(4,4))); tw=d0.textlength(text,font=f)
    w,h=int(tw+pad[0]*2),int(size*1.25+pad[1]*2); im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=bg); d.text((pad[0],pad[1]-1),text,font=f,fill=fg); return im
def hook_img(text):
    f=ImageFont.truetype(FX,60); d0=ImageDraw.Draw(Image.new('RGB',(4,4))); words=text.split(); lines=[];cur=''
    for w in words:
        if d0.textlength((cur+' '+w).strip(),font=f)>600 and cur: lines.append(cur); cur=w
        else: cur=(cur+' '+w).strip()
    lines.append(cur); h=len(lines)*74+44; im=Image.new('RGBA',(W,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    pw=int(max(d0.textlength(l,font=f) for l in lines))+56; d.rounded_rectangle(((W-pw)//2,0,(W+pw)//2,h-1),28,fill=(255,255,255,240))
    for i,l in enumerate(lines): tw=d0.textlength(l,font=f); d.text(((W-tw)/2,20+i*74),l,font=f,fill=(14,14,14,255))
    return im
CFG={
 'v01':dict(clip='V01_MAIN_T01',name='v01',hook="Who's actually prescribing it?",logo_y=545,cap_y=850),
 'v02':dict(clip='V02_MAIN_T02',name='v02',hook='8 hours of sleep, still need coffee?',logo_y=815,cap_y=1010),
 'v03':dict(clip='V03_MAIN_T01',name='v03',hook='Forget the introductory price.',logo_y=870,cap_y=1045),
 'h1':dict(clip='V01_H1_T01',name='v01-hook1',hook=None,logo_y=545,cap_y=850),
 'h2':dict(clip='V01_H2_T02',name='v01-hook2',hook=None,logo_y=545,cap_y=850),
 'h3':dict(clip='V01_H3_T01',name='v01-hook3',hook=None,logo_y=545,cap_y=850),
}
def render(key):
    c=CFG[key]; base=f"build/ax_{c['name']}.mp4"; words,total=build_base(c['clip'],base); cs=P.chunks(words)
    LG=logo(100); DISC=pill('Paid partnership with altRx',24); HK=hook_img(c['hook']) if c['hook'] else None
    pr=find(words,'$89 a month locked in for life'); PRICE=pill('$89/month, locked in for life, if prescribed',27,bg=(255,255,255,235),fg=(14,14,14,255),font=FX)
    pr_t=(pr[0]-0.1,pr[1]+0.5) if pr else None
    lx=W-100-34
    print(key,'dur',round(total,1),'price window',pr_t)
    rd=subprocess.Popen(['ffmpeg','-v','error','-i',base,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    outs={}
    for tag,withcap in (('review',True),):
        if key.startswith('h') and tag=='clean': continue
        outs[tag]=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',base,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos:out_range=tv,format=yuv420p','-c:v','libx264','-crf','18','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-shortest',f"out/altrx-sermorelin-{c['name']}-{tag}.mp4"],stdin=subprocess.PIPE)
    n=0
    while True:
        b=rd.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        t=n/FPS; fr=Image.fromarray(np.frombuffer(b,np.uint8).reshape(H,W,3).copy()).convert('RGBA')
        fr.alpha_composite(LG,(lx,56))
        if HK is not None and t<2.0: fr.alpha_composite(HK,(0,180))
        if pr_t and pr_t[0]<=t<pr_t[1]: fr.alpha_composite(PRICE,((W-PRICE.width)//2,300 if key!='v01' else 190))
        for j,ch in enumerate(cs):
            s0=ch[0][0]; en=ch[-1][1]+0.18
            if j+1<len(cs): en=min(en,cs[j+1][0][0])
            if s0<=t<en:
                act=max([q for q,w in enumerate(ch) if w[0]<=t],default=0)
                fr=Image.alpha_composite(fr,P.caption_img(ch,act,c['cap_y'])); break
        outs['review'].stdin.write(fr.convert('RGB').tobytes()); n+=1
    for o in outs.values(): o.stdin.close(); o.wait()
    json.dump(words,open(f"build/ax_{c['name']}_words.json",'w')); print(key,n,'frames',round(n/FPS,1),'s')
if __name__=='__main__': render(sys.argv[1])
