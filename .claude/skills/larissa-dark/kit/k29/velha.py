"""velha.py — a passageira: velha molhada, pele cinza, olhos brancos, boca que rasga até o peito"""
from base import *
from base import _r,_t
from seres import lados
import inferno,corpo
VA,VS,VE,VZ='#a3aca0','#4a5a60','#1c262e','#d6dccb'
CB,CBS,CBZ='#d4d6d8','#5c6674','#f4f6f4'
def mecha(c,P,w,cor,cs):
    k=cat(P,13);forma(c,pol(tubo(k,[4,w*.9,w*.9,w*.5,3])),cor,[(pol(tubo(k+[w*.22,2],[1,w*.45,w*.4,w*.2,1])),cs)],1,2.6,0)
def maoV(c,x,y,g,e,t,s=1,fecha=.35,sil=0.):
    m_=lambda k:mistura(k,'#04060c',min(.95,sil));b,inferno.brasa=inferno.brasa,lambda *a,**k:None
    inferno.garraD(c,x,y,g,e,t,m_(VA),m_(VS),s,fecha);inferno.brasa=b
def bracoV(c,O,J_,Mn,e,t=0.,sil=0.):
    m_=lambda k:mistura(k,'#04060c',min(.95,sil));b,e0=inferno.brasa,inferno.espinho;inferno.brasa=inferno.espinho=lambda *a,**k:None
    inferno.bracoD(c,O,J_,Mn,e,m_(VA),m_(VS),t);inferno.brasa,inferno.espinho=b,e0
