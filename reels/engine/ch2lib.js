// ---- Chapitre 2 shared drawing kit ----
function anchor(x,y,w,h){el('rect',{x,y,width:w,height:h,fill:'none',stroke:'none'})}
function hl(x,y,w,s=40){const e=stroke(lineD(x,y,x+w,y+3,2),'#ffe066',s);e.setAttribute('opacity',.8);e.setAttribute('stroke-linecap','butt')}
const O=[[0,0],[1000,0],[0,1400],[1000,1400],[0,2800],[1000,2800]];
function stdScene(k,title,col,bullets,tw){const [ox,oy]=O[k];
 scene([ox,oy,900,1270],()=>{A(()=>hl(ox+55,oy+118,tw||title.replace(/<[^>]+>/g,'').length*34,44));A(()=>T(ox+60,oy+40,title,{s:84,c:col?C[col]:C.k}));
  A(()=>anchor(ox+60,oy+220,800,700));bullets.forEach((b,i)=>A(()=>T(ox+60,oy+960+i*66,b,{s:40,w:820})))})}
function hookScene(l1,l2,foot,drawAt=2.4){scene([0,0,900,1270],()=>{A(()=>{T(60,40,l1,{s:56,w:820});T(60,130,l2,{s:56,w:820})},{now:true});A(()=>anchor(80,330,740,780));if(foot)A(()=>T(60,1150,foot,{w:780,a:'center',s:56,c:C.blue}))},{drawAt})}
function ctaScene(big,l2,l3){scene([[.8,[0,0,1900,5600]],[1.4,[0,0,1900,5600]],[2.0,[500,4300,900,1270]]],()=>{
 A(()=>{const L=document.createElement('img');L.src='logo_black.png';Object.assign(L.style,{position:'absolute',left:'880px',top:'4370px',height:'110px'});TX.appendChild(L);ORDER.push(L)});
 A(()=>box(560,4560,780,230,'yellow',big,64));A(()=>T(560,4860,l2,{w:780,a:'center',s:50}));if(l3)A(()=>T(560,4945,l3,{w:780,a:'center',s:50,c:C.blue}))},{drawAt:2.0})}
const BCOL={A:'red',T:'yellow',U:'pink',C:'blue',G:'green'};
const tl=(x,y,b,w=70,fs=44,o=1,ex='')=>`<g opacity="${o}" ${ex}><rect x="${x}" y="${y}" width="${w}" height="${w}" rx="14" fill="${F[BCOL[b]]}" stroke="${C[BCOL[b]]}" stroke-width="4" filter="url(#sh)"/><text x="${x+w/2}" y="${y+w/2+fs*.36}" font-family="Virgil" font-size="${fs}" text-anchor="middle" fill="${C[BCOL[b]]}">${b}</text></g>`;
function seqS(x,y,s,q=1,w=70,gap=6,fs=44){let o='';const n=s.replace(/ /g,'').length;let k=0;[...s].forEach((b,i)=>{if(b===' ')return;const qq=Math.max(0,Math.min(1,q*n-k));k++;if(qq>0){const cx=x+i*(w+gap)+w/2;o+=`<g ${scl(cx,y+w/2,pop(qq))}>${tl(x+i*(w+gap),y,b,w,fs)}</g>`}});return o}
const aa=(x,y,lab,col='violet',r=46,q=1)=>q<=0?'':`<g ${scl(x,y,pop(q))}><circle cx="${x}" cy="${y}" r="${r}" fill="${F[col]}" stroke="${C[col]}" stroke-width="5" filter="url(#sh)"/>${txt(x,y+r*.3,lab,r*.6,C[col])}</g>`;
const ribo=(x,y,s=1,o=1)=>`<g transform="translate(${x} ${y}) scale(${s})" opacity="${o}" filter="url(#sh)"><ellipse cx="0" cy="-62" rx="130" ry="82" fill="#e5dbff" stroke="${C.violet}" stroke-width="5"/><ellipse cx="0" cy="40" rx="118" ry="44" fill="#d0bfff" stroke="${C.violet}" stroke-width="5"/></g>`;
const smallSU=(x,y,o=1)=>`<ellipse cx="${x}" cy="${y+40}" rx="118" ry="44" fill="#d0bfff" stroke="${C.violet}" stroke-width="5" opacity="${o}" filter="url(#sh)"/>`;
const bigSU=(x,y,o=1)=>`<ellipse cx="${x}" cy="${y-62}" rx="130" ry="82" fill="#e5dbff" stroke="${C.violet}" stroke-width="5" opacity="${o}" filter="url(#sh)"/>`;
function trna(x,y,anti,aaLab,o=1,aaCol='violet'){if(o<=0)return'';return `<g opacity="${o}"><path d="M${x-12},${y-175} L${x-12},${y-95} M${x+12},${y-175} L${x+12},${y-95}" stroke="${C.orange}" stroke-width="7" stroke-linecap="round"/>
 <circle cx="${x-50}" cy="${y-80}" r="26" fill="${F.orange}" stroke="${C.orange}" stroke-width="5"/><circle cx="${x+50}" cy="${y-80}" r="26" fill="${F.orange}" stroke="${C.orange}" stroke-width="5"/>
 <path d="M${x-36},${y-70} L${x-36},${y-18} L${x+36},${y-18} L${x+36},${y-70} Z" fill="${F.orange}" stroke="${C.orange}" stroke-width="5"/>${txt(x,y+2,anti,30,C.orange)}${aa(x,y-215,aaLab,aaCol,40)}</g>`}
