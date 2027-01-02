"""cena.py ini fim | v t... — teste: ele anda com medo, para e fala, corre"""
import sys;_a=sys.argv;sys.argv=_a[:1];sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/p7','/tmp/claude-0/s/651813703852/scratchpad/p6']
from rico import *
import filme as Q
import json,os
cv2.setNumThreads(1);W,H=1080,1920;FPS=24
CAR=cv2.imread(B+'x_c_corredor_lado.png');PAL_=json.load(open('/tmp/claude-0/s/651813703852/scratchpad/p7/palavras.json'))
def fundo(cx,cy,z,foco=0.):
    """janela do cenário: cx,cy no desenho de 1344x768, z = px de tela por unidade"""
    k=CAR.shape[1]/1344;M=np.float32([[z/k,0,W/2-cx*z],[0,z/k,H/2-cy*z]]);o=cv2.warpAffine(CAR,M,(W,H),flags=cv2.INTER_LINEAR if z/k>.7 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return cv2.GaussianBlur(o,(0,0),foco) if foco else o
def boca_(n,t):
    """boca desenhada pela letra que está sendo falada"""
    for w,a,b in PAL_[n]:
        if a-.03<=t<b+.02:
            l=[c for c in w.lower() if c.isalpha()];i=min(len(l)-1,max(0,int((t-a)/(b-a+1e-6)*len(l))));c=l[i];return dict(a=1.,á=1.,ã=.85,e=.62,é=.75,i=.40,í=.40,o=.80,ó=.9,õ=.7,ô=.7,u=.45,m=0.,b=0.,p=0.,f=.15,v=.15).get(c,.32)
    return 0.
def boca(n,t): return sum(boca_(n,t+d)*k for d,k in((-.035,.25),(0,.5),(.035,.25)))
def pis(t,*q): return max([max(0,1-abs(t-x)/.085) for x in q]+[0])
def sm(a,b,t): u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def bota(o,t,x,y,e,l,sombra=True,foco=0.):
    """cola a folha: hip x=0,chão y=0 -> (x,y) na tela, e = px por unidade"""
    M=np.float32([[e/S,0,x-t.o[0]*e],[0,e/S,y-t.o[1]*e]]);a=t.a.astype(np.float32)/255
    if e/S<.62: t.c=cv2.GaussianBlur(t.c,(0,0),.36*S/e)
    p=cv2.warpAffine((t.c*a[...,None]),M,(W,H),flags=cv2.INTER_LINEAR);m=np.clip(cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR),0,1);p=p/np.maximum(m,1e-3)[...,None]*(m>0)[...,None]
    if sombra:
        s=np.zeros((H//4,W//4),np.float32)
        for fx,fy,h in t.pes: k=max(0,1-h/260);cv2.ellipse(s,(int((x+(fx+45)*e)/4),int((y+(fy+2)*e)/4)),(int(105*e/4),max(2,int(15*e/4))),0,0,360,float(k),-1)
        cv2.ellipse(s,(int((x+20*e)/4),int((y+14*e)/4)),(int(230*e/4),max(2,int(26*e/4))),0,0,360,.55,-1);o=o*(1-.62*cv2.resize(cv2.GaussianBlur(s,(0,0),3.5),(W,H))[...,None])
    return Q.junta(o,p.astype(np.float32),m,foco,1.,**l)
L1=dict(Q.VERM);L1.update(a=(.92,.90,1.10),b=(.86,.90,1.16),g=1.05,som=.80)
def c1(t,d):
    """anda com medo olhando para trás e para os lados"""
    P=400;ciclo=1.12;v=2*P/ciclo;e=.98;X=-250+v*t;f=t/ciclo+.1;z=2.62;cam=330+t*212      # câmera acompanha
    ox=-.9*sm(.7,.95,t)+1.7*sm(1.7,1.9,t)-1.1*sm(2.6,2.8,t);x=X*e-(cam-330)*z+480;r=ricos(f,P,med=.75,pis=pis(t,.8,1.78,2.7),ox=ox,cab=-.05*sm(.7,1.,t)+.07*sm(1.7,2.,t),inc=5,braco=.8,boca=.12+.08*math.sin(t*7))
    return bota(fundo(cam,384-6+4*math.sin(t*1.7),z),r,x,1770,e,L1)
def c2(t,d):
    """para e fala: 'Leva o carro! Leva a casa! Leva tudo!'"""
    s=t-.35;b=boca('h1_0',s);g=[sm(a,a+.22,s)*(1-sm(a+.55,a+.9,s)) for a in(.05,1.42,2.42)];br=(-14+34*g[0]+26*g[1]+44*g[2],30+44*g[0]+58*g[1]+30*g[2]);bl=(8+40*g[2]+10*g[1],34+34*g[2]+14*g[0]);ba=3*math.sin(t*2.2)
    r=ricos(0,pes=(((-46,-57),0.),((64,-57),0.)),maos=[br,bl],med=.9,boca=b,dy=9+ba-9*sum(g),inc=3+4*g[0]-3*g[1]+6*g[2],cab=.05*g[0]-.05*g[1]+.07*g[2]+.02*math.sin(t*3),extra=6*g[0]-8*g[1]+10*g[2],pis=pis(s,-.1,1.2,2.25),ox=.15*math.sin(t*1.3))
    e=1.75+.16*sm(0,3.5,t);return bota(fundo(800+t*3,330,3.0,5),r,470,1750+930*e/1.75*1.0-60,e,L1,False)
def c3(t,d):
    """corre"""
    P=590;ciclo=.70;v=2*P/ciclo;e=.90;X=-560+v*t;cam=225+t*545;x=X*e-(cam-225)*2.62+840;r=ricos(t/ciclo,P,med=1,modo='corre',boca=.35+.25*math.sin(t*18),ox=-.5*sm(.5,.7,t)*(1-sm(1.1,1.3,t)),cab=-.06)
    k=6*abs(math.sin(math.pi*2*t/ciclo));o=fundo(cam,380,2.62);o=cv2.blur(o,(23,1)) ;return bota(o,r,x,1770-k,e,L1)
C=[('anda',c1,3.4),('fala',c2,3.6),('corre',c3,1.7)];TOT=sum(c[2] for c in C)
G_=np.exp(-(((np.mgrid[0:H,0:W][1]-W/2)/W*1.15)**2+((np.mgrid[0:H,0:W][0]-H/2)/H*1.05)**2)*1.5).astype(np.float32)[...,None]
def quadro(T):
    t=T
    for n,f,d in C:
        if t<d or n==C[-1][0]: break
        t-=d
    o=f(t,d);b=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(o-150,0,255),(W//8,H//8)),(0,0),7),(W,H));return np.clip((o+b*.5)*(.42+.72*G_),0,255).astype(np.uint8)
if __name__=='__main__':
    D='/tmp/claude-0/s/651813703852/scratchpad/p7/f/'
    if _a[1]=='v': cv2.imwrite('/tmp/claude-0/s/651813703852/scratchpad/p6/m.jpg',np.hstack([cv2.resize(quadro(float(x)),(480,853),interpolation=cv2.INTER_AREA) for x in _a[2:]]))
    else:
        for i in range(int(_a[1]),int(TOT*FPS),int(_a[2])): cv2.imwrite(D+'%04d.png'%i,quadro(i/FPS))
