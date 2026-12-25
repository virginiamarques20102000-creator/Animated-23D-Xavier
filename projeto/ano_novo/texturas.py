import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/k26')
from motor import *
g=np.random.default_rng(4);N=1024
def ru(o=(4,8,16,32,64,128),p=.6,s=0):
    r=np.random.default_rng(s);x=np.zeros((N,N),np.float32);a=1.
    for k in o: q=r.normal(0,1,(k,k)).astype(np.float32);q=np.pad(q,2,mode='wrap');u=cv2.resize(q,None,fx=N/k,fy=N/k,interpolation=cv2.INTER_CUBIC);d=int(2*N/k);x+=a*u[d:d+N,d:d+N];a*=p
    x=(x-x.min())/(x.max()-x.min());v=x*5;f=np.floor(v);return (f+np.clip((v-f-.5)*12+.5,0,1))/5
GA=dict(papel=1.6,madeira=1.7,tijolo=1.8,caixa=1.3,piso=1.15)
def sal(n,x): x=x*GA.get(n,1.);cv2.imwrite(B+f'k26/t/{n}.png',np.clip(x,0,255).astype(np.uint8))
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
def tela(fn,cor):
    s=skia.Surface(N,N);c=s.getCanvas();c.clear(C(cor));fn(c);return s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].astype(np.float32)
T=tin
def damasco(c):
    for i in range(-1,5):
        for j in range(-1,5):
            x,y=i*256+(128 if j%2 else 0),j*256
            c.save();c.translate(x+64,y+64)
            for s in(-1,1): c.drawPath(cur([(0,-104),(s*30,-60),(s*58,-20),(s*34,30),(0,104),(s*10,20),(s*22,-14),(s*8,-50)]),T('#4c6a58'));c.drawPath(cur([(s*6,20),(s*48,46),(s*70,14),(s*88,50),(s*50,80),(s*14,60)]),T('#456250'));c.drawPath(oval(s*78,-40,9,14),T('#5a7a64'))
            c.drawPath(oval(0,-6,8,20),T('#6a8a70'));c.restore()
    for i in range(9): c.drawRect(skia.Rect.MakeXYWH(i*128-2,0,4,N),T('#24382f'))
x=tela(damasco,'#31483c');m=ru(s=1)[...,None];e=ru((2,4,8),.7,2)[...,None];x=x*(.45+.75*m)*(1-.65*np.clip((e-.55)*4,0,1));y=np.linspace(0,1,N)[:,None,None];sal('papel',x*(1.05-.35*y))
def assoalho(w,h,cs,s):
    r=np.random.default_rng(s);x=np.zeros((N,N,3),np.float32)
    for i in range(0,N,w):
        off=int(r.integers(0,h));
        for j in range(-1,N//h+1):
            y0=max(0,j*h+off);y1=min(N,(j+1)*h+off)
            if y1<=y0: continue
            k=rgb(cs)*r.uniform(.65,1.2);yy,xx=np.mgrid[y0:y1,0:w].astype(np.float32);f=r.uniform(0,99);v=np.sin((xx+9*np.sin(yy*.012+f)+4*np.sin(yy*.03+f*2))*.38+f)>.62;q=k*(.72+.38*v)[...,None];q[:3]*=.25;q[:,:3]*=.22;q[:,-3:]*=.3;x[y0:y1,i:i+w]=q[:,:x[y0:y1,i:i+w].shape[1]]
    return x
sal('piso',assoalho(128,512,'#5a3a28',1)*(.55+.7*ru(s=5)[...,None]));sal('madeira',assoalho(256,1024,'#4a2c1e',2)*(.6+.6*ru(s=6)[...,None]));sal('caixa',assoalho(170,1024,'#6a4a30',3)*(.6+.6*ru(s=9)[...,None]))
def racha(c):
    r=random.Random(3)
    for _ in range(9):
        x,y,a=r.uniform(0,N),r.uniform(0,N),r.uniform(0,6.3);P=[(x,y)]
        for i in range(26): a+=r.uniform(-.6,.6);x+=math.cos(a)*22;y+=math.sin(a)*22;P.append((x,y))
        c.drawPath(pol(P,False),T('#1c1a18',3));c.drawPath(pol([(u+3,v+3) for u,v in P],False),T('#a09a8c',2,a=.5))
sal('teto',tela(racha,'#6a6860')*(.35+.8*ru(s=7)[...,None])*(1-.6*np.clip((ru((2,4,8,16),.7,8)[...,None]-.6)*5,0,1)))
def azul(c):
    r=random.Random(1)
    for i in range(8):
        for j in range(8): v=r.uniform(.72,1.);c.drawRect(skia.Rect.MakeXYWH(i*128+5,j*128+5,118,118),T('#%02x%02x%02x'%tuple(int(k*v) for k in(150,168,160)),canto=10));c.drawPath(pol([(i*128+14,j*128+14),(i*128+110,j*128+14)],False),T('#e8f4f0',4,a=.4))
    for _ in range(7): x,y=r.uniform(0,N),r.uniform(0,N);c.drawPath(pol([(x,y),(x+60,y+50),(x+70,y+140),(x+130,y+170)],False),T('#10181a',3))
sal('azulejo',tela(azul,'#2c3230')*(.45+.7*ru(s=11)[...,None])*(1-.55*np.clip((ru((3,6,12,24),.7,12)[...,None]-.6)*5,0,1)*np.array([1.,.9,.7])))
def tij(c):
    r=random.Random(2)
    for j in range(16):
        for i in range(-1,8): v=r.uniform(.6,1.1);c.drawRect(skia.Rect.MakeXYWH(i*146+(73 if j%2 else 0)+5,j*64+4,136,55),T('#%02x%02x%02x'%tuple(min(255,int(k*v)) for k in(120,62,50)),canto=7))
sal('tijolo',tela(tij,'#28201e')*(.5+.7*ru(s=13)[...,None]));n=ru(s=14);sal('neve',(200+55*n)[...,None]*np.array([1.,.95,.90]));
# sobreposições (cinza médio = neutro)
po=ru((64,128,256),.8,20);r_=ru((6,12,24),.6,21);sal('pele',np.repeat((60+90*po+80*r_)[...,None],3,2)*np.array([.97,1.,1.05]));f=np.zeros((N,N),np.float32)
for i in range(7000): x,y=g.integers(0,N,2);a=g.normal(1.57,.4);cv2.line(f,(int(x),int(y)),(int(x+math.cos(a)*34),int(y+math.sin(a)*34)),float(g.uniform(.3,1.)),1,cv2.LINE_AA)
sal('pelo',np.repeat((50+170*f)[...,None],3,2));yy,xx=np.mgrid[0:N,0:N];w_=(np.sin(xx*math.pi/4)*np.sin(yy*math.pi/4));sal('pano',np.repeat((118+0*w_+90*(ru((5,10,20,40),.65,22)-.5))[...,None],3,2));sal('osso',np.repeat((40+160*ru((8,32,128,256),.75,23))[...,None],3,2))
def carta(c):
    c.drawRect(skia.Rect.MakeWH(N,N),T('#e8dcc0'))
    for i in range(12): c.drawPath(pol([(60,120+i*70),(960,120+i*70)],False),T('#88aabb',2,a=.5))
sal('papelao',tela(carta,'#e8dcc0')*(.7+.4*ru(s=30)[...,None]))
