"""filme.py PASTA ini passo | PASTA q s1 s2... (segundos) — "O rei que não pode acordar", 24 qps"""
import sys,os,json,subprocess;sys.path.insert(0,'rei');from motor import *
from functools import lru_cache
_N=[cv2.resize(np.random.RandomState(70+k).rand(*s).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC) for k,s in enumerate(((12,7),(22,13)))]
FIM=61.3;N=int(FIM*FPS)
CENAS=[("corredor",0,3.75),("rei",3.75,6.95),("vila",6.95,11.9),("porta",11.9,14.15),("pes",14.15,15.7),("rosto",15.7,18.2),("telhado",18.2,21.9),("ninja",21.9,24.4),("saca",24.4,26.1),("sombras",26.1,29.6),("salto",29.6,31.6),("lua",31.6,34.0),("mira",34.0,35.1),("queda",35.1,38.25),("espada",38.25,40.72),("mao_lamina",40.72,44.2),("alivio",44.2,45.75),("cama",45.75,48.4),("fala",48.4,51.0),("susto",51.0,52.9),("some",52.9,57.3),("olho",57.3,60.45)]
# transição na ENTRADA da cena: (tipo, ângulo)
TR=dict(rei=("zoom",0),vila=("giro",1.57),porta=("giro",0),pes=("giro",1.57),rosto=("giro",1.57),telhado=("giro",1.57),ninja=("corte",0),saca=("giro",0),sombras=("giro",0),salto=("corte",0),lua=("giro",0),mira=("corte",0),queda=("giro",0),espada=("giro",1.57),mao_lamina=("corte",0),alivio=("giro",1.57),cama=("giro",0),fala=("zoom",0),susto=("giro",0),some=("giro",1.57),olho=("zoom",0))
AZ=(255,196,150);OURO=(92,178,255);ROSA=(170,150,255)
E_=json.load(open('rei/arte.json'))
@lru_cache(None)
def arte(n): return le(E_.get(n,n))
@lru_cache(None)
def bon(n):
    b=Boneco(E_.get(n,n),mais=dict(corte=((20,2650),(1064,420),(1056,640),(150,1100),(1400,1100),(400,700),(1300,500),(1200,2000),(300,2000),(560,300),(620,2350),(680,2300),(345,1335),(420,1550),(1170,1620),(1070,1575)),agacha=((900,2050),(1150,2200),(540,1330),(800,2620),(40,2450),(1400,2600),(1125,800)),mao=((60,2000),(120,2500),(1480,2500),(1300,2300),(1480,800),(300,700),(690,900),(960,900),(1260,1200))).get(n,()))
    if n=='punho':
        yy,xx=np.mgrid[:b.h,:b.w];t=np.interp(np.arange(b.w),[500,560,620,700,790,870,940,1010,1060],[430,448,418,386,424,402,440,474,480])-3;b.a=b.a*(yy>t)
        u=np.clip(b.i,0,255).astype(np.uint8);cv2.fillPoly(u,[np.array([[415,1930],[1035,1925],[1120,2300],[1230,b.h+9],[240,b.h+9],[340,2300]])],(160,112,66));[cv2.polylines(u,[np.array(z)],False,(22,16,18),l,cv2.LINE_AA) for z,l in(([[425,1960],[340,2300],[240,b.h]],13),([[1030,1950],[1120,2300],[1230,b.h]],13),([[415,1960],[560,2010],[800,2022],[1035,1965]],11),([[560,2100],[520,2300],[430,2600]],7),([[900,2090],[930,2330],[1010,2620]],8),([[700,2150],[690,2330],[720,2440]],6))];b.i=np.where((yy>1960)[...,None],u,b.i).astype(np.float32);b.a=np.where(yy>1960,(xx>np.interp(np.arange(b.h),[1960,2300,b.h],[420,336,236])[:,None])&(xx<np.interp(np.arange(b.h),[1960,2300,b.h],[1036,1126,1236])[:,None]),b.a);b.a=cv2.GaussianBlur(b.a.astype(np.float32),(0,0),1.)
    if n=='mao':
        a=cv2.GaussianBlur(cv2.morphologyEx((b.a>.5).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))).astype(np.float32),(0,0),1.);g=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))),(0,0),1.2);b.i=b.i*a[...,None]+np.array([22,16,20],np.float32)*(1-a[...,None]);b.a=g
    if n in('corte','agacha'): # tira a sombra do chão do desenho
        l=b.i;h=cv2.cvtColor(np.clip(l,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(int);yy=np.mgrid[:b.h,:b.w][0];s=(yy>b.h*.86)&(((h[...,0]>165)|(h[...,0]<8))&(h[...,1]>95)&(h[...,2]<150) if n=='corte' else (h[...,1]<40)&(h[...,2]>85)&(h[...,2]<140));s=cv2.dilate(cv2.morphologyEx(s.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5))),np.ones((9,9)));m=(b.a*(1-s)>.5).astype(np.uint8);k,lb,st,_=cv2.connectedComponentsWithStats(m);m=np.isin(lb,[i for i in range(1,k) if st[i,4]>4000]);b.a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.)
    return b
def voz(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar','24000','-'],capture_output=True).stdout,np.float32);e=np.array([np.sqrt((x[max(0,i*1000-600):i*1000+1000]**2).mean()) for i in range(len(x)//1000)]);e/=np.percentile(e,93);return np.convolve(np.clip(e,0,1),[.25,.5,.25],'same')
VR=voz('rei/v/r0.mp3')
def luzes(o,a,b,ang=0.,m=.5,l=.5):
    """metade da imagem na luz a (BGR multiplicador), metade na luz b"""
    g=((GX/W-.5)*math.cos(ang)+(GY/H-.5)*math.sin(ang)+.5-m)/l+.5;g=np.clip(g,0,1);g=(g*g*(3-2*g))[...,None];return o*(np.array(a,np.float32)*(1-g)+np.array(b,np.float32)*g)
def tela(i,x,y,e,rot=0.,foco=0.):
    """imagem inteira: (x,y) = ponto da imagem (0 a 1) no centro da tela"""
    h,w=i.shape[:2];e=max(e,1.001*max(W/w,H/h));c,s=math.cos(rot)*e,math.sin(rot)*e;M=np.array([[c,-s,0],[s,c,0]],np.float32);M[:,2]=np.array([W/2,H/2])-M[:,:2]@np.array([x*w,y*h]);return borra(cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_AREA if e<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),foco)
