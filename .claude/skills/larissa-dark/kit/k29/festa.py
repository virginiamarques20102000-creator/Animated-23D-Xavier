"""festa.py — a cozinha, o bolo, as fotos e o demônio de quem nasceu em dezembro (cera, velas no lugar dos olhos)"""
from base import *
from base import _r,_t,_P
from seres import lados,membro,garra
import corpo,elenco
CE,CES,CEE,CEZ='#c4ab7e','#69442f','#2a141a','#efdcae'
AMB,LUA,VERM='#ffb860','#7aa8ff','#ff3a34'
def chama(c,x,y,t,e=1.,s=0,forca=1.,cor=('#ff7a1a','#ffc040','#fff6d8')):
    """chama desenhada, com clarão"""
    f=math.sin(t*9+s)*.5+math.sin(t*14.3+s*2)*.5;h=(96+12*f)*e*forca
    if forca<.03: return
    emite(c,lambda c:(_r(c,x,y-34*e,330*e,cor[0],.42*forca+.05*f),_r(c,x,y-30*e,120*e,cor[1],.55*forca),c.drawPath(cur([(x,y+6*e),(x-24*e,y-18*e),(x-14*e+f*4,y-54*e),(x+7*f*e,y-h),(x+16*e+f*4,y-50*e),(x+23*e,y-18*e)]),_t(cor[1])),c.drawPath(cur([(x,y),(x-13*e,y-16*e),(x-4*e+f*3,y-46*e),(x+5*f*e,y-h*.68),(x+9*e,y-38*e),(x+12*e,y-14*e)]),_t(cor[2]))),(x-330*e,y-370*e,x+330*e,y+300*e))
def fiapo(c,x,y,t,u,s=0):
    """fumaça da vela que apagou"""
    if u<=0: return
    a=max(0,1-u/2.2);emite(c,lambda c:[c.drawPath(pol(tubo(cat([(x,y),(x+14*math.sin(t*2+s+j),y-90*min(1,u*2)),(x-22*math.sin(t*1.7+s+j),y-210*min(1,u*1.4)),(x+40*math.sin(t*1.3+j),y-360*min(1,u))],15),[4,10,18,26])),_t('#b8c8e8',a=.13*a)) for j in range(3)],(x-120,y-420,x+120,y+20))
def bolo(c,t,luz=1.,soprou=-1.,n=1):
    """(0,0) = base do prato"""
    forma(c,oval(0,-6,300,46),'#dfe8ee',[(oval(90,6,260,40),'#6a86a0')],1,4,0)
    forma(c,cur([(-236,-190),(0,-230),(236,-190),(244,-60),(222,-8),(0,26),(-222,-8),(-244,-60)]),'#f4e4cc',[(cur([(60,-240),(300,-240),(300,40),(40,40),(120,-60)]),'#b98a72')],1,5,0)
    forma(c,cur([(-248,-196),(-150,-250),(0,-262),(150,-250),(248,-196),(250,-150),(214,-104),(186,-146),(150,-92),(112,-140),(66,-80),(22,-134),(-26,-84),(-66,-138),(-112,-90),(-150,-142),(-192,-100),(-250,-150)]),'#fff6ea',[(cur([(70,-280),(290,-250),(290,-60),(150,-60),(140,-160)]),'#d8a89a')],1,4,0)
    r=random.Random(3);[c.drawPath(oval(r.uniform(-200,200),-206+r.uniform(-28,30),7,4),tin(('#e8d8c0','#ffffff')[i%2])) for i in range(40)]
    for i in range(7): a=-190+i*63;y=-222+abs(a)*.12;forma(c,oval(a,y,24,22),'#d02c3c',[(oval(a+9,y+6,18,17),'#7a1020')],1,3,0)
    for i in range(n):
        x=(i-(n-1)/2)*70;forma(c,pol([(x-13,-360),(x+13,-360),(x+14,-236),(x-14,-236)]),'#3a9ad8',[(pol([(x+2,-370),(x+20,-370),(x+20,-230),(x+4,-230)]),'#1a4a8a')],1,3,4);[traco(c,[(x-12,-346+j*30),(x+12,-332+j*30)],'#f4f0e8',7) for j in range(4)];traco(c,[(x,-360),(x+2,-382)],'#1a1016',6);chama(c,x+2,-382,t,1.,i,luz);soprou>=0 and fiapo(c,x+2,-386,t,soprou,i)
