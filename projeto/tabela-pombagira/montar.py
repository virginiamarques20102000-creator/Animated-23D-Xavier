import random,math
random.seed(7);F='f/fontsource-'
ff=lambda n,d,w:f"@font-face{{font-family:'{n}';font-weight:{w};src:url({F}{d}-6.0.{'2' if 'vibes' in d else '1' if 'mont' in d else '0'}/package/files/{d}-latin-{w}-normal.woff2)}}"
sp=''
for i in range(150):
    x,y,r=random.random()*1080,random.random()**.8*1920,random.choice([1.5,2,2.5,3.5,5]);c=random.choice(['#ffb13b','#ff6a1f','#ffe08a'])
    if 360<x<900 and 300<y<960: continue
    sp+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{c}" opacity="{random.uniform(.4,1):.2f}"/>'
pt=''
for i in range(26):
    x=random.choice([random.uniform(0,230),random.uniform(925,1080)]);y=random.uniform(230,1900);s=random.uniform(.6,1.7)
    pt+=f'<path transform="translate({x:.0f} {y:.0f}) rotate({random.randrange(360)}) scale({s:.2f} {s*random.uniform(.5,1):.2f})" d="M0,-16C14,-20 22,-4 12,10C6,18 -6,18 -12,10C-22,-4 -12,-18 0,-16Z" fill="url(#p)"/>'
rows=[('1','PERGUNTA','9,99'),('2','PERGUNTAS','19,99'),('3','PERGUNTAS','29,99')]
R=''.join(f'<div class="row"><b class="n">{n}</b><span class="{"w" if i%2==0 else "r"}">{t}</span><i></i><em class="{"g" if i%2==0 else "w"}"><small>R$</small> {v}</em></div>' for i,(n,t,v) in enumerate(rows))
open('p.html','w').write(f'''<meta charset=utf8><style>{ff('CD','cinzel-decorative',900)}{ff('C','cinzel',800)}{ff('GV','great-vibes',400)}{ff('M','montserrat',800)}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1920px;position:relative;overflow:hidden;background:#12020a;font-family:C}}
body>*{{position:absolute}}.im{{left:-30px;top:215px;width:1140px}}
.g{{background:linear-gradient(#fff3b8,#ffc93d 45%,#c97a10 75%,#ffe48c);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 3px 2px #000)}}
.r{{color:#ff3b4e;text-shadow:0 0 18px #ff0a2acc,0 3px 3px #000}}.w{{color:#fff;text-shadow:0 0 14px #ffb0b088,0 3px 3px #000}}
.t{{top:36px;width:100%;text-align:center}}.t .s{{font:400 92px/1 GV}}.t .p{{font:900 104px/1.1 CD;letter-spacing:1px}}
.box{{left:60px;right:60px;top:1010px}}
.yn{{height:150px;border-radius:26px;padding:0 40px;display:flex;align-items:center;justify-content:space-between;background:linear-gradient(100deg,#8d0018ee,#d30f2fee 50%,#6b0012ee);border:4px solid #ffcf57;box-shadow:0 0 45px #ff1a3caa,inset 0 0 30px #0007}}
.yn .q{{font:800 60px C;white-space:nowrap}}em{{font:800 62px M;white-space:nowrap;letter-spacing:-1px}}em small{{font-size:.55em}}
.tb{{margin-top:22px;border-radius:26px;padding:6px 36px;background:#14030ad9;border:3px solid #d9a035;box-shadow:0 0 40px #ff1a3c66}}
.row{{height:112px;display:flex;align-items:center;gap:22px;border-bottom:1px solid #d9a03566}}.row:last-child{{border:0}}
.n{{width:74px;height:74px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ff4a5e,#8d0018);border:3px solid #ffcf57;color:#fff;font:800 42px/68px M;text-align:center;flex:none}}
.row span{{font-size:48px}}.row i{{flex:1;border-bottom:4px dotted #d9a03599;margin-top:22px}}
.six{{margin-top:24px;height:240px;border-radius:26px;padding:0 36px;display:flex;align-items:center;justify-content:space-between;background:linear-gradient(110deg,#ffe48c,#ffc02e 45%,#e08a12);border:4px solid #fff2bd;box-shadow:0 0 60px #ffb02ecc}}
.six .a{{color:#7d0014;font:800 54px/1 C}}.six .a b{{font:800 120px/1 M;display:inline-block;vertical-align:middle;margin-right:14px}}
.six .v{{text-align:center;color:#1a0207}}.six em{{font-size:88px;letter-spacing:-3px;display:block;line-height:1}}
.eco{{display:inline-block;margin-top:16px;background:#a00019;color:#fff;font:800 32px M;padding:12px 24px;border-radius:40px}}
</style>
<div style="inset:0;background:radial-gradient(circle at 56% 24%,#c0182f 0,#5e0a1d 34%,#1c0410 66%,#0b0106)"></div>
<div style="left:100px;top:15px;width:1000px;height:1000px;background:radial-gradient(circle closest-side,#ffb067 60%,#ff5a3acc 66%,#ff3a2a55 80%,#ff3a2a00)"></div>
<div style="left:290px;top:205px;width:620px;height:620px;border-radius:50%;background:radial-gradient(circle at 32% 38%,#e9a77155 0 9%,transparent 14%),radial-gradient(circle at 64% 66%,#c9704a66 0 12%,transparent 18%),radial-gradient(circle at 72% 30%,#d6865a55 0 7%,transparent 12%),radial-gradient(circle,#fff1cf,#ffc987 60%,#f0793f)"></div>
<svg width="1080" height="1920" style="mix-blend-mode:screen"><filter id="s" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".003 .007" numOctaves="4" seed="4"/><feColorMatrix values="0 0 0 0 .75  0 0 0 0 .06  0 0 0 0 .12  2.6 0 0 0 -1.15"/></filter><rect width="1080" height="1920" filter="url(#s)" opacity=".55"/></svg>
<img class="im" src="fg.png" style="filter:contrast(1.08) saturate(1.2) drop-shadow(0 0 14px #ff3a1a)">
<div style="inset:0;background:linear-gradient(#0b0106e6 0,#0b010699 11%,transparent 17%,transparent 40%,#12020acc 54%,#12020af2 70%)"></div>
<svg width="1080" height="1920"><defs><radialGradient id="p" cx=".35" cy=".3"><stop stop-color="#ff5065"/><stop offset="1" stop-color="#7a0010"/></radialGradient></defs><g style="filter:drop-shadow(0 0 5px #ff7a1f)">{sp}</g>{pt}</svg>
<div class="t"><div class="s w">Tarô Espiritual da</div><div class="p g">POMBAGIRA</div></div>
<div class="box"><div class="yn"><div class="q"><span class="w">SIM</span> <span class="g">OU</span> <span class="w">NÃO</span></div><em class="g"><small>R$</small> 3,50</em></div>
<div class="tb">{R}</div>
<div class="six"><div class="a"><b>6</b>PERGUNTAS</div><div class="v"><em><small>R$</small> 49,90</em><span class="eco">ECONOMIZE R$ 10,04</span></div></div></div>''')
