# Add a moving hand to the rig (no redrawing): the open hand (his left hand, image right) is cut out of
# body.png along the sleeve edge and the cuff, and rotates around the wrist under the sleeve.
#   wrist.png  static copy of the wrist inside the cuff (under the hand, so the cuff opening never shows a hole)
#   hand.png   the hand, rotates around rig.json "hand_pivot"
#   body.png   rewritten without the hand pixels (the stack is identical to the cutout at rest)
# Usage: python3 hand_rig.py rigdir
import sys, json
import numpy as np
from PIL import Image, ImageDraw
d=sys.argv[1]
body=np.asarray(Image.open(f'{d}/body.png').convert('RGBA')).copy()
H,W=body.shape[:2];rgb=body[...,:3].astype(int);a=body[...,3]
yy,xx=np.mgrid[0:H,0:W]
region=(xx>=900)&(yy>=630)&(yy<=905)
sleeve=(rgb.min(-1)>165)&((rgb[...,0]-rgb[...,2])<30)
hand=region&(a>0)&~sleeve
# keep the main connected piece only (drop specks on the sleeve folds)
m=Image.fromarray((hand*255).astype(np.uint8)).copy()
ImageDraw.floodfill(m,(1000,760),128);hand=np.asarray(m)==128
# close pinholes inside the hand
def grow(x,r):
    y=x.copy()
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):y|=np.roll(np.roll(x,dy,0),dx,1)
    return y
hand=grow(hand,1)&region&(a>0)&~(sleeve&~grow(hand&~sleeve,0))
hand=hand|( ~grow(~hand,1) )
hand&=region&(a>0)
PIVOT=(948,848)                       # wrist, inside the cuff opening
wrist=hand&(yy>=846)
def save(name,mask):
    o=body.copy();o[...,3]=np.where(mask,a,0);Image.fromarray(o,'RGBA').save(f'{d}/{name}.png',optimize=True)
save('hand',hand);save('wrist',wrist)
nb=body.copy();nb[...,3]=np.where(hand,0,a);Image.fromarray(nb,'RGBA').save(f'{d}/body.png',optimize=True)
j=json.load(open(f'{d}/rig.json'));j['hand_pivot']=list(PIVOT);json.dump(j,open(f'{d}/rig.json','w'),indent=1)
print('hand px',int(hand.sum()),'wrist px',int(wrist.sum()))
