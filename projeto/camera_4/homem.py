"""homem.py — o homem da câmera 4: comprido demais, terno velho, pescoço esticado, sorriso que vai até as orelhas"""
from base import *
from base import _r,_t
from seres import lados
import corpo
HA,HS,HE,HZ='#8d8f80','#3c3d48','#15131f','#b9b8a2'
TE,TES,TEZ='#3a3446','#15121e','#5c5470'
def maoH(c,x,y,g,e,m_,s=1):
    """mão de dedos longos demais"""
    c.save();c.translate(x,y);c.rotate(g);c.scale(e*s,e);F=[]
    for j,(dx,l) in enumerate(((-40,330),(-14,400),(16,388),(42,316))): F+=corpo.dedo_([(dx*.8,20),(dx*1.5,l*.45),(dx*1.35,l*.78),(dx*1.1,l)],[31,24,21,9])
    F+=corpo.dedo_([(50,0),(98,66),(104,150)],[32,24,10]);p=corpo.une(cur([(-44,-70),(44,-70),(64,10),(50,66),(-50,66),(-60,10)]),*F)
    forma(c,p,m_(HA),[(cur([(10,-80),(130,-80),(130,320),(26,320),(34,90)]),m_(HS))],1,6,0)
    if not M.aux: [traco(c,[(dx*1.5-9,l*.45),(dx*1.5+9,l*.45+3)],m_(HS),5) for dx,l in((-40,330),(-14,400),(16,388),(42,316))];[forma(c,cur([(dx*1.1-7,l-22),(dx*1.1+7,l-22),(dx*1.05+3,l+20),(dx*1.05-3,l+20)]),m_('#6a5a48'),(),1,2,0) for dx,l in((-40,330),(-14,400),(16,388),(42,316))]
    c.restore()
