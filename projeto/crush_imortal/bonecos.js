// bonecos.js — bonecos vetoriais articulados: cotovelo e joelho de verdade, mão com dedos, rosto que muda o tempo todo
const {createCanvas,Path2D}=require('@napi-rs/canvas');
const PI=Math.PI,{sin,cos,abs,min,max,sqrt,atan2,hypot,floor}=Math;
const cl=(x,a=0,b=1)=>max(a,min(b,x)),mx=(a,b,u)=>a+(b-a)*u,sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const TI='#1d1130';
const rgb=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),hx=v=>'#'+v.map(x=>cl(Math.round(x),0,255).toString(16).padStart(2,'0')).join('');
const mix=(a,b,u)=>{a=rgb(a);b=rgb(b);return hx(a.map((x,i)=>mx(x,b[i],u)))};
const som=(c,k=.34)=>mix(c,'#3a1a6a',k),luz=(c,k=.35)=>mix(c,'#fff2dc',k);
const al=(c,a)=>{const r=rgb(c);return `rgba(${r[0]},${r[1]},${r[2]},${a})`};
const rnd=s=>{let a=(s*2654435761)>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const ruido=(t,s)=>sin(t*1.7+s*3.1)*.5+sin(t*2.9+s*7.7)*.3+sin(t*5.3+s*1.3)*.2;
// curva suave; ponto [x,y,1] = ponta viva
function spl(P,fecha=true,n=6){
  const N=P.length,R=[],at=i=>fecha?P[(i+N)%N]:P[cl(i,0,N-1)];
  for(let i=0;i<(fecha?N:N-1);i++){let a=at(i-1),b=at(i),c=at(i+1),d=at(i+2);if(b[2])a=b;if(c[2])d=c;
    for(let j=0;j<n;j++){const t=j/n,t2=t*t,t3=t2*t;R.push([0,1].map(k=>.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t2+(3*b[k]-a[k]-3*c[k]+d[k])*t3)))}}
  if(!fecha)R.push(P[N-1].slice(0,2));return R}
function cap(p,q,r1,r2=r1,n=7){const a=atan2(q[1]-p[1],q[0]-p[0]),R=[];for(let i=0;i<=n;i++){const b=a+PI/2+PI*i/n;R.push([p[0]+r1*cos(b),p[1]+r1*sin(b)])}for(let i=0;i<=n;i++){const b=a-PI/2+PI*i/n;R.push([q[0]+r2*cos(b),q[1]+r2*sin(b)])}return R}
const eli=(x,y,rx,ry=rx,n=26,r=0)=>Array.from({length:n},(_,i)=>{const a=i/n*2*PI,c=cos(a)*rx,s=sin(a)*ry;return[x+c*cos(r)-s*sin(r),y+c*sin(r)+s*cos(r)]});
const area=P=>{let s=0;for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length];s+=a[0]*b[1]-b[0]*a[1]}return s};
function cam(polys){const p=new Path2D();for(let P of polys){if(area(P)<0)P=P.slice().reverse();P.forEach((q,i)=>i?p.lineTo(q[0],q[1]):p.moveTo(q[0],q[1]));p.closePath()}return p}
function pinta(g,polys,cor,o={}){const p=cam(polys),lw=o.lw??7;g.lineJoin='round';if(lw){g.strokeStyle=o.ti||TI;g.lineWidth=lw*2;g.stroke(p)}
  g.fillStyle=o.so||som(cor);g.fill(p);g.save();g.clip(p);const d=o.d??1;g.translate(-8*d,-7*d);if(o.br){g.save();g.clip(p);g.fillStyle=mix(cor,luz(cor,.7),o.br*1.6);g.fill(p);g.translate(13*d,11*d);g.fillStyle=cor;g.fill(p);g.restore()}else{g.fillStyle=cor;g.fill(p)}g.restore();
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
 aponta:{E:[-128,-392],D:[262,-660],me:'relax',md:'aponta'},peito:{E:[-128,-392],D:[-5,-610],eD:[150,-555],me:'relax',md:'aberta'},coracao:{E:[-14,-628],D:[16,-604],eE:[-158,-560],eD:[158,-556],me:'junto',md:'junto'},cruza:{E:[62,-560],D:[-62,-572],me:'junto',md:'junto'},
 cabeca:{E:[-128,-850],D:[128,-850],me:'garra',md:'garra'},boca:{E:[-128,-392],D:[40,-748],eD:[158,-590],me:'relax',md:'junto'},aceno:{E:[-128,-392],D:[190,-880],me:'relax',md:'aberta'},oculos:{E:[-128,-392],D:[96,-872],me:'relax',md:'aponta'},
 panico:{E:[-185,-720],D:[185,-720],me:'aberta',md:'aberta'},cabelo:{E:[-128,-392],D:[118,-905],me:'relax',md:'junto'},bandeja:{E:[-92,-500],D:[92,-500],me:'segura',md:'segura'},papel:{E:[-64,-545],D:[66,-545],eE:[-150,-520],eD:[150,-520],me:'segura',md:'segura'},rir:{E:[-30,-520],D:[60,-440],me:'aberta',md:'punho'},vitoria:{E:[-150,-900],D:[150,-900],me:'punho',md:'punho'},ombro:{E:[-128,-392],D:[215,-705],me:'relax',md:'segura'},queixo:{E:[-20,-486],D:[104,-748],eE:[-150,-545],eD:[168,-560],me:'junto',md:'relax'},voo:{E:[-175,-935],D:[175,-935],me:'punho',md:'punho'},paraTras:{E:[-128,-392],D:[-60,-690],me:'relax',md:'segura'},livro:{E:[-10,-540],D:[128,-392],me:'segura',md:'relax'}};
