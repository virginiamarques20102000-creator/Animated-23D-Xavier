"""teste.py k n | q s1 s2..  -> p5/f/%04d.png"""
import sys,os;B_='/tmp/claude-0/s/651813703852/scratchpad';av=sys.argv;sys.argv=av[:1];sys.path[:0]=[B_+'/p5',B_+'/k3'];os.makedirs(B_+'/p5/f',exist_ok=True)
from motor import *
from elenco import *
B_='/tmp/claude-0/s/651813703852/scratchpad'
AR=cv2.resize(cv2.imread(B_+'/p3/a/x_cruz_2.png'),(1536,2688),interpolation=cv2.INTER_CUBIC).astype(np.float32);G_,E_=gordo(),exu();GF=garrafa();E1,E2,FIM=4.0,6.4,9.5
def acende(im,a,luz=(.86,.80,.98),som=.52,rim=(90,120,255),lado=1,b=30,fog=0.,cf=(96,70,60)):
    """sombra dura de um lado e luz de contorno do outro, coladas no corpo em movimento"""
    sh=lambda x,y:cv2.warpAffine(a,np.float32([[1,0,x],[0,1,y]]),(W,H));s=np.clip(a-sh(-lado*b*1.3,-b*.35),0,1);s=np.clip((cv2.GaussianBlur(s,(0,0),1.6)-.42)*6,0,1)[...,None];r=np.clip(a-sh(lado*b*.26,b*.10),0,1)[...,None];o=im*np.array(luz,np.float32)*(1-(1-som)*s);o=o*(1-r*.8)+np.array(rim,np.float32)*r*.8;return o*(1-fog)+np.array(cf,np.float32)*fog
def poe(o,b,x,y,e,k=1.,giro=0.,**q):
    im,a=b.desenha(W,H,x,y,e,giro);m=np.zeros((H,W),np.uint8);cv2.ellipse(m,(int(x),int(y-8*e)),(int(300*e),int(46*e)),0,0,360,255,-1);m=cv2.GaussianBlur(m,(0,0),14*e+1).astype(np.float32)/255*.62*k;o=o*(1-m[...,None]);im=acende(im,a,b=int(34*e)+2,**q);a=(a*k)[...,None];return o*(1-a)+im*a
def olho(o,b,e,k=1.):
    for x,y in b.Tc(b.olhos):
        for r,c,g_ in((60*e,(30,50,255),.9),(15*e,(130,190,255),1.5)): d=((GX-x)**2+(GY-y)**2)/(r*r+1);o=o+(np.exp(-d*4)*k*g_)[...,None]*np.array(c,np.float32)
    return o
def anima(t):
    if t<E1:
        p=S(1.5,2.0,t)*(1-S(2.9,3.4,t));sw=math.sin(t*2.4);G_.objs={'braco.L':(GF,-1.45+.18*sw-(2.05+.18*sw)*p)}
        def m(A): pass
        G_.anda([('Walk_Loop',t*.82,1-.75*p),('Idle_Loop',t,.75*p)],.22*math.sin(t*1.3),cab=.16*math.sin(t*2.4-.8)-.10*p);b=G_.Tc if hasattr(G_,'Tc') else None;h=G_.D['head'];G_.leva('L',(h[0]+92,h[1]+8),p,mao=-1.35);G_.rosto=cara_gordo(pisca=.55 if p<.5 else 1.,grito=.0)
    elif t<E2: u=t-E1;E_.vent=.9;E_.anda([('Walk_Formal_Loop',u*.86+.2,1)],0,cab=-.05+.03*math.sin(u*2))
    else:
        u=t-E2;v=S(.0,.35,u);q=S(1.0,1.25,u)*(1-S(1.75,2.0,u));G_.objs={};G_.anda([('Sprint_Loop',u*.95,1)],0,cab=.10*math.sin(u*9)+.16*q);
        G_.rosto=cara_gordo(grito=.45+.5*S(.7,1.1,u)+.12*math.sin(u*25),medo=1.,olhar=1.*q,pisca=0);E_.vent=1.3;E_.anda([('Walk_Formal_Loop',u*.8+.4,1)],0)
def pinta(t):
    if t<E1:
        e=t/E1;sw=math.sin(t*2.4);z=.40+.36*e;b=avanca(AR,.06+.20*e,vp=(.5,.58),fundo=(.16,.20,.05),desl=(-50+100*e,-30),zoom=1.08,rot=.035-.07*e)
        o=poe(b,G_,W*.5+95*math.sin(t*1.2+.5),1230+420*e,.52+.50*e,giro=.075*math.sin(t*2.4+.5),fog=.10*(1-e))
        o=velas(o,t)
    elif t<E2:
        u=(t-E1)/(E2-E1);b=avanca(AR,.62-.12*u,vp=(.5,.60),fundo=(.16,.20,.05),desl=(40-60*u,20),zoom=1.10,rot=-.05+.03*u,foco=1.);o=nevoa(b,t,(70,60,120),.45,.45,1.05);ee=.62+.55*u*u+.18*u;o=poe(o,E_,W*.50,1400+560*u*u+120*u,ee*1.05,rim=(70,90,255),luz=(1.05,1.0,1.12),som=.45);o=olho(o,E_,ee);o=nevoa(o,t+3,(60,55,120),.35,.78,1.1)
    else:
        u=t-E2;e=u/(FIM-E2);s=np.array([12*math.sin(u*19),16*abs(math.sin(u*9.2))]);b=avanca(AR,.80-.62*e,vp=(.5,.58),fundo=(.16,.20,.05),desl=(20+s[0],-40+s[1]),zoom=1.12,rot=.05-.03*math.sin(u*2),foco=.8);ee=.50+.15*e;o=poe(b,E_,W*.68-60*e,1240+80*e,ee,fog=.12,rim=(70,90,255),som=.5);o=olho(o,E_,ee,1.);o=nevoa(o,t,(70,60,120),.35,.45,1.05);k=.80+.36*e
        o=poe(o,G_,W*.40+36*math.sin(u*2.1)+s[0]*.4,1620+190*e,k,giro=.03*math.sin(u*9.2))
    o=poeira(o,t,(90,120,220),.35,30);return final(o,int(t*24),1.0,1.06)
def velas(o,t): return o
if __name__=='__main__':
    n=int(FIM*24);q=av[1]=='q';Q={int(float(v)*24) for v in av[2:]} if q else {i for i in range(n) if i%int(av[2])==int(av[1])}
    for i in range(max(Q)+1):
        t=i/24
        if i in(int(E1*24),int(E2*24)): 
            for b in(G_,E_): b.y=0;b.lx=0;b.sw=0;b.reini=True
        anima(t)
        if i in Q: cv2.imwrite(f'{B_}/p5/f/{i:04d}.png',np.clip(pinta(t),0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
