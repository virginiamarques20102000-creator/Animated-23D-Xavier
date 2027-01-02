"""texturas próprias em cima de foto: papel de parede, passadeira, retratos a óleo, mão suja"""
import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv/k29');sys.argv=['x','t']
from base import *
import elenco,cv2
P='ph/tx/';O='k30/t/';os.makedirs(O,exist_ok=True);rd=lambda n,s=2048:cv2.resize(cv2.imread(P+(n if n[-2:] in('_n','_r') else n+'_d')+'.jpg'),(s,s),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def nm(h,k): 
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.dstack([-dx,dy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return n
def som(a,b): n=np.dstack([a[...,0]+b[...,0],a[...,1]+b[...,1],a[...,2]]);n/=np.linalg.norm(n,axis=2,keepdims=True);return n
sn=lambda f,n:cv2.imwrite(O+f+'_n.png',np.clip((n[...,::-1]*.5+.5)*255,0,255).astype(np.uint8))
gn=lambda n:rd(n)[...,::-1]*2-1
def nz(s,f,seed,o=5):
    r=np.random.default_rng(seed);x=np.zeros((s,s),np.float32);a=.5
    for i in range(o):
        k=f*2**i;g=r.random((k,k)).astype(np.float32);g=np.pad(g,2,mode='wrap');q=s//k;b=cv2.resize(g,((k+4)*q,(k+4)*q),interpolation=cv2.INTER_CUBIC)[2*q:2*q+s,2*q:2*q+s];x+=a*(b if b.shape==(s,s) else cv2.resize(b,(s,s)));a*=.5
    return x
# --- papel de parede: arabesco dourado em papel verde escuro; onde descolou aparece reboco e tijolo de verdade
S=2048;s=skia.Surface(S,S);c=s.getCanvas();c.clear(0)
def flor(c,x,y,e):
    c.save();c.translate(x,y);c.scale(e,e)
    for sx in(-1,1):
        c.save();c.scale(sx,1);p=skia.Path();p.moveTo(0,-240);p.cubicTo(70,-190,96,-120,30,-60);p.cubicTo(110,-96,170,-40,120,30);p.cubicTo(180,40,150,130,70,110);p.cubicTo(96,160,50,220,0,236);p.lineTo(0,206);p.cubicTo(36,180,50,140,24,96);p.cubicTo(90,100,120,70,84,28);p.cubicTo(110,-20,70,-44,16,-20);p.cubicTo(60,-100,44,-160,0,-200);p.close();c.drawPath(p,skia.Paint(AntiAlias=True,Color=0xffffffff))
        for a,r,q in((0,-6,20),(52,-128,11),(128,-18,12),(98,92,12),(30,196,9),(0,60,13)): c.drawCircle(a,r,q,skia.Paint(AntiAlias=True,Color=0xffffffff))
        q=skia.Path();q.moveTo(0,300);q.cubicTo(80,280,150,210,190,120);q.moveTo(0,-300);q.cubicTo(70,-280,150,-230,196,-120);q.moveTo(170,-150);q.cubicTo(230,-170,230,-230,180,-226);q.moveTo(168,160);q.cubicTo(230,170,236,226,180,232);c.drawPath(q,skia.Paint(AntiAlias=True,Color=0xffffffff,Style=skia.Paint.kStroke_Style,StrokeWidth=13,StrokeCap=skia.Paint.kRound_Cap));c.restore()
    c.restore()
for j in range(-1,5):
    for i in range(-1,5):
        for o in(0,1): flor(c,(i+.5*o)*512,(j+.5*o)*S/3.,.86)
m=s.makeImageSnapshot().toarray()[...,3].astype(np.float32)/255;m=cv2.GaussianBlur(m,(0,0),1.2)
fib=rd('decrepit_wallpaper').mean(2);fib/=fib.mean();u=nz(S,4,3);v=nz(S,3,9,7);man=nz(S,2,21,6)
mu=m*np.clip(1.5-1.2*nz(S,16,8,4),0,1);pap=np.array([.150,.205,.125],np.float32)*(1-mu[...,None])+np.array([.17,.36,.50],np.float32)*mu[...,None]
yy=np.linspace(0,1,S,dtype=np.float32)[:,None];pap=pap*(fib[...,None]**1.7)*(.62+.8*u[...,None]);pap*=(1-.62*np.clip((man-.52)*5,0,1)[...,None]*np.array([.9,.72,.55],np.float32))
rep=rd('damaged_plaster')*np.array([.70,.78,.85],np.float32);d=v+.02*np.sin(np.arange(S)[None]*.01);lim=.705;t=np.clip((d-lim)*70,0,1)[...,None];bo=np.exp(-((d-lim)/.010)**2)[...,None]
al=pap*(1-t)+rep*t+bo*np.array([.30,.40,.46],np.float32)*.8;cv2.imwrite(O+'papel_d.png',np.clip(al*255,0,255).astype(np.uint8))
h=cv2.GaussianBlur(mu,(0,0),1.5)*.9-(t[...,0]*5)+cv2.GaussianBlur(np.exp(-((d-lim+.012)/.012)**2),(0,0),2)*6;sn('papel',som(nm(h.astype(np.float32),.5),gn('decrepit_wallpaper_n')*(1-t)*[.8,.8,1]+gn('damaged_plaster_n')*t))
cv2.imwrite(O+'papel_r.png',np.clip((.60-.26*mu+.32*t[...,0]+.14*(u-.5))*255,0,255).astype(np.uint8))
# --- passadeira (2:8) vermelha com barra
w,hh=1024,2048;s=skia.Surface(w,hh);c=s.getCanvas();c.clear(0xff5a1014);pt=lambda col,wd=0:skia.Paint(AntiAlias=True,Color=col,**(dict(Style=skia.Paint.kStroke_Style,StrokeWidth=wd) if wd else {}))
c.drawRect(skia.Rect.MakeXYWH(0,0,120,hh),pt(0xff14182c));c.drawRect(skia.Rect.MakeXYWH(w-120,0,120,hh),pt(0xff14182c))
for x in(20,112,150,w-20,w-112,w-150): c.drawLine(x,0,x,hh,pt(0xffb08a48,9))
for j in range(17):
    for x in(66,w-66): c.save();c.translate(x,j*128);c.rotate(45);c.drawRect(skia.Rect.MakeXYWH(-24,-24,48,48),pt(0xff9a3a24));c.drawRect(skia.Rect.MakeXYWH(-11,-11,22,22),pt(0xffd0b070));c.restore()
for j in range(5):
    y=j*512;c.save();c.translate(512,y);[(c.save(),c.scale(1-.22*k,1-.22*k),c.drawPath(pol([(0,-250),(230,0),(0,250),(-230,0)]),pt([0xff1c2440,0xffa88444,0xff6a1418,0xffc8a864][k])),c.restore()) for k in range(4)];c.restore()
    for x in(260,764): c.save();c.translate(x,y+256);c.scale(.36,.36);c.drawPath(pol([(0,-250),(180,0),(0,250),(-180,0)]),pt(0xffa88444));c.drawPath(pol([(0,-150),(108,0),(0,150),(-108,0)]),pt(0xff1c2440));c.restore()
a=s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].astype(np.float32)/255;a=cv2.resize(cv2.blur(a,(5,5)),(1024,2048));f=cv2.resize(rd('dirty_carpet').mean(2),(1024,1024));f=np.vstack([f,f]);f/=f.mean();g=cv2.resize(nz(2048,4,5),(1024,2048));a=a*(.45+.55*f[...,None])*(.55+.8*g[...,None]);cv2.imwrite(O+'tapete_d.png',np.clip(a*255,0,255).astype(np.uint8))
g=cv2.resize(gn('dirty_carpet_n'),(1024,1024));sn('tapete',np.vstack([g,g]))
# --- retratos a óleo
def oleo(I,r):
    I=I.astype(np.float32);A=[]
    for dx,dy in((0,0),(-r,0),(0,-r),(-r,-r)):
        k=np.float32([[1,0,-dx-r/2],[0,1,-dy-r/2]]);mm=cv2.warpAffine(cv2.blur(I,(r+1,r+1)),k,(I.shape[1],I.shape[0]),borderMode=1);q=cv2.warpAffine(cv2.blur(I*I,(r+1,r+1)),k,(I.shape[1],I.shape[0]),borderMode=1);A.append((mm,(q-mm*mm).sum(2)))
    V=np.stack([a[1] for a in A]);i=V.argmin(0);M_=np.stack([a[0] for a in A]);return np.take_along_axis(M_,i[None,...,None],0)[0]
def retrato(n,k,fun,W0=768,H0=1024,**kw):
    s=skia.Surface(W0*2,H0*2);c=s.getCanvas();M.aux=False;M.z=700;M.emi=[];M.fil='#c89a60';c.scale(2,2)
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((W0*.42,H0*.36),H0*.72,[skia.Color(*fun),skia.Color(*[int(x*.22) for x in fun])])));c.translate(W0/2,H0*.41);c.scale(1.42,1.42);A=dict(yaw=.22,ab=.86,boca=0.);A.update(kw);elenco.pessoa(c,1.,k,**A)
    a=s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3];a=cv2.resize(a,(W0,H0),interpolation=cv2.INTER_AREA);r=np.random.default_rng(k)
    x=a.astype(np.float32);x+=cv2.resize(nz(1024,32,k,4),(W0,H0))[...,None]*50-25;q=oleo(oleo(x,11),7);q=.8*q+.2*a
    # pincelada: ruído alongado na direção do desenho
    g=cv2.GaussianBlur(cv2.cvtColor(a,6).astype(np.float32),(0,0),6);an=np.arctan2(cv2.Sobel(g,5,0,1),cv2.Sobel(g,5,1,0))+np.pi/2;rn=r.normal(0,1,(H0,W0)).astype(np.float32);b=np.zeros_like(rn);w=b*0
    for i in range(6): t=i*np.pi/6;kk=np.zeros((23,23),np.float32);cv2.line(kk,(int(11-10*np.cos(t)),int(11-10*np.sin(t))),(int(11+10*np.cos(t)),int(11+10*np.sin(t))),1,2);z=cv2.filter2D(rn,-1,kk/kk.sum());e=np.abs(np.cos(an-t))**6;b+=z*e;w+=e
    b=b/(w+1e-3);b/=b.std();q=q*(1+.055*b[...,None]);yy,xx=np.mgrid[0:H0,0:W0].astype(np.float32);sb=1-.55*np.clip((xx/W0-.46)*1.5,0,1)[...,None];q=q*sb*np.array([.66,.84,.98],np.float32)
    cr=cv2.resize(nz(1024,12,k+50,4),(W0,H0));cr=np.exp(-((np.abs(cv2.Laplacian(cv2.GaussianBlur(cr,(0,0),2.),5))-0)/.0009)**2);ln=np.exp(-((np.mod(cr*3,1)-.5)/.04)**2)
    pl=r.random((900,2))*[W0,H0];sub=cv2.Subdiv2D((0,0,W0,H0));[sub.insert((float(min(W0-1,u)),float(min(H0-1,v)))) for u,v in pl];fc,_=sub.getVoronoiFacetList([]);cq=np.zeros((H0,W0),np.uint8);[cv2.polylines(cq,[np.int32(f)],True,255,1,cv2.LINE_AA) for f in fc];cq=cq/255.*np.clip((cv2.resize(nz(1024,3,k+9),(W0,H0))-.42)*4,0,1);q=q*(1-.45*cq[...,None])
    cv2.imwrite(O+f'{n}_d.png',np.clip(q,0,255).astype(np.uint8));te=.5*np.sin(xx*1.5)+.5*np.sin(yy*1.5);sn(n,nm((b*.55+te*.25-cq*1.2).astype(np.float32),.35))
