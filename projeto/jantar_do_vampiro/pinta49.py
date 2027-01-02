"""pinta49.py — texturas desenhadas por código: papel de parede damasco, tapete persa, janelas acesas, prédios da cidade e luz na água"""
import numpy as np,cv2,skia,math
B='/caminho/do/projeto/nv/k49/t/';R=np.random.default_rng(7);C=skia.Color
def tela(w,h,cor): s=skia.Surface(w,h);c=s.getCanvas();c.clear(cor);return s,c
def np_(s): return s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].copy()
def T(cor,w=0,blur=0,a=1.):
    p=skia.Paint(AntiAlias=True,Color=cor)
    if w: p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    p.setAlphaf(a);return p
def folha(c,x,y,l,g,a,p):
    c.save();c.translate(x,y);c.rotate(a);q=skia.Path();q.moveTo(0,0);q.cubicTo(l*.25,-g*1.1,l*.75,-g,l,0);q.cubicTo(l*.75,g*.55,l*.25,g*.6,0,0);c.drawPath(q,p);c.restore()
def espiral(c,x,y,r,s,p,ini=0,v=1.6):
    q=skia.Path();n=60
    for i in range(n+1): t=i/n;a=ini+s*t*v*2*math.pi;k=r*(1-t)**1.1;X,Y=x+k*math.cos(a),y+k*math.sin(a);q.moveTo(X,Y) if i==0 else q.lineTo(X,Y)
    c.drawPath(q,p);c.drawCircle(x,y,r*.13,T(p.getColor()))
def motivo(c,x,y,e,m):
    """ramalhete damasco simétrico"""
    c.save();c.translate(x,y);c.scale(e,e);P=T(m);L=T(m,9)
    for s in(-1,1):
        c.save();c.scale(s,1)
        for a,l,g,yy in((-90,150,44,-60),(-62,150,36,-40),(-34,150,34,-10),(-6,140,30,24),(24,120,26,60),(52,95,22,92)): folha(c,4,yy,l,g,a,P)
        espiral(c,120,-150,52,1,L,math.pi*.9);espiral(c,150,70,46,-1,L,-math.pi*.8);espiral(c,64,190,34,1,L,math.pi)
        q=skia.Path();q.moveTo(0,210);q.cubicTo(90,190,215,110,205,0);q.cubicTo(198,-90,110,-190,30,-262);c.drawPath(q,T(m,11))
        for t in np.linspace(.08,.95,11):
            b=(1-t)**3*np.array([0,210])+3*(1-t)**2*t*np.array([90,190])+3*(1-t)*t*t*np.array([215,110])+t**3*np.array([205,0]);folha(c,b[0],b[1],34,12,-20-t*70,P)
            b=(1-t)**3*np.array([205,0])+3*(1-t)**2*t*np.array([198,-90])+3*(1-t)*t*t*np.array([110,-190])+t**3*np.array([30,-262]);folha(c,b[0],b[1],34,12,-80-t*50,P)
        c.restore()
    folha(c,0,-30,205,52,-90,P);c.drawCircle(0,-10,26,P);folha(c,0,40,140,30,90,P);c.restore()
def damasco():
    n=1024;s,c=tela(n,n,C(0,0,0));m=C(255,255,255)
    for x,y in((n/2,n/2),(0,0),(n,0),(0,n),(n,n)): motivo(c,x,y,1.02,m)
    k=np_(s)[...,0].astype(np.float32)/255;f=np.tile(np.sin(np.arange(n)*2*np.pi/4)*.5+.5,(n,1)).astype(np.float32);nz=cv2.GaussianBlur(R.random((n,n)).astype(np.float32),(0,0),1.)
    d=(.50+.16*f+.35*(nz-.5))[...,None]*(1-k[...,None])*np.float32([1.,1.,1.])+k[...,None]*(np.float32([.62,.86,1.])*(.92+.25*(nz-.5))[...,None]);cv2.imwrite(B+'dam_d.png',np.clip(d*200,0,255).astype(np.uint8))
    r=np.dstack([np.zeros((n,n)),.78-.42*k+.1*(nz-.5),np.ones((n,n))]);cv2.imwrite(B+'dam_r.png',np.clip(r*255,0,255).astype(np.uint8))
    h=cv2.GaussianBlur(k,(0,0),1.6)*2.2+f*.10;gx=cv2.Sobel(h,5,1,0)/4;gy=cv2.Sobel(h,5,0,1)/4;N=np.dstack([np.ones_like(h),gy,-gx]);N/=np.linalg.norm(N,axis=2,keepdims=True);cv2.imwrite(B+'dam_n.png',((N*.5+.5)*255).astype(np.uint8))
