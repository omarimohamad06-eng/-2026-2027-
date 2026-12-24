# Split the cutout into two rigid layers for light head movement (no warping, no redrawing):
#   head.png  = head + neck (drawn first), body.png = everything below the chin (drawn on top).
# The body edge is feathered and the head layer reaches under it, so at rest the stack equals the cutout.
# Usage: python3 split_rig.py mohammed_cutout.png outdir
import sys, json
import numpy as np
from PIL import Image
src,out=sys.argv[1],sys.argv[2]
im=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
H,W=im.shape[:2];a=im[...,3]/255
CHIN_Y,NECK_Y,NX0,NX1=398,440,490,630      # rows/cols measured on the cutout (cutout pixel coords)
PIVOT=(560,448)                            # neck centre, hidden under the polo collar
yy,xx=np.mgrid[0:H,0:W]
body0=(yy>=CHIN_Y)&~((yy<NECK_Y)&(xx>=NX0)&(xx<=NX1))
def boxblur(x,r):
    c=np.cumsum(np.cumsum(np.pad(x,((r+1,r),(r+1,r)),mode='edge'),0),1)
    return (c[2*r+1:,2*r+1:]-c[:-2*r-1,2*r+1:]-c[2*r+1:,:-2*r-1]+c[:-2*r-1,:-2*r-1])/((2*r+1)**2)
mb=np.clip((boxblur(body0.astype(np.float32),6)-0.5)*2+0.5,0,1)   # soft body mask, ramp ~12 px
mb=np.where(yy>NECK_Y+30,1.0,mb)
head0=~body0
hd=boxblur(head0.astype(np.float32),14)>0.001                       # head reaches under the feather
hd&=yy<NECK_Y+40
ab_=a*mb
ah_=np.where(hd,np.where(ab_<0.999,np.clip((a-ab_)/np.maximum(1-ab_,1e-6),0,1),a),0)   # exact stack at rest
for name,alpha in (('head',ah_),('body',ab_)):
    o=im.copy();o[...,3]=np.round(alpha*255)
    Image.fromarray(o.astype(np.uint8),'RGBA').save(f'{out}/{name}.png',optimize=True)
json.dump({'size':[W,H],'pivot':list(PIVOT),'chin_y':CHIN_Y,'neck_y':NECK_Y,'feet_y':H},open(f'{out}/rig.json','w'),indent=1)
# self-check: body over head at rest must match the cutout
hdI=np.asarray(Image.open(f'{out}/head.png')).astype(np.float32)/255;bdI=np.asarray(Image.open(f'{out}/body.png')).astype(np.float32)/255
ab=bdI[...,3:];ah=hdI[...,3:];oa=ab+ah*(1-ab)
oc=(bdI[...,:3]*ab+hdI[...,:3]*ah*(1-ab))/np.maximum(oa,1e-6)
ref=im/255;vis=ref[...,3]>0.98
print('max alpha diff',float(np.abs(oa[...,0]-ref[...,3]).max()),'mean colour diff on opaque px (0-255)',float(np.abs(oc-ref[...,:3])[vis].mean()*255))
