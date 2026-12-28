const T=10,TAU=Math.PI*2,$=q=>document.querySelector(q);
let sd=5;const R=()=>(sd=(sd*16807)%2147483647)/2147483647, U=(a,b)=>a+R()*(b-a);
function GL(c,fs){const g=c.getContext('webgl',{preserveDrawingBuffer:true,premultipliedAlpha:true});const p=g.createProgram();
 for(const[t,s]of[[g.VERTEX_SHADER,'attribute vec2 a;varying vec2 u;void main(){u=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0,1);}'],[g.FRAGMENT_SHADER,'precision highp float;varying vec2 u;uniform float t;uniform sampler2D x;\n'+fs]]){const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);if(!g.getShaderParameter(h,g.COMPILE_STATUS))throw g.getShaderInfoLog(h);g.attachShader(p,h)}
 g.linkProgram(p);g.useProgram(p);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(p,0,'a');const l=g.getAttribLocation(p,'a');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
 const ut=g.getUniformLocation(p,'t');return{g,draw(t){g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.uniform1f(ut,t);g.drawArrays(g.TRIANGLE_STRIP,0,4)}}}
const bg=GL($('#bg'),`
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float F(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
float smoke(vec2 p,float s){vec2 q=p*vec2(2.2,3.4)+vec2(-s*.13,s*.05);return F(q+1.6*F(q*1.1+vec2(0,s*.12)));}
float fire(vec2 p,float s){vec2 q=vec2(p.x*7.,p.y*5.+s*1.5);return F(q+.8*F(q*1.7+s*.4));}
void main(){vec2 p=vec2(u.x*1080.,u.y*1920.);float w=t/10.;
 vec3 c=mix(vec3(.75,.09,.18),vec3(.33,.035,.1),smoothstep(0.,620.,distance(p,vec2(600,480))));c=mix(c,vec3(.05,.006,.022),smoothstep(420.,1250.,distance(p,vec2(600,480))));
 float d=distance(p,vec2(600,515)),pul=.5+.5*sin(w*6.2832*2.);
 c+=vec3(1.,.3,.13)*exp(-max(d-310.,0.)/(70.+45.*pul))*.75*smoothstep(305.,312.,d);
 vec2 m=(p-vec2(600,515))/310.;float cr=F(m*2.3+9.);vec3 mo=mix(vec3(1.,.93,.78),vec3(.98,.62,.36),smoothstep(.0,1.05,length(m)))*(.72+.5*smoothstep(.25,.62,cr));
 c=mix(c,mo*(.95+.07*pul),smoothstep(311.,309.,d));
 vec2 s=p/1080.;float k=smoothstep(0.,1.,w);
 float a=mix(smoke(s,t+10.),smoke(s,t),k);a=smoothstep(.42,.85,a);
 c=mix(c,vec3(.72,.07,.16),a*.62*(d<310.?.6:1.)*smoothstep(1000.,800.,p.y));
 float y=(1920.-p.y)/330.;float f=mix(fire(s,t+10.),fire(s,t),k);f=clamp(f*1.75-y*1.05-.12,0.,1.)*step(y,1.4);
 
 gl_FragColor=vec4(c,1);}`);
const fig=GL($('#fig'),`
float g(vec2 p,vec2 c,vec2 r){vec2 q=(p-c)/r;return exp(-dot(q,q));}
vec2 rot(vec2 p,vec2 c,float a){p-=c;return vec2(p.x*cos(a)-p.y*sin(a),p.x*sin(a)+p.y*cos(a))+c;}
void main(){vec2 p=u*vec2(640,896);float w=t/10.*6.28318;
 p.y+=4.2*sin(w*4.)*smoothstep(640.,380.,p.y);p.x+=3.2*sin(w*2.)*smoothstep(640.,150.,p.y);
 float hh=smoothstep(385.,440.,p.x)*smoothstep(470.,330.,p.y);
 p=mix(p,rot(p,vec2(385,410),.085*sin(w*2.+.6)+.02*sin(w*5.)),hh);
 float hd=smoothstep(215.,150.,p.y)*smoothstep(400.,372.,p.x);
 p=mix(p,rot(p,vec2(322,205),.05*sin(w*1.+.5)+.014*sin(w*3.)),hd);
 float l=smoothstep(110.,215.,p.y)*smoothstep(300.,235.,p.y)*smoothstep(283.,250.,p.x);
 float r=smoothstep(130.,215.,p.y)*smoothstep(275.,240.,p.y)*smoothstep(346.,366.,p.x)*smoothstep(400.,382.,p.x);
 float wv=sin(p.y*.055-w*7.)*6.5+sin(p.y*.1-w*11.+1.)*2.6;
 p.x+=(l*1.25+r*.8)*(wv+l*3.);
 float mn=g(p,vec2(400,300),vec2(45,75));p.x+=mn*2.6*sin(p.y*.09-w*6.);
 vec2 b=p/vec2(640,896);vec4 c=texture2D(x,b);
 float o=0.;for(int i=0;i<12;i++){float a=float(i)*.5236;o+=texture2D(x,b+vec2(cos(a),sin(a))*vec2(9./640.,9./896.)).a+texture2D(x,b+vec2(cos(a),sin(a))*vec2(4./640.,4./896.)).a;}
 o/=24.;vec3 q=c.a>0.?c.rgb/c.a:vec3(0);q=mix(vec3(dot(q,vec3(.3,.6,.1))),q,1.15);
 float rim=(1.-smoothstep(.55,1.,o))*c.a;q+=vec3(1.,.28,.1)*rim*(.45+.2*sin(w*2.));
 float gl=o*(1.-c.a)*(.7+.2*sin(w*2.));gl_FragColor=vec4(q*c.a+vec3(1.,.25,.1)*gl,c.a+gl*.6);}`);