function pose(T,K,d=.2){let E=POSE[K[0][1]].E,D=POSE[K[0][1]].D,n=K[0][1],eE=POSE[n].eE,eD=POSE[n].eD,wE=eE?1:0,wD=eD?1:0;for(let i=1;i<K.length;i++){const x=(T-K[i][0])/d;if(x<=0)break;const u=x>=3?1:1-Math.exp(-3.2*x)*cos(2.6*x),p=POSE[K[i][1]];wE=mx(wE,p.eE?1:0,cl(u));wD=mx(wD,p.eD?1:0,cl(u));eE=p.eE||eE;eD=p.eD||eD;E=E.map((v,j)=>mx(v,p.E[j],u));D=D.map((v,j)=>mx(v,p.D[j],u));if(x>.35)n=K[i][1]}return{E,D,eE,eD,wE,wD,me:POSE[n].me,md:POSE[n].md}}

// ---------- cabelo
const CAB={};
const lote=(g,P,c,o)=>pinta(g,P,c,{br:.0,d:1,...o});
function brilho(g,c,y=-112,u=0,w=1){return h=>{h.globalAlpha=.55;h.strokeStyle=luz(c,.45);h.lineWidth=13*w;h.lineCap='round';h.beginPath();h.ellipse(u*24-10,y+70,86,74,0,PI*1.18,PI*1.55);h.stroke();h.lineWidth=7*w;h.beginPath();h.ellipse(u*24-10,y+70,86,74,0,PI*1.62,PI*1.72);h.stroke();h.globalAlpha=1}}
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

