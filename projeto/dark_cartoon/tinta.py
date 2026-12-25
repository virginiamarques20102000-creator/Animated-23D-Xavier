"""tinta.py — motor vetorial do dark cartoon: formas chapadas angulosas, sombra em camadas, contorno claro de luar, brilho e grão"""
import skia,math,numpy as np,random
W,H=1080,1920
def C(h,a=1.): h=h.lstrip('#');return skia.Color(int(h[:2],16),int(h[2:4],16),int(h[4:6],16),int(255*a))
def mistura(a,b,k): a,b=[[int(x.lstrip('#')[i:i+2],16) for i in(0,2,4)] for x in(a,b)];return '#%02x%02x%02x'%tuple(round(u*(1-k)+v*k) for u,v in zip(a,b))
def tin(cor=None,esp=0,canto=0,blur=0,a=1.,mode=None,ponta=True):
    p=skia.Paint(AntiAlias=True,Color=C(cor,a) if cor else skia.ColorBLACK)
    if esp: p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(esp);p.setStrokeJoin(skia.Paint.kRound_Join);p.setStrokeCap(skia.Paint.kRound_Cap if ponta else skia.Paint.kButt_Cap)
    if canto: p.setPathEffect(skia.CornerPathEffect.Make(canto))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if mode: p.setBlendMode(mode)
    return p
def pol(P,fecha=True): q=skia.Path();q.moveTo(*map(float,P[0]));[q.lineTo(*map(float,p)) for p in P[1:]];fecha and q.close();return q
def cur(P,fecha=True):
    """curva orgânica passando pelos pontos"""
    P=[np.array(p,float) for p in P];n=len(P);q=skia.Path();q.moveTo(*P[0]);g=lambda i:P[i%n] if fecha else P[min(max(i,0),n-1)]
    for i in range(n if fecha else n-1): a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);u=b+(c-a)/6;v=c-(d-b)/6;q.cubicTo(*u,*v,*c)
    if fecha: q.close()
    return q
def oval(x,y,a,b): q=skia.Path();q.addOval(skia.Rect.MakeLTRB(x-a,y-b,x+a,y+b));return q
def forma(c,p,cor,som=(),borda=None,esp=4,canto=9):
    """forma chapada + camadas de sombra recortadas dentro dela + traço fino escuro"""
    if canto: q=skia.Path();tin(canto=canto).getFillPath(p,q) if hasattr(skia.Paint,'getFillPath') else None;p=q if not q.isEmpty() else p
    c.drawPath(p,tin(cor))
    if som:
        c.save();c.clipPath(p,skia.ClipOp.kIntersect,True)
        for s in som: c.drawPath(s[0],tin(s[1],canto=s[2] if len(s)>2 else 8,a=s[3] if len(s)>3 else 1.))
        c.restore()
    if borda: c.drawPath(p,tin(borda,esp))
def traco(c,P,cor,e=6,reta=False):
    """linha orgânica que afina nas pontas"""
    P=[np.array(p,float) for p in P];n=max(6,len(P)*6);m=skia.PathMeasure(pol(P,False) if reta else cur(P,False),False);L=m.getLength();a=[];b=[]
    for i in range(n+1):
        r=m.getPosTan(L*i/n);u,v=(r if not isinstance(r[0],bool) else r[1:]);w=e/2*math.sin(math.pi*min(1,max(0,.06+.94*i/n)))**.7;a.append((u.x()-v.y()*w,u.y()+v.x()*w));b.append((u.x()+v.y()*w,u.y()-v.x()*w))
    c.drawPath(pol(a+b[::-1]),tin(cor))
def tubo(P,w):
    """membro/dedo: tira com largura variável ao longo dos pontos"""
    P=np.array(P,float);d=np.gradient(P,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None];n=np.stack([-d[:,1],d[:,0]],1);w=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(w)),w)[:,None]/2;return [tuple(x) for x in np.vstack([P+n*w,(P-n*w)[::-1]])]
L=dict(luar='#a9c4ff',lado=(3,-3),luz=[],esc=0.,e=3.2)      # luz da cena sobre os personagens
def fecha(c):
    for x,y,r,cor,a in L['luz']: rad(c,x,y,r,cor,a,skia.BlendMode.kSrcATop)
    if L['esc']>0: c.drawPaint(tin('#07050f',a=L['esc'],mode=skia.BlendMode.kSrcATop))
    c.restore()
def grupo(c,luar=None,e=None,lado=None,quad=None):
    """abre camada com contorno claro em volta da silhueta"""
    luar=luar or L['luar'];lado=lado or L['lado'];e=e or L['e'];F=skia.ImageFilters;cf=skia.ColorFilters.Blend(C(luar),skia.BlendMode.kSrcIn);d=F.Dilate(e,e,None);r=F.ColorFilter(cf,F.Offset(lado[0],lado[1],d));p=skia.Paint();p.setImageFilter(F.Merge([r,None]));c.saveLayer(quad,p)
def brilho(c,p,cor,r,a=1.): c.drawPath(p,tin(cor,blur=r,a=a,mode=skia.BlendMode.kPlus))
def rad(c,x,y,r,cor,a=1.,mode=skia.BlendMode.kPlus,ex=1.):
    p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((0,0),r,[C(cor,a),C(cor,a*.35),C(cor,0)],[0,.4,1]));p.setBlendMode(mode);c.save();c.translate(x,y);c.scale(1,ex);c.drawRect(skia.Rect.MakeLTRB(-r,-r,r,r),p);c.restore()
_n=np.random.default_rng(5);_g=_n.normal(0,1,(H//2,W//2));_g=np.clip(128+_g*15,0,255).astype(np.uint8);_G=np.dstack([_g]*3+[np.full_like(_g,255)]);GRAO=skia.Image.fromarray(_G.copy(order='C'),skia.kRGBA_8888_ColorType)
def grao(c,k,a=.30): p=skia.Paint();p.setBlendMode(skia.BlendMode.kSoftLight);p.setAlphaf(a);dx=-(k*37%90);dy=-(k*53%90);c.drawImageRect(GRAO,skia.Rect.MakeXYWH(dx,dy,W+100,H+178),skia.SamplingOptions(skia.FilterMode.kLinear),p)
def sm(a,b,t): u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def noi(t,s): return math.sin(t*1.7+s)*.5+math.sin(t*2.9+s*2.3)*.3+math.sin(t*.8+s*4.1)*.4