def vela(T,k=.05,s=0): return 1+k*(math.sin(T*11+s)*.5+math.sin(T*17.3+s*2)*.3+math.sin(T*5.1+s)*.5)
def lamina(o,x,y,ang,L,cabo=True,larg=.030,bri=.5,foco=0.,gl=1.):
    """katana desenhada: (x,y) = guarda; ponta na direção ang; L = comprimento da lâmina"""
    n=26;c,s=math.cos(ang),math.sin(ang);P=lambda u,v:(x+c*u-s*v,y+s*u+c*v);w=L*larg;cur=lambda u:-L*.045*math.sin(math.pi*u*.55)**2
    A=[P(L*u,cur(u)-w*.5*(1 if u<.93 else (1-u)/.07)) for u in np.linspace(0,1,n)];B=[P(L*u,cur(u)+w*.5*(1 if u<.88 else (1-u)/.12)) for u in np.linspace(1,0,n)];m=np.zeros((H,W),np.uint8);q=lambda Z:np.round(np.array(Z)*16).astype(np.int32);u8=np.clip(o,0,255).astype(np.uint8).copy();cv2.fillPoly(u8,[q(A+B)],(196,186,176),cv2.LINE_AA,4)
    f=[P(L*u,cur(u)+w*.06) for u in np.linspace(0,.95,n)];g=[P(L*u,cur(u)+w*.5*(1 if u<.88 else (1-u)/.12)) for u in np.linspace(.95,0,n)];cv2.fillPoly(u8,[q(f+g)],(246,240,232),cv2.LINE_AA,4);cv2.polylines(u8,[q(A+B)],True,(16,13,16),max(2,int(L*.0055)),cv2.LINE_AA,4)
    if cabo:
        K=[P(-L*.02,-w*.62),P(-L*.36,-w*.55),P(-L*.36,w*.55),P(-L*.02,w*.62)];cv2.fillPoly(u8,[q(K)],(58,34,28),cv2.LINE_AA,4)
        for i in range(9): u0=-L*(.04+.036*i);cv2.fillPoly(u8,[q([P(u0,-w*.5),P(u0-L*.018,0),P(u0,w*.5),P(u0-L*.010,w*.5),P(u0-L*.027,0),P(u0-L*.010,-w*.5)])],(70,60,190),cv2.LINE_AA,4)
        cv2.polylines(u8,[q(K)],True,(16,13,16),max(2,int(L*.006)),cv2.LINE_AA,4);GU=[P(-L*.022,-w*1.5),P(L*.004,-w*1.5),P(L*.004,w*1.5),P(-L*.022,w*1.5)];cv2.fillPoly(u8,[q(GU)],(60,150,205),cv2.LINE_AA,4);cv2.polylines(u8,[q(GU)],True,(16,13,16),max(2,int(L*.006)),cv2.LINE_AA,4)
    r=u8.astype(np.float32)
    if bri is not None and 0<bri<1:
        bx,by=P(L*bri,cur(bri));d2=((GX-bx)**2+(GY-by)**2);r+=(np.exp(-d2/(2*(L*.022)**2))*1.3+np.exp(-abs((GX-bx)*c+(GY-by)*s)/(L*.010))*np.exp(-abs(-(GX-bx)*s+(GY-by)*c)/(L*.09))*.9)[...,None]*np.array([255,245,235],np.float32)*gl
    if foco>.6: d=np.abs(r-o).max(2)>2;m=borra(cv2.dilate(d.astype(np.float32),np.ones((3,3))),foco)[...,None];return o*(1-m)+borra(r,foco)*m
    return r
def corte_luz(o,t,x,y,R_,a0,a1,cor=(255,240,215),w=60):
    """rastro de luz do golpe: arco que nasce e some"""
    if t<0 or t>.42: return o
    f=min(1,t/.07);k=max(0,1-max(0,t-.09)/.33);th=np.arctan2(GY-y,GX-x);d=np.hypot(GX-x,GY-y);u=((th-a0+math.pi)%(2*math.pi)-math.pi)/(a1-a0);ok=(u>0)&(u<f);la=w*np.clip(np.sin(np.pi*np.clip(u/f,0,1)),0,1)**.7*k+.1;g=np.exp(-((d-R_)/la)**2)*ok*k;g2=np.exp(-((d-R_)/(la*3.2))**2)*ok*k*.4;return o+(g+g2)[...,None]*np.array(cor,np.float32)*1.5
def olhos_sam(f,ab,gx=0.,gy=0.):
    """abre os olhos do samurai: ab=0 desenho original, 1 arregalado"""
    if ab<.03: return f
    r=np.clip(f,0,255).astype(np.uint8).copy();q=lambda Z:np.round(np.array(Z)*16).astype(np.int32)
    for cx,cy,s in((612,655,1),(852,645,-1)):
        a=np.linspace(0,2*np.pi,50);X=np.cos(a)*64;Y=np.sin(a)*np.where(np.sin(a)<0,16+27*ab,12+20*ab)*(1-.35*np.abs(np.cos(a))**3);P=np.stack([cx+X,cy+Y-X*s*-.05],1);e=np.stack([cx+X*1.25,cy+2+Y*1.45],1);cv2.fillPoly(r,[q(e)],(126,134,238),cv2.LINE_AA,4);cv2.fillPoly(r,[q(P)],(222,232,240),cv2.LINE_AA,4)
        m=np.zeros(r.shape[:2],np.uint8);cv2.fillPoly(m,[q(P)],255,cv2.LINE_AA,4);z=r.copy();ix,iy=cx+gx*30,cy-3+gy*18;ri=22-5*ab;cv2.circle(z,(int(ix*16),int(iy*16)),int(ri*16),(40,62,112),-1,cv2.LINE_AA,4);cv2.circle(z,(int(ix*16),int(iy*16)),int(ri*16),(16,12,16),4,cv2.LINE_AA,4);cv2.circle(z,(int(ix*16),int(iy*16)),int(ri*8),(14,10,14),-1,cv2.LINE_AA,4);cv2.circle(z,(int((ix+7)*16),int((iy-8)*16)),90,(255,255,255),-1,cv2.LINE_AA,4)
        r=np.where(m[...,None]>127,z,r);cv2.polylines(r,[q(P)],True,(16,12,16),7,cv2.LINE_AA,4);cv2.polylines(r,[q(P[25:])],False,(16,12,16),12,cv2.LINE_AA,4)
    return r.astype(np.float32)
