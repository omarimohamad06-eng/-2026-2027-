# Podcast-style voice: cleanup + compression + EQ, then smooth/even pauses with soft crossfades.
import sys,subprocess,numpy as np
from scipy.io import wavfile
SR=44100
inp,out=sys.argv[1],sys.argv[2]
CH=("highpass=f=80,afftdn=nf=-25:nt=w,deesser=i=0.4,"
    "equalizer=f=180:t=q:w=1:g=2,equalizer=f=350:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1:g=2.5,"
    "acompressor=threshold=-21dB:ratio=3:attack=8:release=160:makeup=3,alimiter=limit=0.95")
raw=subprocess.run(['ffmpeg','-v','error','-i',inp,'-af',CH,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32).astype(np.float64)
# speech/silence map from a 30 ms RMS envelope
w=int(.03*SR);c=np.cumsum(np.insert(x**2,0,0));rms=np.sqrt((c[w:]-c[:-w])/w);rms=np.concatenate([rms,np.full(len(x)-len(rms),rms[-1])])
db=20*np.log10(rms+1e-9);thr=np.percentile(db,95)-32;sil=db<thr
# find silent runs
runs=[];i=0;n=len(x)
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]:j+=1
        runs.append((i,j));i=j
    else:i+=1
MAXP=int(.42*SR);LEAD=int(.18*SR);TAIL=int(.35*SR);FADE=int(.03*SR)
keep=[];cur=0
for a,b in runs:
    L=b-a
    if a==0: tgt=LEAD
    elif b>=n: tgt=TAIL
    elif L>MAXP: tgt=MAXP
    else: continue
    if L<=tgt: continue
    cut0=a+tgt//2 if a>0 else a; cut1=b-(tgt-tgt//2) if b<n else b-0
    if a==0: cut0,cut1=0,b-tgt
    if b>=n: cut0,cut1=a+tgt,n
    keep.append((cur,cut0));cur=cut1
keep.append((cur,n))
segs=[x[s:e].copy() for s,e in keep if e>s]
y=segs[0]
for s in segs[1:]:
    f=min(FADE,len(y),len(s))
    if f>0:
        r=np.linspace(0,1,f);y=np.concatenate([y[:-f],y[-f:]*(1-r)+s[:f]*r,s[f:]])
    else:y=np.concatenate([y,s])
y=y/ (np.max(np.abs(y))+1e-9)*.93
wavfile.write(out,SR,(y*32767).astype(np.int16))
print(f'{len(x)/SR:.2f}s -> {len(y)/SR:.2f}s, pauses capped: {sum(1 for a,b in runs if b-a>MAXP)}')
