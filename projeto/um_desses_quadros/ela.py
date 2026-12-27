"""ela.py — a sexta 'pessoa': busto real deformado, cabelo em fios, dentes, olhos e mãos longas"""
from cena3d import *
b_=gltf('marble_bust_01')[0];V0=b_[1].astype(np.float64).copy();P0=V0[...,:3]
hd=P0[...,1]>.31;ax=P0[hd][:,[0,2]].mean(0);q=P0[(P0[...,1]>.345)&(P0[...,1]<.366)];i=np.argmax(np.hypot(*(q[:,[0,2]]-ax).T)*(q[:,2]<ax[1]));nz_=q[i]
an=math.degrees(math.atan2(-(nz_[0]-ax[0]),-(nz_[2]-ax[1])));Vb=roda(V0,-an,1.,(0,0,0)).astype(np.float64);P0=Vb[...,:3];h=P0[...,1]>.31;ax=P0[h].reshape(-1,3).mean(0);P0[...,0]-=ax[0];P0[...,2]-=ax[2]
q=P0[(P0[...,1]>.345)&(P0[...,1]<.366)];NZ=q[np.argmin(q[:,2])];P0[...,0]-=NZ[0]
if __name__=='__main__': print('nariz',NZ,'ang',an)
OY,OX,BY=.4035,.0318,.3255   # olhos e boca (medidos no busto)
sg=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def _pele():
    """pinta a textura no espaço do rosto: órbita roxa, boca escura, veias, raiz do cabelo"""
    im=cv2.imread(B+b_[2]).astype(np.float32)/255;S=im.shape[0];pm=np.zeros((S,S,3),np.float32);ok=np.zeros((S,S),np.uint8);t=(Vb[...,6:8]%1.0)*S
    for a,p in zip(t,P0):
        x0,y0=np.floor(a.min(0)-1).astype(int);x1,y1=np.ceil(a.max(0)+1).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,S-1),min(y1,S-1)
        if x1<=x0 or y1<=y0 or x1-x0>200: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
        if abs(d)<1e-9: continue
        u=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d;v=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d;w=1-u-v;m=(u>-.06)&(v>-.06)&(w>-.06);pm[y0:y1+1,x0:x1+1][m]=(u[...,None]*p[0]+v[...,None]*p[1]+w[...,None]*p[2])[m];ok[y0:y1+1,x0:x1+1][m]=1
    x,y,z=pm[...,0],pm[...,1],pm[...,2];l=im.mean(2,keepdims=True);l=l/l[ok>0].mean();c=np.array([.50,.56,.60],np.float32)*l**2.1;r=np.random.default_rng(3)
    n=sum(a*cv2.resize(r.random((k,k)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC) for k,a in((12,.5),(30,.3),(80,.2)));f=sg(.02,-.03,z)
    for s in(-1,1): e=np.exp(-(((x-s*OX)/.026)**2+((y-OY+.003)/.021)**2));c=c*(1-.93*np.clip(e*1.75,0,1)[...,None]*f[...,None]*np.array([.80,.96,.88],np.float32))
    e=np.exp(-((x/.034)**2+((y-BY)/.013)**2))*f;c=c*(1-.93*np.clip(e*1.3,0,1)[...,None]*np.array([.97,.99,.86],np.float32))
    ch=np.exp(-(((np.abs(x)-.040)/.013)**2+((y-.345)/.026)**2))*f;c=c*(1-.55*ch[...,None])
    ve=np.exp(-((np.mod(n*7+x*30,1)-.5)/.055)**2)*sg(.40,.62,n);c=c*(1-.50*ve[...,None]*np.array([.45,.75,1.],np.float32));c=c*(1-.35*sg(.52,.70,n)[...,None]*np.array([.8,.8,.3],np.float32))
    # escorrido escuro dos olhos
    for s in(-1,1): dx=x-s*OX-.004*np.sin(y*260+s);c=c*(1-.85*(np.exp(-(dx/.0030)**2)*(y<OY)*(y>.27)*f*sg(.27,.34,y))[...,None])
    cb=np.maximum(sg(.462,.478,y+.30*np.abs(x)),sg(.0,.03,z)*(y>.30));c=c*(.30+.70*sg(.20,.28,y))[...,None];c=c*(1-cb[...,None])+np.array([.012,.012,.014],np.float32)*cb[...,None];cv2.imwrite(B+'k30/t/ela_d.png',np.clip(c**.95*255,0,255).astype(np.uint8))
if not os.path.exists(B+'k30/t/ela_d.png'): _pele()
PEL=mat('ela','k30/t/ela_d.png',b_[3],None,c=(1.,1.,1.),ru=.42,re=.5,nf=1.1,tipo=4);MAO_=mat('elamao','k30/t/reb_mao.png' if os.path.exists(B+'k30/t/reb_mao.png') else 'ph/marble_bust_01/textures/marble_bust_01_diff_1k.jpg',b_[3],c=(.24,.27,.28),ru=.45,re=.4,tipo=4);PRE=mat('preto',c=(.006,.003,.004),ru=.35,re=.6);CAB=mat('cabelo',c=(.012,.011,.013),ru=.38,re=.8);DEN=mat('dente',c=(.27,.21,.11),ru=.22,re=.7);OLH=mat('olho',c=(.30,.29,.23),ru=.12,re=.8);IRI=mat('iris',c=(.055,.06,.055),ru=.10,re=1.);PUP=mat('pupila',c=(.004,.004,.004),ru=.08,re=1.);UNH=mat('unha',c=(.05,.035,.025),ru=.25,re=.8);TRA=mat('trapo','ph/tx/decrepit_wallpaper_d.jpg','ph/tx/quatrefoil_jacquard_fabric_n.jpg',c=(.10,.10,.11),ru=.95)
ES=1.34
cY=P0[...,1].mean(1);cZ=P0[...,2].mean(1);cX=np.abs(P0[...,0].mean(1));KEEP=(cY>.10);Vb=Vb[KEEP];P0=Vb[...,:3].copy()
_f=sg(.03,-.035,P0[...,2]);_low=sg(BY+.0035,BY-.0035,P0[...,1])*_f*sg(.235,.262,P0[...,1]);_cx=P0[...,0].mean(1);_cy=P0[...,1].mean(1);_cz=P0[...,2].mean(1)
_boca=(_f.mean(1)>.6)&(np.abs(_cx)<.027)&(np.abs(_cy-BY)<.0052);_viz=np.exp(-((P0[...,0]/.027)**4+((P0[...,1]-BY)/.010)**4))*_f
_or=sum(np.exp(-(((P0[...,0]-s*OX)/.0175)**2+((P0[...,1]-OY)/.0125)**2)**1.6) for s in(-1,1))*_f
_ch=np.exp(-(((np.abs(P0[...,0])-.043)/.015)**2+((P0[...,1]-.345)/.028)**2))*_f
def esfera(n=12):
    P=[(-math.cos(math.pi*i/n),max(1e-4,math.sin(math.pi*i/n))) for i in range(n+1)];v=lat(P,16);v[...,3:6]=v[...,:3]/np.linalg.norm(v[...,:3],axis=-1,keepdims=True);return v
ESF=esfera()
def tubo3(P,r,m,n=7,uvk=3.):
    P=np.array(P,float);r=np.array(r,float);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;u=np.cross(d,[.3,.2,.93]);u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9;w=np.cross(d,u);a=np.linspace(0,2*np.pi,n+1);N=u[:,None]*np.cos(a)[None,:,None]+w[:,None]*np.sin(a)[None,:,None];Q=P[:,None]+N*r[:,None,None];t=np.concatenate([Q,N,np.stack([np.broadcast_to(a/6.28,Q.shape[:2])*.3,np.broadcast_to(np.arange(len(P))[:,None]/len(P)*.3,Q.shape[:2])],-1)],-1);a,b,c,e=t[:-1,:-1],t[:-1,1:],t[1:,1:],t[1:,:-1];return np.stack([np.stack([a,b,c],2),np.stack([a,c,e],2)],2).reshape(-1,3,8).astype(np.float32),m
def suave(P,n):
    P=np.array(P,float);k=np.linspace(0,len(P)-1,n);i=np.minimum(k.astype(int),len(P)-2);f=(k-i)[:,None];g=lambda j:P[np.clip(j,0,len(P)-1)];a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);return .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
