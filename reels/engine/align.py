import subprocess,re,sys,itertools,json
def sil(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=noise=-35dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    return list(zip(st,en))
def dur(f):return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def align(f,lines):
    S=sil(f);T=dur(f);s0=S[0][1] if S and S[0][0]<.05 else 0;e0=S[-1][0] if S and S[-1][1]>T-.05 else T
    cand=[(a+b)/2 for a,b in S if a>s0+.3 and b<e0-.3];w=[len(l) for l in lines];n=len(lines);tot=sum(w)
    exp=[s0+(e0-s0)*sum(w[:i+1])/tot for i in range(n-1)]
    # DP: pick n-1 increasing candidates minimizing squared error to expected cumulative times
    import math;best={}
    def rec(i,j):
        if i==n-1:return (0,[])
        if (i,j) in best:return best[(i,j)]
        r=(math.inf,[])
        for k in range(j,len(cand)-(n-2-i)):
            c,p=rec(i+1,k+1);c+=(cand[k]-exp[i])**2
            if c<r[0]:r=(c,[cand[k]]+p)
        best[(i,j)]=r;return r
    c,b=rec(0,0);bounds=[0]+b+[T];return [bounds[i+1]-bounds[i] for i in range(n)],b,exp,T
if __name__=='__main__':
    f,txt=sys.argv[1],sys.argv[2];L=[l.strip() for l in open(txt,encoding='utf-8') if l.strip()]
    d,b,e,T=align(f,L);print(json.dumps({'durs':[round(x,3) for x in d],'bounds':[round(x,2) for x in b],'expected':[round(x,2) for x in e],'total':T}))