def pingo(c,x,y,l,w,cor,som=None):
    """cera escorrida: larga em cima, fio no meio, gota na ponta"""
    p=cur([(x-w*1.5,y-8),(x-w*.62,y+l*.22),(x-w*.40,y+l*.62),(x-w*.62,y+l*.90),(x,y+l+w*.55),(x+w*.62,y+l*.90),(x+w*.40,y+l*.62),(x+w*.62,y+l*.22),(x+w*1.5,y-8)]);forma(c,p,cor,[(cur([(x+w*.1,y-10),(x+w*2,y-10),(x+w*2,y+l+w),(x+w*.1,y+l+w)]),som)] if som else (),1,3,0)
def bracoD(c,O,J_,Mn,e,A,S):
    P,U,d,n,w,p,som=corpo.anat((O,J_,Mn),np.array([(0,58,54),(.2,46,42),(.7,32,30),(1.,44,38),(1.25,36,34),(1.8,24,24),(2.,30,30)]),(1.,1.,min(1.5,e)),1,r=.22);forma(c,p,A,[(som,S)],1,5,0)
    if not M.aux:
        for u in(.3,.6,1.3,1.6): i=int(np.argmin(abs(U-u)));traco(c,[P[i]+n[i]*w[i]*.7,P[i]+d[i]*8,P[i]-n[i]*w[i]*.7],S,6)
def chapeu(c,t):
    """chapéu de festa velho, amassado"""
    forma(c,pol([(-132,8),(-20,-330),(26,-352),(46,-318),(140,-4),(60,30),(-60,34)]),'#6a2038',[(pol([(26,-360),(170,-360),(170,40),(30,40),(60,-120)]),'#3c0f2a')],1,6,10)
    c.save();c.clipPath(pol([(-132,8),(-20,-330),(26,-352),(46,-318),(140,-4),(60,30),(-60,34)]),skia.ClipOp.kIntersect,True)
    if not M.aux:
        for i in range(5): y=-10-i*74;c.drawPath(pol([(-160,y+30),(160,y-20),(160,y-46),(-160,y+4)]),tin('#8a6a34',a=.9))
        traco(c,[(-30,-200),(14,-150),(-8,-96),(30,-40)],'#1a0614',9)
    c.restore()
    for i in range(9): a=i*.7;forma(c,pol(tubo([(8,-340),(8+math.cos(a)*60,-352+math.sin(a)*54)],[12,5])),('#d8b048','#a83a5a')[i%2],(),1,2,0)
from inferno import demo as velao,garraD,bracoD,brasa,CD,CDS
# ---------- cozinha: x ±1500, fundo z=3300, quintal até z=8200
def cadeira(c,frente=True):
    for s in(-1,1): forma(c,pol([(s*230-24,-1290),(s*230+24,-1290),(s*216+22,0),(s*216-22,0)]),'#8a5230',[(pol([(s*230+4,-1300),(s*230+40,-1300),(s*216+40,10),(s*216+2,10)]),'#3c1e1c')],1,4,6)
    [forma(c,cur([(-250,y),(0,y-26),(250,y),(250,y+92),(0,y+70),(-250,y+92)]),'#9a5e36',[(cur([(40,y-40),(290,y-20),(290,y+110),(30,y+110)]),'#4a2620')],1,4,0) for y in(-1270,-1090,-910)]
def janela(c,t):
    forma(c,pol([(-420,-360),(420,-360),(420,360),(-420,360)]),'#e4d8c4',[(pol([(300,-370),(430,-370),(430,370),(320,370)]),'#7a6a7a')],1,5,4);forma(c,pol([(-360,-300),(360,-300),(360,300),(-360,300)]),'#16306e',(),1,4,2)
    if not M.aux: c.save();c.clipRect(skia.Rect.MakeLTRB(-360,-300,360,300));[c.drawPath(oval(x,y,r,r*.5),tin('#0c1c48')) for x,y,r in((-200,250,220),(120,280,260),(330,210,160))];c.restore();emite(c,lambda c:(_r(c,130,-110,420,'#8ab4ff',.5),c.drawPath(oval(130,-110,74,74),_t('#f4f4e0')),[c.drawPath(oval(130+a,-110+b,r,r),_t('#c8d0cc')) for a,b,r in((-20,-20,14),(26,10,18),(-10,34,10))]),(-300,-520,560,320))
    [forma(c,pol(p),'#e4d8c4',(),1,3,2) for p in([(-14,-300),(14,-300),(14,300),(-14,300)],[(-360,-14),(360,-14),(360,14),(-360,14)])]
    v=16*math.sin(t*1.1)
    for s in(-1,1): forma(c,cur([(s*440,-420),(s*180,-420),(s*250+v,-120),(s*330+v,120),(s*300+v*1.6,400),(s*450+v,410)]),'#c8503c',[(cur([(s*320,-420),(s*450,-420),(s*460+v,420),(s*390+v,400),(s*370,0)]),'#5e1a2c')],1,4,0)
