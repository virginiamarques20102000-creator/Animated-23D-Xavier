// bonecos.js — bonecos vetoriais articulados: cotovelo e joelho de verdade, mão com dedos, rosto que muda o tempo todo
const {createCanvas,Path2D}=require('@napi-rs/canvas');
const PI=Math.PI,{sin,cos,abs,min,max,sqrt,atan2,hypot,floor}=Math;
const cl=(x,a=0,b=1)=>max(a,min(b,x)),mx=(a,b,u)=>a+(b-a)*u,sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const TI='#1d1130';
const rgb=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),hx=v=>'#'+v.map(x=>cl(Math.round(x),0,255).toString(16).padStart(2,'0')).join('');
const mix=(a,b,u)=>{a=rgb(a);b=rgb(b);return hx(a.map((x,i)=>mx(x,b[i],u)))};
const som=(c,k=.34)=>mix(c,'#2c1050',k),luz=(c,k=.35)=>mix(c,'#fff2dc',k);
const al=(c,a)=>{const r=rgb(c);return `rgba(${r[0]},${r[1]},${r[2]},${a})`};
const rnd=s=>{let a=(s*2654435761)>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const ruido=(t,s)=>sin(t*1.7+s*3.1)*.5+sin(t*2.9+s*7.7)*.3+sin(t*5.3+s*1.3)*.2;
// curva suave; ponto [x,y,1] = ponta viva
function spl(P,fecha=true,n=8){
  const N=P.length,R=[],at=i=>fecha?P[(i+N)%N]:P[cl(i,0,N-1)];
  for(let i=0;i<(fecha?N:N-1);i++){let a=at(i-1),b=at(i),c=at(i+1),d=at(i+2);if(b[2])a=b;if(c[2])d=c;
    for(let j=0;j<n;j++){const t=j/n,t2=t*t,t3=t2*t;R.push([0,1].map(k=>.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t2+(3*b[k]-a[k]-3*c[k]+d[k])*t3)))}}
  if(!fecha)R.push(P[N-1].slice(0,2));return R}
function cap(p,q,r1,r2=r1,n=11){const a=atan2(q[1]-p[1],q[0]-p[0]),R=[];for(let i=0;i<=n;i++){const b=a+PI/2+PI*i/n;R.push([p[0]+r1*cos(b),p[1]+r1*sin(b)])}for(let i=0;i<=n;i++){const b=a-PI/2+PI*i/n;R.push([q[0]+r2*cos(b),q[1]+r2*sin(b)])}return R}
const eli=(x,y,rx,ry=rx,n=26,r=0)=>Array.from({length:n},(_,i)=>{const a=i/n*2*PI,c=cos(a)*rx,s=sin(a)*ry;return[x+c*cos(r)-s*sin(r),y+c*sin(r)+s*cos(r)]});
const area=P=>{let s=0;for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length];s+=a[0]*b[1]-b[0]*a[1]}return s};
function cam(polys){const p=new Path2D();for(let P of polys){if(area(P)<0)P=P.slice().reverse();P.forEach((q,i)=>i?p.lineTo(q[0],q[1]):p.moveTo(q[0],q[1]));p.closePath()}return p}
function pinta(g,polys,cor,o={}){const p=cam(polys),lw=o.lw??7;g.lineJoin='round';if(lw){g.strokeStyle=o.ti||TI;g.lineWidth=lw*2;g.stroke(p)}
  const d=o.d??1;g.save();g.clip(p);if(d>=.5&&!o.so){g.fillStyle=mix(cor,'#9fc0ff',.55);g.fill(p);g.translate(-3.2*d,-1.4*d)}g.fillStyle=o.so||som(cor);g.fill(p);g.translate(-(o.so?8:5.5)*d,-6*d);
  let c=cor;if(d>=.6){let a=1e9,b=-1e9;for(const P of polys)for(const q of P){if(q[1]<a)a=q[1];if(q[1]>b)b=q[1]}if(o.gy)[a,b]=o.gy;const G=g.createLinearGradient(0,a,0,b);G.addColorStop(0,luz(cor,.13));G.addColorStop(.4,cor);G.addColorStop(1,som(cor,.24));c=G}
  if(o.br){g.save();g.clip(p);g.fillStyle=mix(cor,luz(cor,.75),o.br*1.7);g.fill(p);g.translate(11*d,9*d);g.fillStyle=c;g.fill(p);g.restore()}else{g.fillStyle=c;g.fill(p)}g.restore();
  if(o.den){g.save();g.clip(p);o.den(g);g.restore()}return p}
function linha(g,P,w=5,cor=TI,suave=true){g.strokeStyle=cor;g.lineWidth=w;g.lineCap='round';g.lineJoin='round';g.beginPath();(suave?spl(P,false,6):P).forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.stroke()}
function cheio(g,P,cor){g.fillStyle=cor;g.fill(cam([P]))}
function ik(a,b,l1,l2,s){let dx=b[0]-a[0],dy=b[1]-a[1],d=hypot(dx,dy)||1;const D=min(d,(l1+l2)*.995),k=D/d;b=[a[0]+dx*k,a[1]+dy*k];const c=(l1*l1+D*D-l2*l2)/(2*l1*D),A=Math.acos(cl(c,-1,1)),t=atan2(dy,dx)+s*A;return[[a[0]+l1*cos(t),a[1]+l1*sin(t)],b]}

function braco(a,b,l1,l2,s){const dx=b[0]-a[0],dy=b[1]-a[1],d=hypot(dx,dy)||1,D=min(d,(l1+l2)*.995),W=[a[0]+dx*D/d,a[1]+dy*D/d],A=Math.acos(cl((l1*l1+D*D-l2*l2)/(2*l1*D),-1,1)),t=atan2(dy,dx)+s*A;return[[a[0]+l1*cos(t),a[1]+l1*sin(t)],W]}
// ---------- expressões
const NE={bi:0,bo:0,lid:1,low:0,sm:.12,op:0,wi:0,bl:0,sk:0,pu:1,lx:0,ly:0,fg:0,hr:0};
const EX={neutro:{},feliz:{bi:6,bo:8,lid:1.02,low:.32,sm:1,op:.32,wi:.35,bl:.35},sorri:{bi:3,bo:4,low:.22,sm:.85,wi:.2,bl:.2},gargalha:{bi:9,bo:4,lid:.08,low:.5,sm:1,op:.95,wi:.55,bl:.4,hr:-.10},
 apaixonado:{bi:15,bo:3,lid:.84,low:.28,sm:.7,op:.22,bl:1,pu:1.45,hr:.10},susto:{bi:22,bo:20,lid:1.34,sm:-.45,op:.72,wi:-.15,pu:.55},panico:{bi:26,bo:6,lid:1.36,sm:-.9,op:.55,wi:.55,pu:.42},
 vergonha:{bi:18,bo:-6,lid:.8,low:.2,sm:-.35,op:.12,wi:.35,bl:1.1,ly:.35,hr:.08},triste:{bi:20,bo:-10,lid:.72,sm:-.85,bl:0,ly:.4,hr:.07},bravo:{bi:-20,bo:10,lid:.82,low:.25,sm:-.6,op:.1,wi:.2},
 deboche:{bi:-8,bo:14,lid:.66,low:.24,sm:.6,sk:.95,fg:1},desdem:{bi:-3,bo:8,lid:.55,sm:-.15,sk:.4,hr:-.05},tensa:{bi:10,bo:-2,lid:1.1,sm:-.25,wi:-.1},curioso:{bi:4,bo:15,lid:1.12,sm:.15,op:.08},dor:{bi:-16,bo:4,lid:.02,low:.4,sm:-.8,op:.5,wi:.6},
 cochicha:{bi:8,bo:2,lid:.9,sm:.2,op:.15,wi:-.2},misterio:{bi:-4,bo:12,lid:.7,low:.15,sm:.5,sk:.4},irrita:{bi:-14,bo:2,lid:.62,sm:-.5,wi:-.1},torto:{bi:16,bo:14,lid:1.05,sm:.7,op:.35,wi:.8,sk:-.3,bl:.8}};
const exp_=n=>({...NE,...(typeof n==='string'?EX[n]:n)});
const mexe=(a,b,u)=>{const r={};for(const k in NE)r[k]=mx(a[k],b[k],u);return r};
/** quadros-chave de expressão: [[t,'nome'],...] com passada rápida e leve exagero */
function expr(T,K,d=.17){let a=exp_(K[0][1]);for(let i=1;i<K.length;i++){const x=(T-K[i][0])/d;if(x<=0)break;const u=x>=2.6?1:1-Math.exp(-3.4*x)*cos(3.1*x);a=mexe(a,exp_(K[i][1]),u)}return a}
/** valor por quadros-chave com mola */
function chv(T,K,d=.22){let a=K[0][1];const vec=Array.isArray(a);for(let i=1;i<K.length;i++){const x=(T-K[i][0])/(K[i][2]||d);if(x<=0)break;const u=x>=3?1:1-Math.exp(-3.2*x)*cos(2.6*x),b=K[i][1];a=vec?a.map((v,j)=>mx(v,b[j],u)):mx(a,b,u)}return a}

// ---------- mão
const MAO={relax:{c:[.35,.3,.35,.4],sp:.10,th:.55},aberta:{c:[0,0,0,0],sp:.30,th:1.05},punho:{c:[.92,.92,.92,.92],sp:0,th:.15},aponta:{c:[0,.92,.92,.92],sp:0,th:.3},segura:{c:[.6,.6,.6,.6],sp:.04,th:.7},joia:{c:[.92,.92,.92,.92],sp:0,th:1.5},garra:{c:[.42,.38,.38,.42],sp:.34,th:.95},junto:{c:[.08,.05,.08,.1],sp:.02,th:.35}};
function mao(g,w,a,lado,pose,pele,esc=1,unha){const M=MAO[pose]||MAO.relax;g.save();g.translate(w[0],w[1]);g.rotate(a);g.scale(esc,esc*lado);
  const pal=spl([[-6,-13],[12,-19],[36,-19],[42,-6],[42,8],[36,19],[14,17],[-6,12]]),D=[],pt=[];
  [[-14,42,1],[-4.8,48,1.08],[4.8,45,1.02],[13.5,37,.86]].forEach(([y,l,k],i)=>{const c=M.c[i],an=(y/14)*M.sp,b=[36,y],L=l*(1-.55*c),m=[b[0]+L*.55*cos(an),b[1]+L*.55*sin(an)],e=[m[0]+L*.52*cos(an+c*.9),m[1]+L*.52*sin(an+c*.9)];D.push(cap(b,m,7.4*k**.5,7*k**.5),cap(m,e,7*k**.5,5.6*k**.5));pt.push([m,e,an+c*.9])});
  const ta=-M.th,tb=[8,-12],tm=[tb[0]+20*cos(ta),tb[1]+20*sin(ta)],te=[tm[0]+17*cos(ta+.35),tm[1]+17*sin(ta+.35)];D.push(cap(tb,tm,9,8),cap(tm,te,8,6));
  pinta(g,[pal,...D],pele,{lw:5.5,d:.6});
  for(let i=0;i<3;i++){const y=[-9.5,0,9][i];linha(g,[[37,y],[52-10*M.c[i],y*1.15]],2.2,som(pele,.5),false)}
  if(unha)for(const[m,e,an]of pt)cheio(g,eli(e[0]+2*cos(an),e[1]+2*sin(an),6,4,10,an),unha);
  g.restore()}

// ---------- membros
function membro(g,A,B,C,r,cor,o={}){const el=[(A[0]+B[0])/2,(A[1]+B[1])/2],f=mx,m=[mx(B[0],C[0],.3),mx(B[1],C[1],.3)];pinta(g,[cap(A,el,r[0],r[0]*1.02),cap(el,B,r[0]*1.02,r[1]),cap(B,m,r[1],r[1]*1.05),cap(m,C,r[1]*1.05,r[2])],cor,{br:.35,...o});
  // dobra do pano no cotovelo
  if(o.dobra!==false){const a1=atan2(B[1]-A[1],B[0]-A[0]),a2=atan2(C[1]-B[1],C[0]-B[0]);let d=a2-a1;d=atan2(sin(d),cos(d));if(abs(d)>.45){const s=Math.sign(d),n=(a1+a2)/2+s*PI/2+(cos((a1-a2)/2)<0?PI:0),c=som(cor,.6),q=r[1];for(const k of[-.25,.25])linha(g,[[B[0]+q*.9*cos(n+k),B[1]+q*.9*sin(n+k)],[B[0]+q*.1*cos(n+k*4),B[1]+q*.1*sin(n+k*4)]],3,c,false)}}}
