// C2-01 Caractère, phénotype, gène, allèle
function REEL(){
 hookScene('Tes yeux, ton groupe sanguin…','d\'où ça <span class="red">vient</span> ?','');
 stdScene(1,'Caractère','blue',['• se transmet de génération en génération','• <span class="blue">phénotype</span> = la forme qu\'il prend'],360);
 stdScene(2,'Groupe sanguin','red',['1 caractère → <span class="red">4 phénotypes</span>']);
 stdScene(3,'Le gène','green',['• une <span class="green">séquence de nucléotides</span>','• à un emplacement précis : le <span class="green">locus</span>']);
 stdScene(4,'Les allèles','orange',['• les <span class="orange">versions</span> d\'un même gène']);
 stdScene(5,'Allèle 1 ≠ allèle 2','violet',['même gène, <span class="violet">séquence différente</span>'],560);
 ctaScene('Enregistre<br>pour le bac 📌','caractère · phénotype','gène · allèle');
 initFX();
}
const IRIS=['#8d5a2b','#1971c2','#2f9e44','#495057'];
const eye=(x,y,s,c)=>`<g transform="translate(${x} ${y}) scale(${s})" filter="url(#sh)"><path d="M-150,0 Q0,-110 150,0 Q0,110 -150,0Z" fill="#fff" stroke="#1e1e1e" stroke-width="6"/><circle r="62" fill="${c}"/><circle r="28" fill="#1e1e1e"/><circle cx="18" cy="-18" r="11" fill="#fff"/></g>`;
const drop=(x,y,s,lab,q=1)=>q<=0?'':`<g ${scl(x,y,pop(q))}><g transform="translate(${x} ${y}) scale(${s})" filter="url(#sh)"><path d="M0,-90 C40,-30 70,10 70,40 A70,70 0 0 1 -70,40 C-70,10 -40,-30 0,-90Z" fill="#ffc9c9" stroke="${C.red}" stroke-width="6"/>${txt(0,72,lab,lab.length>1?46:60,C.red)}</g></g>`;
const FXF=[
 (t,D,done)=>{const T_=done?1e3:t;let s='';const ci=Math.floor((done?0:t*1.2))%4,f=(done?0:t*1.2)%1,c=f<.8?IRIS[ci]:IRIS[(ci+1)%4];
  s+=`<g ${scl(450,560,pop(sg(T_,.15,.6)))}>${eye(450,560,1.2,c)}</g>`;
  s+=drop(300,900,1,'A',sg(T_,.7,1))+drop(450,900,1,'B',sg(T_,.85,1.15))+drop(600,900,1,'O',sg(T_,1,1.3));
  if(!done&&t>1.6)s+=`<g ${scl(780,430,1+.08*Math.sin(t*6))}>${txt(780,460,'?',110,C.red,sg(t,1.6,1.9))}</g>`;return s},
 (t,D,done)=>{const T_=done?1e3:t,dd=done?1:D,[ox,oy]=O[1];let s='';const G=[[[450,330]],[[300,560],[600,560]],[[200,790],[400,790],[560,790],[720,790]]];
  G.forEach((row,g)=>row.forEach(([x,y],i)=>{const q=done?1:sg(T_,(.08+.2*g+.04*i)*dd,(.2+.2*g+.04*i)*dd);if(q<=0)return;
   s+=`<g ${scl(ox+x,oy+y,pop(q))}><circle cx="${ox+x}" cy="${oy+y}" r="66" fill="#ffe8cc" stroke="#d9a066" stroke-width="5" filter="url(#sh)"/><circle cx="${ox+x-22}" cy="${oy+y-8}" r="12" fill="${IRIS[1]}"/><circle cx="${ox+x+22}" cy="${oy+y-8}" r="12" fill="${IRIS[(g+i)%3==2?0:1]}"/><path d="M${ox+x-20},${oy+y+26} Q${ox+x},${oy+y+40} ${ox+x+20},${oy+y+26}" fill="none" stroke="#1e1e1e" stroke-width="4"/></g>`;
   if(g>0){const par=G[g-1][Math.min(G[g-1].length-1,Math.floor(i/2))];s+=L2(ox+par[0],oy+par[1]+70,ox+x,oy+y-70,'#adb5bd',3,q)}}));
  const l=done?1:sg(T_,.75*dd,.85*dd);s+=txt(ox+820,oy+340,'G1',34,'#868e96',l,'end')+txt(ox+820,oy+570,'G2',34,'#868e96',l,'end')+txt(ox+820,oy+800,'G3',34,'#868e96',l,'end');return s},
 (t,D,done)=>{const T_=done?1e3:t,dd=done?1:D,[ox,oy]=O[2];let s='';
  s+=chip2(ox+250,oy+250,400,90,'caractère : groupe sanguin','red',done?1:sg(T_,.05*dd,.2*dd),34);
  ['A','B','AB','O'].forEach((l,i)=>{const q=done?1:sg(T_,(.3+.12*i)*dd,(.42+.12*i)*dd);if(q>0)s+=arrT(ox+450,oy+345,ox+150+i*200,oy+500,Math.min(1,q*2),'#adb5bd',4)+drop(ox+150+i*200,oy+640,1,l,q)});
  const n=done?4:Math.round(4*sg(T_,.3*dd,.84*dd));s+=`<g ${scl(ox+450,oy+870,1+.15*Math.sin(PI*sg(T_,.82*dd,.92*dd)))}>${txt(ox+450,oy+890,n+' phénotypes',56,C.red,done?1:sg(T_,.3*dd,.4*dd))}</g>`;return s},
 (t,D,done)=>{const T_=done?1e3:t,dd=done?1:D,[ox,oy]=O[3];let s='';const q=pop(done?1:sg(T_,.04*dd,.18*dd));
  s+=`<g ${scl(ox+200,oy+560,q)}>${Xchr(ox+200,oy+560,90,190,C.violet,40)}</g>`;
  const b=done?1:sg(T_,.25*dd,.38*dd);if(b>0)s+=`<rect x="${ox+165}" y="${oy+400}" width="70" height="30" rx="6" fill="${C.green}" opacity="${b}"/>`+txt(ox+110,oy+420,'locus',32,C.green,b,'end');
  const z=done?1:eio(sg(T_,.38*dd,.55*dd));if(z>0)s+=`<path d="M${ox+235},${oy+400} L${ox+380},${oy+330} M${ox+235},${oy+430} L${ox+380},${oy+780}" stroke="${C.green}" stroke-width="3" stroke-dasharray="10 8" opacity="${z}"/><rect x="${ox+380}" y="${oy+330}" width="460" height="450" rx="24" fill="#ebfbee" stroke="${C.green}" stroke-width="5" opacity="${z}"/>`;
  s+=seqS(ox+420,oy+380,'ATG',done?1:sg(T_,.55*dd,.65*dd),110,20,60)+seqS(ox+420,oy+520,'GAG',done?1:sg(T_,.62*dd,.72*dd),110,20,60)+seqS(ox+420,oy+660,'CTA',done?1:sg(T_,.69*dd,.79*dd),110,20,60);return s},
 (t,D,done)=>{const T_=done?1e3:t,dd=done?1:D,[ox,oy]=O[4];let s='';
  [['allèle 1','red',300],['allèle 2','blue',700]].forEach(([l,c,y],i)=>{const q=done?1:sg(T_,(.1+.3*i)*dd,(.25+.3*i)*dd);if(q<=0)return;
   s+=`<g opacity="${q}">${Xchr(ox+200,oy+y,90,120,C[c],28)}<rect x="${ox+178}" y="${oy+y-110}" width="44" height="24" rx="5" fill="${C.green}"/></g>`+chip2(ox+400,oy+y-50,380,100,l,c,q,46)});
  const g=done?1:sg(T_,.7*dd,.82*dd);if(g>0)s+=`<path d="M${ox+830},${oy+250} Q${ox+880},${oy+500} ${ox+830},${oy+750}" fill="none" stroke="${C.orange}" stroke-width="6" opacity="${g}"/>`+txt(ox+850,oy+520,'1 gène',38,C.orange,g,'end');return s},
 (t,D,done)=>{const T_=done?1e3:t,dd=done?1:D,[ox,oy]=O[5];let s='';const a='ATGGAGCTA',b='ATGGTGCTA';
  s+=txt(ox+90,oy+420,'allèle 1',36,C.red,1,'start')+seqS(ox+90,oy+440,a,done?1:sg(T_,.05*dd,.3*dd),80,8,44);
  s+=txt(ox+90,oy+640,'allèle 2',36,C.blue,1,'start')+seqS(ox+90,oy+660,b,done?1:sg(T_,.3*dd,.55*dd),80,8,44);
  const h=done?1:sg(T_,.6*dd,.7*dd);if(h>0){const x=ox+90+4*88;s+=`<rect x="${x-10}" y="${oy+425}" width="100" height="345" rx="18" fill="none" stroke="${C.violet}" stroke-width="7" opacity="${h}"/>`;if(!done)s+=burst(x+40,oy+600,sg(T_,.7*dd,.85*dd),C.violet,12,90)}return s},
 endFX];
function OVERLAY(sc,t,D){let s='';if(sc>=1){const cur=sc<=2?0:sc==3?1:2;s+=tracker([['Caractère','blue'],['Gène','green'],['Allèles','orange']],cur,sc,t,1)}return s+VIG(Math.floor(t*30)%40)}
