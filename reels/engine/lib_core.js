// ================= motion layer =================
const PI=Math.PI,bo=x=>{const c=1.9;x-=1;return 1+(c+1)*x*x*x+c*x*x};
const L2=(x1,y1,x2,y2,c,w,o=1,ex='')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}" stroke-linecap="round" opacity="${o}" ${ex}/>`;
const head=(x,y,a,c,w,s=24)=>L2(x,y,x-Math.cos(a+.45)*s,y-Math.sin(a+.45)*s,c,w)+L2(x,y,x-Math.cos(a-.45)*s,y-Math.sin(a-.45)*s,c,w);
const arr=(x1,y1,x2,y2,c,w,o=1)=>`<g opacity="${o}">${L2(x1,y1,x2,y2,c,w)+head(x2,y2,Math.atan2(y2-y1,x2-x1),c,w)}</g>`;
function burst(x,y,p,col=C.yellow,n=8,r=40){if(p<=0||p>=1)return'';let s='';for(let i=0;i<n;i++){const a=i/n*2*PI+.3,r0=r*.3+r*.5*eo(p),r1=r0+r*.45*(1-p);s+=L2(x+Math.cos(a)*r0,y+Math.sin(a)*r0,x+Math.cos(a)*r1,y+Math.sin(a)*r1,col,5,1-p*.6)}return s}
const CC=[C.red,C.blue,C.green,C.orange],CF=[F.red,F.blue,F.green,F.orange];
const CELLF='#fff4d6';
// chromosome geometry: arm length per chromosome, prophase scatter (relative to nucleus)
const ARM=[60,46,54,40],SCAT=[[-55,-45,30],[55,-40,-50],[-45,55,75],[55,50,12]],EQX=[-150,-50,50,150];
// one chromatid: apex (x,y), rotation ang (deg), arm a, bend (+ = arms trail downward in local frame)
function chd(x,y,ang,a,bend,col,w,o=1){const th=bend,ex=a*Math.cos(th),ey=a*Math.sin(th);
 return `<path d="M${-ex},${ey} Q${-ex*.4},0 0,0 Q${ex*.4},0 ${ex},${ey}" transform="translate(${x} ${y}) rotate(${ang})" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" opacity="${o}"/>`}
// joined chromosome (X): two sisters around centromere
function chromo(x,y,ang,a,col,w,sep=8,o=1,cen=true){return chd(x,y,ang,a,0,col,w,o).replace(/translate\(([^ ]+) ([^)]+)\)/,`translate(${x} ${y}) rotate(${ang}) translate(0 ${-sep}) rotate(0)`).replace(` rotate(${ang})"`,'"')
 .replace('M','M').replace(/Q([^ ]+),0 0,0 Q([^ ]+),0/,'Q$1,0 0,0 Q$2,0')+
 chd(0,0,0,a,0,col,w,o).replace(/translate\(0 0\) rotate\(0\)/,`translate(${x} ${y}) rotate(${ang}) translate(0 ${sep})`)+
 (cen?`<circle cx="${x}" cy="${y}" r="${w*.62}" fill="#1e1e1e" opacity="${o}"/>`:'')}