def homem(c,t,sorri=1.,boca=0.,gira=0.,yaw=0.,sil=0.,costas=False,cabF=None,olho=1.,corpo_=True,pernas=True,maos=None,treme=0.,cx=0.):
    """(0,0) = entre os olhos, sola em y=1740. costas=True de costas; cabF força o lado da cabeça (True = rosto para nós)"""
    m_=lambda k:mistura(k,'#04050b',min(.96,sil));A,S,E,Z=map(m_,(HA,HS,HE,HZ));B1,B2,B3=map(m_,(TE,TES,TEZ));NG=m_('#050308');cabF=(not costas) if cabF is None else cabF;r=math.sin(t*1.1);J=boca*330;c.save()
    if corpo_:
        if pernas:
            for s in(-1,1):
                forma(c,cur([(s*12,1040),(s*170,1040),(s*158,1360),(s*140,1690),(s*46,1690),(s*40,1360)]),B1,[(cur([(s*85+10,1030),(s*85+140,1030),(s*85+140,1720),(s*85+26,1720)]),B2)],1,6,0);forma(c,cur([(s*36,1680),(s*146,1680),(s*170,1722),(s*150,1746),(s*30,1746),(s*24,1716)]),m_('#17131c'),(),1,5,0)
        for i,s in enumerate((-1,1)):   # braços até o joelho
            if maos and maos[i]: x,y,g,e=maos[i];K=[(s*236,560),((s*430+x)/2+s*70,(620+y)/2+90),(x,y)]
            else: e=1.;x,y,g=s*(330+8*r),1290,-s*4;K=[(s*236,560),(s*326,900),(x,y)]
            P=cat(K,13);forma(c,pol(tubo(P,[78,74,66,58*e])),B1,[(pol(tubo([(p[0]+s*18+14,p[1]+4) for p in P],[40,38,34,30*e])),B2)],1,6,0);maoH(c,x,y+20*e,g,e,m_,s)
        forma(c,cur([(-90,420),(-200,466),(-282,540),(-262,800),(-236,1130),(0,1160),(236,1130),(262,800),(282,540),(200,466),(90,420)]),B1,[(cur([(80,410),(320,460),(320,1200),(120,1200),(150,800)]),B2)],1,7,0)
        if not costas:
            forma(c,cur([(-70,430),(70,430),(50,640),(0,860),(-50,640)]),m_('#8a867c'),[(cur([(6,430),(90,430),(60,700),(6,880)]),m_('#3c3a48'))],1,4,0);forma(c,pol([(-18,470),(18,470),(28,780),(0,830),(-28,780)]),m_('#3a1420'),[(pol([(4,460),(30,460),(36,800),(4,840)]),m_('#16060e'))],1,4,4)
            for s in(-1,1): forma(c,pol([(s*64,424),(s*150,470),(s*130,640),(s*14,880),(s*50,620)]),B3 if s<0 else B1,(),1,5,4)
            if not M.aux: [c.drawPath(oval(4,y,11,11),tin(B2)) for y in(930,1030)];traco(c,[(0,880),(6,1150)],B2,8)
        elif not M.aux: traco(c,[(0,520),(6,800),(0,1150)],B2,9);[traco(c,[(s*180,560),(s*160,800),(s*190,1100)],B2,7) for s in(-1,1)]
        # pescoço comprido demais
        k=cat([(cx*.1,470),(cx*.3+10*r,330),(cx*.8,120)],9);forma(c,pol(tubo(k,[92,66,62,70])),A,[(pol(tubo([(p[0]+34,p[1]) for p in k],[56,40,40,44])),S)],1,6,0);M.aux or [traco(c,[(cx*.3+x_,210),(cx*.2+x_*.8,320),(x_*1.2,440)],S,8) for x_ in(-30,0,26)]
    c.translate(cx+treme*6*math.sin(t*61),treme*5*math.sin(t*53));c.rotate(gira)
    if not cabF:   # nuca pálida, fios ralos e molhados
        for s_ in(-1,1): [forma(c,pol(tubo(cat([(s_*(80+i*16),-150+i*30),(s_*(140+i*8)+6*math.sin(t*1.5+i),60+i*30),(s_*(122+i*10)+12*math.sin(t*1.5+i),250+i*40)],11),[8,22,16,2])),m_('#17131b'),(),1,3,0) for i in range(4)]
        [forma(c,oval(s*140,10,24,44),A,(),1,5,0) for s in(-1,1)];forma(c,cur([(0,-268),(96,-236),(142,-120),(136,40),(104,150),(60,214),(-60,214),(-104,150),(-136,40),(-142,-120),(-96,-236)]),A,[(cur([(30,-280),(200,-240),(200,240),(50,240),(80,40)]),S)],1,7,0)
        if not M.aux: [traco(c,[(x*.5,-250),(x*1.02,-90),(x*1.05+5*math.sin(t+i),150+46*(i%3))],m_('#17131b'),(13,8,16)[i%3]) for i,x in enumerate(range(-118,119,17))];[traco(c,[(-50,176+i*18),(0,184+i*18),(50,176+i*18)],S,6) for i in range(2)]
        c.restore();return
    c.translate(yaw*30,0);[forma(c,cur([(s*128,-40),(s*168,-56),(s*176,0),(s*154,60),(s*126,40)]),A,[(cur([(s*140,-20),(s*162,-26),(s*158,20),(s*140,30)]),S)],1,5,0) for s in(-1,1)]
    w1=lambda i:7*math.sin(t*1.5+i)
    # cabelo de trás: ralo, preto, colado
    for s_ in(-1,1): [forma(c,pol(tubo(cat([(s_*(96+i*13),-170+i*26),(s_*(150+i*9)+w1(i),40+i*30),(s_*(136+i*10)+w1(i)*2,240+i*46)],11),[6,20,15,2])),m_('#17131b'),(),1,3,0) for i in range(4)]
    F=lados([(0,-268),(72,-256),(124,-196),(142,-104),(134,-40),(146,24),(130,84+J*.12),(98,150+J*.55),(84,226+J*.85),(46,292+J),(0,304+J)]);F=[(x+(7 if x>0 and y>0 else 0),y) for x,y in F]
    forma(c,cur(F),A,[(cur([(28,-290),(230,-260),(230,330+J),(10,340+J),(60,190+J*.5),(26,60),(52,-60)]),S),(cur([(98,-230),(230,-200),(230,320+J),(70,330+J),(98,180+J*.4),(112,60)]),E)],1,7,0)
    if not M.aux:
        for s_ in(-1,1): forma(c,cur([(s_*88,70),(s_*132,46),(s_*120,120+J*.2),(s_*92,206+J*.6),(s_*70,170+J*.3)]),mistura(S,E,.45),(),None,1,0)
        for i in range(4): traco(c,[(-84+i*6,-196+i*24),(-20,-184+i*25),(6,-190+i*25),(84-i*6,-204+i*24)],S,6)
        [traco(c,p,mistura('#2c3a4a',A,.35),4) for p in([(-128,-120),(-100,-104),(-108,-72),(-86,-60)],[(116,-170),(92,-140),(108,-112)],[(-40,-250),(-54,-214),(-36,-186)],[(60,262+J),(48,236+J*.9),(60,206+J*.8)],[(-70,250+J),(-54,222+J*.9)])]
    # órbitas fundas e tortas, escorrendo; lá dentro só um ponto que nos segue
    for s_ in(-1,1):
        x,y=s_*58+(4 if s_>0 else 0),-34+(9 if s_>0 else 0);k=1.12 if s_>0 else .96
        forma(c,cur([(x-s_*46,y-6),(x-s_*20,y-40*k),(x+s_*26,y-44*k),(x+s_*58,y-8),(x+s_*52,y+44*k),(x+s_*14,y+86*k),(x-s_*26,y+62*k)]),mistura(S,E,.75),(),None,1,0)
        forma(c,cur([(x-s_*34,y+2),(x-s_*12,y-20*k),(x+s_*22,y-26*k),(x+s_*42,y-2),(x+s_*36,y+30*k),(x+s_*8,y+58*k),(x-s_*18,y+42*k)]),NG,(),1,3,0)
        if not M.aux:
            [traco(c,[(x+s_*d,y+46*k),(x+s_*(d+5)+3*math.sin(t+d),y+100+l*.4),(x+s_*(d+2),y+100+l+J*.35)],m_('#0c080e'),e) for d,l,e in((2,70,9),(18,30,6),(-12,16,5))]
            forma(c,pol(tubo(cat([(x-s_*50,y-20),(x-s_*8,y-54*k),(x+s_*62,y-46*k)],9),[16,24,8])),mistura(A,S,.45),(),None,1,4);traco(c,[(x-s_*52,y-8),(x-s_*12,y-34*k),(x+s_*54,y-26*k)],E,8);[traco(c,[(x-s_*30+j*4,y+76+j*15),(x+s_*20,y+98+j*13),(x+s_*62,y+58+j*17)],E,5) for j in range(2)]
        if olho>.02: emite(c,lambda c,x=x,y=y,s_=s_:(_r(c,x+s_*6+yaw*14,y+6,40,'#ffe9c0',.40*olho),c.drawPath(oval(x+s_*6+yaw*14,y+6,5,5.6),_t('#fff4d8',a=min(1,olho)))),(x-60,y-60,x+60,y+60))
    # nariz quebrado
    forma(c,cur([(-8,-30),(14,-10),(20,24),(36,66),(26,92),(4,98),(-22,90),(-28,70),(-10,30)]),mistura(A,Z,.18),[(cur([(8,-30),(60,0),(60,110),(4,110),(20,40)]),S)],None,1,0)
    if not M.aux: [c.drawPath(oval(x,86,8,6.5),tin(NG)) for x in(-12,17)];traco(c,[(-10,-6),(-14,40),(-32,78),(-14,96),(6,99),(28,92)],E,5)
    # o sorriso rasgado: vai da boca até a maçã do rosto
    w=44+72*sorri-14*boca;yc=150-86*sorri*(1-.35*boca);yt=140;yb=176+12*sorri+J*1.05
    if sorri<.1 and boca<.05: traco(c,[(-50,160),(-10,152),(54,164)],E,9)
    else:
        top=[(-w,yc),(-w*.80,yc+34*sorri),(-w*.45,yt+2),(0,yt+12),(w*.45,yt-2),(w*.80,yc+30*sorri),(w+4,yc-8)];bot=[(w*.86,(yc+yb)/2+20*sorri),(w*.48,yb-4),(0,yb+8),(-w*.48,yb),(-w*.84,(yc+yb)/2+24*sorri)];bp=cur(top+bot)
        M.aux or forma(c,cur([(x*1.10,y+(-9 if i<7 else 11)) for i,(x,y) in enumerate(top+bot)]),mistura(S,m_('#4a1822'),.55),(),None,1,0)
        forma(c,bp,m_('#4c1420'),(),1,6,0);c.save();c.clipPath(bp,skia.ClipOp.kIntersect,True);forma(c,cur([(-w*.9,yc+30),(-w*.45,yt+36),(0,yt+44),(w*.45,yt+32),(w*.9,yc+26),(w*.6,yb-24),(0,yb-14),(-w*.6,yb-20)]),NG,(),None,1,0)
        if boca>.3: forma(c,cur([(-w*.36,yb),(-w*.32,yb-J*.42),(0,yb-J*.55),(w*.32,yb-J*.40),(w*.38,yb)]),m_('#5a2230'),[(cur([(4,yb),(6,yb-J*.6),(w*.6,yb-J*.4),(w*.6,yb)]),m_('#260c16'))],1,4,0)
        r2=random.Random(7);x=-w*.96;i=0
        ytf=lambda x:(lambda a:yt+10+(yc-yt+4)*a**2.1)(min(1,abs(x)/w));ybf=lambda x:(lambda a:yb+4-(yb-yc-16)*a**2.3)(min(1,abs(x)/w))
        while x<w*.94:
            d=r2.uniform(8,15);l=r2.uniform(20,34)*(1+1.0*boca)*(1-.45*abs(x)/w);X_=x+d/2;i+=1;co=m_(('#a39a6c','#8f865c','#b3aa80','#6f6644')[i%4])
            if i%7!=3: y=ytf(X_);forma(c,pol([(x+1,y-10),(x+d-1,y-10),(x+d*.80,y+l*.8),(x+d*.52+r2.uniform(-2,2),y+l+7),(x+d*.2,y+l*.8)]),co,[(pol([(x+d*.55,y-10),(x+d+2,y-10),(x+d+2,y+l+10),(x+d*.55,y+l+10)]),m_('#4a4230'))],1,2.6,0)
            if i%6!=4: y=ybf(X_);forma(c,pol([(x+2,y+10),(x+d-2,y+10),(x+d*.78,y-l*.7),(x+d*.45,y-l-4),(x+d*.22,y-l*.7)]),co,[(pol([(x+d*.5,y+10),(x+d+2,y+10),(x+d+2,y-l-8),(x+d*.5,y-l-8)]),m_('#4a4230'))],1,2.6,0)
            x+=d*.98
        c.restore()
        if not M.aux:
            for s_ in(-1,1): [traco(c,[(s_*(w-2+i*3),yc+8+i*22),(s_*(w+20+i),yc-2+i*24),(s_*(w+30),yc-20+i*26)],E,5) for i in range(3)];boca>.3 and [traco(c,[(s_*w*(.86-.1*i),yc+46+i*14),(s_*w*(.80-.06*i),(yc+yb)/2),(s_*w*(.72-.1*i),yb-46)],mistura(A,m_('#7a3a40'),.5),7-i*2) for i in range(2)]
        emite(c,lambda c:[(lambda u_,x:c.drawPath(oval(x,yb-6+u_*(150+J*.3),2.6,9),_t('#c8d4d8',a=.55*(1-u_)*(1-sil))))(((t*.9+i*.43)%1)**1.7,(-.5+i*.33)*w) for i in range(4)],(-140,yb-20,140,yb+280))
    # fios molhados caindo na cara
    for i,(x0,x1,y1) in enumerate(((-30,-96,150),(-6,-44,70),(20,30,30),(52,104,190),(70,128,120))): forma(c,pol(tubo(cat([(x0,-262),(x1*.92+w1(i)*.3,-120),(x1+w1(i),y1)],11),[5,11,9,2])),m_('#17131b'),(),1,2.4,0)
    c.restore()