const POSE={ // mão E, mão D (coordenadas do tronco), dedos, dobra
 solto:{E:[-128,-392],D:[128,-392],me:'relax',md:'relax'},cintura:{E:[-92,-452],D:[92,-452],me:'punho',md:'punho'},cinturaD:{E:[-128,-392],D:[92,-452],me:'relax',md:'punho'},
 mochila:{E:[-62,-622],D:[62,-622],me:'punho',md:'punho'},explica:{E:[-128,-392],D:[205,-590],me:'relax',md:'aberta'},explica2:{E:[-200,-570],D:[205,-590],me:'aberta',md:'aberta'},
 aponta:{E:[-128,-392],D:[262,-660],me:'relax',md:'aponta'},peito:{E:[-128,-392],D:[-5,-610],eD:[150,-555],me:'relax',md:'aberta'},coracao:{E:[-14,-628],D:[16,-604],eE:[-158,-560],eD:[158,-556],me:'junto',md:'junto'},cruza:{E:[34,-566],D:[-40,-578],eE:[-122,-552],eD:[122,-552],me:'junto',md:'junto'},
 cabeca:{E:[-106,-806],D:[106,-806],eE:[-196,-690],eD:[196,-690],me:'garra',md:'garra'},boca:{E:[-128,-392],D:[42,-742],eD:[158,-600],me:'relax',md:'junto'},aceno:{E:[-128,-392],D:[190,-880],me:'relax',md:'aberta'},oculos:{E:[-128,-392],D:[84,-800],me:'relax',md:'aponta'},
 panico:{E:[-185,-720],D:[185,-720],me:'aberta',md:'aberta'},cabelo:{E:[-128,-392],D:[104,-872],eD:[196,-752],me:'relax',md:'junto'},bandeja:{E:[-92,-500],D:[92,-500],me:'segura',md:'segura'},papel:{E:[-64,-545],D:[66,-545],eE:[-150,-520],eD:[150,-520],me:'segura',md:'segura'},rir:{E:[-30,-520],D:[60,-440],me:'aberta',md:'punho'},vitoria:{E:[-150,-900],D:[150,-900],me:'punho',md:'punho'},ombro:{E:[-128,-392],D:[215,-705],me:'relax',md:'segura'},queixo:{E:[-20,-486],D:[62,-742],eE:[-150,-545],eD:[168,-560],me:'junto',md:'relax'},voo:{E:[-175,-935],D:[175,-935],me:'punho',md:'punho'},danca:{E:[-30,-600],D:[215,-640],me:'relax',md:'segura'},paraTras:{E:[-128,-392],D:[-60,-690],me:'relax',md:'segura'},livro:{E:[-10,-540],D:[128,-392],me:'segura',md:'relax'}};
function pose(T,K,d=.2){let E=POSE[K[0][1]].E,D=POSE[K[0][1]].D,n=K[0][1],eE=POSE[n].eE,eD=POSE[n].eD,wE=eE?1:0,wD=eD?1:0;for(let i=1;i<K.length;i++){const x=(T-K[i][0])/d;if(x<=0)break;const u=x>=3?1:1-Math.exp(-3.2*x)*cos(2.6*x),p=POSE[K[i][1]];wE=mx(wE,p.eE?1:0,cl(u));wD=mx(wD,p.eD?1:0,cl(u));eE=p.eE||eE;eD=p.eD||eD;E=E.map((v,j)=>mx(v,p.E[j],u));D=D.map((v,j)=>mx(v,p.D[j],u));if(x>.35)n=K[i][1]}return{E,D,eE,eD,wE,wD,me:POSE[n].me,md:POSE[n].md}}

// ---------- cabelo
const CAB={};
const lote=(g,P,c,o)=>pinta(g,P,c,{br:.0,d:1,...o});
function brilho(g,c,y=-112,u=0,w=1){return h=>{h.lineCap='round';for(let i=-7;i<8;i++){h.strokeStyle=i%2?som(c,.45):luz(c,.20);h.lineWidth=2.4;h.globalAlpha=.6;h.beginPath();h.moveTo(u*20+i*5,y-46);h.quadraticCurveTo(u*22+i*15,y-10,u*22+i*17,y+66);h.stroke()}h.globalAlpha=.55;h.strokeStyle=luz(c,.45);h.lineWidth=13*w;h.lineCap='round';h.beginPath();h.ellipse(u*24-10,y+70,86,74,0,PI*1.18,PI*1.55);h.stroke();h.lineWidth=7*w;h.beginPath();h.ellipse(u*24-10,y+70,86,74,0,PI*1.62,PI*1.72);h.stroke();h.globalAlpha=1}}
const fr=(P,u)=>P.map(p=>[p[0]+u*20*(p[1]<-20?1:.4),p[1],p[2]||0]);
CAB.nerd={f(g,c,u,b){lote(g,[spl(fr([[-101,6,1],[-116,-48],[-108,-104],[-70,-146],[-34,-158],[-30,-192,1],[-2,-166],[26,-196,1],[34,-160],[76,-146],[110,-100],[116,-46],[101,8,1],[92,-34],[80,-66,1],[62,-26+b,1],[44,-70,1],[22,-30+b,1],[6,-72,1],[-22,-24+b,1],[-38,-70,1],[-62,-22+b,1],[-80,-64,1],[-92,-34]],u))],c,{den:brilho(g,c,-112,u)})}};
CAB.longo={t(g,c,u,b){lote(g,[spl([[-84,-120],[-134,-60],[-146,30],[-160+b,120],[-138+b,200],[-164+b*1.6,280],[-112+b*2,318,1],[-60+b,250],[0,190],[60+b,250],[118+b*2,322,1],[162+b*1.6,276],[140+b,200],[160+b,120],[144,30],[134,-60],[84,-120],[0,-150]])],som(c,.28))},
 f(g,c,u,b){lote(g,[spl(fr([[-98,70+b,1],[-126,20],[-122,-60],[-92,-128],[-20,-164],[60,-154],[112,-104],[126,-30],[122,40],[100,96+b,1],[96,20],[88,-40],[40,-84],[6,-104,1],[-30,-62],[-78,-26],[-92,20]],u))],c,{den:h=>{brilho(g,c,-112,u,1.2)(h);linha(h,fr([[4,-104],[-20,-130],[-60,-120],[-104,-60]],u),3,som(c,.5));linha(h,fr([[10,-104],[50,-118],[92,-80],[106,0]],u),3,som(c,.5))}})}};
CAB.topete={f(g,c,u,b){lote(g,[spl(fr([[-98,10,1],[-108,-40],[-104,-92],[-86,-140],[-54,-186],[4,-204],[62,-196+b],[112,-164+b,1],[92,-150],[112,-128,1],[104,-96],[108,-40],[98,10,1],[92,-50],[70,-88],[20,-98],[-40,-92],[-78,-66],[-90,-34]],u))],c,{den:h=>{h.fillStyle=som(c,.5);h.globalAlpha=.6;h.fillRect(-130,-62,46,90);h.fillRect(84+u*10,-62,46,90);h.globalAlpha=1;for(let i=0;i<5;i++)linha(h,fr([[-70+i*30,-92],[-56+i*30,-140],[-10+i*28,-186]],u),3.5,i==2?'#dfe6ff':luz(c,.28));brilho(g,c,-150,u,.8)(h)}})}};
CAB.cachos={f(g,c,u,b){const L=[];[[-96,-30,30],[-104,-74,34],[-82,-116,38],[-42,-146,40],[6,-156,42],[54,-142,40],[90,-112,36],[106,-70,33],[98,-28,28],[-50,-92,34],[-6,-98,34],[40,-92,32]].forEach(([x,y,r],i)=>L.push(eli(x+u*18,y+b*.4*sin(i),r,r,18)));lote(g,L,c,{den:h=>{for(const[x,y]of[[-70,-120],[-28,-138],[20,-140],[62,-118],[84,-80],[-86,-80],[-30,-92],[14,-96]]){h.strokeStyle=luz(c,.28);h.lineWidth=5;h.beginPath();h.arc(x+u*18,y,13,.8,4.4);h.stroke()}}})}};
CAB.coque={t(g,c){lote(g,[eli(0,-176,58,50),eli(0,-178,44,36)],c,{den:h=>{for(let i=0;i<3;i++){h.strokeStyle=luz(c,.3);h.lineWidth=5;h.beginPath();h.arc(-6,-172,16+i*13,3.4,5.4);h.stroke()}}});linha(g,[[-66,-214],[60,-150]],8,'#d8a63a',false)},f(g,c,u){lote(g,[spl(fr([[-100,16,1],[-114,-40],[-100,-104],[-50,-142],[0,-150],[50,-142],[100,-104],[114,-40],[100,16,1],[94,-34],[58,-88],[0,-104],[-58,-88],[-94,-34]],u))],c,{den:h=>{linha(h,fr([[-10,-104],[-24,-130],[-30,-160]],u),12,'#e9e2f5');brilho(g,c,-104,u)(h)}})}};
CAB.franja={t(g,c,u,b){lote(g,[spl([[-90,-110],[-126,-30],[-128,60],[-116+b,118],[-60,120],[0,90],[60,120],[116+b,118],[128,60],[126,-30],[90,-110],[0,-140]])],som(c,.28))},f(g,c,u,b){lote(g,[spl(fr([[-104,88+b,1],[-126,20],[-120,-70],[-76,-138],[0,-158],[76,-138],[120,-70],[126,20],[104,88+b,1],[92,10],[88,-34,1],[50,-30],[0,-34],[-50,-30],[-88,-34,1],[-92,10]],u))],c,{den:brilho(g,c,-108,u)})}};
CAB.rabo={t(g,c,u,b){lote(g,[spl([[60,-130],[130,-160],[176+b,-90],[170+b*2,20],[130+b*2.6,110,1],[120+b,10],[104,-60]])],som(c,.2))},f:CAB.coque.f};
CAB.curto={f(g,c,u,b){lote(g,[spl(fr([[-100,4,1],[-112,-50],[-98,-112],[-44,-150],[20,-156],[82,-134],[112,-78],[110,-30],[100,6,1],[92,-44],[66,-84],[20,-70],[-30,-86],[-74,-72],[-92,-40]],u))],c,{den:brilho(g,c,-110,u)})}};
CAB.moicano={f(g,c,u){lote(g,[spl(fr([[-44,-104],[-60,-150],[-74,-206,1],[-36,-180],[-20,-236,1],[6,-190],[34,-232,1],[44,-184],[82,-200,1],[60,-140],[44,-100]],u))],c,{den:brilho(g,c,-140,u,.7)})}};
CAB.tranca={t(g,c,u,b){for(const s of[-1,1]){const L=[];for(let i=0;i<6;i++)L.push(eli(s*(112+i*3)+b*i*.3,20+i*36,24-i*2,24,14));lote(g,L,c,{});pinta(g,[eli(s*127+b*1.6,212,14,10)],'#ff5a8a',{lw:4,d:.3})}},f:CAB.franja.f};
CAB.espeta={f(g,c,u,b){lote(g,[spl(fr([[-100,8,1],[-120,-34],[-150,-70,1],[-116,-90],[-134,-146,1],[-82,-134],[-70,-196,1],[-26,-156],[8,-212,1],[34,-156],[88,-190,1],[86,-132],[142,-134,1],[116,-84],[146,-54,1],[116,-30],[100,8,1],[90,-40],[58,-34+b,1],[40,-76],[4,-30+b,1],[-16,-78],[-54,-30+b,1],[-84,-54]],u))],c,{den:brilho(g,c,-110,u)})}};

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
  else{const M=spl([A,[X(.30),mx(A[1],mcy+cu*.42,.8)+1],[X(.5),mcy+cu*.42],[X(.70),mx(B[1],mcy+cu*.42,.8)+1],B],false,6);linha(g,M,4.4,TI,false);if(e.sm>.4&&!fem)for(const[q,s]of[[A,-1],[B,1]])linha(g,[[q[0]+s*2,q[1]-5],[q[0]+s*5,q[1]+4]],3.4,TI,false);
    const f_=S.presa||e.fg;if(f_>.3)for(const s of[-1,1]){const x=mcx+s*hw*.48,y=mcy+cu*.20;pinta(g,[[[x-6,y],[x+6,y],[x,y+14*f_]]],'#ffffff',{lw:2.4,d:0,so:'#ffffff'})}}
  if(!fem&&!P.jovem)0;if(fem&&P.pinta)cheio(g,eli(fx(38),72,3,3,8),TI);
  // óculos
  if(P.oculos){const q=P.oculos,r=q.r||40;for(const s of[-1,1]){const cx=fx(s*44),k=1-max(0,s*u)*.22;const pp=q.gato?spl([[cx-r*k,-14],[cx,-26],[cx+r*k+(s>0?10:0),-34+(s<0?20:0),1],[cx+r*.8*k,24],[cx,34],[cx-r*.8*k,24]].map(p=>s<0?[2*cx-p[0],p[1]]:p)):eli(cx,5,r*k,r);
      g.save();g.clip(cam([pp]));g.fillStyle='rgba(190,235,255,.14)';g.fillRect(cx-60,-50,120,110);const rf=((T*.25+seed*.3)%1)*160-80;g.fillStyle='rgba(255,255,255,.26)';for(const[a,w]of[[-14,13],[8,5]]){g.beginPath();g.moveTo(cx+a+rf*.12,-50);g.lineTo(cx+a+w+rf*.12,-50);g.lineTo(cx+a+w-34+rf*.12,60);g.lineTo(cx+a-34+rf*.12,60);g.fill()}g.restore();g.strokeStyle=TI;g.lineWidth=12;g.stroke(cam([pp]));g.strokeStyle=q.c;g.lineWidth=6;g.stroke(cam([pp]))}
    const a=fx(-44)+r*(1-max(0,-u)*.22),b_=fx(44)-r*(1-max(0,u)*.22);if(b_>a)linha(g,[[a,-2],[(a+b_)/2,-8],[b_,-2]],7,TI);linha(g,[[fx(-44)-r*.98,-4],[-101-u*8,-12]],7,TI,false);linha(g,[[fx(44)+r*.98,-4],[101-u*8,-12]],7,TI,false)}
  est.f&&est.f(g,P.cabelo,u,b*.5);
  for(const s of[-1,1]){const j=ruido(T*1.3,seed+s)*1.6,by=cai?-37:-46,bi=by-4-e.bi*.95+j,bo=by-e.bo*.95-(s*e.sk>0?9*abs(e.sk):0),w=fem?6.5:(P.sobr||10),xi=fx(s*16),xm=fx(s*(cai?52:46)),xo=fx(s*(cai?84:80)),cs=P.corSob||som(P.cabelo,.45);
    if(fem)cheio(g,spl([[xi,bi+w*.5],[xi,bi-w*.6],[xm,(bi+bo)/2-9-w*.7],[xo,bo+4,1],[xm,(bi+bo)/2-9+w*.6]]),cs);
    else{const p=[[xi,bi+w*.75,1],[xi+s*1,bi-w*.55,1],[mx(xi,xm,.6),mx(bi,bo,.35)-w*.95],[xm,(bi+bo)/2-8-w*.75,1],[xo,bo+3-w*.15,1],[xo+s*1,bo+8+w*.1,1],[xm,(bi+bo)/2-8+w*.75,1],[mx(xi,xm,.5),mx(bi,bo,.3)+w*.55]];cheio(g,spl(p),cs);linha(g,[[xi+s*4,bi-w*.2],[xm-s*4,(bi+bo)/2-8-w*.4]],2,al('#8a78a0',.45),false)}}
  if(P.fone){g.strokeStyle=TI;g.lineWidth=26;g.beginPath();g.ellipse(0,-24,122,146,0,PI*1.06,PI*1.94);g.stroke();g.strokeStyle=P.fone;g.lineWidth=13;g.beginPath();g.ellipse(0,-24,122,146,0,PI*1.06,PI*1.94);g.stroke();for(const s of[-1,1])pinta(g,[spl([[s*108,-44],[s*136,-40],[s*140,20],[s*108,30]])],P.fone,{lw:6,d:.5})}
  if(P.laco)pinta(g,[spl([[60,-150],[20,-184,1],[26,-128,1]]),spl([[60,-150],[104,-180,1],[100,-124,1]]),eli(61,-152,11,11)],P.laco,{lw:5,d:.5});
  if(P.gorro)pinta(g,[spl([[-112,-62],[-108,-120],[-60,-168],[0,-180],[60,-168],[108,-120],[112,-62],[0,-86]]),spl([[-116,-84],[116,-84],[116,-52],[0,-72],[-116,-52]])],P.gorro,{lw:7,d:1,den:h=>{for(let i=-6;i<7;i++)linha(h,[[i*17,-180],[i*19,-60]],3,som(P.gorro,.5),false)}})}
