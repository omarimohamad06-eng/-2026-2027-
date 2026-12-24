// ---- Med SVT 3D character layer (Pr. Omari) — rigid rig only: no redraw, no lip-sync, no face warp ----
// needs CH = {win:[[a,b,kind],...], beats:[...]}  (global seconds); kind: 'intro' | 'key' | 'outro'
SB.h=860;                                   // board ends at y 1190 so he never covers it
(function(){
 const S=0.5, X=10, Y=1225, HID=760;        // waist-up, bottom-left; hair top at y 1225 (face above the IG caption zone)
 const st=document.createElement('style');st.textContent=`
 #ch{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;pointer-events:none}
 #chf{position:absolute;left:0;top:0;width:1138px;height:2081px;transform-origin:0 0}
 #chs{position:absolute;inset:0;transform-origin:569px 2081px}
 #ch img,#chb{position:absolute;left:0;top:0;width:1138px;height:2081px}
 #chh{transform-origin:560px 448px}#chb{transform-origin:569px 2081px}#chn{transform-origin:948px 848px}`;
 document.head.appendChild(st);
 const d=document.createElement('div');d.id='ch';
 d.innerHTML=`<div id="chf"><div id="chs"><img id="chh" src="rig/head.png"><div id="chb"><img src="rig/wrist.png"><img id="chn" src="rig/hand.png"><img src="rig/body.png"></div></div></div>`;
 document.body.insertBefore(d,document.getElementById('fade'));
 const q=id=>document.getElementById(id),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sg_=(t,a,b)=>cl((t-a)/(b-a));
 const eo_=x=>1-Math.pow(1-x,3),eio_=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
 const bk=x=>{const c=.9,e=c+1;return 1+e*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
 function upd(g){
  // back-to-back moments (gap < 0.8 s) are joined: he stays on screen instead of leaving and coming back
  let wi=-1;for(let i=0;i<CH.win.length;i++){const v=CH.win[i],nx=CH.win[i+1];if(g>=v[0]-.01&&g<=(nx&&nx[0]-v[1]<.8?nx[0]:v[1])+.01){wi=i;break}}
  if(wi<0){d.style.display='none';return}d.style.display='block';
  const w=CH.win[wi],pv=CH.win[wi-1],nx=CH.win[wi+1],[a,b,kind]=w;
  const kin=(pv&&a-pv[1]<.8)?1:sg_(g,a,a+.55),kout=(kind=='outro'||(nx&&nx[0]-b<.8))?0:sg_(g,b-.42,b);
  const off=(1-bk(kin))*HID+eio_(kout)*HID;
  q('chf').style.transform=`translate(${X}px,${Y+off}px) scale(${S})`;
  let beat=0;for(const t0 of CH.beats){const x=(g-t0)/.42;if(x>0&&x<1)beat=Math.max(beat,Math.sin(Math.PI*x)*(1-x*.3))}
  beat*=cl(kin*1.4)*(1-kout);
  const inMove=(kin>0&&kin<1)?Math.sin(Math.PI*kin):0;
  q('chs').style.transform=`rotate(${.35*Math.sin(2*Math.PI*g/5.2)-1.2*inMove}deg)`;
  const sy=1+.006*(.5+.5*Math.sin(2*Math.PI*(g-.4)/3.4)),bounce=-8*beat,lift=(2081-448)*(sy-1);
  q('chb').style.transform=`translateY(${bounce}px) scaleY(${sy})`;
  // key points: palm turns up towards the board in the middle of the scene; head leans towards it
  const mid=kind=='key'?eio_(sg_(g,a+.9,a+1.5))*(1-eio_(sg_(g,b-1.2,b-.6))):0;
  const tilt=1.1*Math.sin(2*Math.PI*g/4.3)+2*mid+(kind=='outro'?1.2:0);
  const nod=2.5*Math.sin(2*Math.PI*g/2.9+1.1)+5*beat;
  q('chh').style.transform=`translateY(${-lift+bounce+nod}px) rotate(${tilt}deg)`;
  q('chn').style.transform=`rotate(${2.6*Math.sin(2*Math.PI*g/2.4+.6)+9*beat-11*mid-3}deg)`;
 }
 const _rc=window.render;window.render=function(sc,t,D,G,TOT,last){_rc(sc,t,D,G,TOT,last);upd(G+t)};
})();