def geladeira(c):
    forma(c,pol([(-330,-1980),(330,-1980),(330,0),(-330,0)]),'#8fd0c0',[(pol([(150,-2000),(350,-2000),(350,10),(170,10)]),'#2c6a74')],1,6,26);traco(c,[(-326,-1330),(326,-1330)],'#123038',10);[forma(c,pol([(-280,y),(-244,y),(-244,y+230),(-280,y+230)]),'#e8f0ee',(),1,3,8) for y in(-1640,-1260)]
    for x,y,co,g in((60,-1720,'#f0c040',-6),(170,-1560,'#e85a4a',8),(20,-1100,'#f4f0e4',5)): c.save();c.translate(x,y);c.rotate(g);forma(c,pol([(-56,-70),(56,-70),(56,70),(-56,70)]),co,(),1,3,3);c.restore()
def lustre(c,l,T):
    forma(c,pol([(-6,-420),(6,-420),(6,0),(-6,0)]),'#120c14',(),None,1,0);forma(c,cur([(-46,-10),(46,-10),(150,120),(190,190),(-190,190),(-150,120)]),'#d8783a',[(cur([(30,-20),(210,-20),(210,200),(60,200),(100,110)]),'#6a2620')],1,5,0);forma(c,oval(0,190,182,22),mistura('#3a1c1a','#fff0c0',l),(),1,3,0)
    if l>.04: emite(c,lambda c:(_r(c,0,220,460,'#ffc878',.42*l),c.drawPath(oval(0,192,150,15),_t('#fff4d0',a=l)),c.drawPath(pol([(-180,196),(180,196),(760,1900),(-760,1900)]),skia.Paint(AntiAlias=True,BlendMode=KP,Shader=skia.GradientShader.MakeLinear([(0,196),(0,1900)],[C('#ffd890',.12*l),C('#ffd890',0.)])))),(-800,-300,800,1900))
def arvoreQ(c,t,s=0):
    forma(c,cur([(-50,0),(-34,-700),(-90,-1200),(90,-1200),(40,-700),(56,0)]),'#1c2038',(),1,5,0);[forma(c,cur([(x-300,y),(x-180,y-260),(x+60+14*math.sin(t+s),y-330),(x+260,y-190),(x+310,y+60),(x+40,y+190),(x-220,y+150)]),co,[(cur([(x+60,y-340),(x+360,y-200),(x+340,y+200),(x+80,y+200)]),'#0a1024')],1,5,0) for x,y,co in((-160,-1300,'#1c3a4c'),(180,-1450,'#22465a'),(0,-1760,'#2a5468'))]