CAB.caio={f(g,c,u,b){const P_=spl(fr([[-86,58,1],[-108,24],[-122,-28],[-116,-96],[-78,-154],[-16,-180],[52,-170],[104,-122],[121,-52],[110,14],[90,56,1],[87,16],[83,-30],[72,-84],[54,-92],[38,-74],[18,-84],[-4,-96],[-24,-86],[-42,-62],[-62,-74],[-78,-58],[-84,-10]],u),true,6),p=cam([P_]);
  g.lineJoin='round';g.strokeStyle=TI;g.lineWidth=13;g.stroke(p);g.save();g.clip(p);g.fillStyle='#86a8ff';g.fill(p);g.save();g.translate(-8,-3);g.clip(p);g.fillStyle='#7d6a72';g.fill(p);g.translate(15,8);g.clip(p);const G=g.createLinearGradient(-110,0,110,0);G.addColorStop(0,luz(c,.10));G.addColorStop(.5,c);G.addColorStop(1,'#0a0508');g.fillStyle=G;g.fill(p);g.restore();
  const r=rnd(77);g.lineCap='round';for(let i=0;i<40;i++){const a=PI*(1.0+(i*.382%1)),q=.70+r()*.24,x=q*114*cos(a)+u*18,y=-34+q*140*sin(a)+b*.3*sin(i),t=i%3;g.strokeStyle=t===0?'#5d5080':t===1?'#050308':'#3b2f52';g.lineWidth=t===0?4.6:4;const a0=r()*6;g.beginPath();g.arc(x,y,9+r()*6,a0,a0+3.4+r());g.stroke()}g.restore()}};
// ---------- ANATOMIA NATURAL (substitui mão, membro e cabeça antigos)
const tin=c=>mix(som(c,.80),TI,.45);
/** membro com volume: ombro/coxa cheios, cotovelo/joelho, barriga do antebraço/panturrilha e punho fino; uma forma só */
function forma(A,B,C,R){const n=R.length-1,P=[],k=.22,b1=[mx(B[0],A[0],k),mx(B[1],A[1],k)],b2=[mx(B[0],C[0],k),mx(B[1],C[1],k)];
  const at=u=>{if(u<.5-k/2){const q=u/(.5-k/2);return[mx(A[0],b1[0],q),mx(A[1],b1[1],q)]}if(u>.5+k/2){const q=(u-.5-k/2)/(.5-k/2);return[mx(b2[0],C[0],q),mx(b2[1],C[1],q)]}const q=(u-.5+k/2)/k,i=1-q;return[i*i*b1[0]+2*i*q*B[0]+q*q*b2[0],i*i*b1[1]+2*i*q*B[1]+q*q*b2[1]]};
  const M=16,rr=u=>{const x=u*n,i=min(n-1,floor(x)),f=x-i,a=R[max(0,i-1)],b=R[i],c=R[i+1],d=R[min(n,i+2)];return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f*f*f)};
  const Q=[];for(let i=0;i<=M;i++)Q.push([at(i/M),rr(i/M)]);for(let i=0;i<M;i++)P.push(cap(Q[i][0],Q[i+1][0],Q[i][1],Q[i+1][1],i&&i<M-1?6:9));return P}
membro=function(g,A,B,C,r,cor,o={}){const R=r.length>3?r:[r[0],r[0]*.97,r[0]*.86,r[1]*.96,r[1]*1.02,mx(r[1],r[2],.62),r[2]*.92];
  pinta(g,forma(A,B,C,R),cor,{lw:4.2,ti:tin(cor),...o});
  if(o.dobra!==false){const a1=atan2(B[1]-A[1],B[0]-A[0]),a2=atan2(C[1]-B[1],C[0]-B[0]);let d=a2-a1;d=atan2(sin(d),cos(d));if(abs(d)>.3){const s=Math.sign(d),n=(a1+a2)/2+s*PI/2+(cos((a1-a2)/2)<0?PI:0),c=al(som(cor,.62),.75),q=R[3];
    for(const[k,l]of[[-.5,.55],[-.05,.15],[.42,.5]])linha(g,[[B[0]+q*.86*cos(n+k),B[1]+q*.86*sin(n+k)],[B[0]+q*.5*cos(n+k*1.3),B[1]+q*.5*sin(n+k*1.3)],[B[0]-q*(.35-l*.5)*cos(n-k*1.1),B[1]-q*(.35-l*.5)*sin(n-k*1.1)]],2.4,c)}}};
const MAO2={relax:{c:[.30,.36,.42,.50],sp:.07,th:.42},aberta:{c:[.06,.02,.05,.10],sp:.24,th:.88},punho:{c:[1,1,1,1],sp:0,th:.12},aponta:{c:[.02,1,1,1],sp:0,th:.25},segura:{c:[.66,.68,.70,.72],sp:.03,th:.55},joia:{c:[1,1,1,1],sp:0,th:1.45},garra:{c:[.42,.38,.38,.42],sp:.26,th:.8},junto:{c:[.12,.08,.10,.16],sp:.02,th:.28}};
mao=function(g,w,a,lado,pose,pele,esc=1,unha){const M=MAO2[pose]||MAO2.relax;g.save();g.translate(w[0],w[1]);g.rotate(a);g.scale(esc*.94,esc*lado*.94);
  const pal=spl([[-14,-10],[4,-12],[20,-17],[38,-17.5],[44,-8],[44,7],[38,15],[18,14.5],[2,11],[-14,10]]),D=[],pt=[];
  [[-12.4,35,1],[-4,40,1.03],[4.4,37,.98],[11.8,29,.84]].forEach(([y,l,k],i)=>{const c=M.c[i],an=(y/12)*M.sp,f=1-.42*c;let p=[39,y],b=an;const R_=[6.7,6.3,5.7,4.5].map(v=>v*k),L_=[.42,.32,.26];L_.forEach((q,j)=>{const n=[p[0]+l*q*f*cos(b),p[1]+l*q*f*sin(b)];D.push(cap(p,n,R_[j],R_[j+1],6));if(j==2)pt.push([p,n,b]);p=n;b+=c*.62})});
  const t=-M.th,b0=[8,-9],b1=[b0[0]+19*cos(t),b0[1]+19*sin(t)],b2=[b1[0]+13*cos(t+.28),b1[1]+13*sin(t+.28)],b3=[b2[0]+11*cos(t+.45),b2[1]+11*sin(t+.45)];
  const ded=[cap(b0,b1,9.5,7.4,6),cap(b1,b2,7.4,6.4,6),cap(b2,b3,6.4,4.6,6)],ti=tin(pele);
  pinta(g,[pal,...D,...ded],pele,{lw:2.9,d:.45,ti});
  const v=al(som(pele,.55),.62);for(let i=0;i<3;i++){const y=[-8.2,.2,8.2][i];linha(g,[[41,y],[52-8*M.c[i],y*1.12]],1.7,v,false)}
  linha(g,[[b1[0]-2,b1[1]+7],[b0[0]+13,b0[1]+11],[b0[0]+5,b0[1]+15]],1.7,v);
  for(const[m,e,an]of pt){const p=[e[0]+.3*cos(an),e[1]+.3*sin(an)];cheio(g,eli(p[0],p[1],unha?4.6:3.3,unha?3:2.4,9,an),unha||al(luz(pele,.45),.75))}
  g.restore()};

/** braço de perto: manga com caimento, dobras e boca reta (nada de tubo) */
function manga(g,A,B,ra,rb,cor,o={}){const dx=B[0]-A[0],dy=B[1]-A[1],l=hypot(dx,dy)||1,x=dx/l,y=dy/l,z=(t,k)=>[A[0]+x*t-y*k,A[1]+y*t+x*k],longo=l>rb*2.2,pele=o.pele,R=t=>mx(ra,rb,t),L=[],D=[],N=longo?7:2;
  for(let i=0;i<=N;i++){const t=i/N,w=longo&&!pele&&i>0&&i<N?1+.045*sin(i*2.6):1;L.push(z(t*l,-R(t)*w));D.push(z(t*l,R(t)*(longo&&!pele&&i>0&&i<N?1+.05*sin(i*1.9+1):1)))}
  const C=[...L.map((p,i)=>i==0||(i==N&&!pele)?[...p,1]:p),...(pele?[z(l+rb*.5,0)]:[z(l+rb*.10,0)]),...D.reverse().map((p,i)=>(i==0&&!pele)||i==N?[...p,1]:p)];
  pinta(g,[spl(C)],cor,{...o,lw:min(6.5,(o.lw||7)*.62),ti:tin(cor),br:0});
  if(longo&&!pele){const c=al(som(cor,.6),.6);for(const[t,k,q]of[[.96,-1,.55],[.90,1,.7],[.80,-1,.8],[.66,1,.55],[.52,-1,.6]]){const r_=R(t);linha(g,[z(t*l,k*r_*.94),z(t*l-r_*.30,k*r_*(1-q*.6)),z(t*l-r_*.75,k*r_*(1-q*1.15))],max(2.4,rb*.045),c)}}
  else if(!pele){const c=al(som(cor,.55),.6);linha(g,[z(l*.24,-R(.24)*.95),z(l*.30,0),z(l*.24,R(.24)*.95)],max(2,rb*.04),c)}}