def sobrancelha(f,d,cx=730,cy=555,rx=330,ry=70):
    yy,xx=np.mgrid[:f.shape[0],:f.shape[1]].astype(np.float32);return cv2.remap(f,xx,yy+d*np.exp(-(((xx-cx)/rx)**4+((yy-cy)/ry)**2)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def respira_(f,t,cy,amp=.012,v=2.2):
    yy,xx=np.mgrid[:f.shape[0],:f.shape[1]].astype(np.float32);k=amp*math.sin(t*v)*np.clip((yy-cy)/600,0,1);return cv2.remap(f,xx+(xx-f.shape[1]/2)*-k,yy+k*340,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def vira(i,a,yaw,pit,c=(745,640),r=(330,640),nariz=(770,900),k=62):
    """gira a cabeça desenhada com volume: o nariz anda mais que a orelha"""
    yy,xx=np.mgrid[:i.shape[0],:i.shape[1]].astype(np.float32);d=np.sqrt(np.clip(1-((xx-c[0])/r[0])**2-((yy-c[1])/r[1])**2,0,1));d=d+.55*np.exp(-(((xx-nariz[0])/85)**2+((yy-nariz[1])/150)**2));d=cv2.GaussianBlur(d,(0,0),9);mx,my=(xx-yaw*k*d).astype(np.float32),(yy-pit*k*d).astype(np.float32);return cv2.remap(i,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),(cv2.remap(a,mx,my,cv2.INTER_LINEAR) if a is not None else None)
def cabeca(i,a,ang,dx,dy,py,h=300):
    """gira a cabeça no pescoço (py) sem mexer o corpo"""
    yy,xx=np.mgrid[:i.shape[0],:i.shape[1]].astype(np.float32);w=1-np.clip((yy-(py-h))/h,0,1);w=w*w*(3-2*w);c,s=math.cos(ang),math.sin(ang);px=i.shape[1]/2;X=(xx-px-dx)*c+(yy-py-dy)*s+px;Y=-(xx-px-dx)*s+(yy-py-dy)*c+py;mx,my=(xx*(1-w)+X*w).astype(np.float32),(yy*(1-w)+Y*w).astype(np.float32);return cv2.remap(i,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.remap(a,mx,my,cv2.INTER_LINEAR)
def raio_(o,t0,T,k=1.):
    f=k*(max(0,1-abs(T-t0-.03)/.05)+.7*max(0,1-abs(T-t0-.19)/.10) if T>=t0-.02 else 0);return o if f<=0 else o+(262-np.clip(o,0,255))*.72*f*np.array([1,.90,.84],np.float32)
def escuro(i,cor=(.16,.11,.09),k=1.): return i*(1-k)+(np.clip(i,0,255)*np.array(cor,np.float32)*.55+np.array([24,15,11],np.float32))*k
# ------------------------------------------------------------------ cenas
def c_corredor(t,D,T):
    x=min(1,t/D);d=2.05*x**1.3;h=tremor(t,5);o=avanca(arte('corredor'),d,vp=(.53,.60),fundo=(.13,.23,.17),rot=.035*math.sin(t*1.1),desl=(h[0],h[1]+18*math.sin(t*7)*(1-x)),zoom=1.04)
    o=luzes(o,(1.12,.92,.80),(.86,.98,1.12),.6)*vela(T);o=raios(o,t,ROSA,.55,(-.12,-.1),1.0);o=raios(o,t+4,OURO,.40,(1.1,-.05),2.2);o=nevoa(o,t,(150,96,70),.55,.55,1.05);return poeira(o,t,(150,205,255),.7,50)
def c_rei(t,D,T):
    e=S(-.3,D,t);i=respira_(arte('rei'),t,1500,.014,2.3);i=vira(i,None,.55*math.sin(t*.9+.5),.35*math.sin(t*2.3),c=(800,980),r=(420,780),nariz=(840,1200),k=58)[0];h=tremor(t,3);o=tela(i,.505+.02*(1-e)+h[0]/1500,.20+.17*e+h[1]/2600,1.30-.36*e,-.045*(1-e))
    o=luzes(o,(1.18,.80,.66),(.70,.88,1.10),.35,.45,.8)*vela(T,.06);o=raios(o,t,AZ,.62,(-.15,-.12),.98);return poeira(nevoa(o,t,(120,70,60),.35,.6,1.1),t,(170,205,255),.6)
@lru_cache(None)
def _vila():
    a=arte('vila');h,w=a.shape[:2];y=np.mgrid[:h,:w][0]/h;q=np.clip((a[...,2]-a[...,0]-18)/60,0,1);q=cv2.GaussianBlur(cv2.dilate(q,np.ones((5,5))),(0,0),4);esc=a*(1-q[...,None])*np.array([.80,.74,.66])+lum(a)*q[...,None]*np.array([.30,.20,.15]);n=cv2.resize(np.random.RandomState(4).rand(60,34).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);return a,esc.astype(np.float32),q,(2.72+1.25*(.55*(1-np.clip((y-.35)/.65,0,1))+.45*n)).astype(np.float32),y
def c_vila(t,D,T):
    a,esc,q,off,y=_vila();v=np.clip((off-t)/.10,0,1)*(1-.0*q);k=np.clip((t-2.7)/1.3,0,1);v=(np.where(q>.02,v,1-k))[...,None];i=esc*(1-v)+a*(1+(.35+.05*math.sin(T*9))*q[...,None])*v;e=S(-.6,D+.6,t);h=tremor(t,4)
    o=avanca(i.astype(np.float32),.42*e,vp=(.5,.17),fundo=(3.,3.,.10),rot=.05*(1-e)-.02,desl=h,zoom=1.10);o=raios(o,t,AZ,.26*(1-.4*k),(.35,-.25),1.5,.5);o=nevoa(o,t,(120-60*k,84-50*k,60-40*k),.62+.25*k,.16,.6,60);return poeira(o,t,(120,190,255),.55*(1-k))
def c_porta(t,D,T):
    e=S(-.25,D+.2,t);h=tremor(t,4);o=avanca(arte('costas'),.62*e,vp=(.5,.52),fundo=(.27,.36,.42),rot=.03*(1-e),desl=(h[0]+36*(1-e),h[1]),zoom=1.05);o=luzes(o,(1.10,.86,.78),(.74,.84,1.04),.9,.45,.8)*vela(T,.05);o=raios(o,t,OURO,.55,(.5,-.2),1.57,.6);o=nevoa(o,t,(110,60,70),.5,.55,1.05);return poeira(o,t,(150,200,255),.7)
def c_pes(t,D,T):
    e=S(-.3,D+.3,t);o=tela(arte('pes'),.44+.12*e,E_['pes_y']-.02*e,E_['pes_e']*(1+.10*e),.05-.06*e);o=luzes(o,(1.12,.82,.66),(.62,.72,.92),.5,.5,.9)*vela(T,.05);o=raios(o,t,AZ,.6,(-.1,-.2),1.05);o=nevoa(o,t,(130,84,60),.55,.55,1.05);return poeira(o,t,(200,215,255),.6)
def rosto(t,T,ab=0.,gx=0.,gy=0.,sob=0.,ang=0.,dy=0.,pis=0.,suor=False,yaw=0.,pit=0.):
    b=bon('samurai');i=olhos_sam(b.i,ab,gx,gy)
    if sob: i=sobrancelha(i,sob)
    if pis>.02:
        for P in(((548,640),(580,612),(640,622),(680,662),(640,688),(575,682)),((775,668),(812,622),(868,598),(912,600),(900,650),(830,690))): i=palpebra(i,P,pis,(120,132,232),6)
    i,a=vira(i,b.a,yaw,pit);return cabeca(i,a,ang,0,dy,1330)
def cena_rosto(o,t,T,i,a,x,y,e,rot=0.,q=(-1,-1),kb=1.):
    o=coloca(o,i,a,x,y,e,rot,.47,.30,luz=((.96,.84,.80),1.,1.05),borda=((120,190,255),1.05*kb,(26,-10)));return coloca_luz(o,t,T)
def coloca_luz(o,t,T): return o
def c_rosto(t,D,T):
    e=S(-.25,1.25,t);e2=S(0,D,t);o=avanca(arte('corredor'),.5+.25*e2,vp=(.53,.60),fundo=(.13,.23,.17),foco=11,zoom=1.15,desl=(60-90*e2,0));o=luzes(o,(1.1,.84,.74),(.8,.9,1.05),.3);i,a=rosto(t,T,.30,-.5+1.1*S(.95,1.12,t)-1.0*S(1.9,2.05,t),0,4*bump(1.2,.3,t),.018*math.sin(t*1.2),6*math.sin(t*2.2),max(bump(.9,.05,t),bump(1.86,.05,t)),yaw=-.75+1.55*S(.88,1.25,t)-.9*S(1.8,2.15,t),pit=.25*(1-S(.2,.9,t))+.06*math.sin(t*2.2));h=tremor(t,4)
    o=coloca(o,i,a,W*.52+h[0]-30*e2,H*(.36-.25*(1-e))+h[1],.92+.13*e2,.03*(1-e2),.475,.29,luz=((1.0,.86,.80),1.,1.03),borda=((110,190,255),1.05,(28,-8)));o=luzes(o,(1.12,.90,.82),(.90,1.0,1.10),0)*vela(T,.04);o=raios(o,t,OURO,.45,(1.12,-.12),2.15);return poeira(nevoa(o,t,(110,70,60),.35,.6,1.1),t,(150,205,255),.7)
def telha(o,y0,inc=0.,cor=(34,22,17)):
    """beiral do telhado em primeiro plano"""
    u=np.clip(o,0,255).astype(np.uint8).copy();X=np.arange(-60,W+61,12);Y=y0+inc*(X-W/2)/W*200+60*((X-W/2)/(W/2))**2*-.6;P=np.concatenate([np.stack([X,Y],1),[[W+60,H+60],[-60,H+60]]]).astype(np.int32);cv2.fillPoly(u,[P],cor,cv2.LINE_AA)
    for k in range(-1,19):
        x=k*62+10;y=np.interp(x,X,Y);cv2.ellipse(u,(int(x),int(y)),(33,24),0,180,360,(62,42,32),-1,cv2.LINE_AA);cv2.ellipse(u,(int(x),int(y)),(33,24),0,180,360,(210,160,120),3,cv2.LINE_AA);cv2.line(u,(int(x+31),int(y)),(int(x+31+(x-W/2)*.55),H+40),(14,9,8),7,cv2.LINE_AA)
    return u.astype(np.float32),lambda x:float(np.interp(x,X,Y))
def c_telhado(t,D,T):
    e=S(-.2,1.7,t);h=tremor(t,4);o=tela(arte('telhado'),.47+.05*S(0,D,t)+h[0]/1600,.24+.24*e+h[1]/2600,1.06-.17*S(1.0,D,t)+.10,-.02);o=nevoa(o,t,(150,104,78),.6,.35,.9,70);o=raios(o,t,AZ,.38,(.25,-.1),1.45);o=chuva(o,t,.42,n=110);yb=H*(1.35-.52*S(.7,1.7,t));fy=telha(o[:,:],yb,-.4)[1]
    for k,(x,t0,n,f) in enumerate(((.24,1.85,'agacha',1),(.76,2.30,'agacha',-1),(.50,2.75,'agacha',1))):
        u=t-t0;b=bon('agacha' if u>-.06 else 'salto')
        if u<-.40: continue
        y=fy(x*W)+14;Y=y-(max(0,-u)/.40)**1.0*H*.95;e_=(.33+.07*(k==2))*(1 if u>-.06 else .95);sq=1-.16*math.exp(-max(0,u)*9)*(u>-.06);o=coloca(o,escuro(b.i),b.a,x*W,Y,e_,0,.5,.868,borda=((255,206,165),.9,(10,14)),ch=(f/sq,sq))
    o=telha(o,yb,-.4)[0]
    for x,t0 in((.24,1.85),(.76,2.30),(.50,2.75)):
        u=t-t0;y=fy(x*W)+14
        if 0<u<.5:
            for j in range(14): an=math.pi*(1+j/13);r=u*520*(.5+.5*((j*5)%7)/7);cv2.circle(o,(int(x*W+math.cos(an)*r),int(y+math.sin(an)*r*.6+u*u*700)),max(1,int(5*(1-u*2))),(235,215,190),-1,cv2.LINE_AA)
    o=chuva(o,t,.85);o=raio_(o,19.05,T);return raio_(o,20.95,T,.45)
def c_ninja(t,D,T):
    e=S(-.2,D,t);h=tremor(t,5);o=tela(arte('telhado'),.42+.08*e,.40,1.35+.12*e,.03,12);b=bon('ninja');i=b.i
    for P in(((470,1100),(540,1058),(640,1072),(672,1110),(610,1142),(530,1142)),((858,1095),(930,1058),(1030,1068),(1064,1095),(1000,1126),(900,1128))): i=palpebra(i,P,min(1,.0+.30*S(1.0,1.6,t)+bump(.55,.06,t)),(108,124,205),5,9*S(.8,1.0,t)-9*S(1.7,1.9,t))
    o=coloca(o,i,b.a,W*.5+h[0]+40*(1-e),H*(.50+.02*(1-e))+h[1],.98+.17*e,-.03+.05*e,.5,.42,luz=((.98,.80,.72),1.,.85),borda=((255,205,160),1.2,(-26,10)));o=luzes(o,(.92,.78,.72),(1.25,1.02,.92),0);o=nevoa(o,t,(130,90,66),.4,.55,1.05,60)
    if t>1.35: q=S(1.35,1.85,t);o=lamina(o,W*(.86-.02*q),H*(1.62-.52*q),-1.72,1500,False,.05,.15+.75*S(1.75,2.25,t),0,1.0)
    o=chuva(o,t,.8);o=raio_(o,21.98,T,1.1);return raio_(o,24.3,T,.5)
def sala(d,foco=0.,des=(0,0),z=1.05,rot=0.): return luzes(avanca(arte('quarto'),d,vp=(.40,.52),fundo=(.21,.24,.14),foco=foco,desl=des,zoom=z,rot=rot),(1.12,.86,.76),(.82,.86,1.0),.2)
def pe(o,x,y,w): return o*(1-.55*np.exp(-(((GX-x)/w)**2+((GY-y)/(w*.17))**2))[...,None]*np.array([.75,1,1.05],np.float32))
def c_saca(t,D,T):
    e=S(-.2,D,t);h=tremor(t,5);o=sala(.10+.42*e,2.0,(70-130*e,0),1.1,.03-.05*e);b=bon('corte');y=H*(.93+.05*e);k=.66+.17*e;o=pe(o,W*.52,y-8,330);o=coloca(o,b.i,b.a,W*(.56-.08*e)+h[0],y+h[1],k,-.02+.02*e,.5,.94,luz=((1.0,.84,.78),1.,1.05),borda=((255,205,170),1.1,(-16,8)));o=raios(o,t,AZ,.55,(-.1,-.1),1.02);o=nevoa(o,t,(110,64,70),.5,.6,1.05);o=poeira(o,t,(170,200,255),.7)
    if 1.05<t<1.6: u=(t-1.05)/.5;bx,by=W*.70,H*(.44-.2*u);o+=(np.exp(-((GX-bx)**2+(GY-by)**2)/(2*30**2))*math.sin(math.pi*u)*1.4)[...,None]*np.array([255,240,225],np.float32)
    return o
def sombra(o,b,x,y,e,rot=0.,ch=(1,1),cx=.5,cy=.94,f=3.,k=.9):
    m=coloca(np.zeros((H,W,1),np.float32),np.ones(b.i.shape[:2]+(1,),np.float32)*255,b.a,x,y,e,rot,cx,cy,ch=ch) if False else None
    h,w=b.a.shape;c,s=math.cos(rot)*e,math.sin(rot)*e;M=np.array([[c*ch[0],-s*ch[1],0],[s*ch[0],c*ch[1],0]],np.float32);M[:,2]=np.array([x,y])-M[:,:2]@np.array([cx*w,cy*h]);m=borra(cv2.warpAffine(b.a,M,(W,H),flags=cv2.INTER_AREA),f)[...,None];return o*(1-m*k*np.array([.90,.97,1.],np.float32))
def c_sombras(t,D,T):
    e=S(-.2,D+.2,t);h=tremor(t,5);sac=16*max(0,1-abs(t-2.80)/.16)*math.sin(t*90)+12*max(0,1-abs(t-3.40)/.12)*math.sin(t*90);o=avanca(arte('shoji'),.06+.22*e,vp=(.51,.45),fundo=(.27,.34,.23),desl=(h[0]+40-80*e+sac,h[1]),zoom=1.06,rot=.015);o=np.clip(o,0,255)*vela(T,.05)*np.array([.92,.98,1.06],np.float32)
    g=1.13+.14*e;chao=H*.80;C_,A_,J_=bon('corte'),bon('agacha'),bon('salto');px=W*(.77-.08*S(2.45,2.8,t));lu=.10*bump(2.8,.12,t);o=sombra(o,C_,px,chao,.40*g,-.10*S(2.5,2.8,t)-lu,(-1,1))
    if t<1.9: o=sombra(o,A_,W*(.10+.16*S(.2,1.2,t)),chao+8*abs(math.sin(t*9))*(t<1.2),.37*g,0,(-1,1))
    else:
        u=min(1,(t-1.9)/.90)
        if t<2.80: o=sombra(o,J_,W*(.20+.27*u),chao-H*.26*math.sin(math.pi*min(1,u*.62+.05)),.38*g,.25-.5*u,(1,1))
        else: v=t-2.8;o=sombra(o,J_,W*(.47-.75*v),chao-H*.20+H*.55*v*v*1.5,.38*g,-.25-3.6*v,(1,1))
    if t>2.80: o=corte_luz(o,t-2.80,px-60,chao-H*.17,330,-2.6,-4.6,(205,235,255),42)
    if 2.80<=t<2.90: o=o*.35+np.array([190,225,255],np.float32)*.65
    o=nevoa(o,t,(60,60,90),.5,.72,1.05);return poeira(luzes(o,(.80,.78,.80),(1.05,1.02,1.0),1.57,.25,.6),t,(140,205,255),.5)
def c_salto(t,D,T):
    # ninja voa na câmera; golpe em T=30.5 (t=.9)
    lento=t if t<.72 else .72+(t-.72)*.32 if t<1.25 else .89+(t-1.25)*1.1;e=S(0,D,t);h=tremor(t,6);o=sala(.45-.25*e,7,(-70+160*e,0),1.15,-.06+.10*e);b=bon('salto');C_=bon('corte');o=pe(o,W*.24,H*.80,170)
    o=coloca(o,C_.i,C_.a,W*(.24+.05*e),H*.80,.36,0,.5,.94,foco=2.2,luz=((1,.8,.72),1.,1.),borda=((255,205,170),.8,(8,4)));u=lento/.9;caiu=max(0,lento-.89);x=W*(.86-.34*min(u,1.05))+h[0]-caiu*700;y=H*(.20+.26*min(u,1.05)**1.5)+h[1]+caiu*caiu*7500;o=coloca(o,b.i,b.a,x,y,.34+.55*min(u,1.1)**1.6,.45-.55*u-2.2*caiu,.5,.45,luz=((.95,.80,.74),1.,1.),borda=((130,195,255),1.1,(22,-10)))
    o=corte_luz(o,t-.9,W*.44,H*.62,640,-2.7,-.35,(255,238,215),95)
    if .90<=t<.98: g=lum(np.clip(o,0,255));o=255-g*np.array([1.,1.,1.],np.float32) if t<.94 else o*.5+130
    o=raios(o,t,AZ,.45,(-.1,-.1),1.02);return poeira(o,t,(170,205,255),.8)
def c_lua(t,D,T):
    # os dois se cruzam contra a lua; golpe em T=32.5 (t=.9), um cai em 33.1+
    e=S(0,D,t);h=tremor(t,3);a=arte('telhado');o=tela(a,.27+.05*e,.20,1.75+.12*e,.0);o=nevoa(o,t,(150,104,78),.45,.4,1.,60);o=chuva(o,T*.35+3,.35,n=100);fy=telha(o,H*.70,.0)[1];u=min(1,t/.9);v=max(0,t-.9);q=u**2.2*.5+min(1,v/.5)**.5*.17*(v>0)
    C_,A_,J_=bon('corte'),bon('agacha'),bon('salto');xs,xn=W*(.10+q*1.08),W*(.92-q*1.08);qu=S(.75,1.35,v);P=lambda i:escuro(i);bo=((255,214,176),1.0,(9,9))
    o=coloca(o,P(A_.i),A_.a,xn-20*qu,fy(xn)+12+190*qu*qu,.42,-1.35*qu,.5,.868,borda=bo,ch=(-1 if u<1 else -1,1));o=coloca(o,P(C_.i),C_.a,xs,fy(xs)+12,.45,.13*u*(1-min(1,v*3)),.5,.915,borda=bo);o=telha(o,H*.70,.0)[0]
    if v>0: k=max(0,1-v/.55);yl=H*.56;g=np.exp(-np.abs(GY-yl-(GX-W/2)*-.10)/(5+22*k))*np.clip(1.25-np.abs(GX-W/2)/(W*.62),0,1)*k;o=o+g[...,None]*np.array([255,245,232],np.float32)*1.1
    if 0<v<.06: o=o*.4+140
    return chuva(o,T*.35,.8)
def c_mira(t,D,T):
    e=S(-.1,D,t);h=tremor(t,5);o=sala(.3,14,(-30+60*e,0),1.2);i,a=rosto(t,T,.22,.55-.9*S(.55,.68,t),.1,-10,.02,4,bump(.52,.05,t),yaw=.7-1.3*S(.5,.80,t),pit=.15);o=coloca(o,i,a,W*.50+h[0]-26*e,H*.47+h[1],1.55+.20*e,-.03+.03*e,.475,.245,luz=((.98,.82,.78),1.,1.05),borda=((255,205,165),1.0,(-30,6)));o=luzes(o,(1.30,1.0,.90),(.66,.66,.78),0,.45,.6)
    u=(t-.25)/.45
    if 0<u<1: yy=H*(-.1+1.2*u);o+=(np.exp(-((GY-yy+(GX-W/2)*.4)/46)**2)*.75)[...,None]*np.array([255,232,205],np.float32)
    return poeira(o,t,(190,210,255),.6)
def c_queda(t,D,T):
    # o último cai devagar; a espada escapa em T~38.0
    e=S(-.2,D,t);h=tremor(t,3);o=sala(.12+.25*e,3.0,(-50+90*e,-20*e),1.1,.04-.06*e);C_,J_=bon('corte'),bon('salto');o=pe(o,W*.30,H*.86,250);Ca=C_.a
    if t>2.42: m=np.zeros(Ca.shape,np.uint8);cv2.fillPoly(m,[np.array([[60,1560],[350,1370],[402,1452],[430,1520],[190,1700],[60,1700]])],1);Ca=Ca*(1-m)
    o=coloca(o,C_.i,Ca,W*.29,H*.87,.52+.05*e,0,.5,.94,foco=1.0,luz=((1,.82,.76),1.,1.02),borda=((255,205,170),1.0,(-12,6)));u=S(-.2,1.9,t);y=H*(.44+.42*u**1.8);r=-.25-1.25*u;k=(H*.93-y)/(H*.5);o=pe(o,W*.68,H*.93,320*(1.15-.4*k));o=coloca(o,J_.i,J_.a,W*(.62+.07*u)+h[0],y,.58,r,.5,.5,luz=((.95,.80,.74),1.,.95),borda=((130,195,255),1.05,(14,-12)))
    p=t-1.85
    if 0<p<.5:
        for j in range(3): o=o+(np.exp(-(((GX-W*(.55+.15*j))/(120+500*p))**2+((GY-H*.94)/(26+130*p))**2))*.35*(1-p*2))[...,None]*np.array([150,170,205],np.float32)
    if t>2.45: q=(t-2.45);o=lamina(o,W*(.11+.62*q),H*(.55+.55*q*q)-170*q,2.55-4.4*q,560,True,.036,.5,0,.7)
    o=raios(o,t,AZ,.6,(-.12,-.1),1.0);o=nevoa(o,t,(110,64,70),.5,.62,1.05);return poeira(o,t,(170,205,255),.8)
def c_espada(t,D,T):
    # câmera lenta acompanhando a espada até quase o chão
    x=t/D;q=x**1.35;h=tremor(t,3);o=avanca(arte('chao'),.10+.25*x,vp=(.5,.47),fundo=(.22,.2,.17),foco=7-3*x,desl=(30*math.sin(t),260*(1-q)),zoom=1.22);o=luzes(o,(1.16,.86,.72),(.84,.88,1.0),.3)*vela(T,.04);an=math.pi/2-5.2*(1-q)**1.15;yy=H*(.10+.27*q)+h[1];L=930+60*x;rx=W*.5+h[0]-math.cos(an)*L*.32;ry=yy+(1-math.sin(an))*120
    o=o*(1-.45*np.exp(-(((GX-W*.5)/(60+300*(1-q)))**2+((GY-H*.90)/(16+50*(1-q)))**2))[...,None]);o=lamina(o,rx,ry,an,L,True,.036,(t*.62)%1.0,0,1.0);u=(t-(D-.30))/.30
    if u>0: b=bon('punho');px,py,pe_=E_['punho_p'];q=S(0,1,u)**1.6;o=chicote(coloca(o,b.i,b.a,W*(1.75-1.20*q),H*(.18+.22*q),pe_*1.05,E_.get('punho_r',0)+.5*(1-q),px,py,foco=3*(1-q),luz=((1.0,.84,.78),1.,1.04),borda=((130,195,255),.95,(18,-10))),26*(1-q)+4,.35)
    o=raios(o,t,AZ,.55,(-.12,-.1),1.0);return poeira(o,t*.35,(180,210,255),.95,60,1.)
def c_mao_lamina(t,D,T): return MAO(t,D,T)
def MAO(t,D,T):
    e=S(-.05,D,t);im=max(0,1-t/.30);sx=16*im*math.sin(t*95);z=1+.10*e;o=avanca(arte('chao'),.38+.12*e,vp=(.5,.47),fundo=(.22,.2,.17),foco=5,desl=(sx,-10),zoom=1.22);o=luzes(o,(1.16,.86,.72),(.80,.84,.98),.3);b=bon('punho');yp=H*.40;ch=H*.895;pt=ch-34;x=W*.5+sx;o=o*(1-.6*np.exp(-(((GX-x)/70)**2+((GY-ch-6)/12)**2))[...,None])
    L=(pt-(H*.02))*1.0;tz=1.5*math.sin(t*21)*(1+im*4)
    o=lamina(o,x+tz,H*.02-60,math.pi/2,pt+60-H*.02,True,.044,.62+.30*S(.4,2.4,t),0,.9);px,py,pe_=E_['punho_p'];o=coloca(o,b.i,b.a,x+tz,yp,pe_,E_.get('punho_r',0),px,py,luz=((1.0,.84,.78),1.,1.04),borda=((130,195,255),.95,(18,-10)),ch=(E_.get('punho_f',1),1));m=lum(o)
    if t>1.55:
        u=t-1.55;y0=yp+150;yv=min(pt-10,y0+230*min(u,.7)**1.3*2.1);y=yv if u<.88 else yv+(u-.88)**2*4200
        if y<ch+4: cv2.ellipse(o,(int(x+tz+4),int(y)),(9,14),0,0,360,(36,24,168),-1,cv2.LINE_AA);cv2.circle(o,(int(x+tz+1),int(y-4)),3,(190,180,250),-1,cv2.LINE_AA)
    t2=t-2.55
    if 0<t2<.9:
        for r in(1,.6): R_=t2*230*r;g=np.exp(-((np.hypot(GX-x,(GY-ch)*4.2)-R_)/7)**2)*(1-t2/.9)*.6;o=o+g[...,None]*np.array([210,215,250],np.float32)
    # câmera desce da mão para a ponta
    M=np.float32([[z*(1+.45*S(.9,2.6,t)),0,0],[0,z*(1+.45*S(.9,2.6,t)),0]]);cy=H*(.45+.27*S(.8,2.5,t));k=M[0,0];M[0,2]=W*.5-k*W*.5;M[1,2]=min(0,max(H-k*H,H*.52-k*cy));o=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);o=raios(o,t,AZ,.42,(-.12,-.1),1.0);return poeira(o,t*.4,(180,210,255),.8,50)
def c_alivio(t,D,T):
    e=S(-.2,D,t);h=tremor(t,4);o=sala(.25,12,(40-60*e,0),1.15);i,a=rosto(t,T,.35*(1-S(.1,.5,t)),0,.4,8*S(.1,.6,t),-.01,16*S(.2,.9,t)-8*(1-S(-.2,.2,t)),max(S(.15,.45,t)*(1-S(1.1,1.25,t)),0),yaw=.35-.5*S(.2,1.0,t)+.9*S(1.12,1.45,t),pit=-.35*(1-S(.3,.8,t))+.75*S(.35,1.1,t)-.5*S(1.1,1.4,t));o=coloca(o,i,a,W*.5+h[0],H*.40+h[1]+10*e,1.10-.06*e,.02,.475,.27,luz=((1.0,.86,.80),1.,1.03),borda=((255,205,170),1.0,(-26,6)));o=luzes(o,(1.22,.98,.88),(.86,.90,1.0),0)
    u=(t-.35)/1.1
    if 0<u<1: q=_N[0]*.6+.4*np.roll(_N[1],int(t*160),0);g=np.exp(-(((GX-W*(.50-.16*u))/(70+260*u))**2+((GY-H*(.60+.03*u))/(40+130*u))**2))*(1-u)*min(1,u*6)*(.6+1.1*q);o=o+(255-np.clip(o,0,255))*(g*.62)[...,None]*np.array([1,.94,.90],np.float32)
    return poeira(raios(o,t,AZ,.42,(-.1,-.1),1.02),t,(180,205,255),.6)
def c_cama(t,D,T):
    e=S(-.2,D+.2,t);h=tremor(t,4);i=respira_(arte('rei'),t,1500,.013,2.4);i=vira(i,None,-.5+.5*t/D,.35*math.sin(t*2.4),c=(800,980),r=(420,780),nariz=(840,1200),k=58)[0];o=tela(i,.5+h[0]/1600,.40+.0*e+h[1]/2600,.72+.24*e,.03*(1-e),3.5*(1-S(.3,1.1,t)));o=luzes(o,(1.18,.80,.66),(.70,.84,1.08),.4,.45,.8)*vela(T,.06);o=raios(o,t,AZ,.62,(-.15,-.12),1.0);b=bon('samurai');f=6+7*S(.3,1.1,t);o=coloca(o,escuro(b.i,(.30,.22,.19),.86),b.a,W*(.16-.20*e),H*(.78+.05*e),.98+.12*e,.04,.475,.30,foco=f,borda=((130,195,255),1.0,(20,-10)),ch=(-1,1));return poeira(nevoa(o,t,(120,70,70),.4,.6,1.1),t,(170,205,255),.7)
def c_fala(t,D,T):
    k=int(round((T-48.5)*FPS));v=VR[k] if 0<=k<len(VR) else 0;e=S(-.2,D+.2,t);i=respira_(arte('rei'),t,1700,.010,2.3);ab=v*62;yy,xx=np.mgrid[:i.shape[0],:i.shape[1]].astype(np.float32);w=np.exp(-((xx-785)/170)**4);sh=ab*np.clip((yy-1452)/14,0,1)*np.clip((2250-yy)/500,0,1)*w;i=cv2.remap(i,xx,(yy-sh).astype(np.float32),cv2.INTER_LINEAR)
    if ab>5:
        u=np.clip(i,0,255).astype(np.uint8);a=np.linspace(0,2*np.pi,60);cx,cy=790,1447+ab*.5;P=np.stack([cx+np.cos(a)*(74-ab*.16),cy+np.sin(a)*(ab*.52+5)],1);q=lambda Z:np.round(Z*16).astype(np.int32);cv2.fillPoly(u,[q(P)],(24,14,30),cv2.LINE_AA,4)
        if ab>22: cv2.ellipse(u,(cx,int(cy+ab*.42)),(40,int(ab*.20)),0,180,360,(96,84,190),-1,cv2.LINE_AA);cv2.fillPoly(u,[np.array([[cx-44,cy-ab*.40],[cx+44,cy-ab*.40],[cx+38,cy-ab*.40+13],[cx-38,cy-ab*.40+13]]).astype(np.int32)],(170,205,222),cv2.LINE_AA)
        i=u.astype(np.float32)
    i=vira(i,None,.45*math.sin(t*1.7)-.2,-.35*v+.25*math.sin(t*1.3),c=(800,980),r=(420,780),nariz=(840,1200),k=58)[0];h=tremor(t,3);o=tela(i,.505+h[0]/1500,.47+.035*e+h[1]/2600,1.12+.30*e,.03-.05*e);o=luzes(o,(1.20,.80,.66),(.68,.80,1.05),.35,.45,.8)*vela(T,.06);return poeira(raios(o,t,AZ,.5,(-.15,-.12),.98),t,(170,205,255),.6)
def c_susto(t,D,T):
    a_=S(.12,.42,t);e=S(-.1,D,t);h=tremor(t,4);o=sala(.2+.35*e,12,(0,0),1.25-.20*e);i,a=rosto(t,T,.28+.72*a_,.0,0,22*a_,.012*math.sin(t*3),-10*a_,bump(.08,.05,t),yaw=.6-.75*a_+.05*math.sin(t*9),pit=.35-.65*a_);o=coloca(o,i,a,W*.5+h[0]+1.6*math.sin(t*44)*a_,H*.44+h[1],1.12+.42*e,.0,.475,.262,luz=((1.0,.86,.82),1.,1.03),borda=((255,205,170),1.05,(-28,6)))
    q=(t-.55)/1.2
    if q>0: X,Y=W*.5+(560-730)*1.12*1.2,0
    o=luzes(o,(1.26,.96,.86),(.74,.76,.90),0,.5,.7);return poeira(o,t,(180,205,255),.6)
_G=np.random.RandomState(9);_Q=np.stack([_G.rand(2600),_G.rand(2600),_G.rand(2600),_G.rand(2600)],1)
@lru_cache(None)
def _fino(h,w): n=sum(k*cv2.resize(np.random.RandomState(s).rand(a,b).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC) for s,a,b,k in((3,26,15,.6),(5,70,40,.4)));return np.clip((n-n.min())/(n.max()-n.min()),0,1)
def c_some(t,D,T):
    e=S(-.2,D,t);h=tremor(t,4);z=S(2.2,2.7,t);o=sala(.15+.2*e,11,(-40+60*e,0),1.15);b=bon('mao');hh,ww=b.a.shape;yy,xx=np.mgrid[:hh,:ww].astype(np.float32);nz_=cv2.resize(_N[0],(ww,hh));lim=.42*(yy/hh)+.22*nz_+.46*_fino(hh,ww);f=(t-2.35)/1.8;fr=-.05+1.12*max(0,f);viva=np.clip((lim-fr)/.012,0,1);pw=np.clip((1250-yy)/900,0,1)**1.3;mx=(xx+pw*(16*np.sin(t*2.6+xx*.006)+7*np.sin(t*23+xx*.01)*z)).astype(np.float32);my=(yy-pw*(34*(.5+.5*np.sin(t*1.9+xx*.004))*(1-.0*z))).astype(np.float32);bi=cv2.remap(b.i,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ba=cv2.remap(b.a,mx,my,cv2.INTER_LINEAR);bor=np.exp(-((lim-fr)/.030)**2)*(f>0)*ba;i=bi+(bor*1.5)[...,None]*np.array([150,215,255],np.float32);k=E_['mao_e']*(1+.12*e);x,y=W*.5+h[0]+2*math.sin(t*24)*z,H*(.60+.35*(1-S(-.2,.6,t)))+h[1];rot=-.06+.10*S(.8,1.7,t)
    o=coloca(o,i,ba*viva,x,y,k,rot,.5,.55,luz=((.80,.74,.76),1.,1.05),borda=((110,170,235),.55,(20,-10)))
    if f>0:
        c,s=math.cos(rot)*k,math.sin(rot)*k;px,py=(_Q[:,0]*ww).astype(int),(_Q[:,1]*hh).astype(int);ok=b.a[py,px]>.5;l0=lim[py,px];t0=2.35+1.8*(l0+.05)/1.12;u=t-t0;vv=ok&(u>0)&(u<1.5);m=np.zeros((H,W,3),np.float32)
        for q in np.where(vv)[0]:
            a=u[q];X=x+(px[q]-.5*ww)*c-(py[q]-.55*hh)*s+a*(90+220*_Q[q,2])+30*math.sin(a*5+q);Y=y+(px[q]-.5*ww)*s+(py[q]-.55*hh)*c-a*(130+330*_Q[q,3])-60*a*a;r=(2+5.5*_Q[q,3])*(1-a/1.5)
            if 0<X<W and 0<Y<H: cv2.circle(m,(int(X*16),int(Y*16)),int(r*16),(150,212,255),-1,cv2.LINE_AA,4)
        o=o+m*.95+borra(m,8)*.9
    o=raios(o,t,AZ,.45,(-.12,-.1),1.0);o=raios(o,t+3,OURO,.35*S(2.3,3.2,t),(.5,-.2),1.57,.6);return poeira(o,t,(170,210,255),.7)
@lru_cache(None)
def _olho():
    i=arte('olhov');P=np.array(E_['olho_P'],np.float32);m=np.zeros(i.shape[:2],np.uint8);G_=P.copy();G_[G_[:,1]<1350]-=[0,150];cv2.fillPoly(m,[G_.astype(np.int32)],255);mp=np.zeros_like(m);cv2.fillPoly(mp,[P.astype(np.int32)],255);k=cv2.GaussianBlur(m,(0,0),16)[...,None]/255.;L=i*(1-k)+np.array(E_['olho_cor'],np.float32)*k
    yy=np.mgrid[:i.shape[0],:i.shape[1]][0];L=L*(1-.10*k*np.clip((yy[...,None]-1000)/600,0,1));u=np.clip(L,0,255).astype(np.uint8)
    for dy,a_ in((-215,.7),(-150,.5)): Z=[(x,1010+dy+((x-800)/600.)**2*220) for x in range(330,1300,20)];cv2.polylines(u,[np.array(Z).astype(np.int32)],False,(70,80,150),5,cv2.LINE_AA)
    return i,u.astype(np.float32),cv2.GaussianBlur(mp,(0,0),1.5)[...,None]/255.
def c_olho(t,D,T):
    # abre em T=58.45 (t=1.15)
    a=S(1.12,1.34,t);e=S(-.1,D,t);ab,fe,mp=_olho();hh,ww=ab.shape[:2];yy,xx=np.mgrid[:hh,:ww].astype(np.float32);tr=5*math.sin(t*37)*S(.6,1.1,t)*(1-a);px=np.array([230,420,600,780,1000,1200,1370,1440]);inf=np.interp(np.arange(ww),px,[1372,1480,1572,1622,1606,1558,1498,1440]);sup=np.interp(np.arange(ww),px,[1368,1130,1008,982,1022,1165,1350,1440]);inf=cv2.GaussianBlur(inf.astype(np.float32)[None],(0,0),25)[0];c=inf+(sup-inf)*a*(1-.12*bump(1.75,.06,t))+tr
    k_=float(np.clip((a-.72)/.28,0,1));i=fe*(1-k_)+ab*k_;ol=np.clip(yy-c,0,1)[...,None]*mp;i=i*(1-ol)+ab*ol
    if a<.995:
        u=np.clip(i,0,255).astype(np.uint8);X=np.arange(225,1445,12);Z=np.stack([X,c[X]],1);cv2.polylines(u,[Z.astype(np.int32)],False,(16,12,18),20,cv2.LINE_AA);G=np.random.RandomState(2)
        for x in range(270,1400,34): d=(x-800)/600.;L=(70+30*G.rand())*(1-a);y=c[x];cv2.polylines(u,[np.array([[x,y],[x+d*L*.5,y+L*.6],[x+d*L*1.1,y+L]]).astype(np.int32)],False,(16,12,18),9,cv2.LINE_AA)
        i=u.astype(np.float32)
    h=tremor(t,3);z=(1.0+.20*e+.14*a+.55*S(2.2,D+.2,t)**2)*E_['olho_z'];o=tela(i,.525+h[0]/1500,.478+h[1]/2600,z,.02-.03*e);o=luzes(o,(1.16,.76,.62),(.62,.70,.95),.3,.45,.8)*vela(T,.05)
    if a>0: g=np.exp(-(((GX-W/2)/330)**2+((GY-H/2)/330)**2))*a*.40;o=o+(g*(.8+.2*math.sin(t*9)))[...,None]*np.array([40,165,255],np.float32)
    return poeira(raios(o,t,AZ,.42,(-.15,-.12),1.0),t,(170,205,255),.6)
def cena(T):
    for n,a,b in CENAS:
        if a<=T<b: return n,a,b
    return None
def zoomb(o,k):
    r=o.copy()
    for j in range(1,25): s=1+k*j/24;r+=cv2.warpAffine(o,np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return r/25
def quadro(i):
    T=i/FPS;c=cena(T)
    if c is None: return np.zeros((H,W,3),np.uint8)
    n,a,b=c;t=T-a;o=globals()['c_'+n](t,b-a,T);o=brilho(o,.34);j=[k for k,_,_ in CENAS].index(n);ent=TR.get(n);sai=TR.get(CENAS[j+1][0]) if j+1<len(CENAS) else None;J=.17
    if ent and ent[0]!='corte' and t<J:
        k=(1-t/J)**1.4;o=chicote(o,380*k,ent[1]) if ent[0]=='giro' else zoomb(o,.45*k)
    if sai and sai[0]!='corte' and b-T<J:
        k=(1-(b-T)/J)**1.4;o=chicote(o,380*k,sai[1]) if sai[0]=='giro' else zoomb(o,.60*k)
    if n=='olho': o=o*1.0
    return final(o,i,.85,1.04)
if __name__=='__main__':
    p=sys.argv[1];os.makedirs(p,exist_ok=True)
    if sys.argv[2]=='q': qs=[int(round(float(x)*FPS)) for x in sys.argv[3:]]
    else: qs=[i for i in range(N) if (i//int(sys.argv[4]) if len(sys.argv)>4 else i)%int(sys.argv[3])==int(sys.argv[2])]
    for i in qs:
        f=f'{p}/{i:05d}.png'
        if os.path.exists(f): continue
        cv2.imwrite(f,quadro(i),[cv2.IMWRITE_PNG_COMPRESSION,1])