def cozinha(q,T,luz=1.,mesa=True,vela=0.,sopro=-1.,festa=False,antes=None,cad=True,zm=820,n=1,teto=True):
    """antes(q) = quem fica entre o fundo e a mesa"""
    q.amb=(.045,.055,.12) if luz<.3 else (.10,.085,.10);q.neb=('#070a1c',11000.);M.fil='#8ab0ff' if luz<.5 else '#ffd8a0';q.molha=.34;Z0,Z1=-900,3300;n_=Z1-Z0
    # quintal pela porta aberta
    q.plano(None,(-5000,-5200,8300),(1,0,0),(0,1,0),10000,5400,1,'#14265c');q.plano(None,(-4000,0,Z1),(1,0,0),(0,0,1),8000,5000,1,'#1c3a3c')
    q.bb(900,-3900,8200,1.,lambda c:emite(c,lambda c:(_r(c,0,0,1500,'#7aa8ff',.45),c.drawPath(oval(0,0,300,300),_t('#f2f2dc')),[c.drawPath(oval(a,b,r,r),_t('#c4cccc')) for a,b,r in((-80,-90,60),(110,40,76),(-50,120,44))]),(-1500,-1500,1500,1500)))
    [q.bb(x,0,z,1.25,arvoreQ,t=T,s=x) for x,z in((-1500,7600),(300,7900),(1700,7200))];[q.plano(None,(-2600+i*230,-1050,6700),(1,0,0),(0,1,0),190,1050,1,'#2c3560') for i in range(24)]
    q.plano('piso',(-1500,0,Z0),(1,0,0),(0,0,1),3000,n_,.9)
    for s in(-1,1): q.plano('azulejo',(s*1500,-1250,Z0),(0,0,1),(0,1,0),n_,1250,.62);q.plano(None,(s*1499,-1250,Z0),(0,0,1),(0,1,0),n_,1250,1,'#e8dcc4',.62);q.plano(None,(s*1500,-3000,Z0),(0,0,1),(0,1,0),n_,1750,1,'#3f8a86' if s<0 else '#377a7c');q.plano(None,(s*1498,-1290,Z0),(0,0,1),(0,1,0),n_,46,1,'#e0a040')
    if teto: q.plano(None,(-1500,-3000,Z0),(1,0,0),(0,0,1),3000,n_,1,'#4a5a72')
    # fundo com vão de porta entre x=250 e 1150
    for x,w_ in((-1500,1750),(1150,350)): q.plano('azulejo',(x,-1250,Z1),(1,0,0),(0,1,0),w_,1250,.62);q.plano(None,(x,-1250,Z1-1),(1,0,0),(0,1,0),w_,1250,1,'#e8dcc4',.62);q.plano(None,(x,-3000,Z1),(1,0,0),(0,1,0),w_,1750,1,'#46988f');q.plano(None,(x,-1290,Z1-2),(1,0,0),(0,1,0),w_,46,1,'#e0a040')
    q.plano(None,(250,-3000,Z1),(1,0,0),(0,1,0),900,560,1,'#46988f')
    for x in(200,1150): q.plano(None,(x,-2500,Z1-4),(1,0,0),(0,1,0),54,2500,1,'#6a3a2a')
    q.plano(None,(200,-2500,Z1-5),(1,0,0),(0,1,0),1004,60,1,'#7a4632')
    q.bb(-560,-1880,Z1-10,1.,janela,t=T);q.bb(-1130,-2,2850,1.,geladeira)
    for z in(700,1750): q.plano(None,(1490,-900,z),(0,0,1),(0,1,0),980,900,1,'#b8643a');q.plano(None,(1486,-860,z+40),(0,0,1),(0,1,0),420,800,1,'#d07a46');q.plano(None,(1486,-860,z+500),(0,0,1),(0,1,0),420,800,1,'#d07a46');q.plano(None,(1486,-2300,z),(0,0,1),(0,1,0),980,700,1,'#c06c40')
    if festa:
        def band(c):
            for j,(x0,x1) in enumerate(((-1450,0),(0,1450))):
                for i in range(9): u=(i+.5)/9;x=x0+(x1-x0)*u;y=230*4*u*(1-u)+8*math.sin(T*1.6+i);forma(c,pol([(x-64,y),(x+64,y),(x+6*math.sin(T*2+i),y+140)]),('#e84a4a','#f0c040','#3aa0d8','#58b868')[(i+j)%4],(),1,3,3)
        q.bb(0,-2880,2300,1.,band)
        for i,(x,co) in enumerate(((-1000,'#e84a4a'),(-760,'#f0c040'),(1240,'#3aa0d8'))): q.bb(x+20*math.sin(T+i),-2380+16*math.sin(T*1.3+i),2300+i*90,1.,lambda c,co=co:(traco(c,[(0,150),(14,420),(-6,760)],'#e8e0e0',4),forma(c,cur([(0,-170),(110,-120),(136,0),(80,120),(0,160),(-80,120),(-136,0),(-110,-120)]),co,[(cur([(40,-180),(190,-160),(190,170),(20,170),(80,20)]),mistura(co,'#180618',.6))],1,4,0)))
    q.bb(0,-2560,1500,1.,lustre,l=luz,T=T)
    if luz>.03: q.lz((0,-2250,1450),'#ffd090',1.55*luz,4200)
    q.lz((760,-2200,4300),LUA,1.5,3600);q.lz((900,-2600,5600),LUA,2.2,5200);q.lz((-560,-1700,2700),LUA,.9,2300)
    if antes: antes(q)
    if mesa: mesaF(q,T,vela,sopro,zm,n)
def mesaF(q,T,vela=1.,sopro=-1.,zm=820,n=1):
    q.plano(None,(-780,-790,zm-330),(1,0,0),(0,0,1),1560,830,1,'#efe6d8')
    for i in range(8): q.plano(None,(-780+i*200,-791,zm-330),(1,0,0),(0,0,1),100,830,1,'#d8503f',.75)
    q.plano(None,(-780,-790,zm-332),(1,0,0),(0,1,0),1560,788,1,'#e4d8c8')
    for i in range(8): q.plano(None,(-780+i*200,-790,zm-334),(1,0,0),(0,1,0),100,788,1,'#c03a34',.8)
    [q.plano(None,(x,-460,zm-300),(1,0,0),(0,1,0),80,460,1,'#5a3424') for x in(-740,660)]
    q.bb(0,-790,zm,.80,bolo,t=T,luz=vela,soprou=sopro,n=n)
    if vela>.03: f=.9+.1*math.sin(T*13)+.06*math.sin(T*31);q.lz((0,-1180,zm-40),AMB,1.75*vela*f,2300,True)