// ---------- cabelo em mechas
/** mecha: cheia na raiz e fina na ponta, seguindo a curva P */
function mecha(P,w,w0=.55){const C=spl(P,false,5),n=C.length-1,A=[],B=[];C.forEach((p,i)=>{const u=i/n,q=C[min(n,i+1)],o=C[max(0,i-1)],a=atan2(q[1]-o[1],q[0]-o[0])+PI/2,r=w*(u<.35?mx(w0,1,u/.35):(1-(u-.35)/.65));A.push([p[0]+r*cos(a),p[1]+r*sin(a)]);B.push([p[0]-r*cos(a),p[1]-r*sin(a)])});return[...A,...B.reverse()]}
/** fios entre duas guias */
function fios(g,A,B,n,c,s=1,lw=2.6){const r=rnd(s*31+5);for(let i=0;i<n;i++){const u=(i+.5+(r()-.5)*.7)/n,P=A.map((a,k)=>[mx(a[0],B[k][0],u)+(r()-.5)*4,mx(a[1],B[k][1],u)+(r()-.5)*4]);g.globalAlpha=.35+.4*r();linha(g,P,lw*(.5+r()*.9),i%3==1?luz(c,.30):som(c,.42+.2*r()))}g.globalAlpha=1}
const FR=(P,u)=>P.map(p=>[p[0]+u*17*(p[1]<-20?1:.45),p[1],p[2]||0]);
const cab_=(g,P,c,den)=>pinta(g,P,c,{lw:3,d:.8,ti:mix(som(c,.75),TI,.4),den});
const lustro=(h,c,u,y,k=1)=>{h.save();h.lineCap='round';h.strokeStyle=luz(c,.6);for(const w of[30,20,10]){h.globalAlpha=.11*k;h.lineWidth=w;h.beginPath();h.ellipse(u*20,y,80,92,0,PI*1.18,PI*1.60);h.stroke()}h.restore();return;h.save();h.globalAlpha=.34*k;h.strokeStyle=luz(c,.55);h.lineCap='round';for(let i=0;i<13;i++){const a=PI*(1.16+i*.050),R=1+.05*sin(i*2.3);h.lineWidth=5.5;h.beginPath();h.moveTo(u*20+92*R*cos(a),y+100*R*sin(a));h.lineTo(u*20+80*cos(a),y+(84-6*(i%2))*sin(a));h.stroke()}h.restore()};
const cachos=(g,u,b,c,bolas,o={})=>{const r=rnd(o.s||5),L=bolas.map(([x,y,q],i)=>eli(x+u*17,y+b*.25*sin(i*1.7),q,q*.94,14,i));cab_(g,L,c,h=>{h.lineCap='round';bolas.forEach(([x,y,q],i)=>{for(let j=0;j<5;j++){const a=r()*7,px=x+u*17+q*.55*cos(a),py=y+b*.25*sin(i*1.7)+q*.55*sin(a),R_=q*(.30+.22*r()),a0=r()*6;h.globalAlpha=.75;h.strokeStyle=j%2?som(c,.55):luz(c,o.l||.20);h.lineWidth=2.6+r()*1.6;h.beginPath();h.arc(px,py,R_,a0,a0+2.6+r()*1.6);h.stroke()}});h.globalAlpha=1})};
CAB.caio={f(g,c,u,b){const r=rnd(77),L=[];for(let i=0;i<=16;i++){const a=PI*(.97+1.06*i/16);L.push([98*cos(a),-42+102*sin(a),19+r()*7])}for(let i=0;i<=11;i++){const a=PI*(1.02+.96*i/11);L.push([68*cos(a),-62+68*sin(a),24+r()*4])}for(const[x,y,q]of[[-30,-98,30],[8,-104,32],[42,-96,28],[-6,-130,30]])L.push([x,y,q]);
  for(const[x,y,q]of[[-90,-26,12],[-93,-8,8],[90,-26,12],[93,-8,8],[-76,-66,16],[-56,-80,16],[-32,-80,15],[-8,-86,15],[16,-80,15],[40,-84,16],[64,-74,16],[80,-60,14]])L.push([x,y,q]);cachos(g,u,b,c,L,{s:9,l:.24})}};
CAB.cachos={t(g,c,u,b){const r=rnd(12),L=[];for(let i=0;i<=14;i++){const a=PI*(.80+1.40*i/14);L.push([108*cos(a),-44+112*sin(a),30+r()*8])}cachos(g,u*.6,b,som(c,.22),L,{s:4,l:.2})},f(g,c,u,b){const r=rnd(31),L=[];for(let i=0;i<=13;i++){const a=PI*(.99+1.02*i/13);L.push([94*cos(a),-46+98*sin(a),24+r()*7])}for(let i=0;i<=8;i++){const a=PI*(1.04+.92*i/8);L.push([60*cos(a),-58+58*sin(a),29])}for(const[x,y,q]of[[-84,-30,17],[-90,-4,13],[-66,-60,20],[-40,-74,19],[-12,-80,18],[18,-78,18],[46,-70,19],[70,-54,18],[86,-28,16],[91,-4,13]])L.push([x,y,q]);cachos(g,u,b,c,L,{s:8,l:.26})}};
CAB.longo={t(g,c,u,b){const w=b,E=spl([[-72,-128],[-112,-72],[-120,10],[-134+w*.6,100],[-124+w,180],[-140+w*1.4,262],[-112+w*1.7,326,1],[-96+w*1.4,286],[-74+w*1.7,344,1],[-52+w,262],[0,214],[52+w,262],[78+w*1.7,346,1],[94+w*1.4,288],[116+w*1.7,322,1],[138+w*1.4,258],[122+w,180],[132+w*.6,100],[120,10],[112,-72],[72,-128],[0,-150]]);cab_(g,[E],som(c,.26),h=>{for(const s of[-1,1])fios(h,[[s*60,-60],[s*66,60],[s*62+w*.5,180],[s*70+w*1.3,330]],[[s*118,-40],[s*132,90],[s*124+w,190],[s*126+w*1.6,330]],11,som(c,.2),s+3)})},
 f(g,c,u,b){const w=b*.6,F=p=>FR(p,u),base=spl(F([[-92,30,1],[-106,-20],[-104,-74],[-78,-126],[-24,-154],[34,-154],[84,-124],[106,-70],[107,-16],[94,34,1],[90,-24],[70,-66],[34,-94],[12,-104,1],[-18,-84],[-60,-52],[-84,-14]])),
  ME=mecha(F([[8,-108],[-34,-92],[-74,-48],[-92,6],[-98+w,64],[-88+w*2,122]]),20,.5),MD=mecha(F([[14,-108],[52,-94],[84,-52],[98,4],[104+w,62],[92+w*2,126]]),19,.5),M3=mecha(F([[6,-106],[-22,-84],[-48,-50],[-60,-18]]),8,.7),M4=mecha(F([[16,-106],[42,-84],[62,-50],[70,-22]]),7,.7);
  cab_(g,[base,ME,MD,M3,M4],c,h=>{fios(h,F([[10,-106],[-22,-92],[-58,-54],[-78,-6],[-84+w,70]]),F([[2,-152],[-60,-136],[-102,-74],[-108,-6],[-108+w,90]]),12,c,2);fios(h,F([[14,-106],[42,-92],[72,-54],[86,-4],[92+w,70]]),F([[16,-152],[70,-132],[106,-70],[112,-4],[116+w,90]]),12,c,7);lustro(h,c,u,-22);linha(h,F([[12,-104],[10,-128],[8,-152]]),2.6,som(c,.6))})}};
const penteado=(g,c,u,b,S,GA,GB,n=14,y=-20)=>cab_(g,S,c,h=>{fios(h,GA,GB,n,c,3);lustro(h,c,u,y,.8)});
CAB.topete={f(g,c,u,b){const F=p=>FR(p,u),B_=spl(F([[-91,18,1],[-101,-22],[-102,-72],[-88,-118],[-52,-154],[4,-168],[58,-160],[94,-126],[104,-74],[101,-22],[91,18,1],[88,-24],[80,-62],[52,-86],[10,-92],[-38,-86],[-74,-60],[-86,-22]])),L=[mecha(F([[-60,-84],[-54,-132],[-10,-172],[52,-172+b]]),17,.7),mecha(F([[-34,-90],[-20,-140],[26,-172],[80,-158+b]]),17,.7),mecha(F([[-4,-94],[14,-138],[56,-160],[100,-134+b]]),16,.7),mecha(F([[30,-92],[46,-126],[82,-138],[110,-108]]),13,.7)];
  cab_(g,[B_,...L],c,h=>{for(const s of[-1,1]){const G=h.createLinearGradient(0,-60,0,20);G.addColorStop(0,al(som(c,.4),0));G.addColorStop(1,al(som(c,.45),.7));h.fillStyle=G;h.fillRect(s>0?74+u*17:-120+u*17,-60,46,90)}fios(h,F([[-70,-70],[-66,-124],[-20,-160],[40,-172]]),F([[60,-82],[76,-112],[98,-124],[112,-104]]),16,c,3);lustro(h,c,u,-36,.8)})}};
CAB.espeta={f(g,c,u,b){const F=p=>FR(p,u),B_=spl(F([[-90,12,1],[-102,-30],[-100,-84],[-72,-134],[-10,-154],[54,-144],[92,-104],[104,-54],[92,12,1],[88,-26],[74,-58],[30,-74],[-30,-74],[-74,-56],[-88,-24]])),L=[[-72,-60,-106,-62,-124,-34,24],[-66,-96,-106,-112,-134,-86,25],[-44,-114,-84,-150,-116,-146,26],[-10,-124,-34,-168,-66,-182,26],[20,-122,22,-174,2,-200,26],[48,-112,74,-156,72,-188,26],[70,-90,110,-124,122,-150,25],[80,-58,116,-76,136,-92,23]].map(q=>mecha(F([[q[0],q[1]],[q[2],q[3]],[q[4],q[5]+b*.4]]),q[6],.9)),fr=[[-66,-92,-78,-52,-70,-26],[-40,-96,-48,-50,-34,-24],[-12,-98,-20,-52,-4,-28],[18,-98,16,-54,30,-26],[46,-94,50,-54,60,-28],[70,-84,80,-46,78,-18]].map(q=>mecha(F([[q[0],q[1]],[q[2],q[3]],[q[4],q[5]+b*.5]]),14,.9));
  cab_(g,[B_,...L,...fr],c,h=>{fios(h,F([[-14,-146],[-50,-120],[-76,-70],[-82,-20]]),F([[2,-150],[8,-110],[4,-70],[6,-34]]),9,c,2);fios(h,F([[8,-148],[20,-110],[22,-70],[28,-34]]),F([[24,-146],[70,-116],[90,-70],[92,-14]]),9,c,4);lustro(h,c,u,-20,.7)})}};
CAB.curto={f(g,c,u,b){const F=p=>FR(p,u);penteado(g,c,u,b,[spl(F([[-90,14,1],[-101,-30],[-98,-86],[-62,-136],[4,-152],[66,-136],[98,-86],[101,-30],[90,14,1],[87,-26],[74,-62],[38,-82],[-34,-76],[-76,-50],[-86,-20]])),mecha(F([[52,-120],[10,-104],[-40,-84],[-74,-40+b*.3]]),17,.8),mecha(F([[60,-116],[34,-96],[2,-80],[-26,-50+b*.3]]),14,.8)],F([[60,-130],[0,-104],[-54,-76],[-80,-30]]),F([[40,-148],[-40,-140],[-90,-92],[-98,-20]]))}};
CAB.nerd={f(g,c,u,b){const F=p=>FR(p,u);penteado(g,c,u,b,[spl(F([[-92,20,1],[-104,-30],[-100,-90],[-60,-140],[4,-156],[68,-138],[102,-88],[104,-30],[92,20,1],[88,-24],[74,-60],[0,-78],[-74,-58],[-88,-22]])),...[-64,-36,-6,26,56].map((x,i)=>mecha(F([[x+16,-112],[x+8,-70],[x-8,-32+b*.4]]),16,.9))],F([[0,-150],[-50,-120],[-86,-70],[-88,-10]]),F([[20,-150],[60,-116],[88,-66],[92,-10]]),16)}};
CAB.franja={t(g,c,u,b){cab_(g,[spl([[-80,-120],[-114,-40],[-120,50],[-112+b,128],[-60,140],[0,120],[60,140],[112+b,128],[120,50],[114,-40],[80,-120],[0,-146]])],som(c,.26),h=>fios(h,[[-110,-60],[-112,40],[-104+b,140]],[[110,-60],[112,40],[104+b,140]],18,som(c,.2),6))},f(g,c,u,b){const F=p=>FR(p,u);penteado(g,c,u,b,[spl(F([[-94,96+b,1],[-110,30],[-106,-60],[-66,-134],[0,-154],[66,-134],[106,-60],[110,30],[94,96+b,1],[90,20],[86,-30,1],[52,-34],[0,-38],[-52,-34],[-86,-30,1],[-90,20]]))],F([[-10,-150],[-60,-110],[-84,-60],[-92,60]]),F([[10,-150],[60,-110],[84,-60],[92,60]]),20)}};
CAB.coque.f=function(g,c,u,b){const F=p=>FR(p,u);penteado(g,c,u,b,[spl(F([[-92,16,1],[-103,-34],[-94,-96],[-50,-140],[0,-150],[50,-140],[94,-96],[103,-34],[92,16,1],[88,-30],[60,-78],[0,-96],[-60,-78],[-88,-30]]))],F([[-88,0],[-76,-60],[-40,-120],[-6,-150]]),F([[88,0],[76,-60],[40,-120],[6,-150]]),16)};CAB.rabo.f=CAB.coque.f;CAB.tranca.f=CAB.franja.f;

