import numpy as np,subprocess,sys,json
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=44100;A='/tmp/claude-0/s/656133599855/scratchpad/old/audio/'
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(raw,np.float32).astype(np.float64)
# cues: (scene, mode, value, sfx, gain)  mode f=fraction of scene, s=seconds into scene, e=seconds before scene end
PAN=[(i,'s',.02,'pan',.5) for i in range(1,7)]
CUES={
'01':PAN+[(0,'s',.82,'snip',.9),(0,'s',1.18,'snip',.9),(0,'s',1.45,'down',.5),(0,'s',2.05,'pop',.6),(0,'s',2.2,'pop',.6),(0,'s',2.35,'pop',.6),
 (1,'f',.05,'popl',.7),(1,'f',.15,'up',.5),(1,'f',.4,'pop',.7),(1,'f',.52,'click',.6),(1,'f',.62,'click',.6),(1,'f',.72,'click',.6),(1,'f',.82,'click',.6),
 (2,'f',.12,'snip',.9),(2,'f',.22,'snip',.9),(2,'f',.32,'whoosh',.5),(2,'f',.72,'buzz',.5),(2,'f',.82,'ding',.6),
 (3,'f',.1,'up',.55),(3,'f',.76,'sparkle',.7),(3,'f',.84,'ding',.6),
 (4,'f',.15,'down',.45),(4,'f',.38,'whoosh',.5),(4,'f',.72,'sparkle',.7),
 (5,'f',.12,'pop',.7),(5,'f',.24,'pop',.7),(5,'f',.5,'chime',.55),
 (6,'s',2.05,'popl',.7),(6,'e',1.6,'confetti',.8)],
'02':PAN+[(0,'s',.15,'popl',.7),(0,'s',.75,'whoosh',.45),(0,'s',1.25,'pop',.8),
 (1,'f',.16,'buzz',.45),(1,'f',.5,'crack',.7),(1,'f',.7,'popl',.6),
 (2,'f',.3,'up',.5),(2,'f',.42,'whoosh',.5),(2,'f',.64,'pop',.8),
 (3,'f',.12,'pop',.6),(3,'f',.26,'pop',.6),(3,'f',.5,'pop',.7),(3,'f',.58,'pop',.7),(3,'f',.66,'pop',.7),(3,'f',.8,'ding',.6),
 (4,'f',.05,'popl',.7),(4,'f',.36,'chime',.5),
 (5,'f',.08,'whoosh',.55),(5,'f',.52,'sparkle',.6),(5,'f',.62,'sparkle',.6),(5,'f',.72,'sparkle',.5),
 (6,'s',2.05,'popl',.7),(6,'e',1.6,'confetti',.8)],
'03':PAN+[(0,'s',.8,'whoosh',.4),(0,'s',2.6,'pop',.6),
 (1,'s',.1,'ding',.45),(1,'f',.15,'sparkle',.55),(1,'f',.42,'pop',.6),(1,'f',.62,'whoosh',.35),
 (2,'s',.1,'ding',.45),(2,'f',.1,'whoosh',.45),(2,'f',.56,'click',.6),(2,'f',.82,'pop',.5),
 (3,'s',.1,'ding',.45),(3,'f',.1,'crack',.7),(3,'f',.25,'whoosh',.5),
 (4,'s',.1,'ding',.45),(4,'f',.2,'whoosh',.45),(4,'f',.45,'pop',.6),
 (5,'f',.1,'pop',.7),(5,'f',.32,'whoosh',.4),(5,'f',.45,'pop',.7),(5,'f',.8,'chime',.5),
 (6,'s',2.05,'popl',.7),(6,'e',1.6,'confetti',.8)]}
def mix(key,voice,durs,out,tail=.6):
    v=load(voice);T=sum(durs)+tail;N=int(T*SR)+1;vo=np.zeros(N);vo[:min(len(v),N)]=v[:N]
    vo=vo/(np.max(np.abs(vo))+1e-9)*.92
    # music with ducking under the voice
    sr,m=wavfile.read(A+'music.wav');m=m.astype(np.float64)/32768;m=np.tile(m,int(N/len(m))+1)[:N]
    win=int(.05*SR);rms=np.sqrt(np.convolve(vo**2,np.ones(win)/win,'same'));act=(rms>.02).astype(float)
    k=int(.25*SR);act=np.convolve(act,np.ones(k)/k,'same');g=.16-.09*np.clip(act*1.5,0,1)
    fade=np.ones(N);fi=int(.6*SR);fo=int(1.8*SR);fade[:fi]=np.linspace(0,1,fi);fade[-fo:]=np.linspace(1,0,fo)
    out_=vo+m*g*fade
    # sfx
    starts=np.cumsum([0]+durs[:-1]);Ds=durs[:-1]+[durs[-1]+tail]
    for sc,mode,val,name,gain in CUES[key]:
        t=starts[sc]+(val*Ds[sc] if mode=='f' else val if mode=='s' else Ds[sc]-val);p=int(t*SR)
        sr,s=wavfile.read(A+f'sfx_{name}.wav');s=s.astype(np.float64)/32768*gain*.55;e=min(len(s),N-p)
        if 0<=p<N:out_[p:p+e]+=s[:e]
    out_=np.tanh(out_*1.1)/np.tanh(1.1)*.95
    wavfile.write(out,SR,(out_*32767).astype(np.int16));return T
if __name__=='__main__':
    key,voice,js,out=sys.argv[1:5];d=json.load(open(js))['durs'];print(mix(key,voice,d,out))
