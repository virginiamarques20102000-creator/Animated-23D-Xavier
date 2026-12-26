"""filme.py — "A Última Porta (Loira do Banheiro)", 2D sombrio, 60 fps, 1440x2560. ini passo de ate | v nome t…"""
import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/k29')
from base import *
from base import _r,_t,_P
import corpo
import elenco,json,os,time
FPS=60;VEL=1.07;W_=json.load(open(B+'k29/w.json'));W_['l0_0']=[w for w in W_['l0_0']]
SEQ=[('n0_1',.55),('n1_1',.25),('n2_1',.30),('s4_1',.05),('n3_1',.65),('s0_2',.30),('n4_0',.30),('l0_0',.30),('n5_1',.35),('k0_1',2.2),('s1_2',1.5),('n6_1',.75),('n7_0',.40),('l1_0',.30),('s3_0',.45),('n8_1',.60),('n9_0',.45),('s2_2',.55)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VEL if n[0]=='n' else 1.;_a+=g;VOZ[n]=round(_a,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=float(__import__('subprocess').run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',B+f'k29/v/{n}.mp3'],capture_output=True,text=True).stdout)/v if not os.path.exists(B+'k29/dur.json') else json.load(open(B+'k29/dur.json'))[n];_a+=DUR[n]
FALA_FIM=_a;json.dump(DUR,open(B+f'k29/dur{os.getpid()}.json','w'));os.replace(B+f'k29/dur{os.getpid()}.json',B+'k29/dur.json')
palco.PV.clear();palco.PV.update({k:W_[k] for k in VOZ});palco.VOZ.clear();palco.VOZ.update(VOZ)
K_={n[:2]:n for n in VOZ}
def w(n,i): return VOZ[K_[n]]+W_[K_[n]][i][1]
def BL(T,*q): return sum(palco.boca(K_[n],T) for n in q)
pul=lambda t,a,v=5.: 0. if t<a else math.exp(-(t-a)*v)
pis=lambda t,*q:.92*(1-max([max(0,1-abs(t-x)/.075) for x in q]+[0]))
def sac(t,s,e=.55):
    """olhar que salta de um ponto a outro, como olho de verdade"""
    u=t/e+s*.37;n=math.floor(u);v=lambda k:random.Random(k*7919+s*13).uniform(-1,1);return v(n-1)+(v(n)-v(n-1))*sm(0,.09,u-n)
def mola(t,a=0.,f=9.,k=7.):
    return 0. if t<a else 1-math.exp(-(t-a)*k)*math.cos((t-a)*f)
# tempos-chave
BAT=(.10,.42,.74);APAGA=w('n3',2)+.05;VOLTA=w('n3',4)-.1;MONSTRO=VOZ['k0_1']-2.1;BATE=VOZ[K_['n6']]-.55;SOLTA=FALA_FIM+.25;BAT2=(SOLTA+.35,SOLTA+.70,SOLTA+1.05);PULA=SOLTA+1.75;FIM=PULA+1.25
VERD,AMB,VERM='#c4ffe6','#ffc070','#ff2f3c'
QUEDA=[(w('n0',18),.10),(w('n0',18)+.22,.07),(w('n1',13),.12),(w('n4',6)-.1,.14),(w('n5',4),.10),(w('n5',4)+.25,.08),(MONSTRO+.6,.12),(MONSTRO+1.1,.10),(w('n8',4),.09),(SOLTA+.1,.2)]
def L(T,i=0):
    """força da lâmpada: zumbe, falha, apaga"""
    if APAGA<T<VOLTA: return 0.
    a=.93+.07*math.sin(T*47+i*2)+.03*math.sin(T*91)
    for q,d in QUEDA:
        if q<T<q+d: a*=.12
    if VOLTA<=T<VOLTA+.8: a*=1. if math.sin((T-VOLTA)*61+i)>-.2+ (T-VOLTA)*-1.2 else .15
    if i==1 and math.sin(T*3.1)*math.sin(T*7.7)>.72: a*=.25
    return a
def tubo_(c,l,T):
    forma(c,pol([(-420,-34),(420,-34),(420,10),(-420,10)]),'#6a7a78',(),1,4,3);forma(c,pol([(-390,6),(390,6),(390,40),(-390,40)]),mistura('#26343a','#f4fff8',l),(),1,3,8)
    if l>.05: emite(c,lambda c:(_r(c,0,24,430,'#9affdc',.26*l,ex=1.),c.drawPath(pol([(-386,10),(386,10),(386,36),(-386,36)]),_t('#f4fff8',a=l)),[c.drawPath(pol([(-380+k*36,40),(380-k*36,40),(760-k*110,2100),(-760+k*110,2100)]),skia.Paint(AntiAlias=True,BlendMode=KP,Shader=skia.GradientShader.MakeLinear([(0,40),(0,1900)],[C('#a8ffe0',.050*l),C('#a8ffe0',0.)]))) for k in range(3)]),(-760,-600,760,2100))
def pia(c,t,j=0):
    forma(c,pol([(-40,60),(40,60),(34,420),(-34,420)]),'#7f9a98',[(pol([(8,40),(60,40),(60,430),(8,430)]),'#33484e')],1,3,8);forma(c,cur([(-230,-40),(230,-40),(214,60),(120,150),(-120,150),(-214,60)]),'#b9cec8',[(cur([(40,-60),(260,-60),(240,170),(60,170),(130,60)]),'#567076')],1,4,0);forma(c,cur([(-200,-30),(0,-46),(200,-30),(150,0),(0,8),(-150,0)]),'#1c2e34',(),1,2,0);forma(c,pol(tubo(cat([(0,-50),(0,-130),(44,-140),(50,-96)],11),[15,14,11])),'#c8b070',(),1,3,3)
    u=(t*.8+j*.37)%1;Y=-90+520*u*u;emite(c,lambda c:c.drawPath(cur([(50,Y-12),(57,Y+2),(50,Y+9),(43,Y+2)]),_t('#dffcff',a=.9)),(40,Y-14,60,Y+12))
def sala_(q,T,ang=0.,dentro=None,vao=1.,escuro=False,porta=True):
    """banheiro comprido; a última porta fica no fundo (z=4600), dobradiça à esquerda"""
    q.molha=.95;q.amb=(.030,.062,.085);q.neb=('#030d12',7200.);M.fil='#7affd8';Z0,Z1=-1100,4600;n=Z1-Z0
    q.plano('lpiso',(-1250,0,Z0),(1,0,0),(0,0,1),2500,n,.86)
    for s in(-1,1): q.plano('lparede',(s*1250,-1560,Z0),(0,0,1),(0,1,0),n,1560,.76);q.plano('reboco',(s*1250,-3000,Z0),(0,0,1),(0,1,0),n,1440,1.5);q.plano(None,(s*1248,-1600,Z0),(0,0,1),(0,1,0),n,54,1,'#17323a')
    q.plano('reboco',(-1250,-3000,Z0),(1,0,0),(0,0,1),2500,n,1.7);q.plano('lparede',(-1250,-1560,Z1),(1,0,0),(0,1,0),2500,1560,.76);q.plano('reboco',(-1250,-3000,Z1),(1,0,0),(0,1,0),2500,1440,1.5);q.plano(None,(-1250,-1600,Z1-2),(1,0,0),(0,1,0),2500,54,1,'#17323a')
    for i in range(3):   # espelhos à esquerda
        z=700+i*1150;q.plano(None,(-1246,-2360,z),(0,0,1),(0,1,0),760,900,1,'#1a120e');q.plano(None,(-1244,-2325,z+35),(0,0,1),(0,1,0),690,830,1,'#2f5f68');q.plano(None,(-1243,-2325,z+110),(0,0,1),(0,1,0),120,830,1,'#7fb8ba',.55);q.plano(None,(-1243,-2325,z+290),(0,0,1),(0,1,0),46,830,1,'#7fb8ba',.45)
    for i in range(4):   # cabines à direita
        z=500+i*980;q.plano(None,(1246,-2260,z-60),(0,0,1),(0,1,0),900,2100,1,'#101c1e');q.plano('pbox',(1242,-2200,z),(0,0,1),(0,1,0),780,1960,.9);q.plano(None,(1240,-1180,z+660),(0,0,1),(0,1,0),60,120,1,'#d0b060')
    if porta:
        q.plano(None,(-690,-2560,Z1-4),(1,0,0),(0,1,0),1380,2560,1,'#1c0c0e');q.plano(None,(-575,-2440,Z1-6),(1,0,0),(0,1,0),1150,2440,1,'#040206')
        a=math.radians(ang);k=min(1,ang/40)
        if ang>.6:
            q.lz((60+300*k,-1300,Z1-160),VERM,(1.0+2.2*k)*vao,3400);q.bb(0,-1250,Z1-8,1,lambda c:emite(c,lambda c:(_r(c,200,0,1200,'#ff2038',.40*k*vao),c.drawPath(pol([(575-1150*(1-math.cos(a))-8,-1190),(575,-1190),(575,1250),(575-1150*(1-math.cos(a))-8,1250)]),_t('#ff3a48',a=.42*vao))),(-1100,-1300,1500,1300)))
        if dentro: dentro(q)
        U=(math.cos(a),0,-math.sin(a));P=lambda x,y,w_,h_,cor,e=0.:q.plano(None,(-575+U[0]*x-math.sin(a)*(8+e),y,Z1-10+U[2]*x-math.cos(a)*(8+e)),U,(0,1,0),w_,h_,1,cor)
        q.plano('pfim',(-575,-2440,Z1-10),U,(0,1,0),1150,2440,1.15)
        for y in(-2260,-1420,-420): P(0,y,1150,120,'#2a1216');P(0,y,1150,26,'#7a3034',2);[P(60+i*170,y+52,34,34,'#c08070',4) for i in range(7)]
        P(960,-1230,110,260,'#1a1014',2);P(986,-1180,58,58,'#d8a850',4)
        for i in range(7): P(300+i*52+(i%3)*8,-1000+(i%4)*40,13,360+(i%3)*90,'#e0888a',2)   # arranhões
    q.plano(None,(-1250,-40,Z1-3),(1,0,0),(0,1,0),2500,40,1,'#0e1c20')
    for i in range(3): z=1100+i*1150;q.bb(-1010,-760,z,1.,pia,t=T,j=i)
    for i,z in enumerate((500,1900,3500)): q.bb(0,-2920,z,1.,tubo_,l=L(T,i),T=T)
def luzS(q,T,k=1.,lant=0.,porta=0.,z=900,x=0):
    for i,zz in enumerate((500,1900,3500)):
        l=L(T,i)
        if l>.02: q.lz((0,-2780,zz),VERD,(1.30,1.05,1.0)[i]*l*k,3000,i==0)
    if APAGA<T<VOLTA: q.lz((-900,-2300,1500),'#4a7aff',.55,4200)
    if lant: q.lz((x+260,-1150,z-420),AMB,1.25*lant,1900)
    if porta: q.lz((-260,-1500,z+520),VERM,1.6*porta,1900);M.fil='#ff6a6a'
def OL(T,porta=0.,lant=0.):
    """reflexos vistos dentro do olho: lâmpada do teto, porta vermelha, lanterna"""
    r=[('#d8fff0',.95*L(T,0),-9,-9,8,3.2)]
    if porta: r.append((VERM,.95*porta,7,3,4,8))
    if lant: r.append((AMB,.9*lant,2,10,4,4))
    return r
def chao(c,r=300): c.drawPath(oval(0,0,r,r*.16),tin('#020608',a=.55)) if not M.aux else None
def lanterna(c):
    c.save();c.translate(0,-30);forma(c,pol([(-26,-60),(26,-60),(26,120),(-26,120)]),'#2a2c34',[(pol([(6,-70),(40,-70),(40,130),(6,130)]),'#101218')],1,4,6);forma(c,pol([(-44,-130),(44,-130),(28,-56),(-28,-56)]),'#4a4e5a',(),1,4,4);c.restore();emite(c,lambda c:(_r(c,0,-160,300,'#ffd890',.75),c.drawPath(oval(0,-158,38,12),_t('#fff6dc'))),(-300,-460,300,140))
def H_(t,d,T,a,b,mundo=None,z=900,x=0,trem=0.,extra=None,antes=None,lant=0.,porta=0.,ang=0.,k=8,luz=1.,dof=1.,**o):
    """vigia de frente, com o corredor atrás dele"""
    cm=cam(t,a,b,d,trem=trem);cm.foco=z-cm.o[2];cm.dof=dof;q=Q(cm);q.teto=.62;A=dict(k=k,medo=.7,suor=.8,resp=math.sin(t*4.4),yaw=.12*noi(t*1.2,2)+.05*sac(t,3),pit=.05*noi(t*1.1,5),gira=2.4*noi(t*.9,4),ab=pis(t,.62,.80,2.4),ox=.45*sac(t,7),oy=.16*sac(t,9),refl=OL(T,porta,lant));A.update(o)
    luzS(q,T,luz,lant,porta,z,x);(T<APAGA or T>VOLTA) and q.lz((x-420,-1750,z-520),'#ffd8b0',.42*luz,1500)
    at=vig(q,t,T,x,z,**A)
    def m(q): (mundo or (lambda q:sala_(q,T,ang)))(q);antes and antes(q);q.bb(x,-2,z,1,chao);at();extra and extra(q)
    po(q,T,34,'#bfffe6',.22);return q,m,{}
def vig(q,t,T,x,z,k=8,clip=None,maos=None,mov=.55,y=-1500,resp=0,tipo=(0,0),obj=None,gira=0.,pernas=None,medo=0.,vel=1.,zm=None,abre=(1,1),cot=(.55,.9,-.1),**A):
    """o vigia com corpo de captura real; clip=(arquivo, quadro inicial); maos = alvos relativos aos olhos"""
    arq,a0=clip or (('40_10',2420) if k==9 else ('79_73',150) if medo>.55 else ('40_10',300));n=min(300,len(np.load(B+f'cmu/{arq}.npz')['P'])-a0-2);at=corpo.Ator(q,arq,a0,n,x,z,k=k).pose(t*vel+.02);at.fixa(x,y,z-70,mov).treme(T,medo*.7);at.cg=1.;at.gc=gira
    for i,s in enumerate((-1,1)):
        if maos and maos[i] is not None: mx,my,_g=maos[i];at.alcanca(s,(at.P[corpo.HD][0]+mx+12*noi(T*1.3,i+80),y+my+14*noi(T*1.6,i+90),z-(zm[i] if zm else 170)),sm(-.12,.10,t),cot);at.abre[i]=abre[i]
        if obj and i: at.obj[1]=obj;at.abre[1]=0
    at.achata(.35);cb=lambda c:elenco.cabecaG(c,T,k,medo=medo,**A)
    return lambda:at.desenha(cb)
def cst(q,t,T,x,z,clip,k=8,alvos=None,vel=1.,vaivem=0.,gira=0.,medo=0.,Ls=None,abre=1,obj=None,y0=0.,andar=False,cot=(.9,.6,-.2)):
    """o vigia de costas, em pé no piso; alvos = pontos do mundo onde as mãos encostam"""
    arq,a0,n=clip;at=corpo.Ator(q,arq,a0,n,x,z,gira=gira,k=k,vira=True).pose(t*vel,vaivem)
    if not andar: m=at.C[:,corpo.HP]@at.R.T;at.P=at.P-[m[:,0].mean(),0,m[:,2].mean()]
    at.treme(T,medo)
    for i,s in enumerate((-1,1)):
        if alvos and alvos[i] is not None: at.alcanca(s,(alvos[i][0],max(alvos[i][1],at.P[corpo.HD][1]+alvos[i][1]+1500),alvos[i][2]),1.,cot);at.abre[i]=abre
    if obj: at.obj[1]=obj;at.abre[1]=0
    return at,lambda:at.cena(lambda c:corpo.nuca(c,T,k),Ls or LP(z),costas=True)
def L_(t,d,T,a,b,z=900,x=0,trem=0.,mundo=None,porta=0.,ang=0.,luz=1.,extra=None,antes=None,dof=1.,teto=.62,**o):
    cm=cam(t,a,b,d,trem=trem);cm.foco=z-cm.o[2];cm.dof=dof;q=Q(cm);q.teto=teto;A=dict(yaw=.1*noi(t*1.1,2),pit=.04*noi(t,5),gira=2.5*noi(t*.8,3),ab=.86*pis(t,1.1),ox=.3*sac(t,5),oy=.1*sac(t,6));A.update(o);luzS(q,T,luz,0.,porta,z,x)
    def m(q): (mundo or (lambda q:sala_(q,T,ang)))(q);antes and antes(q);q.bb(x,-2,z,1,chao);q.bb(x,-1500,z,1,loira,t=T,**A);extra and extra(q)
    po(q,T,34,'#bfffe6',.22);return q,m,{}
def livre(t,d,a,b,T,trem=0.,foco=None,dof=1.,luz=1.,teto=.7,vai=.45,**k):
    cm=cam(t,a,b,d,trem=trem,vai=vai);cm.foco=foco;cm.dof=dof;q=Q(cm);q.teto=teto;luzS(q,T,luz,**k);po(q,T,34,'#bfffe6',.22);return q
def costasV(c,t,k=8,maos=None,anda=None,luzm=0.,forca=0.):
    """vigia de costas; maos empurra a porta; anda = fase do passo"""
    pl,cb,est,ro,_,lg=EST[k];A,S,E,Z=_P[pl];RS=mistura(ro,'#101640',.55);RE=mistura(ro,'#080a24',.8);cb='#77757c' if k==9 else cb;c.save();f=6.283*(anda or 0);c.translate(0,1500);c.rotate(1.8*noi(t*.8,2)+(3*math.sin(f) if anda is not None else 0)+forca*2*math.sin(t*23));c.translate((18*math.sin(f) if anda is not None else 0),-1500-(12*abs(math.sin(f)) if anda is not None else 0))
    for s in(-1,1):
        g=f+(0 if s>0 else math.pi);up=max(0,math.sin(g)) if anda is not None else 0;Y=1440-170*up;membro(c,[(s*78,860),(s*(86+14*forca),1150-60*up),(s*(82+30*forca),Y)],[180,140,108],ro,RS);forma(c,cur([(s*(82+30*forca)-48,Y-30),(s*(82+30*forca)+48,Y-30),(s*(82+30*forca)+56,Y+60),(s*(82+30*forca)-56,Y+60)]),'#241a1c',(),1,3,0)
    if maos:
        for i,s in enumerate((-1,1)):
            if maos[i] is None: continue
            mx,my,g=maos[i];O=np.array([s*240.,360.]);Mn=np.array([mx+5*noi(t*2.2,i),my+6*noi(t*2.6,i+3)]);d=Mn-O;l=max(1,np.linalg.norm(d));n=np.array([-d[1],d[0]])/l;hh=math.sqrt(max(0,max(262,l*.53)**2-l*l/4));J=max([O+d/2+n*hh*z for z in(1,-1)],key=lambda p:p[1]*.5+.9*s*p[0]);a=Mn-J;a=a/np.linalg.norm(a)
            palco._mao0(c,Mn[0],Mn[1],g if g is not None else math.degrees(math.atan2(a[0],-a[1])),'punho' if luzm and s>0 else 'aberta',(S,E,'#1d0e14'),.86,t,None,s);forma(c,capsula(J,Mn-a*26,48,34),A,[(capsula(J+[15,12],Mn-a*26+[12,10],32,22),S)],1,4,0);forma(c,capsula(O,J,66,54),ro,[(capsula(O+[20,16],J+[20,16],46,36),RS)],1,4,0)
    if luzm: mx,my,_g=maos[1];c.save();c.translate(mx,my-20);lanterna(c);c.restore()
    forma(c,cur([(-80,190),(-190,240),(-284,320),(-290,600),(-264,960),(264,960),(290,600),(284,320),(190,240),(80,190)]),ro,[(cur([(60,190),(400,250),(400,1050),(120,1050),(170,640)]),RS),(cur([(230,260),(400,260),(400,1050),(250,1050),(220,640)]),RE)],1,5,0);traco(c,[(-200,420),(0,450),(200,420)],RS,8);forma(c,pol([(-285,890),(285,890),(285,950),(-285,950)]),'#2a1a18',(),1,3,3)
    forma(c,pol([(-66,120),(66,120),(76,250),(-76,250)]),S,(),1,3,8);c.save();c.translate(0,210);c.rotate(3*noi(t*1.1,8));c.translate(0,-210);[forma(c,oval(s*154*lg,10,26,40),A,(),1,3,0) for s in(-1,1)];forma(c,cur([(0,-236),(112,-196),(164,-60),(150,90),(96,180),(0,196),(-96,180),(-150,90),(-164,-60),(-112,-196)]),cb,[(cur([(40,-240),(240,-200),(240,300),(60,330),(110,40)]),mistura(cb,'#000000',.5))],1,5,0);[traco(c,[(x,-150),(x*1.2,-20),(x*1.1,110)],mistura(cb,'#9ad4d0',.25),6) for x in(-80,-20,50)];c.restore();c.restore()
# ================= CENAS
def tranco(T,B_=BAT): return sum(math.exp(-(T-b)*13)*math.sin((T-b)*70) for b in B_ if T>b)
def a1(t,d,T):   # a porta apanha por dentro
    k=sum(pul(T,b,9) for b in BAT);q=livre(t,d,(-160,-1250,2300,-4,0,-7,900),(40,-1300,3250,1,0,3,1050),T,trem=.10+.9*k,foco=1700,luz=.75,porta=0.);q.cam.o[1]-=30*tranco(T)
    q.lz((0,-60,4350),VERM,1.6+2.2*k,1700)
    def m(q):
        sala_(q,T,1.2+7*k);q.bb(0,-40,4560,1,lambda c:emite(c,lambda c:(_r(c,0,0,900,'#ff2a3a',.5+.4*k),c.drawPath(pol([(-560,16),(560,16),(560,34),(-560,34)]),_t('#ff8a80'))),(-900,-900,900,300)))
    def pof(c):
        r=random.Random(3)
        for b in BAT:
            u=T-b
            if 0<u<.9:
                for i in range(26): x=540+r.uniform(-330,330)+r.uniform(-120,120)*u;y=640+r.uniform(-420,300)+900*u*u;e=r.uniform(3,9)*(1-u);c.drawPath(pol([(x-e,y),(x,y-e),(x+e*1.3,y+e*.4)]),_t('#c8a898',a=.8*(1-u)))
    q.fx.append(pof);return q,m,dict(cromo=.7*k,flash=.10*pul(T,.10,16))
def a2(t,d,T):   # ele vira o rosto no susto
    g=mola(t,.03,8,6);return H_(t,d,T,(120,-1490,250,3,0,8),(-10,-1500,470,0,0,-4),lant=.8,yaw=.95-1.05*g,gira=9-9*g,medo=.95,ab=1.,ox=.8-1.*g,oy=-.1,boca=.18*pul(t,.2,2),trem=.12,maos=(None,(300,430,8)),zm=(170,260),obj=lanterna,clip=('79_73',300))
def a3(t,d,T):   # fresta de baixo, sombra de pés do lado de dentro
    q=livre(t,d,(-420,-150,2900,9,2,-6,1000),(180,-130,3350,-4,1,5,1200),T,foco=1300,luz=.45);q.lz((0,-60,4300),VERM,2.8,2300);u=sm(.15,d,t)
    def f(c):
        def g(c):
            _r(c,0,0,1100,'#ff2a3a',.62);c.drawPath(pol([(-570,-30),(570,-30),(570,30),(-570,30)]),_t('#ffb0a0'))
        def tudo(c):
            g(c)
            for s in(-1,1): X=-300+430*u+s*95+(16*math.sin(t*9) if s>0 else 0);c.drawPath(pol([(X-50,-31),(X+44,-31),(X+58,31),(X-60,31)]),skia.Paint(Color=C('#1a0206'),AntiAlias=True))
        emite(c,tudo,(-1100,-1100,1100,800))
    def m(q):
        sala_(q,T,2.)
        for s in(-1,1): X=-300+430*u+s*95+(16*math.sin(t*9) if s>0 else 0);[q.plano(None,(X-60-j*22,-1.5,4540-500*(j+1)),(1,0,0),(0,0,1),120+j*44,500,1,'#0a0003',.72-.2*j) for j in range(3)]
        q.bb(0,-26,4540,1,f)
    return q,m,{}
def a4(t,d,T):   # ele sozinho no corredor com a lanterna
    q=livre(t,d,(300,-1700,-250,-6,4,6,980),(-60,-1380,1350,1,1,-3,1080),T,foco=1700,luz=.95,vai=.1)
    at,des=cst(q,t,T,30,1250,('08_04',20,200),vel=.86,obj=lanterna,andar=True);h=at.P[corpo.HD];at.alcanca(1,(h[0]+300,-1040+16*math.sin(t*9),h[2]+330),1.,(1.,.7,-.3));q.cam.foco=float(h[2]-q.cam.o[2]);z=float(h[2]);q.lz((250,-1250,z+700),AMB,1.9,2300);q.lz((h[0]-300,-1900,z-500),'#cfe8dc',.55,1900);q.lz((0,-1200,4000),VERM,1.1,1700);k0=corpo.RH if at.P[corpo.RA][0]>at.P[corpo.LA][0] else corpo.LH;Pm=at.P[k0]
    def feixeL(c): emite(c,lambda c:[c.drawPath(pol([(-10,0),(14,0),(330+k*70,-470),(560-k*50,-210)]),skia.Paint(AntiAlias=True,BlendMode=KP,Shader=skia.GradientShader.MakeRadial((0,0),620,[C('#ffd890',.30),C('#ffd890',0.)]))) for k in range(3)],(-60,-640,640,60))
    def m(q):
        sala_(q,T,1.5)
        if L(T,0)<.3 or w('n0',18)+.10<T<w('n0',18)+.2: q.bb(0,-1500,4300,1.,loira,t=T,costas=1,maos=[(-240,-60,0),(240,-60,0)],sil=.35)
        q.bb(Pm[0],Pm[1]-160,Pm[2]+40,1,feixeL);des()
    return q,m,{}
def a5(t,d,T): return H_(t,d,T,(70,-1506,545,1,0,-6,1500),(62,-1508,600,0,0,3,2050),porta=.7,lant=.5,medo=1.,ox=.1*sac(t,2,.3),oy=-.05,ab=pis(t,.35),pit=0.,gira=0.)
def b1(t,d,T): return H_(t,d,T,(-190,-1430,80,-7,-2,-6),(60,-1470,330,2,-1,4),boca=BL(T,'n1'),medo=.15,suor=.1,lant=.5,yaw=-.2+.35*sm(.2,1.6,t),clip=('18_08',668))
def vaso(c,t,u):
    forma(c,cur([(-190,-520),(190,-520),(180,-150),(-180,-150)]),'#b4c8c4',[(pol([(50,-540),(230,-540),(230,-120),(80,-120)]),'#50686e')],1,5,0);forma(c,pol([(-210,-560),(210,-560),(210,-512),(-210,-512)]),'#c6d8d2',(),1,4,6);forma(c,pol([(-158,-470),(-90,-470),(-90,-446+34*u),(-158,-446+34*u)]),'#d0a848',(),1,3,5)
    forma(c,cur([(-250,-120),(0,-180),(250,-120),(256,-40),(180,120),(110,330),(-110,330),(-180,120),(-256,-40)]),'#b9cec8',[(cur([(60,-190),(300,-140),(300,340),(40,340),(130,120)]),'#4e676e')],1,5,0);forma(c,oval(0,-86,222,78),'#dfece6',(),1,4,0);forma(c,oval(0,-80,178,56),'#16323a',(),1,3,0)
    if M.aux: return
    c.save();c.clipPath(oval(0,-80,176,54),skia.ClipOp.kIntersect,True)
    for i in range(7): a=np.linspace(0,5.4,26)+i*.9-t*9*(1-.3*i/7);r=np.linspace(176,14,26);traco(c,[(float(x),float(y)) for x,y in zip(np.cos(a)*r,-80+np.sin(a)*r*.31)],('#5aa8a8','#a8e8e0','#2a6a70')[i%3],7+2*(i%2))
    for i in range(5): a=np.linspace(0,4.2,20)+i*1.3-t*8;r=np.linspace(150,10,20);traco(c,[(float(x),float(y)) for x,y in zip(np.cos(a)*r,-80+np.sin(a)*r*.31)],('#d8b048','#f0d880')[i%2],5)
    c.restore()
def b2(t,d,T):   # a descarga dispara sozinha, com cabelo loiro na água
    q=livre(t,d,(-160,-1500,-350,-4,24,-8,1000),(40,-1330,60,1,27,5,1150),T,foco=1000,luz=.0,teto=.7);q.lz((100,-2300,400),VERD,2.2*L(T,1),2900);q.lz((-500,-700,500),'#5affd0',.8,1500);q.amb=(.07,.12,.13);q.neb=('#06171c',9500.);q.molha=.9;u=sm(.0,.12,t)*(1-sm(.7,1.,t))
    def m(q): q.plano('lpiso',(-1500,0,-600),(1,0,0),(0,0,1),3000,2200,.86);q.plano('lparede',(-1500,-3000,1300),(1,0,0),(0,1,0),3000,3000,.76);[q.plano('pbox',(s*620,-2300,-200),(0,0,1),(0,1,0),1500,2100,.9) for s in(-1,1)];q.bb(0,-2,860,1,chao,r=360);q.bb(0,-330,860,1.25,vaso,t=t,u=u)
    return q,m,{}
def b3(t,d,T):   # ele dá de ombros; atrás passa alguém
    u=(t-.35)/1.5
    def an(q):
        if 0<u<1: q.bb(900-1900*u,-1500,3300,1.,loira,t=T,anda=t*1.6,sil=.45,yaw=-.6,ab=.9)
    return H_(t,d,T,(170,-1500,130,7,0,6),(10,-1500,330,0,0,-4),boca=BL(T,'n1'),medo=.0,suor=.0,sorri=.25,antes=an,dof=.5,yaw=.15*math.sin(t*2.2),gira=4*math.sin(t*2.5),ab=.66*pis(t,.9),lant=.4,clip=('18_08',690))
def ralo(c,t):
    forma(c,cur([(-600,-160),(600,-160),(560,260),(300,520),(-300,520),(-560,260)]),'#b9cec8',[(cur([(120,-190),(660,-190),(640,540),(160,540),(330,200)]),'#4e676e')],1,6,0);forma(c,oval(0,70,420,190),'#8fa8a4',[(oval(80,110,380,170),'#40585e')],1,4,0);forma(c,oval(0,110,120,56),'#0a1216',(),1,5,0)
    u=min(1,t/1.0)
    for i in range(30): x=-84+i*5.8;a=i*.8;L0=(420+90*math.sin(i*1.9))*(.35+.65*u);traco(c,[(x,112),(x*1.15+6*math.sin(t*3+a),124+L0*.04),(x*2.0+30*math.sin(t*2.3+a),130+L0*.18),(x*4.0+46*math.sin(t*1.9+a),90+L0*.42+20*math.sin(a)),(x*4.6+70*math.sin(t*1.7+a),110+L0*.85)],('#c89c3c','#7a5520','#f0d880','#a87a2c')[i%4],13-i%3*3)
    forma(c,pol(tubo(cat([(0,-420),(0,-300),(0,-230)],7),[60,56,46])),'#c8b070',[(pol([(16,-430),(80,-430),(80,-220),(16,-220)]),'#5a4020')],1,5,6);v=(t*1.5)%1;Y=-215+320*v*v;emite(c,lambda c:(_r(c,0,Y,60,'#a8fff0',.4),c.drawPath(cur([(0,Y-26),(15,Y+4),(0,Y+20),(-15,Y+4)]),_t('#e8ffff'))),(-60,Y-60,60,Y+60))
def b4(t,d,T):   # cabelo subindo pelo ralo da pia
    q=livre(t,d,(-120,-1500,-200,-4,14,8,1000),(30,-1420,120,1,13,-5,1250),T,foco=800,luz=0.);q.amb=(.07,.12,.13);q.neb=('#06171c',9500.);q.lz((-200,-2300,200),VERD,2.3*L(T,1),2700);q.lz((400,-1000,300),AMB,.7,1300)
    def m(q): q.plano('lparede',(-1800,-3400,1100),(1,0,0),(0,1,0),3600,3600,.76);q.bb(0,-1130,800,1,ralo,t=t)
    return q,m,{}
def LP(z): return [((0,-2780,zz),.85*math.exp(-((z-zz)/1500)**2)) for zz in(500,1900,3500)]
def c1(t,d,T):   # entra decidido: andar de captura real, câmera recua na frente dele
    q=livre(t,d,(-230,-880,2080,-6,-3,-6,1000),(120,-960,-720,3,-2,4,1000),T,foco=1500,luz=1.05,teto=.62,vai=.06);at=corpo.Ator(q,'08_04',20,220,0,3980).pose(t);z=float(at.P[0][2]);x=float(at.P[0][0]);q.cam.foco=max(700,z-q.cam.o[2]);q.lz((x-700,-2100,z-900),'#cfe8dc',.75,2300);q.lz((x+500,-1000,z-700),AMB,.35,1500);q.lz((x-80,-1250,z+420),VERD,1.0*L(T,1),1900)
    def m(q): sala_(q,T,0);at.cena(lambda c:elenco.cabecaG(c,t,8,yaw=.10*math.sin(t*1.7)-.05,pit=.04*math.sin(t*7),sorri=.12,suor=.1,boca=BL(T,'n2')*.0,ab=.82*pis(t,1.,2.3),ox=.35*sac(t,3,.8),oy=0,refl=OL(T)),LP(z))
    return q,m,{}
def moldura(q,T,z=560,baf=0.,rach=0.):
    """espelho visto de frente: moldura, manchas, embaçado e reflexos correndo no vidro"""
    def f(c):
        for p in([(-1400,-2400),(-470,-2400),(-470,2400),(-1400,2400)],[(470,-2400),(1400,-2400),(1400,2400),(470,2400)],[(-480,-2400),(480,-2400),(480,-820),(-480,-820)],[(-480,800),(480,800),(480,2400),(-480,2400)]): forma(c,pol(p),'#5c8a7c',(),None,1,0)
        forma(c,pol([(-520,-870),(520,-870),(470,-820),(-470,-820)]),'#3a2a20',(),1,4,2);forma(c,pol([(-520,850),(520,850),(470,800),(-470,800)]),'#5a4030',(),1,4,2);[forma(c,pol([(s*520,-870),(s*470,-820),(s*470,800),(s*520,850)]),'#4a342a',(),1,4,2) for s in(-1,1)]
        r=random.Random(4);[forma(c,cur([(s*470,y),(s*(470-r.uniform(20,70)),y+30),(s*(470-r.uniform(10,40)),y+90),(s*470,y+140)]),'#2a2018',(),None,1,0) for s in(-1,1) for y in range(-780,760,210)]
        def g(c):
            u=(T*.22)%1.6-.3
            for a,b_ in((0,70),(110,24)): X=-700+1500*u+a;c.drawPath(pol([(max(-470,X),800),(min(470,max(-470,X+b_)),800),(min(470,max(-470,X+b_+420)),-820),(min(470,max(-470,X+420)),-820)]),_t('#bffff0',a=.07))
            if baf>0: _r(c,0,330,330,'#dffff6',.42*baf);_r(c,60,260,220,'#dffff6',.3*baf)
            for i in range(9): x=-400+i*97;v=(T*.05+i*.37)%1;y=-780+1500*v;c.drawPath(pol([(x-1.5,y-120),(x+1.5,y-120),(x+2,y),(x-2,y)]),_t('#dffff6',a=.25));c.drawPath(oval(x,y,5,8),_t('#f0fffa',a=.7))
        emite(c,g,(-520,-900,520,860))
    q.bb(0,-1480,z,.80,f)
def esp(t,d,T,a,b,baf=0.,antes=None,k=8,ombro=True,**o):
    """ele no espelho: o reflexo de frente e o ombro dele no primeiro plano"""
    def ex(q):
        moldura(q,T,560,baf)
        if ombro: q.bb(-330,-1330,330,1,costasV,t=T,k=k)
    q,m,p=H_(t,d,T,a,b,z=1050,extra=ex,antes=antes,k=k,dof=.55,**o);q.cam.foco=900;return q,m,p
def c2(t,d,T): return esp(t,d,T,(170,-1470,-560,5,0,6),(50,-1480,-300,1,0,-3),boca=BL(T,'n2'),medo=.0,suor=.15,ab=.86*pis(t,.7),yaw=.1*math.sin(t*2),lant=.4,clip=('40_10',310))
def c3(t,d,T):   # provoca; no fim ela já está atrás
    u=sm(w('s4',4),w('s4',4)+.1,T);v=sm(w('s4',4)-.2,w('s4',4)+1.,T)
    return esp(t,d,T,(-120,-1480,-420,-4,0,-6),(20,-1490,-60,0,0,4),boca=BL(T,'s4')*1.2,baf=.3*pul(T,w('s4',2),1.2),medo=.35*u,suor=.1,sorri=.9*(1-u),ab=(.62+.3*u)*pis(t,.5),ox=.15-.6*u,yaw=-.12+.05*math.sin(t*3),gira=-5+4*math.sin(t*2.4),ombro=False,antes=lambda q:v>0 and q.bb(560-190*v,-1540,2900,1.,loira,t=T,sil=.30,ab=.95,yaw=-.2),lant=.3,clip=('18_08',596))
def d0(t,d,T):   # a lâmpada estoura
    k=1. if T<APAGA else 0.;q=livre(t,d,(150,-1500,300,4,-17,8,1000),(-40,-1700,700,0,-15,-6,1150),T,trem=.5*pul(T,APAGA,3),foco=1500,luz=1.)
    q,m,p=q,(lambda q:(sala_(q,T,0),vig(q,t,T,0,1500,k=8,medo=.8*(1-k)+.2,pit=-.5,oy=-.8,suor=.4,ab=.92,refl=OL(T),clip=('79_73',40))())),dict(flash=.5*pul(T,APAGA,14))
    def f(c):
        u=T-APAGA
        if 0<u<1.2:
            r=random.Random(9)
            for i in range(60): a=r.uniform(-.3,3.4);v=r.uniform(200,1100);x=540+math.cos(a)*v*u;y=360+math.sin(a)*v*u*.6+1500*u*u;l=1-u/1.2;c.drawPath(pol([(x,y),(x-math.cos(a)*26,y-30-60*u)],False),_t(('#fff0b0','#a8fff0','#ffc060')[i%3],3.5,a=l))
            _r(c,540,360,500,'#dffff4',.6*math.exp(-u*7))
    q.fx.append(f);return q,m,p
def porta_mae(q,T,z=4330,**k): q.bb(0,-2,z,1,chao);q.bb(0,-1500,z,1.,loira,**(dict(t=T,costas=1,maos=[(-250,-80,-4),(250,-80,4)],medo=1.3)|k))
def d1(t,d,T):   # acende: a mulher de costas no fundo
    q=livre(t,d,(-140,-1520,-300,-2,0,-6,1050),(20,-1500,1100,0,0,2,1250),T,foco=3000,dof=.5);q.lz((0,-1300,4300),VERM,1.4,1500);k=.5+.5*math.sin(T*23)*math.sin(T*3)
    def m(q): sala_(q,T,1.5+1.8*k);porta_mae(q,T);cst(q,t,T,-400,760,('79_73',60,200),Ls=LP(700))[1]()
    return q,m,dict(flash=.18*pul(t,.02,12))
def d2(t,d,T):   # chegando nela
    k=max(0,math.sin(T*9))**6;q=livre(t,d,(260,-1150,2500,7,2,7,1000),(-60,-1500,3300,-2,0,-4,1100),T,foco=1300,trem=.25*k);q.lz((0,-700,4200),VERM,1.7,1700);return q,lambda q:(sala_(q,T,1.+4*k),porta_mae(q,T,vento=.4)),{}
def d3(t,d,T):   # as mãos dela na porta que treme
    k=max(0,math.sin(T*9))**6;q=livre(t,d,(-420,-1700,3250,7,3,-9,1150),(-300,-1620,3480,1,2,5,1250),T,foco=900,trem=.35*k);q.lz((-500,-1500,4150),VERM,1.1,1400);q.lz((300,-2300,3700),VERD,1.4,1900);return q,lambda q:(sala_(q,T,1.+4*k),porta_mae(q,T,medo=2.)),{}
def d4(t,d,T): return H_(t,d,T,(160,-1460,120,6,-1,7),(-20,-1490,400,0,0,-4),boca=BL(T,'s0')*1.1,medo=1.,ab=pis(t,.4,.55,1.5,2.3),ox=.7*sac(t,3,.4),clip=('79_73',215),porta=.25,trem=.05,gira=5*math.sin(t*3.1))
def d5(t,d,T): return H_(t,d,T,(-64,-1504,520,-1,0,7,1350),(-58,-1508,575,0,0,-3,1850),boca=BL(T,'s0'),medo=1.,porta=.6,ab=pis(t,.3,.45,1.2),ox=.12*sac(t,3,.3),oy=0.,pit=0.,gira=0.)
def e1(t,d,T):   # mão estendida, chegando por trás dela
    u=sm(0,d,t);q=livre(t,d,(300,-1650,1500,6,2,-6,1050),(120,-1560,2300,2,0,3,1150),T,foco=1900);q.lz((0,-900,4300),VERM,1.3,1600)
    at,des=cst(q,t,T,-240,2560,('17_03',520,199),andar=True);h=at.P[corpo.HD];u2=sm(.2,1.1,t);at.alcanca(1,(h[0]+330,-1330-90*u2,h[2]+440),.35+.65*u2,(.9,.8,-.2));at.abre[1]=1;q.lz((h[0]-200,-2000,h[2]-600),'#cfe8dc',.7,2100)
    def m(q): sala_(q,T,1.5);porta_mae(q,T,medo=.8);des()
    return q,m,{}
def e2(t,d,T):   # a cabeça dela vira
    v=w('n4',7);u=T-v;g=mola(T,v,7,7);tr=1 if u>0 else 0
    return L_(t,d,T,(60,-1500,340,2,0,-5),(0,-1500,440,0,0,3),trem=.5*pul(T,v,5),costas=0 if tr else 1,yaw=.9-.95*g,gira=-24*(1-min(1,g)) if tr else 4*math.sin(t*5),ab=.95 if u>.18 else .1,ox=0,oy=0,medo=1.,vento=1.*pul(T,v,2.5),porta=.2)
def e3(t,d,T): return L_(t,d,T,(26,-1452,585,0,0,8,1300),(4,-1430,610,0,0,-3,1700),ox=.06*sac(t,3,.3),oy=0,yaw=0.,gira=0.,ab=.95,medo=1.,choro=0.,porta=.15)
def e4(t,d,T): return L_(t,d,T,(-160,-1440,180,-6,-2,-7),(20,-1470,420,0,0,4),boca=BL(T,'l0')*1.15,medo=1.6,choro=.9,ab=.95,maos=((-190,430,20),(190,420,-20)),porta=.3,trem=.06,gira=6*math.sin(t*4.3))
def e5(t,d,T): return L_(t,d,T,(120,-1420,330,4,-3,9),(-10,-1450,520,0,-1,-3),boca=BL(T,'l0')*1.3,medo=2.,choro=1.,ab=1.,ox=.9,yaw=.25,porta=.55,trem=.12,vento=.6)
def f1(t,d,T): u=sm(w('n5',2)-.1,w('n5',2)+.1,T);return H_(t,d,T,(-90,-1500,330,-3,0,5),(30,-1505,500,0,0,-3),boca=0.,medo=.6+.4*u,ox=-.9*u,yaw=-.1-.3*u,ab=pis(t,.35),porta=.25+.5*u)
def f2(t,d,T):   # abre devagar, ninguém segurando
    u=sm(.1,d+.4,t);q=livre(t,d,(-300,-1300,1900,-5,0,-7,1050),(60,-1350,3000,1,0,3,1100),T,foco=1700,luz=.7);q.lz((-900,-1800,2500),VERD,1.5,2900);return q,lambda q:sala_(q,T,4+34*u),{}
def maoB(c,t,g,i): membro(c,[(520,150+40*i),(300,70),(40,0)],[150,120,84],CSo,CEs);garra(c,0,0,g,2.3,.7,t,CA_,CSo,.12+.1*math.sin(t*3+i))
def dedosP(q,T,ang,u,z0=4600):
    a=math.radians(ang)
    for i,(y,g) in enumerate(((-1720,-96),(-1240,-84))): x=-575+1150*math.cos(a);z=z0-1150*math.sin(a)-30;q.bb(x+150-190*mola(u,i*.35,7,6),y,z-20,1.,maoB,t=T,g=g,i=i)
def f3(t,d,T): q=livre(t,d,(420,-1500,2300,3,0,8,1150),(330,-1480,2850,0,0,-3,1250),T,foco=1250,luz=.55,trem=.15);q.lz((500,-1500,3000),VERD,1.,1500);q.lz((-900,-1800,2700),VERD,1.2,2600);return q,lambda q:(sala_(q,T,40),dedosP(q,T,40,t)),{}
def f4(t,d,T):   # ela sai de dentro, curvada
    u=sm(.1,d-.1,t);q=livre(t,d,(-200,-900,1500,-3,-5,-8,1050),(60,-1100,2100,0,-5,4,1150),T,foco=2100,luz=.6,trem=.2+.3*u);q.lz((0,-2300,3500),VERD,1.,1900)
    def den(q): (lambda v:q.bb(60,-1500-420*u,4560-600*u,.74+.41*v,coisa,t=T,boca=.05+.25*u,gira=-14*(1-u)+4*math.sin(t*3),maos=[(-300-260*v,1000-900*v,-14,1.),(300+260*v,980-920*v,16,1.)] if u>.3 else None,olhos=.6))(sm(.3,1.,u))
    def m(q): sala_(q,T,40+45*u,dentro=None if u>.3 else den);u>.3 and den(q)
    return q,m,dict(cromo=.25*u)
def mons(t,d,T,a,b,z=1700,trem=.1,ang=88,y=-1850,**k):
    cm=cam(t,a,b,d,trem=trem);cm.foco=z-cm.o[2];q=Q(cm);q.teto=.62;luzS(q,T,.8);q.lz((-420,-2100,z-900),VERD,1.2,2300);q.lz((700,-1100,z-300),VERM,2.0,2200);po(q,T,30,'#ffb0b0',.25);A=dict(boca=.12,maos=[(-600,200,-12,1.1),(600,140,14,1.1)],gira=5*math.sin(t*2.2));A.update(k)
    def m(q): sala_(q,T,ang);M.fil='#8affe0';q.bb(0,y,z,1.,coisa,t=T,**A)
    return q,m,{}
def g1(t,d,T): return mons(t,d,T,(-180,-1650,-200,-5,-2,-9),(20,-1780,330,0,0,4),boca=.06+.42*BL(T,'k0'),olhos=.5)
def g2(t,d,T): return mons(t,d,T,(60,-1730,700,1,-3,7,1150),(0,-1660,930,0,-1,-4,1250),boca=.30+.45*BL(T,'k0')+.4*sm(d-.5,d,t),olhos=1.,gira=2*math.sin(t*3),maos=None)
def g3(t,d,T): u=sm(0,.15,t);q,m,p=H_(t,d,T,(120,-1440,250,5,-2,-10),(-20,-1470,420,0,0,6),porta=.9,grito=u,medo=1.,ab=1.,ox=0,oy=-.2,trem=.5,maos=((-300,40,-30),(310,20,30)),zm=(260,240),clip=('79_73',230));return q,m,dict(cromo=.4)
def par(q,T,ang,forca=1.,t0=0.):
    """os dois com as mãos encostadas na folha da porta, onde ela estiver"""
    tg=math.tan(math.radians(min(ang,40)));f=lambda x:4588-(x+575)*tg-26;x=300;zz=f(x)-420
    at,des=cst(q,T-t0,T,x,zz,('81_05',90,200),vel=.75,vaivem=1.5,alvos=((x-265,-1480,f(x-265)),(x+265,-1430,f(x+265))),medo=.8*forca)
    q.bb(-330,-1480,min(4230,f(-330)-110),1.,loira,t=T,costas=1,maos=[(-200,-120,-6),(230,-160,6)],medo=2.,vento=.7);des()
def bracoM(q,T,ang,u):
    a=math.radians(ang);x=-575+1150*math.cos(a);z=4600-1150*math.sin(a);q.bb(x,-1900,z-30,1.,lambda c:(membro(c,[(60,60),(110,-230*u),(-120*u,-160+60*math.sin(T*6))],[120,96,70],CA_,CSo),garra(c,-150*u,-120+60*math.sin(T*6),-120+20*math.sin(T*7),2.5,1.,T,CA_,CSo,.12)))
def h1(t,d,T):   # os dois empurram
    k=.5+.5*math.sin(T*11);ang=26-10*sm(0,d,t)+5*k;q=livre(t,d,(-420,-1900,1900,8,4,-9,1000),(180,-1560,2700,-3,1,5,1100),T,foco=1700,trem=.45);q.lz((500,-1400,3700),VERM,1.6,1900);return q,lambda q:(sala_(q,T,ang),bracoM(q,T,ang,1),par(q,T,ang)),dict(cromo=.2)
def h2(t,d,T): return H_(t,d,T,(150,-1440,260,6,-2,9),(0,-1470,470,0,0,-5),boca=BL(T,'s1')*1.3,medo=1.,ab=.45+.45*(BL(T,'s1')>.2),trem=.35,porta=.9,gira=7*math.sin(t*9),yaw=.3,clip=('79_73',235),pit=.1)
def h3(t,d,T):   # a cara dela espremida na fresta
    k=.5+.5*math.sin(T*11);q=livre(t,d,(330,-1700,3000,0,0,8,1150),(300,-1650,3350,0,0,-4,1250),T,foco=1150,trem=.4,luz=.8);q.lz((500,-1800,3700),VERD,1.6,1400);q.lz((600,-1200,4300),VERM,1.6,1400)
    def m(q): sala_(q,T,34,dentro=lambda q:q.bb(420,-1760,4540,1.,coisa,t=T,boca=.25+.5*k,gira=16+6*math.sin(t*8),olhos=1.));dedosP(q,T,34,9)
    return q,m,dict(cromo=.35)
def h4(t,d,T): return L_(t,d,T,(-140,-1450,250,-5,-1,-9),(20,-1480,470,0,0,5),boca=.25+.2*math.sin(t*13),medo=2.2,ab=.6,choro=.5,trem=.35,porta=.9,gira=-8*math.sin(t*8),vento=1.2,maos=((-250,-60,-10),(260,-80,10)))
def h5(t,d,T):   # fecha
    u=min(1,max(0,(T-(BATE-.35))/.35))**2;ang=22*(1-u);k=pul(T,BATE,6);q=livre(t,d,(-300,-1700,2200,5,2,-8,1050),(80,-1450,2950,-1,0,3,1100),T,foco=1600,trem=.3+1.6*k)
    def f(c):
        v=T-BATE
        if 0<v<1.: r=random.Random(7);[c.drawPath(oval(540+r.uniform(-420,420)*(1+v),r.uniform(300,1500)+500*v*v,r.uniform(3,10)*(1-v),r.uniform(3,8)*(1-v)),_t('#c8c0b0',a=.7*(1-v))) for _ in range(70)]
    q.fx.append(f);return q,lambda q:(sala_(q,T,ang),u<.8 and bracoM(q,T,max(ang,3),1-u),par(q,T,ang,1-.6*u)),dict(flash=.45*pul(T,BATE,12),cromo=.6*k)
def i1(t,d,T): return H_(t,d,T,(-170,-1450,150,-6,-1,-6),(30,-1480,390,1,0,3),boca=BL(T,'n6'),medo=.45,suor=1.,ab=.7*pis(t,.8),resp=1.3*math.sin(t*8),pit=.12,clip=('40_10',1200),mov=.8,porta=.15)
def i2(t,d,T): return L_(t,d,T,(170,-1470,200,6,-1,6),(20,-1490,420,0,0,-3),boca=.35*BL(T,'n6'),medo=.3,ab=.62*pis(t,.7),pit=.08,yaw=.25,ox=-.4,hum=.12)
def aula(q,T):
    q.molha=.0;q.amb=(.22,.18,.13);q.neb=('#3a2a1c',12000.);M.fil='#ffe0a0';q.plano('piso',(-2000,0,-900),(1,0,0),(0,0,1),4000,4000,1.4);q.plano(None,(-2000,-3200,2300),(1,0,0),(0,1,0),4000,3200,1,'#c89a60');q.plano('madeira',(-1250,-2450,2290),(1,0,0),(0,1,0),2500,1350,1.);q.plano(None,(-1180,-2380,2284),(1,0,0),(0,1,0),2360,1210,1,'#1f5a44')
    def giz(c):
        if M.aux: return
        [traco(c,[(x+i*46,y+20*math.sin(i*2.1+y)) for i in range(n)],'#e8f4e4',9) for x,y,n in((-1000,-360,9),(-1000,-230,12),(-1000,-100,7),(420,-360,10),(420,-240,8),(420,-120,11))];traco(c,[(480,160),(640,40),(800,160),(480,160)],'#f0e0a0',9)
    q.bb(0,-1720,2278,1,giz)
def i3(t,d,T):   # quando ela era professora
    q,m,p=L_(t,d,T,(-240,-1380,-250,-7,0,4),(80,-1420,120,2,0,-2),luz=0.,mundo=lambda q:aula(q,T),hum=1.,medo=0.,ab=.8*pis(t,.9),boca=.3*abs(math.sin(t*7)),ox=.4*math.sin(t*1.6),yaw=.2*math.sin(t*1.6),maos=((-300,640,20),(330,150+20*math.sin(t*5),14)),teto=.46);q.lz((-900,-2300,300),'#ffd890',1.0,3400);q.lz((800,-1500,200),'#ffb070',.4,2400);feixe(q,-200,260,300,1000,1900,'#ffe0a0',.07);brasas_(q,t);return q,m,dict(sat=1.2,bloom=1.)
def brasas_(q,t):
    def f(c):
        r=np.random.default_rng(6);[_r(c,(a*1200+40*math.sin(t+b*9))%1100,(b*1950-t*30)%1950,10+10*e,'#ffe8b0',.35+.3*math.sin(t*2+a*20)) for a,b,e in r.random((40,3))]
    q.fx.append(f)
def i4(t,d,T):   # os anos passando
    u=t/max(d,.1);s=.5+.5*math.sin(t*17);q=livre(t,d,(-360,-2350,1500,7,11,-6,1000),(60,-1700,2700,-1,4,3,1100),T,foco=2100,luz=.35+.8*s);q.lz((-1100,-2500,3300),('#ffd8a0' if s>.5 else '#5a80ff'),2.2,3400);return q,lambda q:(sala_(q,T,1.5+1.5*s),porta_mae(q,T,vento=.5)),dict(cromo=.15)
def j1(t,d,T):   # as mãos dela voltando a ter cor
    u=sm(.2,d,t);q=livre(t,d,(-60,-1330,120,-1,20,7,1050),(20,-1290,330,0,23,-3,1150),T,foco=680,luz=.8,teto=.5);q.lz((0,-700,560),'#ffd8a0',.7*u,1300)
    def m(q): sala_(q,T,0);q.bb(0,-1500,1000,1,loira,t=T,maos=((-135,500,-16),(135,500,16)),hum=u,medo=.6*(1-u),pit=.4,ab=.35);q.bb(0,-1000,960,1,lambda c:emite(c,lambda c:_r(c,0,0,420,'#ffdca0',.12*u),(-420,-420,420,420)))
    return q,m,{}
def j2(t,d,T): u=sm(0,.35,t);return L_(t,d,T,(110,-1480,260,4,0,-5),(0,-1500,480,0,0,3),hum=.45,medo=.3,ab=.4+.5*u,pit=.3*(1-u),oy=.6*(1-u),ox=0,choro=.3+.7*sm(.6,1.4,t),yaw=.1)
def j3(t,d,T): return L_(t,d,T,(66,-1500,560,1,0,-6,1350),(58,-1502,600,0,0,3,1750),hum=.7,medo=.25,ab=.8*pis(t,.4),choro=1.,ox=0.,yaw=0.,gira=0.,oy=0.)
def j4(t,d,T): q,m,p=L_(t,d,T,(-130,-1460,250,-4,-1,5),(0,-1480,450,0,0,-3),hum=1.,medo=.35,boca=BL(T,'l1')*1.1,ab=.78*pis(t,.5,2.2),choro=1.,gira=3*math.sin(t*2.6),maos=((-120,470,34),(120,480,-34)));q.lz((300,-1700,500),'#ffd8a0',.45,1600);q.teto=.48;return q,m,p
def k1(t,d,T):   # ela vai embora pela luz
    u=sm(.2,d+.3,t);q=livre(t,d,(260,-1560,250,5,1,-6,1050),(-40,-1520,520,-1,0,3,1150),T,foco=2300,luz=.7)
    at,des=cst(q,t,T,-330,1130,('79_73',200,200));h=at.P[corpo.HD];at.alcanca(1,(h[0]+330,-1330-100*u,h[2]+430),sm(0,.6,t),(.9,.8,-.2));at.abre[1]=1
    def m(q):
        sala_(q,T,0,porta=False);q.plano(None,(-420,-2300,4590),(1,0,0),(0,1,0),840,2300,1,'#ffe8c0');q.bb(0,-1150,4570,1,lambda c:emite(c,lambda c:(_r(c,0,0,1700,'#ffdca0',.62),c.drawPath(pol([(-420,-1150),(420,-1150),(420,1150),(-420,1150)]),_t('#fff2d8',a=.85)),[c.drawPath(pol([(-420+k*60,-1150),(420-k*60,-1150),(1100-k*120,1500),(-1100+k*120,1500)]),_t('#ffdca0',a=.05)) for k in range(3)]),(-1700,-1700,1700,1700)))
        q.bb(0,-1500,2700+1300*u,1.,loira,t=T,costas=1,hum=1.,anda=t*1.1,medo=0.);des()
    q.lz((0,-1300,4100),'#ffd8a0',2.6,3600);return q,m,dict(bloom=1.25)
def k2(t,d,T): return H_(t,d,T,(140,-1450,170,6,-1,-8),(-10,-1480,430,0,0,5),boca=BL(T,'s3')*1.35,medo=1.,ab=pis(t,.7,1.9),trem=.12,maos=(None,(270,150+30*math.sin(t*6),14)),zm=(170,300),clip=('79_73',200),gira=6*math.sin(t*4.1),luz=.8)
def prensa(q,t,T,k,**A):   # costas coladas na porta, braços abertos segurando a folha
    at=corpo.Ator(q,'79_73',160,200,0,4390,k=8).pose(t);m=(at.C[:,corpo.HP]@at.R.T).mean(0);at.P=at.P-[m[0],0,m[2]+90*k];at.treme(T,.9);h=at.P[corpo.HD]
    for i,s_ in enumerate((-1,1)): at.alcanca(s_,(s_*440,-1010+40*s_,4545-90*k),1.,(.5,1.,-.4));at.abre[i]=1
    at.gc=5*math.sin(t*6);at.cena(lambda c:elenco.cabecaG(c,T,8,**A),LP(3900))
def k3(t,d,T):   # a porta empurra as costas dele
    k=max(0,math.sin(t*10))**4;q=livre(t,d,(-300,-1250,2300,-6,-1,8,1000),(40,-1420,2900,0,0,-4,1100),T,foco=1300,trem=.25+.6*k);q.lz((0,-1300,3700),VERM,.7+.9*k,1900);q.lz((200,-1500,3500),'#d8f0e4',.7,1500);q.lz((-300,-2300,3300),VERD,1.4,1900);return q,lambda q:(sala_(q,T,2+7*k),prensa(q,t,T,k,medo=1.,grito=.35*BL(T,'s3'),boca=BL(T,'s3'),suor=1.,ab=1.,ox=.5*sac(t,2,.3),refl=OL(T,.5))),dict(cromo=.3*k)
def segura(q,t,T,k): cst(q,t+(1.2 if k==9 else 0),T,0,4140,('81_05',90,200),k=k,vel=.6 if k==8 else .4,vaivem=1.6,alvos=((-265,-1480,4570),(265,-1430,4570)),medo=.35)[1]()
def l1(t,d,T):   # tempo passando, ele de costas na porta
    s=.5+.5*math.sin(t*15);q=livre(t,d,(60,-1600,2900,0,1,5,1100),(-40,-1750,300,0,2,-3,950),T,foco=2800,dof=.4,luz=.35+.7*s);q.lz((-1000,-2500,3000),'#ffd8a0' if s>.5 else '#4a70ff',2.,3400);q.lz((0,-900,4300),VERM,1.2,1500);return q,lambda q:(sala_(q,T,1.5+s),segura(q,t,T,8 if t<d*.5 else 9)),{}
def l2(t,d,T): return H_(t,d,T,(-120,-1470,260,-4,-1,-6),(20,-1485,460,0,0,3),k=9,boca=BL(T,'n8'),medo=.1,suor=.0,ab=.52*pis(t,.8,1.7),oy=.25,pit=.12,porta=.2,luz=.85,clip=('40_10',2420))
def l3(t,d,T): k=max(0,math.sin(T*8))**6;q=livre(t,d,(-420,-1560,2750,5,2,8,1100),(-200,-1430,3050,0,1,-4,1250),T,foco=1200,trem=.3*k);q.lz((-500,-1500,4100),VERM,.9,1400);q.lz((300,-2300,3700),VERD,1.4,1900);return q,lambda q:(sala_(q,T,1.+4*k),segura(q,t,T,9)),{}
def m1(t,d,T): return H_(t,d,T,(130,-1490,280,4,0,5),(0,-1495,520,0,0,-3),k=9,boca=BL(T,'n9'),medo=.15,suor=0.,ab=.6*pis(t,.9),ox=0.,oy=0.,yaw=.05*math.sin(t*1.4),gira=2*math.sin(t*1.6),porta=.15,clip=('40_10',2860),mov=.9)
def casa(q,T):
    q.molha=0.;q.amb=(.16,.13,.16);q.neb=('#241a30',9000.);M.fil='#ffc8a0';q.plano('azulejo',(-1500,-3000,2400),(1,0,0),(0,1,0),3000,3000,.8);q.plano(None,(-1500,-3000,2392),(1,0,0),(0,1,0),3000,3000,1,'#a87088',.55);q.plano(None,(300,-2300,2380),(1,0,0),(0,1,0),760,2300,1,'#1a1018');q.plano(None,(-1200,-2100,2384),(1,0,0),(0,1,0),560,520,1,'#5a3a50')
def m2(t,d,T,ele=0.):   # alguém brincando no espelho de casa
    f=.5+.5*abs(math.sin(t*2.4))
    def an(q):
        if ele>0: vig(q,t,T,520-120*ele,1800,k=9,y=-1560,medo=.0,ab=.75,sorri=0.,luaolho=.55,refl=OL(T),clip=('40_10',2860))()
    cm=cam(t,(-150,-1470,-520,-4,0,-6),(20,-1480,-160,0,0,3),d);cm.foco=1250;cm.dof=.4;q=Q(cm);q.teto=.62;q.teto=.44;q.lz((-450,-2300,500),'#ffd0a0',1.1*(1-.5*ele),2600);q.lz((200,-1100,700),'#ffb060',.5*f,1400);q.lz((900,-1700,1400),'#6affd8',1.9*ele,1500)
    def m(q): casa(q,T);an(q);q.bb(-60,-1450,1050,1,pessoa,t=T,k=2,medo=.7*ele,suor=0.,sorri=.8*(1-ele),boca=.35*abs(math.sin(t*6))*(1-ele),ab=pis(t,.8),ox=.5*ele,yaw=-.1+.1*math.sin(t*2),maos=(None,(200,430,-6)),refl=[('#ffd090',.9,-4,6,3,7)]);moldura(q,T,560,.5*(1-ele))
    return q,m,{}
def m3(t,d,T): return m2(t,d,T,sm(.1,.5,t))
def n1(t,d,T): u=sm(d-1.2,d-.15,t);return H_(t,d,T,(0,-1500,420,0,0,-3,1200),(0,-1502,560,0,0,2,1500),k=9,boca=BL(T,'s2')*.8,medo=0.,suor=0.,ab=.62*(1-u)*pis(t,.5)+.03,oy=.3+.3*u,ox=0.,yaw=0.,pit=.1*u,gira=5*u,porta=.4*u,luz=.8)
def n2(t,d,T):   # as mãos escorregam, três batidas, a porta solta
    k=sum(pul(T,b,9) for b in BAT2);u=sm(BAT2[2]+.15,PULA,T);q=livre(t,d,(-160,-1250,2300,-4,0,-6,950),(20,-1300,3000,0,0,3,1050),T,trem=.1+.9*k,foco=1700,luz=.6);q.lz((-700,-1900,2700),VERD,1.6,2800);q.lz((0,-60,4300),VERM,1.4+2*k,1700)
    def m(q): sala_(q,T,1.2+6*k+26*u);u>.05 and dedosP(q,T,1.2+26*u,u*1.4)
    return q,m,dict(cromo=.5*k)
def n3(t,d,T):   # ela pula na câmera
    u=min(1,t/.42);v=u*u*(3-2*u);q,m,p=mons(t,d,T,(0,-1700,-300,0,0,-14),(0,-1720,350,0,0,14),z=3300-2150*v,trem=1.5,boca=.35+.85*v,olhos=1.,y=-1850+60*v,maos=[(-640+80*v,-60,-10,1.3),(640-80*v,-90,12,1.3)]);return q,m,dict(cromo=.4*(1-v)+.12,flash=.4*pul(t,0,14))
def preto(t,d,T): return Q(Cam3(0,0,0)),lambda q:None,dict(fade=1.)
CENAS=[(0,a1),(1.52,a2),(w('n0',5)-.05,a3),(w('n0',11)-.05,a4),(w('n0',18)+.35,a5),(VOZ[K_['n1']]-.1,b1),(w('n1',9)-.05,b2),(w('n1',13)-.05,b3),(w('n1',18)-.05,b4),(VOZ[K_['n2']]-.1,c1),(w('n2',9)-.05,c2),(VOZ[K_['s4']]-.05,c3),(VOZ[K_['n3']]-.3,d0),(VOLTA,d1),(w('n3',12)-.05,d2),(w('n3',16)-.05,d3),(VOZ[K_['s0']]-.1,d4),(VOZ[K_['s0']]+DUR[K_['s0']]-1.25,d5),(VOZ[K_['n4']]-.05,e1),(w('n4',6)-.1,e2),(w('n4',11)-.1,e3),(VOZ[K_['l0']]-.1,e4),(VOZ[K_['l0']]+DUR[K_['l0']]*.52,e5),(VOZ[K_['n5']]-.05,f1),(w('n5',5)-.1,f2),(w('n5',9)+.25,f3),(MONSTRO,f4),(VOZ[K_['k0']]-.1,g1),(VOZ[K_['k0']]+DUR[K_['k0']]*.62,g2),(VOZ[K_['s1']]-.85,g3),(VOZ[K_['s1']]-.05,h2),(VOZ[K_['s1']]+1.15,h1),(VOZ[K_['s1']]+2.55,h3),(VOZ[K_['s1']]+3.45,h4),(VOZ[K_['s1']]+4.45,h5),(VOZ[K_['n6']]+.75,i1),(w('n6',7)-.05,i2),(w('n6',9)-.05,i3),(w('n6',12)-.05,i4),(VOZ[K_['n7']]-.1,j1),(w('n7',6)-.05,j2),(w('n7',10)-.05,j3),(VOZ[K_['l1']]-.1,j4),(VOZ[K_['s3']]-.1,k1),(VOZ[K_['s3']]+1.7,k2),(VOZ[K_['s3']]+4.2,k3),(VOZ[K_['n8']]-.1,l1),(w('n8',6)-.05,l2),(w('n8',12)-.05,l3),(VOZ[K_['n9']]-.1,m1),(w('n9',7)-.05,m2),(w('n9',15)-.05,m3),(VOZ[K_['s2']]-.25,n1),(SOLTA+.02,n2),(PULA,n3),(FIM-.25,preto)]
ENT=dict(a2='dir',a3='baixo',a4='abre',a5='zoom',b1='esq',b2='baixo',b3='dir',b4='zoom',c1='esq',c2='zoom',c3='zoom',d0='cima',d1='seco',d2='zoom',d3='dir',d4='esq',d5='zoom',e1='abre',e2='zoom',e3='zoom',e4='gira',e5='zoom',f1='esq',f2='zoom',f3='zoom',f4='abre',g1='zoom',g2='zoom',g3='gira',h1='dir',h2='esq',h3='zoom',h4='esq',h5='abre',i1='dir',i2='esq',i3='seco',i4='abre',j1='baixo',j2='cima',j3='zoom',j4='seco',k1='abre',k2='zoom',k3='gira',l1='abre',l2='zoom',l3='dir',m1='esq',m2='dir',m3='zoom',n1='seco',n2='seco',n3='zoom')
GOLPE=[(b,.10) for b in BAT+BAT2]+[(w(n,i),f) for n,i,f in(('n0',4,.07),('n0',10,.10),('n0',19,.09),('n1',3,.07),('n1',10,.09),('n1',20,.08),('n2',8,.07),('n2',12,.08),('s4',1,.08),('s4',5,.10),('n3',6,.09),('n3',15,.09),('s0',0,.07),('n4',7,.12),('n4',14,.10),('l0',3,.10),('n5',4,.09),('n5',7,.08),('k0',0,.09),('s1',0,.10),('n6',6,.10),('n6',10,.07),('n6',17,.08),('n7',5,.07),('n7',10,.06),('l1',1,.06),('s3',0,.08),('n8',7,.08),('n8',14,.08),('n9',11,.07),('n9',17,.10))]
def cena(T): return max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6)
def quadro(T,k=0):
    M.T=T;M.sol=None;M.fil='#7affd8';i=cena(T);a,fn=CENAS[i];d=(CENAS[i+1][0] if i+1<len(CENAS) else FIM)-a;t=T-a
    en=ENT.get(fn.__name__,'seco');sa=ENT.get(CENAS[i+1][1].__name__,'seco') if i+1<len(CENAS) else 'seco';M.corte=(en if i else 'abre',sa);M.lado=1 if i%2 else -1;M.golpe=sum(f*min(1,(T-g)/.05)*math.exp(-(T-g)*4.2) for g,f in GOLPE if T>g)
    if fn is preto: return np.zeros((HH,WW,3),np.uint8)
    q,m,p=fn(t,d,T);I=revela(q,m,k);v=lambda e:'zoom' if e in('zoom','abre','gira') else e in('cima','baixo')
    c0=max(0,1-t/.13)**1.5*(.8 if en!='seco' else 0)*(i>0);c1=max(0,1-(d-t)/.10)**1.6*(.7 if sa!='seco' else 0)
    if max(c0,c1)>p.get('chic',0): p['chic']=max(c0,c1);p['vert']=v(en if c0>=c1 else sa)
    p.setdefault('sat',1.30);return fim(I,k,**p)
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],round(FIM,2),'curtas',[(f.__name__,round(b[0]-a,2)) for (a,f),b in zip(CENAS,CENAS[1:]) if b[0]-a<.6])
    elif sys.argv[1] in 'vc':
        r=[]
        for x in sys.argv[3:]:
            if sys.argv[1]=='c': i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;x=CENAS[i][0]+(CENAS[i+1][0]-CENAS[i][0])*u
            try: r.append(cv2.resize(quadro(float(x)),(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+f'k29/{sys.argv[2]}.jpg',np.hstack(r))
    else:
        for i in range(int(sys.argv[1]),int(sys.argv[4]),int(sys.argv[2])):
            o=B+f'k29/{os.environ.get("SAI","f")}/{i:05d}.jpg'
            if i<int(sys.argv[3]) or os.path.exists(o): continue
            try: cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,93]);os.rename(o[:-4]+'.tmp.jpg',o)
            except Exception: print(i,traceback.format_exc()[-300:],flush=True)