// ---------- cabeça em proporção de gente
const ROS={oval:[[0,121],[24,115],[56,88],[80,42],[90,-8],[92,-62],[66,-116],[0,-136]],fino:[[0,122],[19,114],[50,86],[77,42],[88,-8],[91,-62],[66,-116],[0,-136]],redondo:[[0,115],[34,110],[68,84],[86,40],[92,-8],[93,-62],[66,-114],[0,-134]],quadrado:[[0,126],[27,121],[60,93],[82,44],[90,-8],[92,-62],[66,-116],[0,-136]],caio:[[0,123],[27,117],[60,90],[80,44],[88,-8],[91,-62],[66,-116],[0,-136]]};
cabeca=function(g,P,e,T,S){
  const u=cl(S.vira||0,-1,1),pe=P.pele,sp=mix(som(pe,.30),'#a03050',.12),TL=mix(som(pe,.78),TI,.35),fx=x=>98*sin(Math.asin(cl(x/104,-1,1))+u*.50),seed=P.sem||1,fem=P.fem,cai=P.caio;
  const F=(ROS[P.rosto]||ROS.oval).map(p=>fem?[p[0]*.965,p[1]>60?p[1]-3:p[1]]:p),R=F.map(p=>[p[0]+u*(p[1]>40?13:3),p[1]]),L=F.slice(1,-1).reverse().map(p=>[-p[0]+u*(p[1]>40?13:3),p[1]]),est=CAB[P.estilo]||CAB.curto,b=(S.bal||0);
  for(const s of[-1,1]){if(s*u>.75)continue;const x=s*88-u*9,Q=P.redonda?spl([[x-s*8,-22],[x+s*9,-31],[x+s*21,-22],[x+s*21,0],[x+s*13,22],[x+s*3,34],[x-s*8,28]]):spl([[x-s*8,-20],[x+s*10,-28],[x+s*31,-52,1],[x+s*24,-10],[x+s*13,16],[x+s*3,29],[x-s*8,24]]);
    pinta(g,[Q],pe,{lw:2.7,d:.4,ti:TL});linha(g,P.redonda?[[x+s*3,-18],[x+s*13,-20],[x+s*14,-2],[x+s*8,14]]:[[x+s*4,-14],[x+s*19,-32],[x+s*16,-8],[x+s*8,10]],2.6,al(sp,.95));linha(g,[[x+s*4,-4],[x+s*9,2],[x+s*5,12]],2.2,al(sp,.9));
    if(P.brinco)pinta(g,[eli(x+s*7,36,4.4,6)],P.brinco,{lw:2,d:.2})}
  const face=cam([spl([...R,...L])]);g.lineJoin='round';g.strokeStyle=TL;g.lineWidth=5.6;g.stroke(face);g.save();g.clip(face);
  const G0=g.createRadialGradient(-24+u*16,6,20,0,6,165);G0.addColorStop(0,luz(pe,.20));G0.addColorStop(.6,pe);G0.addColorStop(1,som(pe,.16));g.fillStyle=G0;g.fill(face);
  // sombra do lado do rosto, da testa (cabelo) e do queixo, macias
  const Gs=g.createLinearGradient(fx(34),0,fx(88),12);Gs.addColorStop(0,al(sp,0));Gs.addColorStop(.55,al(sp,.34));Gs.addColorStop(1,al(sp,.72));g.fillStyle=Gs;g.fillRect(-120,-140,240,280);
  const G=g.createLinearGradient(0,-104,0,-28);G.addColorStop(0,al(sp,.95));G.addColorStop(.5,al(sp,.5));G.addColorStop(1,al(sp,0));g.fillStyle=G;g.fillRect(-120,-140,240,140);
  const Gq=g.createLinearGradient(0,96,0,126);Gq.addColorStop(0,al(sp,0));Gq.addColorStop(1,al(sp,.6));g.fillStyle=Gq;g.fillRect(-120,90,240,50);
  for(const s of[-1,1]){const x=fx(s*54),q=g.createRadialGradient(x,42,2,x,42,34);q.addColorStop(0,`rgba(255,70,90,${P.frio?0:cl(.14+.44*e.bl)})`);q.addColorStop(1,'rgba(255,70,90,0)');g.fillStyle=q;g.fillRect(x-40,4,80,80);
    const o=g.createRadialGradient(fx(s*41),0,6,fx(s*41),0,38);o.addColorStop(0,al(sp,fem?.42:.55));o.addColorStop(1,al(sp,0));g.fillStyle=o;g.fillRect(fx(s*41)-40,-40,80,80)}
  if(e.sm>.5&&!fem)for(const s of[-1,1])linha(g,[[fx(s*31),62],[fx(s*38),74],[fx(s*38),86]],2.2,al(sp,.55*cl((e.sm-.5)*2)));
  if(P.sardas)for(const[x,y]of[[-60,36],[-49,43],[-38,35],[-28,41],[28,41],[38,35],[49,43],[60,36]])cheio(g,eli(fx(x),y,2,2,7),al('#8a3a1a',.5));
  g.restore();
  // olhos amendoados
  const pis=((T*1.0+seed*1.37)%(2.6+(seed%3)*.5)),pc=pis<.13?abs(pis-.065)/.065:1,sac=k=>{const q=floor(T*1.6+seed+k*.3);return(rnd(q*13+seed*7+k)()-.5)},lx=cl(e.lx+(S.ox||0)+sac(1)*.16,-1,1),ly=cl(e.ly+(S.oy||0)+sac(2)*.10,-1,1),cy=0;
  for(const s of[-1,1]){const cx=fx(s*41),kx=sqrt(max(.3,1-((s*41/104+u*.50)**2)*.8)),rx=(fem?26:24.5)*kx,ry=fem?20.5:17.5,op=cl(e.lid*pc,0,1.36),lw_=e.low*.55+(1-pc)*.4,can=fem?5:3,K=Array.from({length:17},(_,i)=>-1+i/8);
    const cor_=k=>cy+3-(k*s+1)*.5*can*1.5,up=k=>{const o=k*s,z=Math.pow(max(0,1-Math.pow(abs(k),2.2)),.70);return cor_(k)-ry*.98*z*mx(-.28,1,min(1.24,op))*(1-.10*o)+z*(e.bi<0?-e.bi*.30*(1-o)*.5:e.bi*.10*(1+o)*.5)},lo=k=>cor_(k)+ry*.66*(1-lw_*.85)*Math.pow(max(0,1-k*k),.75);
    const U=K.map(k=>[cx+k*rx,min(up(k),lo(k))]),D=K.map(k=>[cx+k*rx,lo(k)]);
    if(op>.14){const p=cam([[...U,...D.slice().reverse()]]);const Gb=g.createLinearGradient(0,cy-ry,0,cy+ry);Gb.addColorStop(0,'#c9c6dd');Gb.addColorStop(.5,'#fbf8fb');Gb.addColorStop(1,'#fdeeea');g.fillStyle=Gb;g.fill(p);g.save();g.clip(p);
      const ir=(fem?14.6:13.2)*min(1.03,kx+.1),ix=cx+lx*rx*.40,iy=cy-1.5+ly*ry*.34;cheio(g,eli(ix,iy,ir+1.4,ir+1.4),som(P.olho,.80));const q=g.createRadialGradient(ix,iy+5,1,ix,iy,ir);q.addColorStop(0,luz(P.olho,.45));q.addColorStop(.55,P.olho);q.addColorStop(1,som(P.olho,.55));g.fillStyle=q;g.fill(cam([eli(ix,iy,ir,ir)]));
      g.strokeStyle=al(luz(P.olho,.6),.45);g.lineWidth=1.1;g.beginPath();for(let i=0;i<14;i++){const a=i*PI/7+.2;g.moveTo(ix+ir*.5*cos(a),iy+ir*.5*sin(a));g.lineTo(ix+ir*.84*cos(a),iy+ir*.84*sin(a))}g.stroke();
      const pp=6*mx(1,e.pu,.7);cheio(g,eli(ix,iy,P.gato?pp*.6:pp,P.gato?pp*1.3:pp,16),'#0c0612');cheio(g,eli(ix-4.8,iy-5.4,3.9,3.6,12),'#ffffff');cheio(g,eli(ix+4.8,iy+5,1.9,1.9,8),'rgba(255,255,255,.75)');if(S.brilhoOlho)cheio(g,eli(ix+3.6,iy-6.6,1.9,1.9,8),'#fff');
      g.fillStyle='rgba(50,24,70,.32)';g.fill(cam([[...U,...U.slice().reverse().map(q=>[q[0],q[1]+7])]]));g.restore();linha(g,D.slice(2,-2),1.9,al(TL,.55),false);
      if(S.lagrima>0){cheio(g,D.slice(3,-3).concat(D.slice(3,-3).reverse().map(q=>[q[0],q[1]-4])),'rgba(200,235,255,.8)');const y0=cy+ry*.6,l=S.lagrima;g.save();g.globalAlpha=.85;const q=g.createLinearGradient(0,y0,0,y0+60*l);q.addColorStop(0,'rgba(190,230,255,.35)');q.addColorStop(1,'rgba(215,242,255,.95)');g.fillStyle=q;g.fill(cam([spl([[cx+s*7,y0,1],[cx+s*12,y0+34*l],[cx+s*14,y0+52*l],[cx+s*9.5,y0+61*l],[cx+s*5,y0+52*l],[cx+s*6,y0+30*l]])]));g.restore()}}
    // linha dos cílios: fina no canto de dentro, cheia no de fora
    const th=i=>{const o=(K[i]*s+1)/2;return(fem?1.6+4.0*o:1.5+2.6*o)};cheio(g,[...U.map((q,i)=>[q[0],q[1]-th(i)]),...U.map((q,i)=>[q[0],q[1]+(i<1||i>15?.6:1.1)]).reverse()],mix(TI,TL,.3));const ex=s>0?U[16]:U[0];
    if(fem){cheio(g,[[ex[0]-s*5,ex[1]-5],[ex[0]+s*11,ex[1]-9],[ex[0]-s*1,ex[1]+2.4]],TI);for(const[i,l]of[[1.4,7],[3,6.4]]){const q=s>0?U[Math.round(16-i*1.4)]:U[Math.round(i*1.4)];linha(g,[[q[0],q[1]-2],[q[0]+s*l*.8,q[1]-l*1.1]],2.2,TI,false)}
      if(P.sombra){const Gz=g.createLinearGradient(0,U[8][1]-13,0,U[8][1]);Gz.addColorStop(0,al(P.sombra,0));Gz.addColorStop(1,al(P.sombra,.42));g.fillStyle=Gz;g.fill(cam([[...U.map(q=>[q[0],q[1]-3]),...U.slice().reverse().map(q=>[q[0]+s*2,q[1]-13])]]))}}
    linha(g,U.slice(3,-2).map(q=>[q[0],q[1]-7.5]),1.8,al(TL,.55),false)}
  // nariz: sombra, asa e narinas, sem risco preto
  const n0=fx(1)+u*8,nl=u>.2?1:-1,nw=fem?.72:1,sn=al(sp,.62);
  cheio(g,spl([[n0-nl*4,-8,1],[n0-nl*7,14],[n0-nl*13*nw,38],[n0-nl*9*nw,45],[n0-nl*1,42],[n0-nl*2,20]]),al(sp,fem?.32:.5));cheio(g,spl([[n0-9*nw,45],[n0,51],[n0+9*nw,45],[n0,47]]),sn);
  for(const s of[-1,1]){linha(g,[[n0+s*12.5*nw,33],[n0+s*15.5*nw,40],[n0+s*12*nw,45.5]],2.4,al(TL,fem?.55:.8));cheio(g,eli(n0+s*6.4*nw,46,3.6*nw,2,10,s*.25),al(TL,.95))}
  linha(g,[[n0-3,49.4],[n0,50.2],[n0+3,49.4]],1.8,al(TL,.5));cheio(g,eli(n0+1,36,3.4,2.6,10),al('#ffffff',.30));linha(g,[[n0+nl*2,4],[n0+nl*3,24]],3,al(luz(pe,.6),.35));
  // boca
  const fa=S.fala||{ab:0,lg:0},ab=cl(max(e.op*(1-min(1,fa.ab*3)*.75),fa.ab*.92),0,1.05),wi=e.wi*.7+fa.lg*.30*min(1,fa.ab*4),mcx=fx(0)+u*8+e.sk*4,mcy=75+ab*1.2,hw=(fem?23:25.5)*(1+wi*.5),cu=e.sm*9+ruido(T*1.1,seed+9)*.6,cL=cu*(e.sk<0?1-e.sk*.5:1-e.sk*.55),cR=cu*(e.sk>0?1+e.sk*.6:1+e.sk*.4);
  const A=[mcx-hw*(1-u*.10),mcy-cL*.8],B=[mcx+hw*(1+u*.10),mcy-cR*.8],X=q=>mx(A[0],B[0],q),mt=mcy+cu*.30-ab*5,mb=mcy+cu*.35+ab*25+(ab>.03?1.5:0),lab=P.batom||mix(pe,'#c04a4a',fem?.5:.30),ls=fem?6.4:4.6,lb=fem?8.4:6.6;
  const Up=spl([A,[X(.28),mx(A[1],mt,.85)],[X(.5),mt+1],[X(.72),mx(B[1],mt,.85)],B],false,5),Dn=spl([B,[X(.8),mx(B[1],mb,.80)],[X(.5),mb],[X(.2),mx(A[1],mb,.80)],A],false,5);
  const Lu=spl([[A[0]-1,A[1],1],[X(.22),mx(A[1],mt,.7)-ls*.62],[X(.40),mt-ls],[X(.5),mt-ls*.66],[X(.60),mt-ls],[X(.78),mx(B[1],mt,.7)-ls*.62],[B[0]+1,B[1],1]],false,5),Ld=spl([[B[0]+1,B[1],1],[X(.76),mx(B[1],mb,.8)+lb*.72],[X(.5),mb+lb],[X(.24),mx(A[1],mb,.8)+lb*.72],[A[0]-1,A[1],1]],false,5);
  const lp=cam([[...Lu,...Ld]]);if(fem||P.batom){g.strokeStyle=al(som(lab,.6),.7);g.lineWidth=2.2;g.stroke(lp)}const Gl=g.createLinearGradient(0,mt-ls,0,mb+lb);Gl.addColorStop(0,som(lab,.22));Gl.addColorStop(.45,lab);Gl.addColorStop(1,luz(lab,.16));g.fillStyle=Gl;g.globalAlpha=fem?1:.85;g.fill(lp);g.globalAlpha=1;
  cheio(g,eli(X(.46),mb+lb*.48,hw*.26,1.6,12),'rgba(255,255,255,.34)');linha(g,[[X(.34),mb+lb+5],[X(.5),mb+lb+7],[X(.66),mb+lb+5]],2.4,al(sp,.75));
  if(ab>.05){const mp=cam([[...Up,...Dn]]);g.strokeStyle=al(TL,.95);g.lineWidth=2.4;g.stroke(mp);g.save();g.clip(mp);const Gm=g.createLinearGradient(0,mt,0,mb);Gm.addColorStop(0,'#2a0616');Gm.addColorStop(1,'#6a1a30');g.fillStyle=Gm;g.fillRect(mcx-80,mt-20,160,100);cheio(g,eli(mcx,mb+4,hw*.6,ab*13+3),'#cf5a6c');const dh=3.5+min(6,ab*11);g.fillStyle='#fbf8fb';g.beginPath();Up.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));Up.slice().reverse().forEach(q=>g.lineTo(q[0],q[1]+dh));g.fill();
    if(P.presas!==0)for(const s of[-1,1]){const x=mcx+s*hw*.44,y=mt+dh-1;g.fillStyle='#fbf8fb';g.beginPath();g.moveTo(x-3.6,y-2);g.lineTo(x+3.6,y-2);g.lineTo(x+s*.6,y+6+2.5*ab);g.fill()}g.restore()}
  else{linha(g,spl([A,[X(.30),mx(A[1],mcy+cu*.42,.8)+.6],[X(.5),mcy+cu*.42],[X(.70),mx(B[1],mcy+cu*.42,.8)+.6],B],false,6),2.6,TL,false);for(const q of[A,B])cheio(g,eli(q[0],q[1],2.2,2.2,8),al(TL,.7));
    const f_=S.presa||e.fg;if(f_>.3)for(const s of[-1,1]){const x=mcx+s*hw*.46,y=mcy+cu*.22;pinta(g,[[[x-3.4,y],[x+3.4,y],[x,y+9*f_]]],'#ffffff',{lw:1.2,d:0,so:'#ffffff',ti:TL})}}
  if(fem&&P.pinta)cheio(g,eli(fx(34),64,2,2,8),TL);
  if(P.oculos){const q=P.oculos,r=(q.r||40)*.84;for(const s of[-1,1]){const cx=fx(s*41),k=1-max(0,s*u)*.22,pp=q.gato?spl([[cx-r*k,-14],[cx,-24],[cx+r*k+(s>0?8:0),-30+(s<0?18:0),1],[cx+r*.8*k,20],[cx,28],[cx-r*.8*k,20]].map(p=>s<0?[2*cx-p[0],p[1]]:p)):eli(cx,2,r*k,r*.92);g.save();g.clip(cam([pp]));g.fillStyle='rgba(190,235,255,.16)';g.fillRect(cx-60,-50,120,110);g.fillStyle='rgba(255,255,255,.2)';g.beginPath();g.moveTo(cx-8,-50);g.lineTo(cx+6,-50);g.lineTo(cx-26,60);g.lineTo(cx-40,60);g.fill();g.restore();g.strokeStyle=TI;g.lineWidth=7.5;g.stroke(cam([pp]));g.strokeStyle=q.c;g.lineWidth=3.8;g.stroke(cam([pp]))}
    linha(g,[[fx(-41)+r*.94,-3],[fx(0),-8],[fx(41)-r*.94,-3]],4,TI)}
  // sobrancelhas naturais (debaixo da franja)
  for(const s of[-1,1]){const j=ruido(T*1.3,seed+s)*1.2,by=fem?-31:-29,bi=by-3-e.bi*.62+j,bo=by+1-e.bo*.62-(s*e.sk>0?6*abs(e.sk):0),w=fem?3.8:min(6.6,(P.sobr||10)*.46),xi=fx(s*17),xm=fx(s*47),xo=fx(s*70),cs=P.corSob||som(P.cabelo,.45),ym=mx(bi,bo,.62)-6;
    cheio(g,spl([[xi,bi+w,1],[xi+s*1,bi-w*.6,1],[mx(xi,xm,.55),mx(bi,ym,.6)-w],[xm,ym-w*.75],[xo,bo+5,1],[xm,ym+w*.75],[mx(xi,xm,.5),mx(bi,ym,.5)+w*.9]]),cs)}
  est.f&&est.f(g,P.cabelo,u,b*.5);
  if(P.fone){g.lineCap='round';for(const[w,c]of[[17,TI],[10,P.fone]]){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.ellipse(u*6,-26,106,134,0,PI*1.05,PI*1.95);g.stroke()}for(const s of[-1,1])pinta(g,[spl([[s*92,-40],[s*112,-36],[s*118,-6],[s*112,24],[s*92,28]])],P.fone,{lw:4,d:.5})}
  if(P.laco)pinta(g,[spl([[60,-140],[24,-168,1],[30,-118,1]]),spl([[60,-140],[98,-166,1],[94,-116,1]]),eli(61,-142,9,9)],P.laco,{lw:3.4,d:.5});
  if(P.gorro)pinta(g,[spl([[-104,-60],[-101,-114],[-58,-160],[0,-172],[58,-160],[101,-114],[104,-60],[0,-82]]),spl([[-107,-82],[107,-82],[107,-52],[0,-70],[-107,-52]])],P.gorro,{lw:4.4,d:1,den:h=>{for(let i=-6;i<7;i++)linha(h,[[i*15,-172],[i*17,-60]],2.6,som(P.gorro,.4),false)}})};