def tapete():
    w,h=1536,1536;V,A,O,M,P=C(96,10,20),C(14,26,58),C(196,142,66),C(214,196,160),C(20,10,14);s,c=tela(w,h,V)
    def borda(m,cor): c.drawRect(skia.Rect.MakeLTRB(m,m,w-m,h-m),T(cor))
    borda(0,P);borda(26,O);borda(38,A);borda(196,O);borda(206,M);borda(224,O);borda(232,V)
    for i in range(14):
        t=38+79+(w-76-158)*i/13
        for x,y,a in((t,117,0),(t,h-117,180),(117,t,90),(w-117,t,-90)):
            c.save();c.translate(x,y);c.rotate(a)
            for k in range(8): folha(c,0,0,44,13,k*45,T((O,V)[k%2]))
            c.drawCircle(0,0,13,T(M));c.drawCircle(0,0,6,T(V));[folha(c,s_*52,0,30,10,90*s_,T(M)) for s_ in(-1,1)];c.restore()
    cx=w/2;q=skia.Path()
    for i in range(361): a=math.radians(i);r=(420+46*math.cos(a*12))*(1/(abs(math.cos(a))**1.1+abs(math.sin(a))**1.1))**.9;(q.moveTo if i==0 else q.lineTo)(cx+r*math.cos(a),cx+r*math.sin(a))
    c.drawPath(q,T(A));c.drawPath(q,T(O,9))
    c.save();c.translate(cx,cx)
    for k in range(16): folha(c,0,0,330,52,k*22.5,T((V,O)[k%2],0,0,.95));
    for k in range(16): folha(c,0,0,300,20,k*22.5,T((O,A)[k%2]))
    for k in range(12): folha(c,0,0,150,30,k*30,T(M))
    c.drawCircle(0,0,52,T(V));c.drawCircle(0,0,30,T(O))
    for k in range(24): a=k*math.pi/12;c.drawCircle(370*math.cos(a),370*math.sin(a),10,T(M))
    c.restore()
    for sx in(-1,1):
        for sy in(-1,1):
            c.save();c.translate(cx+sx*420,cx+sy*420);c.scale(sx,sy)
            for k in range(5): folha(c,60,60,190,30,180+k*22.5,T((O,M,A,M,O)[k]))
            espiral(c,-70,60,50,1,T(O,8));espiral(c,60,-70,50,-1,T(O,8));c.restore()
    a=np_(s).astype(np.float32);y=np.arange(h)[:,None];x=np.arange(w)[None];tr=.86+.14*np.sin(x*2*np.pi/6)*np.sin(y*2*np.pi/5);nz=cv2.GaussianBlur(R.random((h,w)).astype(np.float32),(0,0),1.2);a*=(tr*(.80+.45*nz))[...,None];cv2.imwrite(B+'tap_d.jpg',np.clip(a,0,255).astype(np.uint8),[1,95])
def janelas():
    """8 salas acesas vistas de fora, com cortina, abajur e gente em contraluz; a máscara r = onde brilha"""
    n=512;I=[];K=[]
    for i in range(8):
        hu=((255,196,120),(255,170,92),(255,214,150),(170,196,255),(255,150,84),(255,206,136),(255,186,110),(190,150,255))[i];s,c=tela(n,n,C(*[int(q*.62) for q in hu]))
        g=skia.Paint(Shader=skia.GradientShader.MakeRadial(((.3,.7,.5,.62)[i%4]*n,(.42,.3)[i%2]*n),n*.7,[C(*hu),C(*[int(q*.45) for q in hu]),C(*[int(q*.16) for q in hu])]));c.drawRect(skia.Rect.MakeWH(n,n),g)
        c.drawRect(skia.Rect.MakeLTRB(0,n*.82,n,n),T(C(34,20,14)))
        if i%3==0: c.drawRect(skia.Rect.MakeLTRB(n*.58,n*.30,n*.86,n*.84),T(C(48,28,20)));[c.drawRect(skia.Rect.MakeLTRB(n*.60,n*(.33+.12*k),n*.84,n*(.42+.12*k)),T(C(92+16*k,60+8*k,34+5*k))) for k in range(4)]
        if i%3==1: c.drawRect(skia.Rect.MakeLTRB(n*.56,n*.28,n*.82,n*.46),T(C(60,34,26)));c.drawRect(skia.Rect.MakeLTRB(n*.58,n*.30,n*.80,n*.44),T(C(150,96,70)))
        x=(.3,.7,.5,.62)[i%4]*n;q=skia.Path();q.moveTo(x-34,n*.52);q.lineTo(x+34,n*.52);q.lineTo(x+20,n*.42);q.lineTo(x-20,n*.42);q.close();c.drawPath(q,T(C(255,244,214)));c.drawPath(q,T(C(255,226,160),0,26,.9));c.drawLine(x,n*.52,x,n*.82,T(C(40,26,20),6))
        if i in(1,4,6): X=(.62,.36,.3)[(1,4,6).index(i)]*n;p=T(C(16,9,10));c.drawCircle(X,n*.46,25,p);z=skia.Path();z.moveTo(X-48,n);z.cubicTo(X-58,n*.60,X-26,n*.53,X,n*.52);z.cubicTo(X+26,n*.53,X+58,n*.60,X+48,n);z.close();c.drawPath(z,p)
        for lado in(0,1):
            L_=(.20,.13,.30,.10)[(i+lado)%4]*n;cor=((150,40,40),(170,150,120),(60,80,110),(120,100,80))[i%4]
            for k in range(9): x0=L_*k/9;x1=L_*(k+1)/9;x0,x1=(x0,x1) if lado==0 else (n-x1,n-x0);f=.45+.5*(k%2);c.drawRect(skia.Rect.MakeLTRB(x0,0,x1+1,n),T(C(*[int(q*f) for q in cor])))
        if i in(3,7): [c.drawRect(skia.Rect.MakeLTRB(0,y,n,y+7),T(C(40,34,34),0,0,.8)) for y in range(0,int(n*.55),16)]
        a=cv2.GaussianBlur(np_(s),(0,0),1.4);I.append(a);K.append(a.max(2))
    I=np.vstack([np.hstack(I[:4]),np.hstack(I[4:])]);cv2.imwrite(B+'jan_d.jpg',I,[1,94])
