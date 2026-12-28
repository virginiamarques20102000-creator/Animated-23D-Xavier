// ---------- cabeça (traço do Caio: íris com raios, nariz, lábios, luz quente de um lado e fria do outro)
const FORMA={oval:[[0,120],[42,106],[82,58],[101,-6],[98,-70],[62,-118],[0,-134]],fino:[[0,126],[32,110],[76,56],[98,-4],[97,-70],[62,-118],[0,-134]],redondo:[[0,114],[52,104],[95,58],[107,-4],[100,-72],[62,-116],[0,-130]],quadrado:[[0,124],[46,117],[84,66],[101,-4],[98,-70],[62,-118],[0,-134]],caio:[[0,130],[34,117],[74,62],[94,0],[98,-66],[62,-118],[0,-134]]};
function cabeca(g,P,e,T,S){
  const u=cl(S.vira||0,-1,1),pe=P.pele,sp=som(pe,.34),fx=x=>100*sin(Math.asin(cl(x/104,-1,1))+u*.52),seed=P.sem||1,fem=P.fem,cai=P.caio;
  const F=FORMA[P.rosto||'oval'],R=F.map(p=>[p[0]+u*(p[1]>40?15:3),p[1]]),L=F.slice(1,-1).reverse().map(p=>[-p[0]+u*(p[1]>40?15:3),p[1]]),est=CAB[P.estilo]||CAB.curto,b=(S.bal||0);
  for(const s of[-1,1]){if(s*u>.75)continue;const x=s*(cai?94:98)-u*9;
    if(P.redonda){pinta(g,[spl([[x-s*8,-16],[x+s*14,-26],[x+s*31,-12],[x+s*33,16],[x+s*22,42],[x+s*4,54],[x-s*8,44]])],pe,{lw:6.5,d:.7});cheio(g,spl([[x+s*4,-6],[x+s*16,-10],[x+s*22,8],[x+s*15,30],[x+s*5,38]]),som(pe,.42))}
    else{pinta(g,[spl([[x-s*8,-22],[x+s*18,-30],[x+s*42,-56,1],[x+s*33,-6],[x+s*17,26],[x-s*6,34]])],pe,{lw:6,d:.6});cheio(g,spl([[x+s*6,-14],[x+s*17,-20],[x+s*31,-40,1],[x+s*23,-5],[x+s*12,14]]),som(pe,.4))}
    if(P.brinco)pinta(g,[eli(x+s*13,40,6,8)],P.brinco,{lw:3,d:.2})}
  // rosto: contorno, luz fria, luz quente, pele em degradê, plano de sombra
  const face=cam([spl([...R,...L])]);g.lineJoin='round';g.strokeStyle=TI;g.lineWidth=14;g.stroke(face);g.save();g.clip(face);
  g.fillStyle=mix(pe,'#a9c6ff',.72);g.fill(face);g.save();g.translate(-8,-2);g.clip(face);g.translate(-1,0);g.fillStyle=mix(pe,'#ffe2b8',.55);g.fill(face);g.translate(10,2);
  const G0=g.createRadialGradient(-26,18,20,0,10,170);G0.addColorStop(0,luz(pe,.16));G0.addColorStop(.55,pe);G0.addColorStop(1,som(pe,.22));g.fillStyle=G0;g.fill(face);g.restore();
  g.save();g.translate(-8,-2);g.clip(face);g.fillStyle=al(sp,.62);g.fill(cam([[[fx(40),-140],[fx(56),-52],[fx(82),30],[fx(70),92],[110,130],[130,-140]]]));
  const G=g.createLinearGradient(0,-130,0,-6);G.addColorStop(0,al(sp,.95));G.addColorStop(1,al(sp,0));g.fillStyle=G;g.fillRect(-140,-140,280,140);
  const Gq=g.createLinearGradient(0,84,0,132);Gq.addColorStop(0,al(sp,0));Gq.addColorStop(1,al(sp,.7));g.fillStyle=Gq;g.fillRect(-140,84,280,60);g.restore();
  for(const s of[-1,1]){const x=fx(s*60),q=g.createRadialGradient(x,48,2,x,48,36);q.addColorStop(0,`rgba(255,64,90,${cl(.10+.50*e.bl)})`);q.addColorStop(1,'rgba(255,64,90,0)');g.fillStyle=q;g.fillRect(x-42,8,84,84);if(e.bl>.7)for(let i=-1;i<2;i++)linha(g,[[x+i*11-3,54],[x+i*11+3,42]],3,`rgba(215,30,70,${cl(e.bl-.6)*.75})`,false);
    // olheira
    const o=g.createRadialGradient(fx(s*44),16,8,fx(s*44),16,42);o.addColorStop(0,al(som(pe,.55),fem?.22:.42));o.addColorStop(1,al(som(pe,.55),0));g.fillStyle=o;g.fillRect(fx(s*44)-44,-30,88,90)}
  // testa franzida e sulcos do sorriso
  const fr_=cl((e.bi-9)/14);if(fr_>0&&!fem)for(const y of[-66,-56])linha(g,spl([[fx(-40),y+4],[fx(-14),y-3-e.bi*.15],[fx(12),y-3-e.bi*.15],[fx(38),y+4]],false,5),3,al(som(pe,.6),.75*fr_),false);
  if(e.bi<-9)for(const s of[-1,1])linha(g,[[fx(s*6),-32],[fx(s*9),-46]],3.4,al(som(pe,.65),.8),false);
  const sul=cl(.30+abs(e.sm)*.6)*(fem?.30:.85);for(const s of[-1,1])cheio(g,spl([[fx(s*21),46],[fx(s*37),62],[fx(s*43),84-e.sm*4],[fx(s*40),94-e.sm*4,1],[fx(s*39),82],[fx(s*33),66]]),al(som(pe,.55),sul));
  if(P.sardas)for(const[x,y]of[[-62,40],[-50,48],[-40,38],[40,38],[50,48],[62,40]])cheio(g,eli(fx(x),y,3,3,8),al('#8a3a1a',.6));
  g.restore();
  // olhos
  const pis=((T*1.0+seed*1.37)%(2.6+(seed%3)*.5)),pc=pis<.13?abs(pis-.065)/.065:1,sac=k=>{const q=floor(T*1.6+seed+k*.3);return(rnd(q*13+seed*7+k)()-.5)};
  const lx=cl(e.lx+(S.ox||0)+sac(1)*.16,-1,1),ly=cl(e.ly+(S.oy||0)+sac(2)*.10,-1,1);
  for(const s of[-1,1]){const cx=fx(s*44),kx=sqrt(max(.2,1-((s*44/104+u*.52)**2)*.75)),OG=P.olhoG||29,rx=OG*1.06*kx,ry=OG*1.02,cy=4,op=cl(e.lid*pc,0,1.4),lw_=e.low*.6+(1-pc)*.4,sl=(e.bi<0?-e.bi*.55:-e.bi*.22)*s;
    const up=k=>cy+mx(ry*.55,-ry*.98,min(1.18,op)*.90)*Math.pow(max(0,1-Math.pow(abs(k+s*.12*0),2.3)),.62)+(-sl*.5)*k*-.8-s*k*2.2,lo=k=>cy+ry*.82*(1-lw_*.85)*Math.pow(max(0,1-k*k),.72)-s*k*2.2,K=Array.from({length:17},(_,i)=>-1+i/8);
    const U=K.map(k=>[cx+k*rx,min(up(k),lo(k))]),D=K.map(k=>[cx+k*rx,lo(k)]);
    if(op>.12){const poly=[...U,...D.slice().reverse()],p=cam([poly]);const Gb=g.createLinearGradient(0,cy-ry,0,cy+ry);Gb.addColorStop(0,'#cfd3ee');Gb.addColorStop(.42,'#ffffff');Gb.addColorStop(1,'#fdeee9');g.fillStyle=Gb;g.fill(p);g.save();g.clip(p);
      if(P.veias)for(const q of[-1,1])for(let i=-2;i<3;i++){const y=cy+i*8+3;linha(g,[[cx+q*rx*1.02,y],[cx+q*rx*.78,y+i*1.2+2],[cx+q*rx*.60,y+i*.4-1]],1.5,'rgba(225,60,80,.55)')}
      const ix=cx+lx*rx*.44,iy=cy+ly*ry*.42+1,ir=18.2*(fem?1.08:1)*min(1.05,kx+.12);
      cheio(g,eli(ix,iy,ir+2.6,ir+2.6),'#130a1a');const q=g.createRadialGradient(ix,iy+5,2,ix,iy,ir);q.addColorStop(0,luz(P.olho,.62));q.addColorStop(.5,luz(P.olho,.14));q.addColorStop(1,som(P.olho,.72));g.fillStyle=q;g.fill(cam([eli(ix,iy,ir,ir)]));
      g.strokeStyle=al(luz(P.olho,.75),.75);g.lineWidth=1.5;g.beginPath();for(let i=0;i<16;i++){const a=i*PI/8+.2;g.moveTo(ix+ir*.42*cos(a),iy+ir*.42*sin(a));g.lineTo(ix+ir*(.78+.1*(i%2))*cos(a),iy+ir*(.78+.1*(i%2))*sin(a))}g.stroke();
      cheio(g,eli(ix,iy,7.8*e.pu,(P.gato?11:7.8)*e.pu),'#0c0612');cheio(g,eli(ix-6.2,iy-7.2,5.6,5.2,14),'#ffffff');cheio(g,eli(ix+6.5,iy+7,2.8,2.8,10),'rgba(255,255,255,.85)');
      if(S.brilhoOlho){cheio(g,eli(ix+4,iy-9,3,3,8),'#fff');cheio(g,eli(ix-9,iy+5,2.4,2.4,8),'#fff')}
      g.fillStyle='rgba(50,24,90,.34)';g.fill(cam([[...U,...U.slice().reverse().map(q=>[q[0],q[1]+10])]]));g.restore();linha(g,D.slice(2,-2),2.8,al('#b0405a',.75),false);
      if(S.lagrima>0){const q=cam([spl([[cx+s*8,cy+ry*.7,1],[cx+s*14,cy+ry*.7+14*S.lagrima+6],[cx+s*8,cy+ry*.7+26*S.lagrima+6],[cx+s*2,cy+ry*.7+14*S.lagrima+6]])]);g.fillStyle='rgba(170,225,255,.92)';g.fill(q)}}
    const pal=[...U.map(q=>[q[0],q[1]-(fem?4.4:3.6)]),...U.slice().reverse().map((q,i)=>[q[0],q[1]+(i<2||i>14?1:2.4)])];cheio(g,pal,TI);const ex=s>0?U[16]:U[0];linha(g,[[ex[0]-s*2,ex[1]-1],[ex[0]+s*3,ex[1]+3]],5,TI,false);
    if(op<1.1&&op>.12)linha(g,U.slice(2,-2).map(q=>[q[0],q[1]-10.5]),2.8,al(som(pe,.62),.9),false);
    if(fem){for(const[i,l]of[[0,18],[1,15],[2,12],[3,9]]){const q=s>0?U[16-i*2]:U[i*2];linha(g,[[q[0],q[1]-1],[q[0]+s*l*.6,q[1]-l*.62],[q[0]+s*l*.95,q[1]-l*.85-i*2]],4.4-i*.6,TI)}
      if(P.sombra&&op<1.25){const Gs=g.createLinearGradient(0,U[8][1]-20,0,U[8][1]);Gs.addColorStop(0,al(P.sombra,0));Gs.addColorStop(1,al(P.sombra,.62));g.fillStyle=Gs;g.fill(cam([[...U.map(q=>[q[0],q[1]-3]),...U.slice().reverse().map(q=>[q[0]+s*3,q[1]-20])]]))}}}
  // nariz
  const n0=fx(2)+u*7,nl=u>.25?1:-1,sn=al(som(pe,.55),fem?.38:.62);
  if(fem){cheio(g,[[n0+3,6],[n0+10+u*4,34],[n0+13+u*3,42],[n0+2,46]],sn);linha(g,[[n0+nl*9,36],[n0+nl*12,42],[n0+nl*7,46]],3.4,som(pe,.75));for(const s of[-1,1])cheio(g,eli(n0+s*5.5+u*2,46,3.4,2.1,10),som(pe,.85))}
  else{const w=cai?1:.88,lf=nl;cheio(g,[[n0-lf*2,0],[n0-lf*8,18],[n0-lf*21*w,42],[n0-lf*18*w,52],[n0-lf*1,55],[n0-lf*4,30]],sn);
    linha(g,[[n0+lf*4,-2],[n0+lf*5,20],[n0+lf*17*w,42],[n0+lf*17*w,51],[n0+lf*10*w,56]],4.6,TI);linha(g,[[n0-lf*21*w,38],[n0-lf*21*w,48],[n0-lf*13*w,54]],4,TI);linha(g,[[n0-6,59],[n0,60.5],[n0+7,59]],3.4,TI);
    for(const s of[-1,1])cheio(g,eli(n0+s*8.5*w,53.5,5.2,3.6,12,s*.3),'#1a0a14');cheio(g,eli(n0+lf*1-3,43,5,3.4,10),al('#ffffff',.22))}
  // boca com lábios
  const fa=S.fala||{ab:0,lg:0},ab=cl(max(e.op*(1-min(1,fa.ab*3)*.75),fa.ab*.95),0,1.1),wi=e.wi*.8+fa.lg*.32*min(1,fa.ab*4),mcx=fx(0)+u*7+e.sk*5,mcy=81+ab*1.5,hw=30*(1+wi*.55),cu=e.sm*12+ruido(T*1.1,seed+9)*.8,cL=cu*(e.sk<0?1-e.sk*.5:1-e.sk*.55),cR=cu*(e.sk>0?1+e.sk*.6:1+e.sk*.4);
  const A=[mcx-hw*(1-u*.10),mcy-cL*.8],B=[mcx+hw*(1+u*.10),mcy-cR*.8],X=q=>mx(A[0],B[0],q),mt=mcy+cu*.30-ab*7,mb=mcy+cu*.35+ab*32+(ab>.03?2:0),lab=P.batom||mix(pe,cai?'#d8503c':'#b8423f',fem?.6:.44),li=1-min(.35,abs(e.wi)*.3),ls=(fem?8.5:7.5)*li,lb=(fem?11.5:10)*li;
  const Up=spl([A,[X(.28),mx(A[1],mt,.85)],[X(.5),mt+1],[X(.72),mx(B[1],mt,.85)],B],false,5),Dn=spl([B,[X(.8),mx(B[1],mb,.80)],[X(.5),mb],[X(.2),mx(A[1],mb,.80)],A],false,5);
  const Lu=spl([[A[0]-3,A[1],1],[X(.22),mx(A[1],mt,.7)-ls*.62],[X(.40),mt-ls],[X(.5),mt-ls*.62],[X(.60),mt-ls],[X(.78),mx(B[1],mt,.7)-ls*.62],[B[0]+3,B[1],1]],false,5),Ld=spl([[B[0]+3,B[1],1],[X(.76),mx(B[1],mb,.8)+lb*.72],[X(.5),mb+lb],[X(.24),mx(A[1],mb,.8)+lb*.72],[A[0]-3,A[1],1]],false,5);
  const lp=cam([[...Lu,...Ld]]);g.strokeStyle=TI;g.lineWidth=fem?5.5:6.5;g.stroke(lp);const Gl=g.createLinearGradient(0,mt-ls,0,mb+lb);Gl.addColorStop(0,som(lab,.32));Gl.addColorStop(.45,lab);Gl.addColorStop(1,luz(lab,.18));g.fillStyle=Gl;g.fill(lp);
  g.save();g.clip(lp);cheio(g,eli(X(.44),mb+lb*.52,hw*.30,2.3,12),'rgba(255,255,255,.42)');g.restore();
  if(ab>.05){const poly=[...Up,...Dn],mp=cam([poly]);g.strokeStyle=TI;g.lineWidth=3.4;g.stroke(mp);g.save();g.clip(mp);const Gm=g.createLinearGradient(0,mt,0,mb);Gm.addColorStop(0,'#2a0616');Gm.addColorStop(1,'#6a1430');g.fillStyle=Gm;g.fillRect(mcx-80,mt-20,160,100);cheio(g,eli(mcx,mb+4,hw*.62,ab*17+4),'#e0526e');cheio(g,eli(mcx-4,mb-1,hw*.25,ab*4+1),'rgba(255,190,200,.6)');const dh=5+min(8,ab*15);g.fillStyle='#fdfbff';g.beginPath();Up.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));Up.slice().reverse().forEach(q=>g.lineTo(q[0],q[1]+dh));g.fill();
    g.strokeStyle='rgba(120,90,150,.35)';g.lineWidth=1.3;g.beginPath();for(let i=-3;i<4;i++){g.moveTo(mcx+i*hw*.24,mt-6);g.lineTo(mcx+i*hw*.24,mt+dh+1)}g.stroke();if(P.presas!==0)for(const s of[-1,1]){const x=mcx+s*hw*.46,y=mt+dh-1;g.fillStyle='#fdfbff';g.beginPath();g.moveTo(x-6,y-3);g.lineTo(x+6,y-3);g.lineTo(x+s*1,y+10+3*ab);g.fill()}if(ab>.55&&e.wi>.2){g.fillStyle='#e9e4f6';g.fillRect(mcx-hw*.5,mb-6,hw,9)}g.restore()}
  else{const M=spl([A,[X(.30),mx(A[1],mcy+cu*.42,.8)+1],[X(.5),mcy+cu*.42],[X(.70),mx(B[1],mcy+cu*.42,.8)+1],B],false,6);linha(g,M,4.4,TI,false);if(e.sm>.4)for(const[q,s]of[[A,-1],[B,1]])linha(g,[[q[0]+s*2,q[1]-5],[q[0]+s*5,q[1]+4]],3.4,TI,false);
    const f_=S.presa||e.fg;if(f_>.3)for(const s of[-1,1]){const x=mcx+s*hw*.48,y=mcy+cu*.20;pinta(g,[[[x-6,y],[x+6,y],[x,y+14*f_]]],'#ffffff',{lw:2.4,d:0,so:'#ffffff'})}}
  if(!fem&&!P.jovem)0;if(fem&&P.pinta)cheio(g,eli(fx(38),72,3,3,8),TI);
  // óculos
  if(P.oculos){const q=P.oculos,r=q.r||40;for(const s of[-1,1]){const cx=fx(s*44),k=1-max(0,s*u)*.22;const pp=q.gato?spl([[cx-r*k,-14],[cx,-26],[cx+r*k+(s>0?10:0),-34+(s<0?20:0),1],[cx+r*.8*k,24],[cx,34],[cx-r*.8*k,24]].map(p=>s<0?[2*cx-p[0],p[1]]:p)):eli(cx,5,r*k,r);
      g.save();g.clip(cam([pp]));g.fillStyle='rgba(190,235,255,.14)';g.fillRect(cx-60,-50,120,110);const rf=((T*.25+seed*.3)%1)*160-80;g.fillStyle='rgba(255,255,255,.26)';for(const[a,w]of[[-14,13],[8,5]]){g.beginPath();g.moveTo(cx+a+rf*.12,-50);g.lineTo(cx+a+w+rf*.12,-50);g.lineTo(cx+a+w-34+rf*.12,60);g.lineTo(cx+a-34+rf*.12,60);g.fill()}g.restore();g.strokeStyle=TI;g.lineWidth=12;g.stroke(cam([pp]));g.strokeStyle=q.c;g.lineWidth=6;g.stroke(cam([pp]))}
    const a=fx(-44)+r*(1-max(0,-u)*.22),b_=fx(44)-r*(1-max(0,u)*.22);if(b_>a)linha(g,[[a,-2],[(a+b_)/2,-8],[b_,-2]],7,TI);linha(g,[[fx(-44)-r*.98,-4],[-101-u*8,-12]],7,TI,false);linha(g,[[fx(44)+r*.98,-4],[101-u*8,-12]],7,TI,false)}
  est.f&&est.f(g,P.cabelo,u,b*.5);
  for(const s of[-1,1]){const j=ruido(T*1.3,seed+s)*1.6,by=cai?-40:-46,bi=by-4-e.bi*.95+j,bo=by-e.bo*.95-(s*e.sk>0?9*abs(e.sk):0),w=fem?6.5:(P.sobr||10),xi=fx(s*16),xm=fx(s*(cai?52:46)),xo=fx(s*(cai?84:80)),cs=P.corSob||som(P.cabelo,.45);
    if(fem)cheio(g,spl([[xi,bi+w*.5],[xi,bi-w*.6],[xm,(bi+bo)/2-9-w*.7],[xo,bo+4,1],[xm,(bi+bo)/2-9+w*.6]]),cs);
    else{const p=[[xi,bi+w*.75,1],[xi+s*1,bi-w*.55,1],[mx(xi,xm,.6),mx(bi,bo,.35)-w*.95],[xm,(bi+bo)/2-8-w*.75,1],[xo,bo+3-w*.15,1],[xo+s*1,bo+8+w*.1,1],[xm,(bi+bo)/2-8+w*.75,1],[mx(xi,xm,.5),mx(bi,bo,.3)+w*.55]];cheio(g,spl(p),cs);linha(g,[[xi+s*4,bi-w*.2],[xm-s*4,(bi+bo)/2-8-w*.4]],2,al('#8a78a0',.45),false)}}
  if(P.fone){g.strokeStyle=TI;g.lineWidth=26;g.beginPath();g.ellipse(0,-24,122,146,0,PI*1.06,PI*1.94);g.stroke();g.strokeStyle=P.fone;g.lineWidth=13;g.beginPath();g.ellipse(0,-24,122,146,0,PI*1.06,PI*1.94);g.stroke();for(const s of[-1,1])pinta(g,[spl([[s*108,-44],[s*136,-40],[s*140,20],[s*108,30]])],P.fone,{lw:6,d:.5})}
  if(P.laco)pinta(g,[spl([[60,-150],[20,-184,1],[26,-128,1]]),spl([[60,-150],[104,-180,1],[100,-124,1]]),eli(61,-152,11,11)],P.laco,{lw:5,d:.5});
  if(P.gorro)pinta(g,[spl([[-112,-62],[-108,-120],[-60,-168],[0,-180],[60,-168],[108,-120],[112,-62],[0,-86]]),spl([[-116,-84],[116,-84],[116,-52],[0,-72],[-116,-52]])],P.gorro,{lw:7,d:1,den:h=>{for(let i=-6;i<7;i++)linha(h,[[i*17,-180],[i*19,-60]],3,som(P.gorro,.5),false)}})}