// ---------- corpo
function boneco(g,P,S,T){const e=S.e||exp_('neutro'),k=(S.esc||1)*(P.alt||1),d=S.dir||1,seed=P.sem||1,C0=P.corpo||{sw:88,ww:66,hw:70},C={sw:C0.sw*(C0.sw>99?1.04:P.fem?1.08:1.14),ww:C0.ww*(P.fem?1:1.04),hw:C0.hw},GY=[-735,-395],R=P.roupa,res=sin(T*2.1+seed)*2.2,vento=S.vento||0;
  g.save();g.translate(S.x||0,S.y||0);g.scale(k*d,k);
  if(S.somb!==0&&!S.semPerna){const q=g.createRadialGradient(0,0,6,0,0,150);q.addColorStop(0,'rgba(30,10,60,.42)');q.addColorStop(1,'rgba(30,10,60,0)');g.save();g.scale(1,.17);g.fillStyle=q;g.beginPath();g.arc(0,0,150,0,7);g.fill();g.restore()}
  // pernas
  const an=S.anda,HY=-428,f=an?an.f:0,hb=an?abs(sin(f*2*PI))*-9*(an.a??1):res*.4,qx=(S.qx||0)+(an?0:ruido(T*.5,seed)*5),pes=[];
  for(const s of[-1,1]){let fxx=s*(S.aberto||38)*1.0+(s>0?6:-6),fy=0;if(an){const p=((f+(s>0?.5:0))%1+1)%1,A=(an.a??1);if(an.modo==='frente'){fxx=s*34;fy=-max(0,sin(p*2*PI))*46*A}else{const S_=74*A;if(p<.58)fxx=mx(S_,-S_,p/.58);else{const w=(p-.58)/.42;fxx=mx(-S_,S_,w*w*(3-2*w));fy=-sin(w*PI)*44*A}}}pes.push([fxx,fy])}
  const calca=P.perna||{t:'calca',c:'#2c2f55',s:'#ffffff'},saia=calca.t==='saia',vest=R.t==='vestido';
  g.save();g.translate(qx,hb+(S.agacha||0));const perna=(s,i)=>{const H=[s*30,HY],F=[pes[i][0]-qx,pes[i][1]-46-hb-(S.agacha||0)],[K,Z]=ik(H,F,192,192,an&&an.modo!=='frente'?-1:s>0?-1:1);const fr_=an&&an.modo==='frente';if(fr_)K[0]=mx((H[0]+Z[0])/2,K[0],.16)+s*2;const c=saia?calca.m:calca.c;membro(g,H,K,Z,saia?[33,31,25,20,23,18,13]:[41,39,33,28,28,25,23],c,{dobra:!saia});
      const a=an&&an.modo!=='frente'?(pes[i][1]<-4?-.35*min(1,-pes[i][1]/30):0):0;g.save();g.translate(Z[0],Z[1]+16);g.rotate(-a);const sx=an&&an.modo!=='frente'?1:s*(fr_?.15:.40),sc=calca.s;const L=78;
      const q_=sx<0?-1:1,l_=abs(sx)*62,sh=spl([[-17,-22],[16,-22],[20*1,-10],...[[19+l_*.45,-2],[17+l_*.95,8],[19+l_,22],[16+l_*.9,29]],[-14,29],[-22,22],[-21,2]].map(p=>[p[0]*q_,p[1]]));if(calca.bota)pinta(g,[[[-23,-92],[23,-92],[20,-50],[17,-8],[-17,-8],[-21,-50]]],sc,{lw:4.2,ti:tin(sc)});pinta(g,[sh],sc,{lw:4.2,d:.6,ti:tin(sc),den:h=>{h.fillStyle=calca.sola||som(sc,.35);h.fillRect(-100,21,200,14)}});if(!calca.bota)for(const y of[-14,-4])linha(g,[[-6+sx*18,y],[12+sx*18,y+3]],2.6,calca.cad||'#ffffff',false);g.restore()};
  if(!vest&&!S.semPerna){perna(-1,0);perna(1,1)}
  g.restore();
  // tronco
  g.save();g.translate(qx,HY+hb+(S.agacha||0));g.rotate((S.incl||0)+ruido(T*.6,seed+4)*.010);g.translate(0,-HY);
  const sob=S.ombro||0,bal=ruido(T*1.4,seed+2)*5+vento*9+(an?sin(f*4*PI)*7:0),vr=S.vira||0;
  const Kp=S.capa||P.capa;if(Kp){const w=bal*3;pinta(g,[spl([[-70,-722],[70,-722],[150+w,-420],[168+w*1.6,-120],[90+w*1.7,-96],[0+w*1.6,-128],[-90+w*1.7,-96],[-168+w*1.6,-120],[-150+w,-420]])],Kp,{d:1.4,lw:4.4,ti:tin(Kp)})}
  const ZC=P.cab?.79:.745,hy=-866+res*.6+sob*.4-(S.pesc||0),hr=(S.rol||0)+e.hr*1+ruido(T*.8,seed+5)*.018,cab=h=>{g.save();g.translate(vr*6,-764+res*.5-(S.pesc||0));g.rotate(hr);g.translate(0,-88);g.scale(ZC*.98,ZC);h();g.restore()};
  if(CAB[P.estilo]&&CAB[P.estilo].t)cab(()=>CAB[P.estilo].t(g,P.cabelo,vr,bal));
  const po=S.pose||pose(0,[[0,'solto']]),bra=(s)=>{const H=[s*(C.sw-24),-687+sob+res*.5],M_=s<0?po.E:po.D,sw=an&&!S.trava?sin(f*2*PI+(s>0?0:PI))*(an.modo==='frente'?20:64)*(an.a??1):0,tg=[M_[0]+ruido(T*.9,seed+s*3)*5+sw,M_[1]+ruido(T*1.1,seed+s*5)*5-abs(sw)*.2+res],cz=M_[0]*s<20,sg=cz?-1:mx(-1,1,max(sm(120,185,abs(M_[0])),sm(-690,-760,M_[1]))),BR=braco(H,tg,150,142,s*sg),xe=s<0?po.eE:po.eD,we=s<0?po.wE:po.wD,E_=xe&&we>.01?[mx(BR[0][0],xe[0],we),mx(BR[0][1],xe[1]+res,we)]:BR[0],W_=xe&&we>.01?[mx(BR[1][0],tg[0],we),mx(BR[1][1],tg[1],we)]:BR[1];const a=atan2(W_[1]-E_[1],W_[0]-E_[0]),mc=R.manga||R.c1,curta=R.curta;
      const w=S['giro'+(s<0?'E':'D')]||0;mao(g,W_,a+w,(s>0?1:-1)*(M_[1]<-640?-1:1)*-1,s<0?po.me:po.md,P.pele,(P.mao||(P.fem?.90:.99)),P.unha);
      if(curta){membro(g,H,E_,W_,[24,23,19,17,19,15,11.5],P.pele,{dobra:false});const m=[mx(H[0],E_[0],.55),mx(H[1],E_[1],.55)];pinta(g,[cap(H,m,23,27)],mc,{lw:4.2,ti:tin(mc),gy:GY})}
      else{membro(g,H,E_,W_,P.forte?[28,32,28,24,25,22,18]:P.fem?[21,22,20,18,18.5,16,13]:[24,26.5,23,21,21.5,18.5,15.5],mc,{gy:GY});pinta(g,[(()=>{const n=P.forte?20:P.fem?14.5:17.5,x=cos(a),y=sin(a),z=(t,k)=>[W_[0]+x*t-y*k,W_[1]+y*t+x*k];return spl([z(-13,-n,1),z(1,-n*.96),z(3,0),z(1,n*.96),z(-13,n),z(-10,0)].map((p,i)=>i%5==0||i==1||i==3||i==4?[...p,1]:p),true,4)})()],R.punho||som(mc,.25),{lw:3.8,d:.4,ti:tin(R.punho||mc)})}
      {const rr=curta?28:P.forte?33:P.fem?24:28,q=P_=>{const G=g.createLinearGradient(0,GY[0],0,GY[1]);G.addColorStop(0,luz(mc,.13));G.addColorStop(.4,mc);G.addColorStop(1,som(mc,.24));g.fillStyle=G;g.fill(cam([P_]))};const baixo=E_[1]>H[1]-60;if(baixo&&veste){g.save();g.clip(cam([spl([[H[0]-s*(rr+7),-760],[H[0]+s*1,-760],[H[0]+s*2,H[1]-rr*.5],[H[0]-s*rr*.30,H[1]+rr*.35],[H[0]-s*rr*.62,H[1]+rr*1.0],[H[0]-s*(rr+7),H[1]+rr*.9]])]));veste();g.restore()}if(baixo)linha(g,[[H[0]-s*(rr*.62),H[1]+rr*1.0],[H[0]-s*(rr*.34),H[1]+rr*.40],[H[0]-s*(rr*.10),H[1]-rr*.25],[H[0]+s*(rr*.02),H[1]-rr*.80]],1.8,al(som(mc,.65),.5))}
      };
  const atras=S.bracoAtras||0;if(atras)bra(atras);
  // pescoço
  if(!P.gola){const nw=P.fem?20:P.forte?29:26;pinta(g,[spl([[-nw-16,-700],[-nw-2,-722],[-nw+1,-750],[-nw+2+vr*5,-790],[nw-2+vr*5,-790],[nw-1,-750],[nw+2,-722],[nw+16,-700],[0,-668]])],P.pele,{lw:4.2,ti:tin(P.pele),d:.6,den:h=>{const G=h.createLinearGradient(0,-775,0,-722);G.addColorStop(0,al(mix(som(P.pele,.42),'#a03050',.12),.95));G.addColorStop(1,al(som(P.pele,.4),0));h.fillStyle=G;h.fillRect(-80,-800,160,90);for(const s of[-1,1])linha(h,[[s*(nw-5),-748],[s*8,-704]],2.4,al(som(P.pele,.5),.5),false)}})};
  // roupa
  const y0=-722+sob*.8+res*.4,sw=C.sw*(1+res*.0022),T0=[[-30,y0-9],[-sw*.52,y0+1],[-(sw-25),y0+(P.forte?6:10)],[-(sw-13),y0+38],[-sw*.88,y0+112],[-C.ww,-540],[-C.hw,-428],[-C.hw*.98,-400],[C.hw*.98,-400],[C.hw,-428],[C.ww,-540],[sw*.88,y0+112],[sw-13,y0+38],[sw-25,y0+(P.forte?6:10)],[sw*.52,y0+1],[30,y0-9]];
  var veste=()=>{if(vest){const w=bal*1.6;pinta(g,[spl([...T0.slice(0,6),[-C.hw*1.1,-420],[-C.hw*1.7+w,-150],[-C.hw*1.9+w,-14],[0+w,4],[C.hw*1.9+w,-14],[C.hw*1.7+w,-150],[C.hw*1.1,-420],...T0.slice(10)])],R.c1,{lw:4.4,ti:tin(R.c1),gy:GY,d:1.1,den:h=>{for(const x of[-70,-20,40,90])linha(h,[[x*.5,-420],[x+w*.6,-200],[x*1.25+w,0]],5,som(R.c1,.55));h.fillStyle=R.c2;h.fillRect(-120,-548,240,30)}});pinta(g,[spl([[-46,y0-14],[0,y0+34],[46,y0-14],[64,y0+16],[0,y0+84,1],[-64,y0+16]])],R.c2,{lw:3.4,d:.6});pinta(g,[eli(0,y0+62,13,15)],'#ff3a5a',{lw:4,d:.4,br:.5})}
  else{
   const vx=vr*9;pinta(g,[spl(T0)],R.c1,{lw:4.4,ti:tin(R.c1),gy:GY,d:1.1,den:h=>{const V=(cor,w,y)=>cheio(h,[[vx-w,-760],[vx+w,-760],[vx,y]],cor);
     if(R.t==='blazer'||R.t==='couro'){V(R.c2,R.t==='couro'?56:44,-520);if(R.t==='couro'){h.fillStyle=som(R.c2,.4);h.fillRect(vx-6,-690,0,0);V(R.c2,46,-420)}
       if(R.gravata){cheio(h,[[vx-10,-706],[vx+10,-706],[vx+15,-610],[vx,-580],[vx-15,-610]],R.gravata);cheio(h,[[vx-13,-722],[vx+13,-722],[vx+8,-698],[vx-8,-698]],som(R.gravata,.2))}
       for(const s of[-1,1]){const lp=[[vx+s*30,-732],[vx+s*62,-716],[vx+s*(R.t==='couro'?64:54),-640],[vx+s*8,-540]];g.fillStyle=som(R.lap||R.c1,.18);h.fill(cam([lp]));linha(h,[lp[3],lp[2],lp[1]],2.6,TI,false);linha(h,[lp[0],lp[3]],2.6,TI,false)}linha(h,[[vx,-540],[vx+2,-396]],2.8,TI,false);if(R.t==='blazer'){for(const y of[-510,-462])cheio(h,eli(vx+13,y,6,6,12),R.bot||'#ffd257');cheio(h,spl([[sw*.36,-660],[sw*.66,-660],[sw*.64,-625],[sw*.5,-608,1],[sw*.37,-625]]),R.bras||'#ffd257')}else{linha(h,[[-C.ww*.9,-470],[-C.ww*.35,-486]],5,'#d8dcef',false);linha(h,[[C.ww*.9,-470],[C.ww*.35,-486]],5,'#d8dcef',false);linha(h,[[vx+4,-530],[vx+6,-400]],3,'#d8dcef',false)}}
     else if(R.t==='colete'){V(R.c2,58,-600);linha(h,[[vx-58,-760],[vx,-600],[vx+58,-760]],8,som(R.c1,.35),false);h.fillStyle=R.c3||luz(R.c1,.4);for(let i=0;i<9;i++)for(const y of[-520]){cheio(h,[[-108+i*27,y],[-94+i*27,y-15],[-80+i*27,y],[-94+i*27,y+15]],R.c3||luz(R.c1,.4))}h.fillStyle=som(R.c1,.3);h.fillRect(-120,-418,240,20)}
     else if(R.t==='polo'){linha(h,[[vx,-700],[vx,-560]],4,som(R.c1,.6),false);for(const y of[-650,-600])cheio(h,eli(vx+9,y,5,5,10),'#fff3c4');for(const s of[-1,1]){linha(h,[[s*C.ww*.92,-600],[s*C.ww*.55,-560],[s*C.ww*.8,-520]],4,al(som(R.c1,.6),.6));linha(h,[[s*C.hw,-430],[s*C.hw*.5,-450]],4,al(som(R.c1,.6),.6))}}else if(R.t==='terno'){V('#ffffff',40,-520);for(const s of[-1,1]){const lp=[[vx+s*26,-732],[vx+s*62,-716],[vx+s*50,-600],[vx+s*4,-500]];h.fillStyle=R.lap||som(R.c1,.3);h.fill(cam([lp]));linha(h,[lp[3],lp[2],lp[1]],2.6,TI,false);linha(h,[lp[0],lp[3]],2.6,TI,false)}linha(h,[[vx,-500],[vx+2,-396]],2.8,TI,false);for(const y of[-480,-440])cheio(h,eli(vx+13,y,6,6,12),R.bot||'#ffd257')}
     else if(R.t==='moletom'){h.fillStyle=som(R.c1,.3);h.fillRect(-120,-420,240,24);cheio(h,spl([[-44,-500],[44,-500],[58,-430],[-58,-430]]),som(R.c1,.18));if(R.c2){h.fillStyle=R.c2;h.fillRect(-140,-600,280,34)}for(const s of[-1,1])linha(h,[[vx+s*16,-712],[vx+s*19,-650]],5,'#ffffff',false)}
     else{linha(h,[[vx,-720],[vx,-398]],4,som(R.c1,.5),false);for(const y of[-650,-590,-530,-470])cheio(h,eli(vx+8,y,5,5,10),R.bot||'#ffffff');if(R.c2){h.fillStyle=R.c2;for(let i=0;i<5;i++)h.fillRect(-140,-690+i*66,280,14)}}}});
   if(R.t==='moletom')pinta(g,[spl([[-64,y0+22],[-52,y0-32],[0,y0-16],[52,y0-32],[64,y0+22],[0,y0+50]])],som(R.c1,.10),{lw:6,d:.8});
   else if(R.t==='polo'){for(const s of[-1,1])pinta(g,[spl([[vx+s*10,y0+10,1],[vx+s*30,y0-34],[vx+s*62,y0-24],[vx+s*78,y0+14],[vx+s*66,y0+58],[vx+s*36,y0+72],[vx+s*14,y0+58]])],R.gola,{lw:4,d:.8})}
   else if(R.t!=='couro'&&!P.gola){for(const s of[-1,1])pinta(g,[[[vx+s*4,y0+8],[vx+s*30,y0-26],[vx+s*50,y0-2],[vx+s*26,y0+36]]],R.gola||'#ffffff',{lw:3.2,d:.5})}
   if(P.medalhao){const y=y0+(S.medY||118),q=S.medalhao||0;linha(g,[[vx-30,y0+20],[vx,y-14],[vx+30,y0+20]],4,'#c9922a');pinta(g,[eli(vx,y,17,19)],'#ffcf4a',{lw:4.5,d:.5});cheio(g,eli(vx,y,9,11),q>.05?mix('#b01838','#ff7a4a',min(1,q)):'#b01838');cheio(g,eli(vx-3,y-4,3,3,8),'#ffffff');if(q>.05){g.save();g.globalCompositeOperation='lighter';const G=g.createRadialGradient(vx,y,4,vx,y,150*q);G.addColorStop(0,'rgba(255,110,50,.9)');G.addColorStop(1,'rgba(255,60,30,0)');g.fillStyle=G;g.fillRect(vx-160,y-160,320,320);g.restore()}}
   if(R.borb)pinta(g,[[[vx,y0+14],[vx-32,y0-4],[vx-32,y0+34]],[[vx,y0+14],[vx+32,y0-4],[vx+32,y0+34]],eli(vx,y0+15,9,10)],R.borb,{lw:3.2,d:.5});
   if(P.garg)linha(g,[[-23,-734],[vr*3,-727],[23,-734]],6,P.garg);
   if(saia&&!S.semPerna){const w=bal*1.2+(an?sin(f*4*PI)*8:0),q=calca.c;pinta(g,[spl([[-C.hw*.96,-436],[C.hw*.96,-436],[C.hw*1.5+w,-262],[C.hw*.7+w,-250],[0+w,-256],[-C.hw*.7+w,-250],[-C.hw*1.5+w,-262]])],q,{lw:4.2,ti:tin(q),den:h=>{for(let i=-3;i<4;i++)linha(h,[[i*19,-430],[i*33+w,-245]],4,som(q,.6),false);h.fillStyle=calca.x||luz(q,.4);h.globalAlpha=.8;h.save();h.fillRect(-160,-286,320,9);h.restore();h.globalAlpha=1}});pinta(g,[[[-C.hw*.99,-446],[C.hw*.99,-446],[C.hw,-422],[-C.hw,-422]]],som(q,.35),{lw:3,d:.4})}
   if(P.mochila)for(const s of[-1,1])pinta(g,[spl([[s*70,y0+6],[s*48,y0+2],[s*46,y0+110],[s*62,-540],[s*82,-548],[s*70,y0+110]])],P.mochila,{lw:3.2,d:.6})}};veste();
  cab(()=>cabeca(g,P,e,T,{...S,bal}));
  if(P.lobo)cab(()=>{for(const q of[-1,1]){const w=sin(T*1.7+q)*.05+(sin(T*.9+q)>.96?.18*q:0);g.save();g.translate(q*74+vr*6,-118);g.rotate(q*.22+w);pinta(g,[spl([[-36,14,1],[-32,-54],[q*6,-104,1],[34,-50],[36,14,1]])],P.cabelo,{lw:4.4,d:1.2});cheio(g,spl([[-17,2,1],[-15,-38],[q*4,-72,1],[17,-36],[18,2,1]]),'#ffb8a8');g.restore()}});
  if(P.chapeu==='coz')cab(()=>{g.save();g.translate(vr*8,-118);g.rotate(.05);pinta(g,[eli(-52,-84,56,52),eli(52,-84,56,52),eli(0,-112,66,58),[[-74,-66],[74,-66],[78,10],[-78,10]]],'#ffffff',{lw:8,d:2});linha(g,[[-76,-22],[0,-14],[76,-22]],6,'#d8c8e8',false);g.restore()});
  if(P.chapeu==='enf')cab(()=>{g.save();g.translate(vr*8,-132);pinta(g,[spl([[-62,10,1],[-74,-52,1],[0,-66],[74,-52,1],[62,10,1]])],'#ffffff',{lw:7,d:1.4});for(const[a,b]of[[8,24],[24,8]])cheio(g,[[-a,-26-b],[a,-26-b],[a,-26+b],[-a,-26+b]],'#ff3a5e');g.restore()});
  for(const s of[-1,1])if(s!==atras)bra(s);
  S.mao&&S.mao(g,po);
  g.restore();g.restore()}