// ---------- cabeça
const FORMA={oval:[[0,120],[42,106],[82,58],[101,-6],[98,-70],[62,-118],[0,-134]],fino:[[0,124],[30,110],[74,58],[98,-4],[97,-70],[62,-118],[0,-134]],redondo:[[0,112],[54,104],[98,58],[110,-4],[100,-72],[62,-116],[0,-130]],quadrado:[[0,122],[48,116],[86,66],[102,-4],[98,-70],[62,-118],[0,-134]]};
function cabeca(g,P,e,T,S){
  const u=cl(S.vira||0,-1,1),pe=P.pele,sp=som(pe,.36),fx=x=>100*sin(Math.asin(cl(x/104,-1,1))+u*.52),seed=P.sem||1;
  const F=FORMA[P.rosto||'oval'],R=F.map(p=>[p[0]+u*(p[1]>40?15:3),p[1]]),L=F.slice(1,-1).reverse().map(p=>[-p[0]+u*(p[1]>40?15:3),p[1]]),est=CAB[P.estilo]||CAB.curto,b=(S.bal||0);
  // orelhas pontudas
  for(const s of[-1,1]){if(s*u>.75)continue;const x=s*98-u*9;pinta(g,[spl([[x-s*8,-22],[x+s*18,-30],[x+s*42,-56,1],[x+s*33,-6],[x+s*17,26],[x-s*6,34]])],pe,{lw:6,d:.6});cheio(g,spl([[x+s*6,-14],[x+s*17,-20],[x+s*31,-40,1],[x+s*23,-5],[x+s*12,14]]),mix(pe,'#d0486a',.32));if(P.brinco)pinta(g,[eli(x+s*13,40,6,8)],P.brinco,{lw:3,d:.2})}
  pinta(g,[spl([...R,...L])],pe,{lw:7.5,d:1.15,den:h=>{ // bochecha, sombra do cabelo
    const G=h.createLinearGradient(0,-130,0,-20);G.addColorStop(0,al(sp,.75));G.addColorStop(1,al(sp,0));h.fillStyle=G;h.fillRect(-140,-140,280,150);
    for(const s of[-1,1]){const x=fx(s*58),q=h.createRadialGradient(x,46,2,x,46,34);q.addColorStop(0,`rgba(255,70,110,${cl(.10+.48*e.bl)})`);q.addColorStop(1,'rgba(255,70,110,0)');h.fillStyle=q;h.fillRect(x-40,8,80,80);if(e.bl>.7)for(let i=-1;i<2;i++)linha(h,[[x+i*11-3,52],[x+i*11+3,40]],3,`rgba(230,40,90,${cl(e.bl-.6)*.8})`,false)}
    if(P.sardas)for(const[x,y]of[[-62,40],[-50,48],[-40,38],[40,38],[50,48],[62,40]])cheio(h,eli(fx(x),y,3,3,8),al('#a0502a',.65))}});
  // olhos
  const pis=((T*1.0+seed*1.37)%(2.6+(seed%3)*.5)),pc=pis<.13?abs(pis-.065)/.065:1,sac=k=>{const q=floor(T*1.6+seed+k*.3);return(rnd(q*13+seed*7+k)()-.5)};
  const lx=cl(e.lx+(S.ox||0)+sac(1)*.16,-1,1),ly=cl(e.ly+(S.oy||0)+sac(2)*.10,-1,1),fem=P.fem;
  for(const s of[-1,1]){const cx=fx(s*44),kx=sqrt(max(.2,1-((s*44/104+u*.52)**2)*.75)),rx=(P.olhoG||29)*kx,ry=(P.olhoG||29)*1.14,cy=4,op=cl(e.lid*pc,0.0,1.4),lw_=e.low*(.6)+(1-pc)*.4,sl=(e.bi<0?-e.bi*.55:-e.bi*.22)*s;
    const up=k=>cy+mx(ry*.55,-ry*.98,min(1.18,op)*.92)*Math.pow(max(0,1-k*k),.55)*1+(-sl*.5)*k*-1*.8,lo=k=>cy+ry*.92*(1-lw_*.85)*Math.pow(max(0,1-k*k),.6),K=Array.from({length:15},(_,i)=>-1+i/7);
    const U=K.map(k=>[cx+k*rx,min(up(k),lo(k))]),D=K.map(k=>[cx+k*rx,lo(k)]);
    if(op>.12){const poly=[...U,...D.slice().reverse()],p=cam([poly]);g.fillStyle='#ffffff';g.fill(p);g.save();g.clip(p);const ix=cx+lx*rx*.46,iy=cy+ly*ry*.42+1,ir=18.5*(fem?1.06:1)*min(1.05,kx+.12),q=g.createRadialGradient(ix,iy+6,2,ix,iy,ir);q.addColorStop(0,luz(P.olho,.5));q.addColorStop(.55,P.olho);q.addColorStop(1,som(P.olho,.62));cheio(g,eli(ix,iy,ir+2.4,ir+2.4),TI);g.fillStyle=q;g.fill(cam([eli(ix,iy,ir,ir)]));cheio(g,eli(ix,iy,8.6*e.pu,(P.gato?11.5:8.6)*e.pu),'#14091c');cheio(g,eli(ix-6.5,iy-7.5,5.8,5.8,14),'#ffffff');cheio(g,eli(ix+6.5,iy+7,2.8,2.8,10),'rgba(255,255,255,.85)');
      g.globalAlpha=.28;g.fillStyle='#4a2a7a';g.fill(cam([[...U,...U.slice().reverse().map(q=>[q[0],q[1]+9])]]));g.globalAlpha=1;g.restore();linha(g,D.slice(2,-2),2.6,som(pe,.62),false)}
    linha(g,U.map(q=>[q[0],q[1]-1]),fem?7.5:6,TI,false);
    if(op<.95&&op>.12)linha(g,U.slice(2,-2).map(q=>[q[0],q[1]-9]),2.6,som(pe,.55),false);
    if(fem){const o=s>0?U[14]:U[0];for(const[i,l]of[[0,17],[1,14],[2,11]]){const q=s>0?U[14-i*2]:U[i*2];linha(g,[[q[0],q[1]-1],[q[0]+s*l*.85,q[1]-l*.75-i*2]],4.6-i*.6,TI,false)}
      if(P.sombra&&op<1.2){g.globalAlpha=.38;g.fillStyle=P.sombra;g.fill(cam([[...U.map(q=>[q[0],q[1]-3]),...U.slice().reverse().map((q,i)=>[q[0]+s*3,q[1]-15])]]));g.globalAlpha=1}}
}
  // nariz
  const nx=fx(3);linha(g,[[nx+u*6-1,20],[nx+u*13+4,38],[nx+u*8-3,45]],4.4,som(pe,.62));cheio(g,eli(nx+u*8+7,46,5,2.6,10),al(som(pe,.7),.35));
  // boca: formato vem da fala + expressão
  const fa=S.fala||{ab:0,lg:0},ab=cl(max(e.op*(1-min(1,fa.ab*3)*.75),fa.ab*1.0),0,1.1),wi=e.wi*.8+fa.lg*.30*min(1,fa.ab*4),mcx=fx(0)+u*7+e.sk*5,mcy=75+ab*2,hw=31*(1+wi*.55),cu=e.sm*13+ruido(T*1.1,seed+9)*.8,cL=cu*(e.sk<0?1-e.sk*.5:1-e.sk*.55),cR=cu*(e.sk>0?1+e.sk*.6:1+e.sk*.4);
  const A=[mcx-hw*(1-u*.10),mcy-cL*.8],B=[mcx+hw*(1+u*.10),mcy-cR*.8],mt=mcy+cu*.35-ab*7,mb=mcy+cu*.35+ab*40+(ab>.03?3:0);
  if(ab>.05){const Up=spl([A,[mx(A[0],B[0],.28),mx(A[1],mt,.85)],[mx(A[0],B[0],.5),mt+1],[mx(A[0],B[0],.72),mx(B[1],mt,.85)],B],false,5),Dn=spl([B,[mx(A[0],B[0],.8),mx(B[1],mb,.80)],[mx(A[0],B[0],.5),mb],[mx(A[0],B[0],.2),mx(A[1],mb,.80)],A],false,5),poly=[...Up,...Dn];
    pinta(g,[poly],'#5a0f2c',{lw:fem?6:4.6,ti:fem&&P.batom?P.batom:TI,d:0,so:'#5a0f2c',den:h=>{cheio(h,eli(mcx,mb+3,hw*.62,ab*20+4),'#ef5a78');const dh=5+min(9,ab*17);h.fillStyle='#fff';h.beginPath();Up.forEach((q,i)=>i?h.lineTo(q[0],q[1]):h.moveTo(q[0],q[1]));Up.slice().reverse().forEach(q=>h.lineTo(q[0],q[1]+dh));h.fill();for(const s of[-1,1]){const x=mcx+s*hw*.44,y=mt+dh+cu*-.08;h.beginPath();h.moveTo(x-6.5,y-3);h.lineTo(x+6.5,y-3);h.lineTo(x+s*1,y+11+3*ab);h.fill()}if(ab>.55&&e.wi>.2){h.fillStyle='#f2eefc';h.fillRect(mcx-hw*.5,mb-7,hw,9)}}});
    if(fem&&P.batom)linha(g,Up,2.2,TI,false)}
  else{const M=spl([A,[mx(A[0],B[0],.5),mcy+cu*.42],B],false,8);if(fem&&P.batom){linha(g,M,9.5,P.batom,false);linha(g,M,3,TI,false)}else linha(g,M,5.4,TI,false);if(e.sm>.4)for(const[q,s]of[[A,-1],[B,1]])linha(g,[[q[0]+s*2,q[1]-5],[q[0]+s*5,q[1]+4]],3.6,TI,false);
    if(e.fg>.3||S.presa)for(const s of[-1,1]){if(S.presa)e.fg=S.presa;const x=mcx+s*hw*.48,y=mcy+cu*.18;pinta(g,[[[x-6,y],[x+6,y],[x,y+14*e.fg]]],'#ffffff',{lw:2.6,d:0,so:'#ffffff'})}}
  if(fem&&P.pinta)cheio(g,eli(fx(38),70,3.2,3.2,8),TI);
  // óculos
  if(P.oculos){const q=P.oculos,r=q.r||40;for(const s of[-1,1]){const cx=fx(s*44),k=1-max(0,s*u)*.22;const pp=q.gato?spl([[cx-r*k,-14],[cx,-26],[cx+r*k+(s>0?10:0),-34+(s<0?20:0),1],[cx+r*.8*k,24],[cx,34],[cx-r*.8*k,24]].map(p=>s<0?[2*cx-p[0],p[1]]:p)):eli(cx,5,r*k,r);
      g.save();g.clip(cam([pp]));g.fillStyle='rgba(190,235,255,.16)';g.fillRect(cx-60,-50,120,110);const rf=((T*.25+seed*.3)%1)*160-80;g.fillStyle='rgba(255,255,255,.30)';for(const[a,w]of[[-14,13],[8,5]]){g.beginPath();g.moveTo(cx+a+rf*.12,-50);g.lineTo(cx+a+w+rf*.12,-50);g.lineTo(cx+a+w-34+rf*.12,60);g.lineTo(cx+a-34+rf*.12,60);g.fill()}g.restore();g.strokeStyle=TI;g.lineWidth=13;g.stroke(cam([pp]));g.strokeStyle=q.c;g.lineWidth=6.5;g.stroke(cam([pp]))}
    const a=fx(-44)+r*(1-max(0,-u)*.22),b_=fx(44)-r*(1-max(0,u)*.22);if(b_>a)linha(g,[[a,-2],[(a+b_)/2,-8],[b_,-2]],8,TI);linha(g,[[fx(-44)-r*.98,-4],[-101-u*8,-12]],8,TI,false);linha(g,[[fx(44)+r*.98,-4],[101-u*8,-12]],8,TI,false)}
  est.f&&est.f(g,P.cabelo,u,b*.5);
  for(const s of[-1,1]){const fem=P.fem;        const j=ruido(T*1.3,seed+s)*1.6,bi=-50-e.bi*.95+j,bo=-46-e.bo*.95-(s*e.sk>0?9*abs(e.sk):0),w=fem?6.5:(P.sobr||9.5),xi=fx(s*17),xm=fx(s*46),xo=fx(s*80);const B=[[xi,bi+w*.5],[xi,bi-w*.6],[xm,(bi+bo)/2-9-w*.7],[xo,bo+4,1],[xm,(bi+bo)/2-9+w*.6]];cheio(g,spl(B),P.corSob||som(P.cabelo,.45))}
  if(P.fone){g.strokeStyle=TI;g.lineWidth=26;g.beginPath();g.ellipse(0,-24,122,146,0,PI*1.06,PI*1.94);g.stroke();g.strokeStyle=P.fone;g.lineWidth=13;g.beginPath();g.ellipse(0,-24,122,146,0,PI*1.06,PI*1.94);g.stroke();for(const s of[-1,1])pinta(g,[spl([[s*108,-44],[s*136,-40],[s*140,20],[s*108,30]])],P.fone,{lw:6,d:.5})}
  if(P.laco)pinta(g,[spl([[60,-150],[20,-184,1],[26,-128,1]]),spl([[60,-150],[104,-180,1],[100,-124,1]]),eli(61,-152,11,11)],P.laco,{lw:5,d:.5});
  if(P.gorro)pinta(g,[spl([[-112,-62],[-108,-120],[-60,-168],[0,-180],[60,-168],[108,-120],[112,-62],[0,-86]]),spl([[-116,-84],[116,-84],[116,-52],[0,-72],[-116,-52]])],P.gorro,{lw:7,d:1})}

