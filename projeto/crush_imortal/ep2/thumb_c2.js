// ---- thumbnail do episódio 2
const {GlobalFonts}=require('@napi-rs/canvas');GlobalFonts.registerFromPath('../fonte/package/files/luckiest-guy-latin-400-normal.woff2','Titulo');
{const c=createCanvas(1920,1080),g=c.getContext('2d'),T=2.35;TT=T;const cam0=()=>set({x:0,y:0,z:0,F:1000,hy:.5,r:0});
 raios(g,960,430,.1,'#5a1fc0','#8a35e0',22);brilha(g,960,420,1000,'rgba(255,120,200,.9)',.8);cam0();
 for(const[x,y,r,a,k]of[[120,150,210,.2,'#ffb43a'],[1800,140,220,.5,'#ff6a8a'],[470,60,130,.1,'#5ad8c8'],[1460,60,130,.4,'#ffd257']])D_.engre(g,x,y,r,a,k);
 g.save();g.translate(960,1190);g.scale(.98,.88);D_.espelhoA(g,T,g=>{g.save();g.translate(0,240);g.scale(1.45,1.45);boneco(g,EL.aurora,{somb:0,brilhoOlho:1,e:{...exp_('panico')},pose:pose(9,[[0,'panico']]),lagrima:1,vira:0},T);g.restore()});g.restore();cam0();
 for(const[x,y,s]of[[640,110,2.4],[1290,110,2.3],[560,330,1.6],[1370,320,1.6]])morceg(g,x,y,s,x*.01,'#1d1140');
 const ator2=(P,o)=>{const l=createCanvas(1920,1080),h=l.getContext('2d');boneco(h,P,{somb:0,...o},T);const s=createCanvas(1920,1080),k=s.getContext('2d');k.drawImage(l,0,0);k.globalCompositeOperation='source-in';k.fillStyle='#fff';k.fillRect(0,0,1920,1080);for(let i=0;i<24;i++){const a=i/24*2*PI;g.drawImage(s,11*cos(a),11*sin(a))}g.drawImage(l,0,0)};
 ator2({...CMC,medalhao:1},{x:360,y:2130,esc:1.98,brilhoOlho:1,e:{...exp_('susto'),bl:.3},pose:pose(9,[[0,'peito']]),vira:.35,ox:.5,rol:.07});
 ator2(EL.scarlet,{x:1560,y:2130,esc:1.98,brilhoOlho:1,e:{...exp_('misterio')},pose:pose(9,[[0,'cinturaD']]),vira:-.35,ox:-.5,rol:-.07,vento:3});
 const v=g.createRadialGradient(960,480,620,960,540,1250);v.addColorStop(0,'rgba(20,0,60,0)');v.addColorStop(1,'rgba(20,0,60,.6)');g.fillStyle=v;g.fillRect(0,0,1920,1080);
 const fx=(t,y,s,c1,c2)=>{g.save();g.translate(960,y);g.rotate(-.035);g.font=`${s}px Titulo`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.strokeStyle='#1a0838';g.lineWidth=s*.24;g.strokeText(t,0,s*.05);g.lineWidth=s*.17;g.strokeText(t,0,0);const q=g.createLinearGradient(0,-s*.5,0,s*.5);q.addColorStop(0,c1);q.addColorStop(1,c2);g.fillStyle=q;g.fillText(t,0,0);g.restore()};
 fx('NÃO CONFIE NELA!',930,205,'#fff6b0','#ffae00');fs.writeFileSync('thumb2.jpg',c.toBuffer('image/jpeg',93))}