_r=np.random.default_rng(11);FIO=[]
for i in range(330):
    a=_r.uniform(-1.05,1.05)*math.pi;el=_r.uniform(.15,1.2);fr=abs(a)<.75;R_=.074
    if fr and _r.random()<.93: a=math.copysign(_r.uniform(.78,1.25),a)
    FIO.append((a,el,_r.uniform(.30,.62) if abs(a)>.7 else _r.uniform(.12,.42),_r.uniform(.0011,.0030),_r.uniform(0,6.28),_r.uniform(.8,1.25)))
def cabelo(T,mov=0.,vento=0.):
    R=[]
    for a,el,l,w,s,k in FIO:
        x,z=math.sin(a),-math.cos(a);c=math.cos(el);r=np.array([.071*c*x,.447+.071*math.sin(el),.082*c*z+.012]);u=np.array([.080*x*k,.43,.094*z*k+.012]);d=np.array([.092*x*k+.010*math.sin(s),.37,.100*z*k+.010]);e=d+[.02*x+.012*math.sin(s*3+T*1.1)+mov*.10*math.sin(s+T*7),-l*.5,.012*z+vento*.05];g=e+[.016*math.sin(s*2+T*.9)+mov*.16*math.sin(s+T*7-.6),-l*.5,.010*math.cos(s)+vento*.10]
        R.append(tubo3(suave([r,u,d,e,g],9),np.array([1,1.1,1,.95,.9,.8,.62,.4,.08])*w*1.35,CAB,4)[0])
    return np.concatenate(R),CAB