// ---------- corpo
function boneco(g,P,S,T){const e=S.e||exp_('neutro'),k=(S.esc||1)*(P.alt||1),d=S.dir||1,seed=P.sem||1,C=P.corpo||{sw:88,ww:66,hw:70},R=P.roupa,res=sin(T*2.1+seed)*2.2,vento=S.vento||0;
  g.save();g.translate(S.x||0,S.y||0);g.scale(k*d,k);
  if(S.somb!==0&&!S.semPerna){const q=g.createRadialGradient(0,0,6,0,0,150);q.addColorStop(0,'rgba(30,10,60,.42)');q.addColorStop(1,'rgba(30,10,60,0)');g.save();g.scale(1,.17);g.fillStyle=q;g.beginPath();g.arc(0,0,150,0,7);g.fill();g.restore()}
  // pernas
  const an=S.anda,HY=-428,f=an?an.f:0,hb=an?abs(sin(f*2*PI))*-9*(an.a??1):res*.4,qx=(S.qx||0)+(an?0:ruido(T*.5,seed)*5),pes=[];
  for(const s of[-1,1]){let fxx=s*(S.aberto||38)*1.0+(s>0?6:-6),fy=0;if(an){const p=((f+(s>0?.5:0))%1+1)%1,A=(an.a??1);if(an.modo==='frente'){fxx=s*34;fy=-max(0,sin(p*2*PI))*46*A}else{const S_=74*A;if(p<.58)fxx=mx(S_,-S_,p/.58);else{const w=(p-.58)/.42;fxx=mx(-S_,S_,w*w*(3-2*w));fy=-sin(w*PI)*44*A}}}pes.push([fxx,fy])}
  const calca=P.perna||{t:'calca',c:'#2c2f55',s:'#ffffff'},saia=calca.t==='saia',vest=R.t==='vestido';
  g.save();g.translate(qx,hb+(S.agacha||0));const perna=(s,i)=>{const H=[s*30,HY],F=[pes[i][0]-qx,pes[i][1]-46-hb-(S.agacha||0)],[K,Z]=ik(H,F,192,192,an&&an.modo!=='frente'?-1:s>0?-1:1);const fr_=an&&an.modo==='frente';if(fr_)K[0]=mx((H[0]+Z[0])/2,K[0],.16)+s*2;const c=saia?calca.m:calca.c;membro(g,H,K,Z,saia?[29,22,17]:[38,31,25],c,{lw:7,br:saia?.2:.3,dobra:!saia});
      const a=an&&an.modo!=='frente'?(pes[i][1]<-4?-.35*min(1,-pes[i][1]/30):0):0;g.save();g.translate(Z[0],Z[1]+16);g.rotate(-a);const sx=an&&an.modo!=='frente'?1:s*(fr_?.15:.62),sc=calca.s;const L=78;
      const sh=spl([[-22,-26],[18,-26],[26+sx*10,-8],[sx>0?8+L*sx:22,8],[sx>0?10+L*sx:26,27],[sx<0?-10+L*sx:-26,27],[sx<0?-8+L*sx:-24,6]]);if(calca.bota)pinta(g,[cap([0,-70],[0,-10],25,23)],sc,{lw:7});pinta(g,[sh],sc,{lw:7,d:.8,den:h=>{h.fillStyle=calca.sola||'#fff';h.fillRect(-90,17,180,14)}});if(!calca.bota)for(const y of[-14,-4])linha(g,[[-6+sx*18,y],[12+sx*18,y+3]],4,calca.cad||'#ffffff',false);g.restore()};
  if(!vest&&!S.semPerna){perna(-1,0);perna(1,1)}
  g.restore();
  // tronco
  g.save();g.translate(qx,HY+hb+(S.agacha||0));g.rotate((S.incl||0)+ruido(T*.6,seed+4)*.010);g.translate(0,-HY);
  const sob=S.ombro||0,bal=ruido(T*1.4,seed+2)*5+vento*9+(an?sin(f*4*PI)*7:0),vr=S.vira||0;
  const Kp=S.capa||P.capa;if(Kp){const w=bal*3;pinta(g,[spl([[-70,-722],[70,-722],[150+w,-420],[168+w*1.6,-120],[90+w*1.7,-96],[0+w*1.6,-128],[-90+w*1.7,-96],[-168+w*1.6,-120],[-150+w,-420]])],Kp,{d:1.4})}
  const hy=-866+res*.6+sob*.4-(S.pesc||0),hr=(S.rol||0)+e.hr*1+ruido(T*.8,seed+5)*.018,cab=h=>{g.save();g.translate(vr*8,-752+res*.5-(S.pesc||0));g.rotate(hr);g.translate(0,-118);const z=P.cab||1.08;g.scale(z,z);h();g.restore()};
  if(CAB[P.estilo]&&CAB[P.estilo].t)cab(()=>CAB[P.estilo].t(g,P.cabelo,vr,bal));
  const po=S.pose||pose(0,[[0,'solto']]),bra=(s)=>{const H=[s*(C.sw-15),-690+sob+res*.5],M_=s<0?po.E:po.D,sw=an&&!S.trava?sin(f*2*PI+(s>0?0:PI))*(an.modo==='frente'?20:64)*(an.a??1):0,tg=[M_[0]+ruido(T*.9,seed+s*3)*5+sw,M_[1]+ruido(T*1.1,seed+s*5)*5-abs(sw)*.2+res],cz=M_[0]*s<20,sg=cz?-1:mx(-1,1,max(sm(120,185,abs(M_[0])),sm(-690,-760,M_[1]))),BR=braco(H,tg,150,142,s*sg),xe=s<0?po.eE:po.eD,we=s<0?po.wE:po.wD,E_=xe&&we>.01?[mx(BR[0][0],xe[0],we),mx(BR[0][1],xe[1]+res,we)]:BR[0],W_=xe&&we>.01?[mx(BR[1][0],tg[0],we),mx(BR[1][1],tg[1],we)]:BR[1];const a=atan2(W_[1]-E_[1],W_[0]-E_[0]),mc=R.manga||R.c1,curta=R.curta;
      const w=S['giro'+(s<0?'E':'D')]||0;mao(g,W_,a+w,(s>0?1:-1)*(M_[1]<-640?-1:1)*-1,s<0?po.me:po.md,P.pele,(P.mao||1.16),P.unha);
      if(curta){membro(g,H,E_,W_,[23,19,15],P.pele,{dobra:false});const m=[mx(H[0],E_[0],.55),mx(H[1],E_[1],.55)];pinta(g,[cap(H,m,33,33)],mc,{br:.3})}
      else{membro(g,H,E_,W_,P.forte?[36,30,24]:[32,27,21],mc);const p=[mx(E_[0],W_[0],.88),mx(E_[1],W_[1],.88)],q=[mx(E_[0],W_[0],1.02),mx(E_[1],W_[1],1.02)];pinta(g,[cap(p,q,P.forte?25:22.5,P.forte?25:22.5,8)],R.punho||som(mc,.25),{lw:6,d:.5})}
      if(R.t==='couro'&&!curta)linha(g,[[H[0]-s*8,H[1]-22],[H[0]+s*20,H[1]-6]],4,luz(mc,.3))};
  const atras=S.bracoAtras||0;if(atras)bra(atras);
  // pescoço
  if(!P.gola)pinta(g,[cap([0,-690],[vr*6,-770],P.fem?24:29,P.fem?23:28)],som(P.pele,.16),{lw:7});
  // roupa
  const y0=-722+sob*.8+res*.4,sw=C.sw*(1+res*.0022),T0=[[-26,y0-4],[-sw*.72,y0+8],[-sw,y0+38],[-sw*.93,y0+110],[-C.ww,-540],[-C.hw,-428],[-C.hw*.98,-400],[C.hw*.98,-400],[C.hw,-428],[C.ww,-540],[sw*.93,y0+110],[sw,y0+38],[sw*.72,y0+8],[26,y0-4]];
  if(vest){const w=bal*1.6;pinta(g,[spl([...T0.slice(0,5),[-C.hw*1.1,-420],[-C.hw*1.7+w,-150],[-C.hw*1.9+w,-14],[0+w,4],[C.hw*1.9+w,-14],[C.hw*1.7+w,-150],[C.hw*1.1,-420],...T0.slice(9)])],R.c1,{br:.4,d:1.3,den:h=>{for(const x of[-70,-20,40,90])linha(h,[[x*.5,-420],[x+w*.6,-200],[x*1.25+w,0]],5,som(R.c1,.55));h.fillStyle=R.c2;h.fillRect(-120,-548,240,30)}});pinta(g,[spl([[-46,y0-14],[0,y0+34],[46,y0-14],[64,y0+16],[0,y0+84,1],[-64,y0+16]])],R.c2,{lw:5,d:.6});pinta(g,[eli(0,y0+62,13,15)],'#ff3a5a',{lw:4,d:.4,br:.5})}
  else{
   const vx=vr*9;pinta(g,[spl(T0)],R.c1,{br:.4,d:1.35,den:h=>{const V=(cor,w,y)=>cheio(h,[[vx-w,-760],[vx+w,-760],[vx,y]],cor);
     if(R.t==='blazer'||R.t==='couro'){V(R.c2,R.t==='couro'?56:44,-520);if(R.t==='couro'){h.fillStyle=som(R.c2,.4);h.fillRect(vx-6,-690,0,0);V(R.c2,46,-420)}
       if(R.gravata){cheio(h,[[vx-10,-706],[vx+10,-706],[vx+15,-610],[vx,-580],[vx-15,-610]],R.gravata);cheio(h,[[vx-13,-722],[vx+13,-722],[vx+8,-698],[vx-8,-698]],som(R.gravata,.2))}
       for(const s of[-1,1]){const lp=[[vx+s*30,-732],[vx+s*62,-716],[vx+s*(R.t==='couro'?64:54),-640],[vx+s*8,-540]];g.fillStyle=som(R.lap||R.c1,.18);h.fill(cam([lp]));linha(h,[lp[3],lp[2],lp[1]],4,TI,false);linha(h,[lp[0],lp[3]],4,TI,false)}linha(h,[[vx,-540],[vx+2,-396]],4.5,TI,false);if(R.t==='blazer'){for(const y of[-510,-462])cheio(h,eli(vx+13,y,6,6,12),R.bot||'#ffd257');cheio(h,spl([[sw*.36,-660],[sw*.66,-660],[sw*.64,-625],[sw*.5,-608,1],[sw*.37,-625]]),R.bras||'#ffd257')}else{linha(h,[[-C.ww*.9,-470],[-C.ww*.35,-486]],5,'#d8dcef',false);linha(h,[[C.ww*.9,-470],[C.ww*.35,-486]],5,'#d8dcef',false);linha(h,[[vx+4,-530],[vx+6,-400]],3,'#d8dcef',false)}}
     else if(R.t==='colete'){V(R.c2,58,-600);linha(h,[[vx-58,-760],[vx,-600],[vx+58,-760]],8,som(R.c1,.35),false);h.fillStyle=R.c3||luz(R.c1,.4);for(let i=0;i<9;i++)for(const y of[-520]){cheio(h,[[-108+i*27,y],[-94+i*27,y-15],[-80+i*27,y],[-94+i*27,y+15]],R.c3||luz(R.c1,.4))}h.fillStyle=som(R.c1,.3);h.fillRect(-120,-418,240,20)}
     else if(R.t==='moletom'){h.fillStyle=som(R.c1,.3);h.fillRect(-120,-420,240,24);cheio(h,spl([[-44,-500],[44,-500],[58,-430],[-58,-430]]),som(R.c1,.18));if(R.c2){h.fillStyle=R.c2;h.fillRect(-140,-600,280,34)}for(const s of[-1,1])linha(h,[[vx+s*16,-712],[vx+s*19,-650]],5,'#ffffff',false)}
     else{linha(h,[[vx,-720],[vx,-398]],4,som(R.c1,.5),false);for(const y of[-650,-590,-530,-470])cheio(h,eli(vx+8,y,5,5,10),R.bot||'#ffffff');if(R.c2){h.fillStyle=R.c2;for(let i=0;i<5;i++)h.fillRect(-140,-690+i*66,280,14)}}}});
   if(R.t==='moletom')pinta(g,[spl([[-64,y0+22],[-52,y0-32],[0,y0-16],[52,y0-32],[64,y0+22],[0,y0+50]])],som(R.c1,.10),{lw:6,d:.8});
   else if(R.t!=='couro'&&!P.gola){for(const s of[-1,1])pinta(g,[[[vx+s*4,y0+8],[vx+s*30,y0-26],[vx+s*50,y0-2],[vx+s*26,y0+36]]],R.gola||'#ffffff',{lw:5,d:.5})}
   if(R.borb)pinta(g,[[[vx,y0+14],[vx-32,y0-4],[vx-32,y0+34]],[[vx,y0+14],[vx+32,y0-4],[vx+32,y0+34]],eli(vx,y0+15,9,10)],R.borb,{lw:5,d:.5});
   if(P.garg)linha(g,[[-23,-734],[vr*3,-727],[23,-734]],9,P.garg);
   if(saia&&!S.semPerna){const w=bal*1.2+(an?sin(f*4*PI)*8:0),q=calca.c;pinta(g,[spl([[-C.hw*.96,-436],[C.hw*.96,-436],[C.hw*1.5+w,-262],[C.hw*.7+w,-250],[0+w,-256],[-C.hw*.7+w,-250],[-C.hw*1.5+w,-262]])],q,{br:.3,den:h=>{for(let i=-3;i<4;i++)linha(h,[[i*19,-430],[i*33+w,-245]],4,som(q,.6),false);h.fillStyle=calca.x||luz(q,.4);h.globalAlpha=.8;h.save();h.fillRect(-160,-286,320,9);h.restore();h.globalAlpha=1}});pinta(g,[[[-C.hw*.99,-446],[C.hw*.99,-446],[C.hw,-422],[-C.hw,-422]]],som(q,.35),{lw:5,d:.4})}
   if(P.mochila)for(const s of[-1,1])pinta(g,[spl([[s*70,y0+6],[s*48,y0+2],[s*46,y0+110],[s*62,-540],[s*82,-548],[s*70,y0+110]])],P.mochila,{lw:5,d:.6})}
  cab(()=>cabeca(g,P,e,T,{...S,bal}));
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
 teo:{sem:1,pele:'#f3cdb6',cabelo:'#6b3a22',estilo:'nerd',olho:'#3f9a4a',rosto:'fino',sardas:1,alt:.97,corpo:{sw:80,ww:60,hw:64},roupa:{t:'colete',c1:'#2fa88f',c2:'#ffffff',c3:'#ffd257',manga:'#ffffff',punho:'#e6e2f2',borb:'#ff4d5e'},perna:{t:'calca',c:'#7a5a3e',s:'#ff4d5e'},oculos:{c:'#ffcf3a',r:43},mochila:'#ff8a2b',sobr:11,corSob:'#34170c'},
 mosca:{sem:2.3,pele:'#8a5434',cabelo:'#231420',estilo:'cachos',olho:'#a8601c',rosto:'redondo',alt:.84,cab:1.18,corpo:{sw:102,ww:96,hw:92},forte:1,roupa:{t:'moletom',c1:'#ffc42e',c2:'#7a3cff'},perna:{t:'calca',c:'#3f57b8',s:'#ffffff'},fone:'#29d3c2',sobr:12},
 scarlet:{sem:3.1,fem:1,pele:'#f7dcd6',cabelo:'#e0243e',estilo:'longo',olho:'#8a35d8',rosto:'fino',olhoG:31,alt:.99,corpo:{sw:76,ww:52,hw:66},roupa:{t:'blazer',c1:'#6a2be0',c2:'#ffffff',gravata:'#ff3a6a',bot:'#ffd257'},perna:{t:'saia',c:'#ff3a6a',m:'#2c1a4a',s:'#2c1a4a',bota:1,x:'#ffffff'},batom:'#d0173c',sombra:'#b04aff',garg:'#2c1a4a',brinco:'#ffd257',unha:'#d0173c',corSob:'#8a1428',pinta:1},
 dante:{sem:4.2,pele:'#dcc3d6',cabelo:'#191528',estilo:'topete',olho:'#e02a2a',gato:1,rosto:'quadrado',alt:1.09,forte:1,corpo:{sw:106,ww:74,hw:72},roupa:{t:'couro',c1:'#2b2f52',c2:'#ff5a2a',punho:'#171a33'},perna:{t:'calca',c:'#1f2140',s:'#d02a3a',bota:1},brinco:'#e8ecff',sobr:12},
 prof:{sem:5.4,fem:1,pele:'#d9e6d4',cabelo:'#7a3fb8',estilo:'coque',olho:'#2a9a8a',rosto:'fino',alt:1.07,corpo:{sw:78,ww:52,hw:66},roupa:{t:'vestido',c1:'#0f8f86',c2:'#ffcf4a'},oculos:{c:'#ff3a6a',r:36,gato:1},batom:'#8a1f5a',sombra:'#2ad0c0',brinco:'#ff3a6a',unha:'#8a1f5a'}};