// ---------- figurantes
const PEL=['#f1c9b2','#e8b08c','#c98a62','#9a5f3e','#6d4028','#e9d6ee','#f6dcd0','#b87a52'],COR=['#ff5a7a','#ffb13b','#38c6b4','#4f8cff','#9a5cff','#ff7ac2','#7ed957','#ff7a3c','#3ad0ff'],CBL=['#2a1a2e','#5a2f1c','#a8552a','#e8b04a','#ff6aa8','#4a6aff','#8a4adf','#e9e2f5','#35b79a','#c83a4a'];
function figur(i){const r=rnd(i*97+11),e=a=>a[floor(r()*a.length)],fem=r()<.5,uni=r()<.55,c=e(COR);const P={sem:i*1.7+2,fem,pele:e(PEL),cabelo:e(CBL),estilo:fem?e(['longo','franja','rabo','tranca','coque','cachos']):e(['curto','espeta','topete','cachos','moicano','curto','nerd']),olho:e(['#c22a4a','#4a8a3a','#3a6ad0','#8a4a22','#9a3ad0','#d08a1a']),rosto:fem?e(['oval','fino','redondo']):e(['oval','quadrado','redondo']),alt:.90+r()*.16,corpo:fem?{sw:76,ww:55,hw:66}:{sw:90+r()*12,ww:68+r()*14,hw:72+r()*8},
   roupa:uni?{t:'blazer',c1:'#8a1f4a',c2:'#ffffff',gravata:'#ffc23b'}:e([{t:'moletom',c1:c,c2:r()<.5?'#ffffff':null},{t:'camisa',c1:c,c2:r()<.5?luz(c,.6):null},{t:'colete',c1:c,c2:'#ffffff',manga:'#ffffff'}]),
   perna:fem&&r()<.6?{t:'saia',c:uni?'#3a2a6a':e(COR),m:e(['#2a2040','#f4eaff','#5a2a6a']),s:e(['#2a2040','#ffffff','#ff5a7a']),bota:r()<.5}:{t:'calca',c:e(['#3a4a8a','#2c2f55','#5a4a7a','#46607a']),s:e(['#ffffff','#ff5a7a','#3ad0ff','#ffc23b'])}};
  if(r()<.16)P.oculos={c:e(COR),r:37};if(r()<.14)P.fone=e(COR);if(fem&&r()<.3)P.laco=e(COR);if(!fem&&r()<.14)P.gorro=e(COR);if(fem)P.batom=e(['#c8284a','#b04a7a','#7a2a6a']);if(r()<.18)P.capa=e(['#5a1a5a','#3a2a7a','#8a1f3a']);if(r()<.35)P.mochila=e(COR);return P}

