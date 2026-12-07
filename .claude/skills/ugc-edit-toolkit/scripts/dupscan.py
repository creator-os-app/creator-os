import sys, subprocess, numpy as np
def scan(p, thr=0.25):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-vf','scale=180:320,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    F = np.frombuffer(r,np.uint8).reshape(-1,320,180).astype(float)
    d = np.abs(np.diff(F,axis=0)).mean(axis=(1,2)); return d
if __name__=='__main__':
    d = scan(sys.argv[1]); a=float(sys.argv[2]); b=float(sys.argv[3])
    i0,i1=int(a*30),int(b*30); w=d[i0:i1]
    print(sys.argv[1].split('/')[-1], f'{a}-{b}s', 'frames',len(w),'near-zero diffs',int((w<0.25).sum()), 'median diff %.2f'%np.median(w))