module.exports={createCanvas,Path2D,PI,cl,mx,sm,mix,som,luz,al,rnd,ruido,spl,cap,eli,cam,pinta,linha,cheio,ik,EX,exp_,expr,chv,pose,POSE,mao,boneco,figur,EL,TI,CAB};
if(require.main===module){const c=createCanvas(2000,1500),g=c.getContext('2d');g.fillStyle='#ffd9c0';g.fillRect(0,0,2000,1500);const L=[['teo','torto','mochila'],['mosca','gargalha','explica'],['scarlet','misterio','cinturaD'],['dante','deboche','cruza'],['prof','bravo','aponta']];
  L.forEach(([n,e,p],i)=>boneco(g,EL[n],{x:200+i*400,y:730,esc:.66,e:exp_(e),pose:pose(9,[[0,p]]),vira:[-.4,.3,0,.4,-.3][i],fala:{ab:i==0?.5:0,lg:.3}},i*.7+.4));
  [['teo','apaixonado','coracao'],['scarlet','sorri','cabelo'],['teo','panico','cabeca']].forEach(([n,e,p],i)=>boneco(g,EL[n],{x:160+i*290,y:1470,esc:.66,e:exp_(e),pose:pose(9,[[0,p]])},1.1));
  for(let i=0;i<6;i++)boneco(g,figur(i+1),{x:960+i*190,y:1470,esc:.6,e:exp_(['feliz','curioso','gargalha','susto','sorri','desdem'][i]),anda:i%2?{f:.15*i,modo:'lado'}:0},i);
  require('fs').writeFileSync('b.jpg',c.toBuffer('image/jpeg',88))}