retrato('avo',20,(110,84,56),yaw=.25);retrato('celia',7,(96,60,60),yaw=-.22);retrato('primo1',17,(70,88,80),yaw=.12);retrato('primo2',8,(92,88,52),yaw=-.2);retrato('padrinho',16,(66,74,96),yaw=.2)
# --- marca de dedos sujos na parede (alfa)
s=skia.Surface(512,512);c=s.getCanvas();c.clear(0)
for i,(x,l,an) in enumerate(((150,150,-16),(212,190,-6),(272,196,3),(330,168,12))):
    c.save();c.translate(x,300);c.rotate(an);c.drawRoundRect(skia.Rect.MakeXYWH(-19,-l,38,l*.86),19,19,pt(0xffffffff));[c.drawLine(q,-l*.3,q+2,170,pt(0x90ffffff,7)) for q in(-12,-2,9)];c.restore()
c.drawOval(skia.Rect.MakeXYWH(140,270,190,130),pt(0xd0ffffff));c.save();c.translate(130,350);c.rotate(-62);c.drawRoundRect(skia.Rect.MakeXYWH(-20,-120,40,110),20,20,pt(0xffffffff));c.restore()
a=s.makeImageSnapshot().toarray()[...,3].astype(np.float32)/255;a=cv2.GaussianBlur(a,(0,0),2.5)*np.clip(nz(512,8,4)*2.6-.55,0,1);np.save(O+'mao.npy',a)
cv2.imwrite('k30/pt.jpg',np.hstack([cv2.resize(cv2.imread(O+n+'_d.png'),(300,400) if n not in('papel','tapete') else (400,400) if n=='papel' else (200,400)) for n in('papel','tapete','avo','celia','primo1','primo2','padrinho')]))