def cidade():
    """fachadas da cidade: 4 tipos lado a lado, com janelas; r vermelho = janela acesa"""
    n=1024;D=np.zeros((n,n,3),np.uint8);K=np.zeros((n,n,3),np.uint8)
    for i in range(4):
        m=n//2;par=((74,70,78),(96,82,74),(58,64,80),(88,88,94))[i][::-1];a=np.zeros((m,m,3),np.float32)+np.float32(par);a*=(.86+.28*cv2.resize(R.random((40,40)).astype(np.float32),(m,m),interpolation=cv2.INTER_CUBIC))[...,None];r=np.zeros((m,m,3),np.float32);r[...,1]=190;nx,ny=((8,12),(12,14),(6,16),(16,12))[i];px,py=m/nx,m/ny
        for y in range(ny):
            for x in range(nx):
                x0,x1,y0,y1=[int(q) for q in((x+(.18,.10,.05,.22)[i])*px,(x+(.82,.90,.95,.78)[i])*px,(y+.18)*py,(y+(.80,.74,.86,.82)[i])*py)];u=R.random();ac=u<(.30,.24,.20,.28)[i]
                if ac:
                    cor=np.float32([(110,190,255),(150,214,255),(90,160,250),(230,210,190)][int(R.integers(0,4))])*R.uniform(.55,1.);g=np.linspace(1.,.55,y1-y0)[:,None,None];a[y0:y1,x0:x1]=cor*g;cb=int((x1-x0)*R.uniform(0,.4));a[y0:y1,x0:x0+cb]*=.45;r[y0:y1,x0:x1,2]=255
                else: a[y0:y1,x0:x1]=np.float32((44,34,26))*R.uniform(.6,1.3);r[y0:y1,x0:x1,1]=22
                a[y1:y1+2,x0-1:x1+1]*=1.35;a[y0-1:y0,x0:x1]*=.4
        Y,X=(i//2)*m,(i%2)*m;D[Y:Y+m,X:X+m]=np.clip(a,0,255);K[Y:Y+m,X:X+m]=r
    cv2.imwrite(B+'cid_d.png',D);cv2.imwrite(B+'cid_r.png',K)
def caustica():
    n=1024;P=R.random((70,2))*n;y,x=np.mgrid[0:n,0:n].astype(np.float32);d=np.full((3,n,n),1e9,np.float32);wx=18*np.sin(y*2*np.pi*3/n)+9*np.sin(x*2*np.pi*5/n);wy=18*np.sin(x*2*np.pi*2/n)+9*np.sin(y*2*np.pi*4/n)
    for p in P:
        dx=np.abs(x+wx-p[0]);dx=np.minimum(dx%n,n-dx%n);dy=np.abs(y+wy-p[1]);dy=np.minimum(dy%n,n-dy%n);q=np.sqrt(dx*dx+dy*dy);d[2]=np.minimum(d[2],q);d.sort(axis=0)
    e=.75*np.exp(-(d[1]-d[0])/8)+.45*np.exp(-(d[1]-d[0])/26);e=cv2.GaussianBlur(np.tile(e,(1,1)),(0,0),3.2);a=np.float32([.44,.32,.03])+e[...,None]*np.float32([.55,.62,.42]);cv2.imwrite(B+'cau_d.jpg',np.clip(a*255,0,255).astype(np.uint8),[1,94])
damasco();tapete();janelas();cidade();caustica()
r=[cv2.resize(cv2.imread(B+f),(480,480) if 'jan' not in f else (960,480),interpolation=3) for f in('dam_d.png','tap_d.jpg','cid_d.png','cau_d.jpg','jan_d.jpg')];cv2.imwrite(B+'../y1.jpg',np.vstack([np.hstack(r[:4]),np.hstack([r[4],cv2.resize(cv2.imread(B+'dam_n.png'),(960,480))])]))
