// ---- thumbnail do episódio 2
const {GlobalFonts}=require('@napi-rs/canvas');GlobalFonts.registerFromPath('../fonte/package/files/luckiest-guy-latin-400-normal.woff2','Titulo');
{const c=createCanvas(1920,1080),g=c.getContext('2d'),T=2.35;TT=T;const cam0=()=>set({x:0,y:0,z:0,F:1000,hy:.5,r:0});
 raios(g,960,430,.1,'#5a1fc0','#8a35e0',22);g.save();g.beginPath();g.moveTo(1010,0);g.lineTo(1920,0);g.lineTo(1920,1080);g.lineTo(910,1080);g.clip();raios(g,960,430,.1,'#c01f4a','#ea3f6e',22);g.restore();brilha(g,960,420,900,'rgba(255,190,120,.9)',.8);cam0();
 g.save();g.translate(960,430);g.scale(1.0,1.0);sinoB(g,T,{gira:.05,bat:.6,den:g=>brilha(g,0,-120,460,'rgba(255,240,170,.95)',.9)});g.restore();
 for(const s of[-1,1]){g.save();g.translate(960+s*38,330+s*10);g.rotate(s*.13);g.beginPath();const z=[[0,-330],[-36,-120],[34,-30],[-34,80],[10,330]];g.moveTo(s*420,-340);z.forEach(q=>g.lineTo(...q));g.lineTo(s*420,340);g.clip();cora(g,0,10,6.6,'#ff2f5a');g.restore()}
 const ator2=(P,o)=>{const l=createCanvas(1920,1080),h=l.getContext('2d');boneco(h,P,{somb:0,...o},T);const s=createCanvas(1920,1080),k=s.getContext('2d');k.drawImage(l,0,0);k.globalCompositeOperation='source-in';k.fillStyle='#fff';k.fillRect(0,0,1920,1080);for(let i=0;i<24;i++){const a=i/24*2*PI;g.drawImage(s,11*cos(a),11*sin(a))}g.drawImage(l,0,0)};
 ator2(FE.caio,{x:380,y:2130,medalhao:1,esc:1.98,brilhoOlho:1,lagrima:1,e:{...exp_('triste'),lid:1.15},pose:pose(9,[[0,'peito']]),vira:.35,ox:.5,rol:.09});
 ator2(FE.scarlet,{x:1540,y:2130,esc:1.98,brilhoOlho:1,lagrima:.7,e:{...exp_('desdem')},pose:pose(9,[[0,"cruza"]]),vira:-.3,ox:-.6,rol:-.06,vento:3});
 const v=g.createRadialGradient(960,480,620,960,540,1250);v.addColorStop(0,'rgba(20,0,60,0)');v.addColorStop(1,'rgba(20,0,60,.6)');g.fillStyle=v;g.fillRect(0,0,1920,1080);
 const fx=(t,y,s,c1,c2)=>{g.save();g.translate(960,y);g.rotate(-.035);g.font=`${s}px Titulo`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.strokeStyle='#1a0838';g.lineWidth=s*.24;g.strokeText(t,0,s*.05);g.lineWidth=s*.17;g.strokeText(t,0,0);const q=g.createLinearGradient(0,-s*.5,0,s*.5);q.addColorStop(0,c1);q.addColorStop(1,c2);g.fillStyle=q;g.fillText(t,0,0);g.restore()};
 fx('ERA MENTIRA?',925,225,'#fff6b0','#ffae00');fs.writeFileSync('thumb3.jpg',c.toBuffer('image/jpeg',93))}