def velha(c,t,boca=0.,gira=0.,yaw=0.,baixa=0.,sil=0.,olho=1.,corpo_=True,cinto=False,maos=None,treme=0.,cobre=.3):
    """(0,0) = entre os olhos; baixa=1 cabeça caída, só cabelo; boca 0..1; cobre = cabelo na cara"""
    J=boca*400;m_=lambda k:mistura(k,'#04060c',min(.95,sil));A,S,E,Z,H1_,H2_,H3_=map(m_,(VA,VS,VE,VZ,CB,CBS,CBZ));r=math.sin(t*1.3);NG=m_('#060406');c.save()
    if corpo_:
        v=m_('#8c93a6');vs=m_('#363e56')
        forma(c,cur([(-70,300),(-150,420),(-330,500+6*r),(-390,660),(-370,1000),(-420,1500),(420,1500),(370,1000),(390,660),(330,500+6*r),(150,420),(70,300)]),v,[(cur([(40,300),(460,460),(480,1540),(120,1540),(160,900)]),vs)],1,7,0)
        if not M.aux:
            r2=random.Random(4)
            for i in range(26): x,y=r2.uniform(-330,330),r2.uniform(560,1400);[c.drawPath(oval(x+13*math.cos(a),y+13*math.sin(a),9,9),tin(m_('#6a5a78' if i%2 else '#5a6a7a'))) for a in(0,1.57,3.14,4.71)];c.drawPath(oval(x,y,7,7),tin(m_('#c8b890')))
            [traco(c,p,vs,9) for p in([(-250,620),(-200,900),(-260,1300)],[(-90,560),(-60,900),(-110,1350)],[(180,620),(120,1000),(200,1400)])]
        forma(c,cur([(-74,170),(-66,300),(-120,430),(0,520),(120,430),(66,300),(74,170)]),A,[(cur([(6,170),(100,170),(140,430),(10,530),(40,340)]),S)],1,5,0);[traco(c,[(s*22,250),(s*34,340),(s*14,470)],S,10) for s in(-1,1)]
        if cinto: k=cat([(-330,520),(-40,820),(330,1230)],9);forma(c,pol(tubo(k,[74]*3)),m_('#20242e'),[(pol(tubo(k+[16,16],[24]*3)),m_('#0a0c12'))],1,5,0);not M.aux and [traco(c,[(p[0]-24,p[1]+22),(p[0]+24,p[1]-22)],m_('#4a5060'),4) for p in cat([(-320,530),(-40,820),(330,1230)],30)]
    if maos:
        for i,s in enumerate((-1,1)):
            if maos[i]: x,y,g,e=maos[i];bracoV(c,(s*300,600),((s*430+x)/2+s*120,(660+y)/2+150),(x,y+40*e),e,t,sil);maoV(c,x,y,g,e,t,s,.3,sil)
    c.translate(treme*6*math.sin(t*61),treme*5*math.sin(t*53)+90*baixa);c.rotate(gira)
    # cabelo de trás, comprido e encharcado
    w=lambda i:9*math.sin(t*1.7+i)
    forma(c,cur([(0,-262),(110,-240),(190,-130),(214,60),(236+w(1),340),(214+w(2),620),(150+w(3),800),(96,560),(-96,560),(-150+w(4),800),(-214+w(5),620),(-236+w(6),340),(-214,60),(-190,-130),(-110,-240)]),H2_,[(cur([(60,-270),(260,-200),(280,860),(90,860),(130,300)]),m_('#2c3444'))],1,7,0)
    for i,(x,y0,x1,y1) in enumerate(((-196,-40,-232,720),(196,-40,240,760),(-216,160,-270,900),(214,180,262,880),(-170,300,-176,960),(172,320,166,940))): mecha(c,[(x,y0),((x+x1)/2+w(i),(y0+y1)/2),(x1+w(i)*2,y1)],54,H1_,H2_)
    c.save();c.translate(yaw*34,46*baixa)
    # rosto comprido, maçã saltada, face chupada
    F=lados([(0,-214),(84,-202),(142,-130),(150,-40),(148,30),(118,96+J*.10),(98,170+J*.45),(78,236+J*.86),(40,282+J),(0,292+J)])
    forma(c,cur(F),A,[(cur([(50,-230),(230,-200),(230,320+J),(30,310+J),(86,170+J*.4),(66,40)]),S),(cur([(118,-170),(230,-150),(230,280+J),(90,290+J),(128,90)]),E)],1,7,0)
    for s in(-1,1):
        forma(c,cur([(s*92,64),(s*134,48),(s*116,130+J*.2),(s*92,196+J*.5),(s*78,140+J*.3)]),mistura(S,E,.4),(),None,1,0);traco(c,[(s*146,26),(s*112,62),(s*76,70)],S,7)
        [traco(c,[(s*(34+i*8),96+i*4),(s*(66+i*9),150+J*.25+i*8),(s*(58+i*10),224+J*.7)],S,5) for i in range(2)]
    for i in range(5): traco(c,[(-92,-172+i*20),(-34,-184+i*21),(20,-178+i*21),(94,-170+i*20)],S,5)
    [traco(c,p,mistura('#5a3a58',A,.35),3.5) for p in([(-120,-110),(-96,-84),(-110,-60),(-92,-40)],[(104,-140),(88,-112),(108,-92)],[(-60,250+J*.8),(-40,226+J*.75),(-52,200+J*.7)])]
    # olhos brancos no fundo da órbita
    for s in(-1,1):
        x,y=s*63,-24;forma(c,cur([(x-56,y-4),(x-36,y-44),(x+4,y-52),(x+44,y-36),(x+56,y+6),(x+34,y+46),(x-8,y+54),(x-46,y+36)]),m_('#14131c'),(),None,1,0);[traco(c,[(x-44+j*3,y+52+j*13),(x,y+68+j*13),(x+44,y+50+j*13)],S,5) for j in range(2)]
        ab=.25+.75*olho
        forma(c,oval(x,y+2,35,30*ab),mistura('#eceade','#04060c',min(.8,sil*.8)),(),1,2,0)
        if not M.aux:
            c.save();c.clipPath(oval(x,y+2,35,30*ab));[traco(c,[(x+math.cos(a)*36,y+2+math.sin(a)*31),(x+math.cos(a+.2)*24,y+2+math.sin(a+.2)*20),(x+math.cos(a)*15,y+2+math.sin(a)*13)],m_('#b04a4a'),2) for a in np.arange(.3,6.3,.62)];c.drawPath(oval(x+yaw*10,y+2,17,17),tin(m_('#c4ccc8')));c.drawPath(oval(x+yaw*10,y+2,12,12),tin(m_('#dfe4dc')));c.drawPath(oval(x+yaw*10,y+2,4.5,4.5),tin(m_('#101418')));c.restore()
            if sil<.9 and olho>.2 and baixa<.5: emite(c,lambda c,x=x,y=y:(_r(c,x,y,70,'#cfe0ff',.20*olho*(1-sil*.6)),c.drawPath(oval(x-11,y-9,6,7),_t('#ffffff',a=.95*(1-sil)))),(x-80,y-80,x+80,y+80))
        forma(c,pol(tubo(cat([(s*22,-62),(s*70,-88+20*boca),(s*124,-58)],9),[9,14,4])),mistura(H2_,A,.3),(),None,1,3)
    # nariz fino
    forma(c,cur([(0,-20),(12,20),(22,56),(30,80),(12,96),(-12,96),(-30,80),(-22,56),(-12,20)]),mistura(A,Z,.2),[(cur([(4,-20),(50,0),(50,110),(4,104),(16,60)]),S)],None,1,0);[c.drawPath(oval(s*13,86,8,6),tin(NG)) for s in(-1,1)] if not M.aux else 0;traco(c,[(-16,10),(-28,76),(-12,96)],E,5)
    # boca
    if boca<.06: traco(c,[(-52,152),(-20,142),(20,142),(52,154)],E,9);[traco(c,[(x,132),(x*1.05,146),(x*1.1,166)],S,4) for x in range(-40,41,16)]
    else:
        bw=54+26*min(1,boca*1.4);b0=130;b1=196+J*1.02;bp=cur([(0,b0+6),(bw*.6,b0),(bw,b0+26),(bw*1.08,(b0+b1)/2),(bw*.8,b1-26),(0,b1),(-bw*.8,b1-26),(-bw*1.08,(b0+b1)/2),(-bw,b0+26),(-bw*.6,b0)])
        forma(c,bp,m_('#5a1a26'),[(cur([(0,b0+26),(bw*.6,b0+24),(bw*.86,(b0+b1)/2),(bw*.6,b1-40),(0,b1-24),(-bw*.6,b1-40),(-bw*.86,(b0+b1)/2),(-bw*.6,b0+24)]),NG)],1,6,0);c.save();c.clipPath(bp,skia.ClipOp.kIntersect,True)
        forma(c,cur([(-bw*.5,b1),(-bw*.42,b1-60-J*.12),(0,b1-86-J*.16),(bw*.42,b1-60-J*.12),(bw*.5,b1)]),m_('#6a3a46'),[(cur([(0,b1),(4,b1-80-J*.16),(bw*.6,b1-50),(bw*.6,b1)]),m_('#2c1420'))],1,4,0)
        for i in range(9):
            u=(i-4)/4.;x=u*bw*.82;l=(30+16*abs(math.sin(i*2.7)))*(1+boca*.9);
            if i not in(2,6): forma(c,pol([(x-8,b0+4+12*abs(u)),(x+8,b0+4+12*abs(u)),(x+6,b0+l*.8),(x+1+3*math.sin(i),b0+l+10)]),m_('#c8b98a'),[(pol([(x+1,b0),(x+12,b0),(x+10,b0+l+16)]),m_('#6a5638'))],1,2.6,0)
            if i not in(1,4): y=b1-14-22*u*u*2;forma(c,pol([(x*.82-8,y),(x*.82+8,y),(x*.82+5,y-l*.75),(x*.82-3,y-l-6)]),m_('#a8976c'),(),1,2.6,0)
        c.restore()
        for x0,x1 in((-.86,-.74),(.84,.70),(-.40,-.62)): traco(c,[(x0*bw,b0+30),((x0+x1)/2*bw*.92,(b0+b1)/2),(x1*bw,b1-34)],mistura(A,m_('#8a4a50'),.4),6)
        emite(c,lambda c:[(lambda u_,x:c.drawPath(oval(x,b0+30+u_*(b1-b0+160),3,9),_t('#cfe6f4',a=.6*(1-u_)*(1-sil))))(((t*1.3+i*.37)%1)**1.7,(-.7+i*.35)*bw) for i in range(5)],(-120,b0-10,120,b1+220))
    c.restore()
    # cabelo da frente colado na cara
    forma(c,cur([(-168,40),(-190,-90),(-150,-214),(-70,-268),(0,-276),(70,-268),(150,-214),(190,-90),(168,40),(142,-60),(100,-150),(8,-226),(-14,-226),(-100,-150),(-142,-60)]),H1_,[(cur([(30,-290),(230,-220),(230,60),(140,60),(130,-110),(70,-190)]),H2_)],1,6,0)
    [traco(c,[(s*8,-262),(s*(60+i*26),-222+i*14),(s*(120+i*20),-120+i*30)],H2_,5) for s in(-1,1) for i in range(3)]
    n=int(5+9*max(cobre,baixa))
    for i in range(n): u=(i/(n-1)-.5)*2;k=max(cobre*.8,baixa);x1=u*(150-20*k)+(0 if k>.5 else 70*(1 if u>=0 else -1)*(1-abs(u)));mecha(c,[(u*40,-250),(u*130+(1-k)*60*(1 if u>=0 else -1),-90),(x1+w(i)*.6,120+90*abs(math.sin(i*1.9))),(x1*1.04+w(i),330+260*abs(math.sin(i*2.3))*max(.35,k))],26+26*k,H1_ if i%2 else H3_,H2_)
    # água pingando das pontas
    emite(c,lambda c:[(lambda u_,x,y:c.drawPath(oval(x,y+u_*300,3.5,10),_t('#d8ecff',a=.7*(1-u_)*(1-sil))))(((t*1.1+i*.29)%1)**1.8,(-200+i*66),560+90*math.sin(i*2.)) for i in range(7)],(-260,400,260,1000))
    c.restore()
if __name__=='__main__':
    import sys;os.environ;T=1.3;M.T=T;I_=[]
    from motor import revela,fim,Cam3
    for k in(dict(baixa=1.,cinto=True),dict(cobre=.5,maos=[(-260,900,-10,1.),(250,860,10,1.)]),dict(boca=.35,gira=8),dict(boca=1.,maos=[(-420,140,-16,1.5),(420,120,16,1.5)]),dict(sil=.7)):
        q=Q(Cam3(0,-1450,250,f=1000,foco=1500));q.amb=(.10,.12,.18);q.lz((-500,-2100,700),'#cfe0ff',1.2,2600);q.lz((600,-1500,1900),'#ff9050',.9,2000)
        I_.append(cv2.resize(fim(revela(q,lambda q:(q.plano(None,(-4000,-4000,3000),(1,0,0),(0,1,0),8000,8000,1,'#1c2844'),q.bb(0,-1700,1650,1.,velha,t=T,**k))),0,sat=1.3),(360,640),interpolation=cv2.INTER_AREA))
    cv2.imwrite(B+'k29/s0.jpg',np.hstack(I_))