// ---------- elenco fixo
const EL={
 caio:{sem:1,caio:1,redonda:1,veias:1,pele:'#dc8f4c',cabelo:'#241016',estilo:'caio',olho:'#3f9d7c',rosto:'caio',alt:.98,olhoG:28,sobr:15,corSob:'#120810',corpo:{sw:84,ww:63,hw:66},roupa:{t:'polo',c1:'#c08a35',gola:'#ffbe2c',punho:'#e2a63c'},perna:{t:'calca',c:'#33508c',s:'#f4f4ff',cad:'#ff4d5e',sola:'#ff4d5e'},mochila:'#7a3a2a',medalhao:1},
 teo:{sem:1,pele:'#f3cdb6',cabelo:'#6b3a22',estilo:'nerd',olho:'#3f9a4a',rosto:'fino',sardas:1,alt:.97,corpo:{sw:80,ww:60,hw:64},roupa:{t:'colete',c1:'#2fa88f',c2:'#ffffff',c3:'#ffd257',manga:'#ffffff',punho:'#e6e2f2',borb:'#ff4d5e'},perna:{t:'calca',c:'#7a5a3e',s:'#ff4d5e'},oculos:{c:'#ffcf3a',r:43},mochila:'#ff8a2b',sobr:11,corSob:'#34170c'},
 mosca:{sem:2.3,pele:'#8a5434',cabelo:'#efe6ff',corSob:'#5a4868',estilo:'espeta',olho:'#b8701c',rosto:'redondo',alt:.88,cab:1.14,corpo:{sw:100,ww:92,hw:88},forte:1,roupa:{t:'moletom',c1:'#2fae5c',c2:'#ffffff'},perna:{t:'calca',c:'#4a3f8c',s:'#ff7a2c'},fone:'#ff5a2c',sobr:11},
 vo:{sem:6.6,fem:1,pele:'#e2b48c',cabelo:'#d9d4e6',corSob:'#8a849a',estilo:'coque',olho:'#7a5a2a',rosto:'redondo',alt:.80,cab:1.16,corpo:{sw:88,ww:86,hw:92},roupa:{t:'vestido',c1:'#8a4a9a',c2:'#ffc9dc'},oculos:{c:'#ffcf4a',r:37},batom:'#b04a5a',brinco:'#ffd257'},
 diretor:{frio:1,sem:7.7,pele:'#cfc4d8',cabelo:'#e6e6f2',corSob:'#b8b8cc',estilo:'topete',olho:'#c8922a',rosto:'quadrado',alt:1.14,forte:1,sobr:17,corpo:{sw:108,ww:84,hw:80},roupa:{t:'terno',c1:'#4a1a3a',lap:'#c02a4a',bot:'#ffd257'},perna:{t:'calca',c:'#2a1a36',s:'#1a1020'},capa:'#7a1030'},
 scarlet:{sem:3.1,fem:1,pele:'#f7dcd6',cabelo:'#e0243e',estilo:'longo',olho:'#8a35d8',rosto:'fino',olhoG:31,alt:.99,corpo:{sw:76,ww:52,hw:66},roupa:{t:'blazer',c1:'#6a2be0',c2:'#ffffff',gravata:'#ff3a6a',bot:'#ffd257'},perna:{t:'saia',c:'#ff3a6a',m:'#2c1a4a',s:'#2c1a4a',bota:1,x:'#ffffff'},batom:'#d0173c',sombra:'#b04aff',garg:'#2c1a4a',brinco:'#ffd257',unha:'#d0173c',corSob:'#8a1428',pinta:1},
 dante:{sem:4.2,pele:'#dcc3d6',cabelo:'#191528',estilo:'topete',olho:'#e02a2a',gato:1,rosto:'quadrado',alt:1.09,forte:1,corpo:{sw:106,ww:74,hw:72},roupa:{t:'couro',c1:'#2b2f52',c2:'#ff5a2a',punho:'#171a33'},perna:{t:'calca',c:'#1f2140',s:'#d02a3a',bota:1},brinco:'#e8ecff',sobr:12},
 luna:{sem:5.1,fem:1,lobo:1,pele:'#c98a5a',cabelo:'#b8542a',estilo:'cachos',olho:'#e8a010',olhoG:30,rosto:'redondo',alt:.95,presas:1,sardas:1,corpo:{sw:80,ww:58,hw:68},roupa:{t:'moletom',c1:'#ffb82e',c2:'#ffffff'},perna:{t:'calca',c:'#2f6a8a',s:'#ff5a7a'},batom:'#c0503a',corSob:'#6a2a14',brinco:'#5ae0d0'},
 enf:{sem:6.1,fem:1,pele:'#bfe6d2',cabelo:'#2fa8b8',estilo:'franja',olho:'#d0407a',rosto:'fino',alt:1.02,chapeu:'enf',corpo:{sw:80,ww:56,hw:70},roupa:{t:'vestido',c1:'#ffffff',c2:'#ff5a7a'},batom:'#d8285a',sombra:'#5ad0e0',brinco:'#ff3a5e',unha:'#d8285a',corSob:'#1a5a68'},
 coz:{sem:7.2,fem:1,forte:1,pele:'#c8b4e0',cabelo:'#8a3a4a',estilo:'coque',olho:'#7a3a1a',rosto:'redondo',alt:1.0,cab:1.16,chapeu:'coz',corpo:{sw:112,ww:108,hw:108},roupa:{t:'vestido',c1:'#e8483a',c2:'#ffffff'},batom:'#a01838',brinco:'#ffd257',sobr:15,corSob:'#4a1a24',pinta:1},
 aurora:{sem:9,fem:1,pele:'#dc8f4c',cabelo:'#241016',estilo:'cachos',olho:'#3f9d7c',olhoG:29,rosto:'oval',batom:'#b83a4a',redonda:1,alt:1.0,corSob:'#241016',corpo:{sw:80,ww:58,hw:68},roupa:{t:'blazer',c1:'#6a2be0',c2:'#ffffff',gravata:'#ff3a6a',bot:'#ffd257'},perna:{t:'saia',c:'#ff3a6a',m:'#2c1a4a',s:'#2c1a4a',bota:1,x:'#ffffff'},brinco:'#ffd257'},
 prof:{sem:5.4,fem:1,pele:'#d9e6d4',cabelo:'#7a3fb8',estilo:'coque',olho:'#2a9a8a',rosto:'fino',alt:1.07,corpo:{sw:78,ww:52,hw:66},roupa:{t:'vestido',c1:'#0f8f86',c2:'#ffcf4a'},oculos:{c:'#ff3a6a',r:36,gato:1},batom:'#8a1f5a',sombra:'#2ad0c0',brinco:'#ff3a6a',unha:'#8a1f5a'}};
module.exports={manga,forma,mecha,fios,createCanvas,Path2D,PI,cl,mx,sm,mix,som,luz,al,rnd,ruido,spl,cap,eli,cam,pinta,linha,cheio,ik,EX,exp_,expr,chv,pose,POSE,mao,boneco,figur,EL,TI,CAB};
if(require.main===module){const c=createCanvas(2000,1500),g=c.getContext('2d');g.fillStyle='#7f9ad8';g.fillRect(0,0,2000,1500);const L=[['caio','torto','mochila'],['mosca','gargalha','explica'],['scarlet','misterio','cinturaD'],['dante','deboche','cruza'],['prof','bravo','aponta']];
  L.forEach(([n,e,p],i)=>boneco(g,EL[n],{x:200+i*400,y:730,esc:.66,e:exp_(e),pose:pose(9,[[0,p]]),vira:[-.4,.3,0,.4,-.3][i],fala:{ab:i%2?.0:.5,lg:.3}},i*.7+.4));
  [['caio','apaixonado','coracao'],['vo','sorri','cintura'],['diretor','bravo','aponta']].forEach(([n,e,p],i)=>boneco(g,EL[n],{x:160+i*290,y:1470,esc:.66,e:exp_(e),pose:pose(9,[[0,p]])},1.1));
  for(let i=0;i<6;i++)boneco(g,figur(i+1),{x:960+i*190,y:1470,esc:.6,e:exp_(['feliz','curioso','gargalha','susto','sorri','desdem'][i]),anda:i%2?{f:.15*i,modo:'lado'}:0},i);
  const h_=createCanvas(1600,900),q=h_.getContext('2d');q.fillStyle='#1040c0';q.fillRect(0,0,1600,900);boneco(q,EL.caio,{x:400,y:2330,esc:2.2,e:exp_('susto'),vira:.12,rol:-.1},1.1);boneco(q,EL.scarlet,{x:1150,y:2330,esc:2.2,e:exp_('sorri'),vira:-.2},1.1);require('fs').writeFileSync('b2.jpg',h_.toBuffer('image/jpeg',90));
  require('fs').writeFileSync('b.jpg',c.toBuffer('image/jpeg',88))}