CAB.caio={f(g,c,u,b){const P_=spl(fr([[-86,58,1],[-108,24],[-122,-28],[-116,-96],[-78,-154],[-16,-180],[52,-170],[104,-122],[121,-52],[110,14],[90,56,1],[86,20],[78,-22],[62,-62],[46,-54],[28,-38],[8,-56],[-12,-62],[-28,-46],[-44,-26],[-64,-46],[-78,-30],[-80,14]],u),true,6),p=cam([P_]);
  g.lineJoin='round';g.strokeStyle=TI;g.lineWidth=13;g.stroke(p);g.save();g.clip(p);g.fillStyle='#86a8ff';g.fill(p);g.save();g.translate(-8,-3);g.clip(p);g.fillStyle='#7d6a72';g.fill(p);g.translate(15,8);g.clip(p);const G=g.createLinearGradient(-110,0,110,0);G.addColorStop(0,luz(c,.10));G.addColorStop(.5,c);G.addColorStop(1,'#0a0508');g.fillStyle=G;g.fill(p);g.restore();
  const r=rnd(77);g.lineCap='round';for(let i=0;i<44;i++){const a=PI*(1.02+r()*.96),q=.60+r()*.36,x=q*112*cos(a)+u*18,y=-30+q*142*sin(a)+b*.3*sin(i),t=i%3;g.strokeStyle=t===0?'#5d5080':t===1?'#050308':'#3b2f52';g.lineWidth=t===0?4.6:4;const a0=r()*6;g.beginPath();g.arc(x,y,9+r()*6,a0,a0+3.4+r());g.stroke()}g.restore()}};