def mao3(p,di,cima,ab=1.,s=1,esc=1.,T=0.,gar=0.):
    """mão longa: p=pulso, di=direção dos dedos, cima=dorso; gar 0..1 fecha em garra"""
    p,di,cima=[np.array(x,float) for x in(p,di,cima)];di/=np.linalg.norm(di);la=np.cross(cima,di);la/=np.linalg.norm(la);cima=np.cross(di,la);R=[];Q=lambda a,b,c:p+(di*a+la*b*s+cima*c)*esc
    R.append(tubo3([Q(-.02,0,0),Q(.02,0,.002),Q(.055,.003,.004),Q(.088,.004,.002),Q(.10,.004,0)],np.array([.020,.024,.033,.034,.012])*esc,MAO_,9))
    for i,(o,l) in enumerate(((-.030,.92),(-.010,1.08),(.011,1.02),(.031,.80))):
        sp=o*(1+.9*ab);g=gar+.10*math.sin(T*5+i*1.3);a=[Q(.045,o*.7,.010),Q(.092,o,.012)];an_=.15+.35*g;x,y=.092,.012;L_=[.052*l,.040*l,.034*l]
        for j,k in enumerate(L_): x+=k*math.cos(an_);y-=k*math.sin(an_);a.append(Q(x,o+(sp-o)*(j+1)/3*1.6,y));an_+=.25+.85*g
        R.append(tubo3(suave(a,13),np.array([.0085,.0095,.0100,.0105,.0082,.0076,.0092,.0074,.0066,.0080,.0062,.0052,.0030])*esc,MAO_,7));q=np.array(a);d=q[-1]-q[-2];d/=np.linalg.norm(d);R.append(tubo3([q[-1]-d*.010*esc+cima*.003*esc,q[-1]+d*.008*esc,q[-1]+d*.026*esc-cima*.004*esc],np.array([.0050,.0044,.0004])*esc,UNH,5))
    R.append(tubo3(suave([Q(.01,-.022,0),Q(.045,-.046,-.004),Q(.075,-.060,-.012-.02*gar),Q(.105,-.062,-.022-.03*gar)],9),np.array([.013,.014,.0115,.0095,.0092,.0098,.0080,.0066,.0030])*esc,MAO_,7));return R