function Xchr(x,y,ang,a,col,w,o=1,sep){sep=sep||w*.55;const t1=`translate(${x} ${y}) rotate(${ang})`;
 const sis=sy=>`<path d="M${-a},${sy*1.9} Q${-a*.4},${sy*.2} 0,${sy*.15} Q${a*.4},${sy*.2} ${a},${sy*1.9}" transform="${t1} translate(0 ${sy})" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
 return `<g opacity="${o}">${sis(-sep)}${sis(sep)}<circle cx="${x}" cy="${y}" r="${Math.max(4,w*.6)}" fill="#1e1e1e"/></g>`}
function squig(cx,cy,r,ph,o,w=4){if(o<=0)return'';let s='';for(let k=0;k<4;k++){const by=-r*.55+k*r*.37;let d='';const hw=Math.sqrt(Math.max(0,r*r-by*by))*.78;
  for(let x=-hw;x<=hw;x+=6){const y=by+r*.12*Math.sin(x*.07+ph+k*1.7);d+=(x==-hw?'M':'L')+(cx+x).toFixed(1)+','+(cy+y).toFixed(1)}s+=`<path d="${d}" fill="none" stroke="${CC[k]}" stroke-width="${w}" stroke-linecap="round" opacity="${o}"/>`}return s}
function aster(x,y,s=1,o=1){if(s<=0)return'';let r='';for(let i=0;i<10;i++){const a=i/10*2*PI;r+=L2(x+Math.cos(a)*8*s,y+Math.sin(a)*8*s,x+Math.cos(a)*30*s,y+Math.sin(a)*30*s,'#1e1e1e',3,o)}return r+`<circle cx="${x}" cy="${y}" r="${6*s}" fill="#1e1e1e" opacity="${o}"/>`}
function spindle(cx,y1,y2,o,n=7,sp=62){if(o<=0)return'';let s='';const cy=(y1+y2)/2;for(let k=-(n-1)/2;k<=(n-1)/2;k++)s+=`<path d="M${cx},${y1} Q${cx+k*sp*1.6},${cy} ${cx},${y2}" fill="none" stroke="#adb5bd" stroke-width="3" opacity="${o}"/>`;return s}
const cell=(cx,cy,rx,ry=rx)=>`<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${CELLF}" stroke="#1e1e1e" stroke-width="6" filter="url(#sh)"/>`;
const goo=circ=>`<g filter="url(#gooO)">${circ.map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r+8}" fill="#1e1e1e"/>`).join('')}</g><g filter="url(#gooF)">${circ.map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${CELLF}"/>`).join('')}</g>`;
const nuc=(x,y,r,o=1,dash=0)=>r<=0?'':`<circle cx="${x}" cy="${y}" r="${r}" fill="${F.violet}" fill-opacity="${.55*o}" stroke="${C.violet}" stroke-width="5" opacity="${o}" ${dash?`stroke-dasharray="${18-dash*14} ${dash*30}"`:''}/>`;
let FXG=[];
function initFX(){const d=document.createElementNS(NS,'defs');
 d.innerHTML=`<filter id="sh" x="-20%" y="-20%" width="150%" height="160%"><feDropShadow dx="3" dy="6" stdDeviation="2" flood-color="#000" flood-opacity=".16"/></filter>
 <filter id="gl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <filter id="gooO" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="13"/><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 36 -16"/><feDropShadow dx="3" dy="6" stdDeviation="2" flood-color="#000" flood-opacity=".16"/></filter>
 <filter id="gooF" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="13"/><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 36 -16"/></filter>
 <linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>`;
 S.appendChild(d);for(let i=0;i<FXF.length;i++){const g=document.createElementNS(NS,'g');S.appendChild(g);FXG.push(g)}}
function shineOn(x,y,w,h,p,id){if(p<=0||p>=1)return'';const sx=lerp(x-200,x+w+60,p);return `<clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="18"/></clipPath><rect clip-path="url(#${id})" x="${sx}" y="${y-20}" width="150" height="${h+40}" fill="url(#shine)"/>`}

const BC={A:'red',T:'yellow',C:'blue',G:'green'},CP={A:'T',T:'A',C:'G',G:'C'},NB=b=>(b=='G'||b=='C')?3:2;
const tile=(x,y,b,w,h,fs,ex='')=>`<g ${ex}><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${Math.min(w,h)*.2}" fill="${F[BC[b]]}" stroke="${C[BC[b]]}" stroke-width="4" filter="url(#sh)"/><text x="${x+w/2}" y="${y+h/2+fs*.35}" font-family="Virgil" font-size="${fs}" text-anchor="middle" fill="${C[BC[b]]}">${b}</text></g>`;
const pop=p=>p<=0?0:Math.min(1.1,bo(Math.min(1,p)));
const scl=(x,y,s)=>`transform="translate(${x} ${y}) scale(${s}) translate(${-x} ${-y})"`;
const txt=(x,y,s,fs,col,o=1,a='middle')=>`<text x="${x}" y="${y}" font-family="Virgil" font-size="${fs}" text-anchor="${a}" fill="${col}" opacity="${o}">${s}</text>`;
const drawP=(d,col,w,p,ex='')=>p<=0?'':`<path d="${d}" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="${1-p}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${ex}/>`;
const polyPts=(cx,cy,R,n,a0)=>Array.from({length:n},(_,i)=>{const a=(a0+360*i/n)*PI/180;return [cx+R*Math.cos(a),cy+R*Math.sin(a)]});
const dOf=(pts,close=true)=>'M'+pts.map(p=>p.map(v=>v.toFixed(1)).join(',')).join(' L')+(close?' Z':'');
const dash=(x1,x2,y,o=1,col='#868e96',w=4)=>L2(x1,y,x2,y,col,w,o,'stroke-dasharray="9 8"');
const _setP=setP;setP=function(e,p){_setP(e,p);if(e._k=='f'&&e.tagName=='path'){e.style.transformBox='fill-box';e.style.transformOrigin='center';e.style.transform=`scale(${p>=1?1:Math.max(0,bo(p))})`;e.setAttribute('filter','url(#sh)')}};
let ZX=1;const _setCam=setCam;setCam=function([x,y,w,h]){const cx=x+w/2,cy=y+h/2;_setCam([cx-w/2/ZX,cy-h/2/ZX,w/ZX,h/ZX])};
const _render=window.render;
window.render=function(sc,t,D,G,TOT,last){
 const kf=Array.isArray(WB.cams[sc][0]);ZX=kf?1:1+.04*Math.sin(PI*sg(t,0,D));
 _render(sc,t,D,G,TOT,last);
 WORLD.style.filter=(!kf&&sc>0&&t<.7)?`blur(${(3.2*Math.sin(PI*t/.7)).toFixed(2)}px)`:'none';
 FXG.forEach((g,i)=>{g.innerHTML=i>sc?'':FXF[i](i==sc?t:1000,i==sc?D:1,i<sc)});
};
