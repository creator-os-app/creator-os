import numpy as np,glob,json,sys
from PIL import Image,ImageDraw,ImageFilter
def gray(p): return np.array(Image.open(p).convert('L'),dtype=np.float64)
def box_sum(a,h,w):
    c=np.cumsum(np.cumsum(np.pad(a,((1,0),(1,0))),0),1)
    return c[h:,w:]-c[:-h,w:]-c[h:,:-w]+c[:-h,:-w]
def ncc(img,tpl):
    th,tw=tpl.shape;t=tpl-tpl.mean();tn=np.sqrt((t**2).sum())
    H,W=img.shape;sh=(H+th,W+tw)
    num=np.fft.irfft2(np.fft.rfft2(img,sh)*np.conj(np.fft.rfft2(t,sh)),sh)[:H-th+1,:W-tw+1]
    s=box_sum(img,th,tw);s2=box_sum(img**2,th,tw);n=th*tw
    den=np.sqrt(np.maximum(s2-s*s/n,1e-6))*tn
    return num/den