def ela(T,pos,yaw=0.,boca=0.,olho=(0.,0.),pit=0.,rol=0.,abre=1.,mov=0.,esc=ES,maos=None,pupi=1.,sorri=0.):
    """pos = ponto entre os olhos no mundo; yaw 0 = virada para -z; maos=[(pulso,direção,dorso,lado,gar)] no mundo"""
    j=boca;P=P0.copy();P[...,1]-=_low*.058*j;P[...,2]+=_low*.012*j;P[...,2]+=_viz*.020*j;P[...,2]+=_or*.021;P[...,2]+=_ch*(.007+.006*j);P[...,0]*=1-.10*sg(.375,.30,P0[...,1])*sg(.255,.285,P0[...,1]);P[...,0]+=np.sign(P0[...,0])*_viz*.010*sorri;P[...,1]+=(np.abs(P0[...,0])/.027)**2*_viz*.012*sorri
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n0=np.cross(P0[:,1]-P0[:,0],P0[:,2]-P0[:,0]);v=Vb.copy();v[...,:3]=P;dn=(n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)-n0/(np.linalg.norm(n0,axis=1,keepdims=True)+1e-12))*np.sign((n0*Vb[:,0,3:6]).sum(1))[:,None];v[...,3:6]+=dn[:,None]*.8;v[...,3:6]/=np.linalg.norm(v[...,3:6],axis=-1,keepdims=True);v=v.astype(np.float32);bo=_boca if j>.02 else _boca&False;R=[(v[~bo],PEL)]
    if bo.any(): R.append((v[bo],PRE))
    fz=NZ[2]
    if j>.05:   # garganta e dentes
        yc=BY-.029*j;e=roda(ESF,0,(.027,.034*j+.004,.022),(0,yc,fz+.043));R.append((e,PRE))
        for lin in(0,1):
            for i in range(9 if lin==0 else 8):
                u=(i-(4 if lin==0 else 3.5))/4.4;x=.0225*u;z=fz+.0165+.013*u*u;l=(.0125+.006*((i*7)%3)/2+(.007 if i in(2,6) else 0))*min(1,j*1.6)*(.55+.75*abs(math.sin(i*2.7+lin*1.9)));y0=BY+.0035 if lin==0 else BY-.058*j-.001;s=-1 if lin==0 else 1;R.append(tubo3([(x,y0,z),(x+.0008*math.sin(i*5),y0+s*l*.55,z-.0008),(x+.0014*math.sin(i*3),y0+s*l,z+.001)],[.0027,.0021,.0004],DEN,6))
    for s in(-1,1):   # olhos leitosos, pupila mínima
        c=np.array([s*OX,OY-.0005,fz+.0525]);R.append((roda(ESF,0,(.0150,.0150*(.25+.75*abre),.0135),c),OLH))
        for m,ra,d in((IRI,.0066,.0002),(PUP,.0024*pupi,.0007)):
            f=np.array([olho[0]*.45,olho[1]*.45,-1.]);f/=np.linalg.norm(f);u=np.cross(f,[0,1,0]);u/=np.linalg.norm(u);w=np.cross(u,f);a=np.linspace(0,2*np.pi,15);o=c+f*(.0135*.965+d)
            t=[]
            for k in range(14):
                for q_,rr in((o+f*.0004,0),(o+(u*math.cos(a[k])+w*math.sin(a[k]))*ra-f*ra*ra/.0264,ra),(o+(u*math.cos(a[k+1])+w*math.sin(a[k+1]))*ra-f*ra*ra/.0264,ra)): t.append([*q_,*f,0,0])
            if abre>.4: R.append((np.array(t,np.float32).reshape(-1,3,8),m))
    R.append(cabelo(T,mov))
    # vestido velho
    yy=np.linspace(0,1,12);R.append(lat_ov(yy))
    piv=np.array([0,OY,fz+.05]);A=[]
    for v,m in R: w=v.copy();w[...,:3]-=piv.astype(np.float32);A.append((roda(w,yaw,esc,pos,pit,rol),m))
    for x in maos or (): A+=x
    return A
def lat_ov(yy):
    v=lat([(.225-.60*t,.055+.075*sm3(min(1,t*5))+.05*t) for t in yy],22);v[...,0]*=1.32;v[...,2]=v[...,2]*.75+.02;a=np.arctan2(v[...,2],v[...,0]);v[...,:3]*=(1+.03*np.sin(a*9))[...,None]*[1,0,1]+np.array([0,1,0]);v[...,6]=a/6.28*2;v[...,7]=v[...,1]*2;return v.astype(np.float32),TRA
sm3=lambda x:x*x*(3-2*x)
