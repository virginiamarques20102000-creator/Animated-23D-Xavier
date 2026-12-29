// colar no fim de ep2.js (depois de module.exports) e rodar com PF=l_ LARGO=1
{const {GlobalFonts}=require('@napi-rs/canvas');GlobalFonts.registerFromPath('../fonte/package/files/luckiest-guy-latin-400-normal.woff2','Titulo');
const c=createCanvas(1920,1080),g=c.getContext('2d'),T=1.3;TT=T;
g.fillStyle='#0c0a3a';g.fillRect(0,0,1920,1080);raios(g,960,560,.1,'#141a6a','#2438a8',22);brilha(g,960,560,1000,'rgba(90,200,255,.9)',.6);
const cont=(P,o,w=10,cor='#fff',pos)=>{const l=createCanvas(1920,1080),h=l.getContext('2d');boneco(h,P,{somb:0,...o},T);if(pos)pos(h);const s=createCanvas(1920,1080),k=s.getContext('2d');k.drawImage(l,0,0);k.globalCompositeOperation='source-in';k.fillStyle=cor;k.fillRect(0,0,1920,1080);for(let i=0;i<24;i++){const a=i/24*2*PI;g.drawImage(s,w*cos(a),w*sin(a))}g.drawImage(l,0,0)};
// turma rindo atrás
for(const[i,x,p,v]of[[1,250,'rir',.6],[2,1690,'rir',-.6],[13,545,'aponta',.6],[16,1390,'ombro',-.6]]){const e=exp_('gargalha');e.op=1;const l=createCanvas(1920,1080),h=l.getContext('2d');boneco(h,fig(i),{somb:0,x,y:1500+(i>9?-40:60),esc:1.32,e,vira:v,rol:v*.1,fala:{ab:1,lg:.3},pose:pose(9,[[0,p]])},T);h.globalCompositeOperation='source-atop';h.fillStyle='rgba(50,40,170,.38)';h.fillRect(0,0,1920,1080);g.drawImage(l,0,0)}
// Caio congelado, meio normal, meio pedra
const esc=1.72,y0=1900,X=960;const mk=P=>{const l=createCanvas(1920,1080),h=l.getContext('2d');boneco(h,P,{somb:0,x:X,y:y0,esc,frio:0,brilhoOlho:1,lagrima:1,e:{...exp_('triste'),lid:1.12,op:.12},pose:pose(9,[[0,'solto']]),vira:0},T);return l};
const A=mk({...FE.caio,medalhao:0}),B2=mk({...PED,cabelo:PED.cabelo});
const s=createCanvas(1920,1080),k=s.getContext('2d');k.drawImage(A,0,0);k.globalCompositeOperation='source-in';k.fillStyle='#fff';k.fillRect(0,0,1920,1080);for(let i=0;i<28;i++){const a=i/28*2*PI;g.drawImage(s,12*cos(a),12*sin(a))}
g.drawImage(A,0,0);g.save();g.beginPath();const Z=[[X+4,150],[X-14,300],[X+16,400],[X-10,520],[X+14,640],[X-12,780],[X+10,900],[X,1100]];g.moveTo(1920,0);g.lineTo(X,0);Z.forEach(q=>g.lineTo(...q));g.lineTo(1920,1100);g.clip();g.drawImage(B2,0,0);g.globalCompositeOperation='source-atop';g.restore();
// rachadura luminosa
for(const[w,cr]of[[16,'rgba(255,40,70,.45)'],[6,'#ffd0c0']]){g.strokeStyle=cr;g.lineWidth=w;g.lineJoin='round';g.beginPath();g.moveTo(X+2,250);Z.slice(1,5).forEach(q=>g.lineTo(...q));g.stroke()}
const ey=y0-860*esc;brilha(g,X+39*esc,ey,150,'rgba(255,20,40,1)',.8);
// coração metade vermelho, metade pedra
const hy=880;brilha(g,X,hy,330,'rgba(255,90,120,1)',.9);cora(g,X,hy,4.75,'#ffffff');for(const q of[-1,1]){g.save();g.translate(X+q*7,hy);g.rotate(q*.05);g.beginPath();const z=[[0,-240],[-16,-90],[16,-20],[-14,70],[4,240]];g.moveTo(q*400,-260);z.forEach(p=>g.lineTo(...p));g.lineTo(q*400,260);g.clip();cora(g,0,0,4.6,q<0?'#ff2348':'#8f8ba6');g.restore()}
// cubos de gelo voando
for(const[x,y,z,a]of[[70,820,58,.3],[215,985,66,.9],[400,900,40,.5],[560,1010,56,.2],[715,330,36,.7],[690,640,34,1.1],[1235,330,34,.4],[1245,620,38,.8],[1400,1000,60,.6],[1560,880,38,.2],[1700,1000,64,1.],[1860,840,56,.4]])cubo(g,x,y,z,a);
g.save();g.translate(X,y0);g.scale(esc,esc);gorroN(g);g.restore();
const V=g.createRadialGradient(960,540,560,960,540,1200);V.addColorStop(0,'rgba(8,0,40,0)');V.addColorStop(1,'rgba(8,0,40,.6)');g.fillStyle=V;g.fillRect(0,0,1920,1080);
const fx=(t,x,y,s,ro,c1,c2)=>{g.save();g.translate(x,y);g.rotate(ro);g.font=`${s}px Titulo`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.strokeStyle='#12042c';g.lineWidth=s*.27;g.strokeText(t,0,s*.05);g.strokeStyle='#fff';g.lineWidth=s*.10;g.strokeText(t,0,0);const q=g.createLinearGradient(0,-s*.5,0,s*.5);q.addColorStop(0,c1);q.addColorStop(1,c2);g.fillStyle=q;g.fillText(t,0,0);g.restore()};
fx('CORAÇÃO',385,150,175,-.05,'#fff27a','#ffa800');fx('DE GELO?',1535,150,175,.05,'#d8fbff','#38b8ff');
fs.writeFileSync('thumb6.jpg',c.toBuffer('image/jpeg',94))}
