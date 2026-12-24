# Procedural music bed + sound effects (no external assets, no copyright issues)
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=44100
def t_(d):return np.arange(int(SR*d))/SR
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def env(n,a,r):e=np.ones(n);na=max(1,int(a*SR));e[:na]=np.linspace(0,1,na);return e*np.exp(-np.arange(n)/SR/r)
def norm(x,p=.9):return x/np.max(np.abs(x)+1e-9)*p
rng=np.random.default_rng(7)
# ---------- music: soft lo-fi loop, 88 bpm, Cmaj7 - Am7 - Fmaj7 - G6 ----------
def music(dur):
    bpm=88;beat=60/bpm;bar=4*beat;N=int(SR*dur);out=np.zeros(N);pad=np.zeros(N);arp=np.zeros(N);drum=np.zeros(N);bass=np.zeros(N)
    m=lambda n:440*2**((n-69)/12)
    chords=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,64]];roots=[36,33,29,31]
    nb=int(dur/bar)+1
    for b in range(nb):
        c=chords[b%4];s0=int(b*bar*SR);L=int(bar*SR)
        if s0>=N:break
        tt=t_(bar);seg=np.zeros(L)
        for n in c:
            f=m(n);seg+=np.sin(2*np.pi*f*tt+.3*np.sin(2*np.pi*.4*tt))*.5+np.sin(2*np.pi*f*2.001*tt)*.12
        e=np.minimum(1,tt/.6)*np.minimum(1,(bar-tt)/.4);seg*=e
        e2=min(L,N-s0);pad[s0:s0+e2]+=seg[:e2]
        bl=np.sin(2*np.pi*m(roots[b%4])*tt)*env(L,.01,.9);bass[s0:s0+e2]+=bl[:e2]
        for k in range(8):
            n=c[[0,1,2,3,2,1,2,3][k]]+12;p0=s0+int(k*beat/2*SR);ln=int(.5*SR)
            if p0>=N:break
            tk=t_(.5);note=(np.sin(2*np.pi*m(n)*tk)+.3*np.sin(2*np.pi*m(n)*2*tk))*env(ln,.004,.18)*(.9 if k%2==0 else .6)
            e3=min(ln,N-p0);arp[p0:p0+e3]+=note[:e3]
        for k in range(4):
            p0=s0+int(k*beat*SR)
            if p0>=N:break
            if k in(0,2):
                tk=t_(.3);f=60+90*np.exp(-tk*30);kick=np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tk),.001,.09);e3=min(len(kick),N-p0);drum[p0:p0+e3]+=kick[:e3]*1.0
            else:
                ln=int(.18*SR);sn=hp(rng.standard_normal(ln),1800)*env(ln,.001,.05)*.35;e3=min(ln,N-p0);drum[p0:p0+e3]+=sn[:e3]
            ph=s0+int((k+.5)*beat*SR)
            if ph<N:ln=int(.06*SR);h=hp(rng.standard_normal(ln),7000)*env(ln,.001,.015)*.18;e3=min(ln,N-ph);drum[ph:ph+e3]+=h[:e3]
    out=lp(pad,1800)*.35+lp(arp,3500)*.28+lp(bass,300)*.4+drum*.45
    # vinyl crackle
    cr=np.zeros(N);idx=rng.integers(0,N,int(dur*25));cr[idx]=rng.uniform(-.3,.3,len(idx));out+=lp(cr,4000)*.08
    return norm(out,.8)
# ---------- sound effects ----------
def whoosh(d=.55,up=True,amp=1):
    tt=t_(d);n=rng.standard_normal(len(tt));out=np.zeros(len(tt));steps=24
    for i in range(steps):
        a,b=i*len(tt)//steps,(i+1)*len(tt)//steps;u=i/steps;fc=(400+3000*u) if up else (3400-3000*u)
        out[a:b]=bp(n,max(100,fc*.6),min(18000,fc*1.4))[a:b]
    e=np.sin(np.pi*np.linspace(0,1,len(tt)))**1.5;return norm(out*e,.7*amp)
def pop(f0=500,f1=1100,d=.09):tt=t_(d);f=f0+(f1-f0)*tt/d;return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tt),.002,.035),.8)
def ding(f=1320,d=1.3):tt=t_(d);s=sum(a*np.sin(2*np.pi*f*h*tt)*np.exp(-tt*(2.5+h)) for h,a in[(1,1),(2.01,.4),(3.02,.2),(4.2,.1)]);return norm(s,.55)
def snip():
    out=np.zeros(int(.16*SR))
    for o in(0,.07):ln=int(.03*SR);p=int(o*SR);out[p:p+ln]+=hp(rng.standard_normal(ln),3000)*env(ln,.0005,.006)
    return norm(out,.8)
def sparkle(n=6,d=.9):
    out=np.zeros(int(d*SR));fs=[1568,1976,2349,2637,3136,3520]
    for i in range(n):p=int(i*.07*SR);ln=int(.35*SR);tt=t_(.35);s=np.sin(2*np.pi*fs[i%6]*tt)*env(ln,.002,.08);e=min(ln,len(out)-p);out[p:p+e]+=s[:e]
    return norm(out,.5)
def buzz(d=.28):tt=t_(d);s=np.sign(np.sin(2*np.pi*140*tt))*.5+np.sin(2*np.pi*210*tt)*.3;return norm(lp(s,1200)*env(len(tt),.005,.12),.55)
def crack():ln=int(.25*SR);return norm(bp(rng.standard_normal(ln),600,5000)*env(ln,.001,.05),.8)
def click():ln=int(.04*SR);tt=t_(.04);return norm(np.sin(2*np.pi*1800*tt)*env(ln,.0005,.008),.6)
def confetti():
    out=np.zeros(int(1.6*SR));p=pop(300,900,.12);out[:len(p)]+=p
    for i in range(14):q=int(rng.uniform(.05,1.1)*SR);c=pop(rng.uniform(900,2000),rng.uniform(1500,3000),.05)*.4;out[q:q+len(c)]+=c
    sp=sparkle(6,1.0);out[int(.1*SR):int(.1*SR)+len(sp)]+=sp*.7;return norm(out,.7)
SFX={'whoosh':lambda:whoosh(),'pan':lambda:whoosh(.45,True,.45),'down':lambda:whoosh(.6,False),'up':lambda:whoosh(.7,True),'pop':lambda:pop(),'popl':lambda:pop(300,700,.12),
 'ding':lambda:ding(),'snip':snip,'sparkle':sparkle,'buzz':buzz,'crack':crack,'click':click,'confetti':confetti,'chime':lambda:ding(1760,1.6)}
if __name__=='__main__':
    wavfile.write('music.wav',SR,(music(60)*32767).astype(np.int16))
    for k,f in SFX.items():wavfile.write(f'sfx_{k}.wav',SR,(f()*32767).astype(np.int16))
    print('ok')