const im=new Image();window.ready=new Promise(r=>im.onload=()=>{const g=fig.g;g.bindTexture(g.TEXTURE_2D,g.createTexture());g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);for(const k of[g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,k,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);r()});im.src=window.FG;
const emb=[...Array(130)].map(()=>({x:U(0,1080),p:R(),n:R()<.7?1:2,r:U(1.3,4.6),a:U(10,50),k:1+Math.floor(R()*3),q:R()*TAU,c:['255,177,59','255,106,31','255,224,138'][Math.floor(R()*3)]}));
const pet=[...Array(34)].map((_,i)=>({x:i%3==0?U(0,1080):i%2?U(-10,190):U(930,1090),p:R(),n:1,s:U(.7,1.8),a:U(20,60),q:R()*TAU,k:1+Math.floor(R()*3),z:R()<.5?1:-1,front:0}));
pet.forEach(p=>p.c=p.x>230&&p.x<900);
const X=$('#fx').getContext('2d'),P=new Path2D('M0,-16C14,-20 22,-4 12,10C6,18 -6,18 -12,10C-22,-4 -12,-18 0,-16Z');
const box=(a)=>Math.max(0,1-Math.abs(a));
const items=[$('.yn'),...document.querySelectorAll('.row'),$('.six')];
items.forEach(e=>{const d=document.createElement('div');d.className='gl';e.appendChild(d);e.g=d});
function star(x,y,s,a){if(s<=0)return;X.save();X.translate(x,y);X.rotate(a);X.globalAlpha=Math.min(1,s);const g=X.createRadialGradient(0,0,0,0,0,26*s);g.addColorStop(0,'#fff');g.addColorStop(.25,'#ffe9a8aa');g.addColorStop(1,'#ffc04000');X.fillStyle=g;X.beginPath();X.arc(0,0,26*s,0,TAU);X.fill();X.fillStyle='#fff';for(let i=0;i<4;i++){X.rotate(TAU/4);X.beginPath();X.moveTo(-2.4,0);X.lineTo(0,-46*s);X.lineTo(2.4,0);X.fill()}X.restore()}
window.draw=t=>{const w=t/T;bg.draw(t);fig.draw(t);X.clearRect(0,0,1080,1920);
 for(const p of pet){const f=(p.p+w*p.n)%1,y=-60+f*1080,x=p.x+Math.sin(w*TAU*p.k+p.q)*p.a;let al=1;if(p.c)al=y<190?1:Math.max(0,1-(y-190)/60);al*=Math.min(1,Math.max(0,(985-y)/110));if(al<=0)continue;X.save();X.globalAlpha=al;X.translate(x,y);X.rotate(p.q+p.z*w*TAU*p.k);X.scale(p.s,p.s*(.35+.65*Math.abs(Math.cos(w*TAU*p.k*.5*2+p.q))));const g=X.createRadialGradient(-4,-5,1,0,0,20);g.addColorStop(0,'#ff5065');g.addColorStop(1,'#7a0010');X.fillStyle=g;X.fill(P);X.restore()}
 X.globalCompositeOperation='lighter';
 for(const e of emb){const f=(e.p+w*e.n)%1,y=1000-f*1040,x=e.x+Math.sin(w*TAU*e.k+e.q)*e.a;let a=Math.min(1,f*8)*(1-f*.75)*(.65+.35*Math.sin(w*TAU*9+e.q*5));if(x>370&&x<900&&y>320&&y<930)a*=.12;const g=X.createRadialGradient(x,y,0,x,y,e.r*4);g.addColorStop(0,`rgba(${e.c},${a})`);g.addColorStop(.25,`rgba(${e.c},${a*.8})`);g.addColorStop(1,`rgba(${e.c},0)`);X.fillStyle=g;X.fillRect(x-e.r*4,y-e.r*4,e.r*8,e.r*8)}
 for(const[x,y,c]of[[535,318,.6],[462,350,2.6],[560,335,7.4]])star(x,y,box((t-c)/.45),t*.6);
 X.globalCompositeOperation='source-over';
 bg.g.finish();fig.g.finish()};
