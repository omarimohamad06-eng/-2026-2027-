# Transparent cutout of the character from a plain warm-cream background, numpy + Pillow only.
# 1) background candidates by colour (warm cream chroma), 2) keep only what is connected to the image border,
# 3) soft alpha in a thin edge band by projecting each pixel between the local background and local foreground
#    colours, 4) colour decontamination so no cream halo stays on hair or coat, 5) tight crop.
import sys
import numpy as np
from PIL import Image, ImageDraw
src,dst=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB');A=np.asarray(im).astype(np.float32);H,W,_=A.shape
R,G,B=A[...,0],A[...,1],A[...,2]
cand=((R-B)>=22)&((R-B)<=44)&((G-B)>=11)&((G-B)<=24)&(R>=195)
# floor shadow near the shoes is darker cream: relax brightness only in the floor band (still must connect to border)
floor=np.zeros_like(cand);floor[int(H*0.885):,:]=True
cand|=floor&((R-B)>=18)&((R-B)<=46)&((G-B)>=8)&((G-B)<=26)&(R>=168)
mx=A.max(-1);sat=(mx-A.min(-1))/np.maximum(mx,1)
cand|=floor&(sat<0.36)&(R>=110)&(R>G)&(G>B)
# connected-to-border background via flood fill on the candidate mask
m=Image.fromarray((cand*255).astype(np.uint8)).copy()
seeds=[(x,0) for x in range(0,W,8)]+[(x,H-1) for x in range(0,W,8)]+[(0,y) for y in range(0,H,8)]+[(W-1,y) for y in range(0,H,8)]
for s in seeds:
    if m.getpixel(s)==255: ImageDraw.floodfill(m,s,128)
bg=(np.asarray(m)==128)
# close tiny holes in the background mask (JPEG noise) and in the foreground
def shift_or(x,r):
    y=x.copy()
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy<=r*r: y|=np.roll(np.roll(x,dy,0),dx,1)
    return y
def erode(x,r): return ~shift_or(~x,r)
def dilate(x,r): return shift_or(x,r)
fg=~bg
# remove isolated foreground specks (noise islands far from the body): keep components touching the main body
fgm=Image.fromarray((fg*255).astype(np.uint8)).copy();cy,cx=H//2,W//2
ys,xs=np.where(fg[H//3:2*H//3,W//3:2*W//3]);seed=(int(xs[0]+W//3),int(ys[0]+H//3))
ImageDraw.floodfill(fgm,seed,128);fg=(np.asarray(fgm)==128)
bg=~fg
def boxblur(x,r):
    c=np.cumsum(np.cumsum(np.pad(x,((r+1,r),(r+1,r))),0),1)
    return (c[2*r+1:,2*r+1:]-c[:-2*r-1,2*r+1:]-c[2*r+1:,:-2*r-1]+c[:-2*r-1,:-2*r-1])
def normblur(img,mask,r):
    w=boxblur(mask.astype(np.float32),r)
    out=np.stack([boxblur(img[...,k]*mask,r) for k in range(3)],-1)
    return out/np.maximum(w,1e-3)[...,None]
bgc=erode(bg,3);fgc=erode(fg,3)
Bl=normblur(A,bgc,24);Fl=normblur(A,fgc,6)
band=dilate(fg,2)&dilate(bg,2)
d=Fl-Bl;den=(d*d).sum(-1)
a=np.where(fg,1.0,0.0).astype(np.float32)
proj=((A-Bl)*d).sum(-1)/np.maximum(den,1e-3)
good=band&(den>15*15)
a[good]=np.clip(proj[good],0,1)
weak=band&~good
if weak.any():
    soft=boxblur(fg.astype(np.float32),1)/9.0
    a[weak]=soft[weak]
a[fgc]=1.0;a[bgc&~band]=0.0
# floor band: semi-transparent pixels that are not dark shoe/sole are leftover shadow -> drop them
fl=floor&(a<1)&(A.mean(-1)>140)
for _ in range(2):
    a[fl]=0;near=dilate(a<0.5,1)&floor&(A.mean(-1)>150)&(a<1);fl=near
# decontaminate: remove the cream background contribution from semi-transparent edge pixels
aa=a[...,None];Fc=np.where(aa>0.02,(A-(1-aa)*Bl)/np.maximum(aa,0.02),A)
Fc=np.clip(Fc,0,255)
edge=(a>0)&(a<1)
out=A.copy();out[edge]=Fc[edge]
rgba=np.dstack([out,a*255]).astype(np.uint8)
ys,xs=np.where(a>0.01);m_=12
box=(max(0,xs.min()-m_),max(0,ys.min()-m_),min(W,xs.max()+m_+1),min(H,ys.max()+m_+1))
Image.fromarray(rgba,'RGBA').crop(box).save(dst,optimize=True)
print('saved',dst,'crop box',box,'edge px',int(edge.sum()))