const mrna=(x,y,s,q=1,w=56)=>`<line x1="${x-20}" y1="${y+w+8}" x2="${x+s.replace(/ /g,'').length*(w+4)+(s.split(' ').length-1)*(w+4)+20}" y2="${y+w+8}" stroke="${C.pink}" stroke-width="7" stroke-linecap="round" opacity="${q>0?1:0}"/>`+seqS(x,y,s,q,w,4,34);
const dish=(x,y,r,fill='#fff9db',lab='')=>`<ellipse cx="${x}" cy="${y+10}" rx="${r}" ry="${r*.45}" fill="#ced4da" filter="url(#sh)"/><ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r*.45}" fill="#e9ecef" stroke="#495057" stroke-width="5"/><ellipse cx="${x}" cy="${y-4}" rx="${r*.9}" ry="${r*.37}" fill="${fill}"/>${lab?txt(x,y+r*.45+50,lab,34,'#495057'):''}`;
const colony=(x,y,r,col='#f08c00',o=1)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${col}" opacity="${o}"/>`;
const arrT=(x1,y1,x2,y2,q,col='#1e1e1e',w=6)=>q<=0?'':arr(x1,y1,lerp(x1,x2,q),lerp(y1,y2,q),col,w);
const chip2=(x,y,w,h,lab,col,q=1,fs=40)=>q<=0?'':`<g ${scl(x+w/2,y+h/2,pop(q))}><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${h/2}" fill="${F[col]}" stroke="${C[col]}" stroke-width="5" filter="url(#sh)"/>${txt(x+w/2,y+h/2+fs*.35,lab,fs,C[col])}</g>`;
const cardB=(x,y,w,h,col,inner,q=1)=>q<=0?'':`<g ${scl(x+w/2,y+h/2,pop(q))}><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="24" fill="#fff" stroke="${C[col]}" stroke-width="5" filter="url(#sh)"/>${inner}</g>`;
function endFX(t,D,done){if(done)return'';return shineOn(560,4560,780,230,sg(t,D-1.7,D-1.0),'cpE')+confetti(950,4675,t-(D-1.6))}
// triplets laid out in columns: x0, spacing per triplet
function trip(x0,y,codons,q,w=44,sp=160,fs=28){let s='';const n=codons.length;codons.forEach((c,i)=>{const qq=Math.max(0,Math.min(1,q*n-i));if(qq<=0)return;[...c].forEach((b,j)=>{const x=x0+i*sp+j*(w+4);s+=`<g ${scl(x+w/2,y+w/2,pop(qq))}>${tl(x,y,b,w,fs)}</g>`})});return s}
const strand=(x1,x2,y,col,w=8,o=1)=>L2(x1,y,x2,y,col,w,o);
const polym=(x,y,s=1,o=1,col='green')=>`<g transform="translate(${x} ${y}) scale(${s})" opacity="${o}" filter="url(#sh)"><ellipse rx="110" ry="80" fill="${F[col]}" stroke="${C[col]}" stroke-width="5" opacity=".92"/></g>`;
