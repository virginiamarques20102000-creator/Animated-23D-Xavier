"""corpo.py — corpo inteiro movido por captura real (CMU): juntas em 3D, projetadas pela câmera da cena; pés presos ao piso, sombra lançada pela lâmpada"""
from base import *
from base import _r,_t,_P
import elenco
from motor import _tin
_c={}
IX='Hips LeftUpLeg LeftLeg LeftFoot LeftToeBase LeftToeBase_fim RightUpLeg RightLeg RightFoot RightToeBase RightToeBase_fim Spine1 Neck1 Head LeftArm LeftForeArm LeftHand RightArm RightForeArm RightHand Head_fim LeftHandIndex1 RightHandIndex1'.split()
HP,LU,LL,LF,LT,LE,RU,RL,RF,RT,RE_,SP,NK,HD,LA,LFA,LH,RA,RFA,RH,HE,LI,RI=range(23)
PERNA=665.;BR=(262.,236.)
def clipe(arq,a,n):
    """trecho alinhado: anda para +z local; pernas na escala do boneco, tronco e braços com o tamanho dele e o ângulo da pessoa filmada"""
    ch=(arq,a,n)
    if ch in _c: return _c[ch]
    d=np.load(B+f'cmu/{arq}.npz');nm=list(d['nm']);P=d['P'][a:a+n][:,[nm.index(x) for x in IX]].astype(float);k=np.array([1,4,6,4,1])/16.;Pp=np.pad(P,((2,2),(0,0),(0,0)),'edge');P=sum(k[i]*Pp[i:i+len(P)] for i in range(5))
    e=PERNA/np.linalg.norm(P[0,LU]-P[0,LL])*np.linalg.norm(P[0,LU]-P[0,LL])/(np.linalg.norm(P[0,LU]-P[0,LL])+np.linalg.norm(P[0,LL]-P[0,LF]));P*=e
    v=P[-1,HP]-P[0,HP];v[1]=0
    if np.linalg.norm(v)<300: s=(P[:,LU]-P[:,RU]).mean(0);v=np.array([-s[2],0,s[0]])*-1.;v=np.cross(s,[0,1,0])
    v/=np.linalg.norm(v);X=np.array([v[2],0,-v[0]]);o=P[0,HP]*[1,0,1];P=P-o;P=np.stack([P@X,-P[...,1],P@v],-1)   # x lado, y para baixo, z frente
    ch_=np.minimum.reduce([-P[:,j,1] for j in(LF,LT,LE,RF,RT,RE_)]);P[...,1]+=np.percentile(ch_,8)+16
    Q_=P.copy();H_0=(P[:,LU]+P[:,RU])/2;u=lambda a,b:(P[:,b]-P[:,a])/np.linalg.norm(P[:,b]-P[:,a],axis=1,keepdims=True)
    hx=u(RU,LU);Q_[:,LU]=H_0+hx*86;Q_[:,RU]=H_0-hx*86;Q_[:,HP]=H_0
    for a_,b_,c_ in((LU,LL,LF),(RU,RL,RF)): Q_[:,b_]=Q_[:,a_]*.35+P[:,b_]*.65+(Q_[:,a_]*.65-P[:,a_]*.65)*.5+ (P[:,a_]-Q_[:,a_])*.35
    ts=H_0-P[:,NK];tr=-(ts/np.linalg.norm(ts,axis=1,keepdims=True));Q_[:,SP]=H_0+tr*215;Q_[:,NK]=H_0+tr*500;sx=u(RA,LA)
    for A_,F,H,s in((LA,LFA,LH,1),(RA,RFA,RH,-1)): Q_[:,A_]=Q_[:,NK]+tr*-92+sx*s*196;Q_[:,F]=Q_[:,A_]+u(A_,F)*BR[0];Q_[:,H]=Q_[:,F]+u(F,H)*BR[1]
    Q_[:,LI]=Q_[:,LH]+u(LH,LI)*96;Q_[:,RI]=Q_[:,RH]+u(RH,RI)*96;hd=u(NK,HE);hd=hd*.45+np.array([0,-1,0])*.55;hd/=np.linalg.norm(hd,axis=1,keepdims=True);Q_[:,HD]=Q_[:,NK]+hd*205;_c[ch]=(Q_,hx,sx);return _c[ch]
def tubos(P,w,n=15):
    k=cat(P,n);r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(w)),w);return k,pol(tubo(k,list(r*1.75)))
def _une0(*p):
    o=skia.OpBuilder();[o.add(x,skia.PathOp.kUnion_PathOp) for x in p];return o.resolve()
def une(*p):
    """união sem furos: soma uma forma por vez, já simplificada"""
    def limpa(x):
        x=skia.Path(x);x.setFillType(skia.PathFillType.kWinding)
        try: return skia.Simplify(x) or x
        except Exception: return x
    r=limpa(p[0])
    for x in p[1:]:
        try: r=skia.Op(r,limpa(x),skia.PathOp.kUnion_PathOp) or r
        except RuntimeError: r=skia.Path(r);r.setFillType(skia.PathFillType.kWinding);r.addPath(x)
    return r
from scipy.interpolate import PchipInterpolator as _Pc
BRACO=np.array([(0,44,40),(.16,61,48),(.42,57,50),(.78,47,45),(1.,49,43),(1.24,50,45),(1.6,40,37),(1.88,31,30),(2.,35,34)],float)
PERNA_=np.array([(0,86,78),(.28,90,76),(.68,71,63),(1.,61,57),(1.28,66,58),(1.66,50,47),(1.92,47,46),(2.,53,52)],float)
def anat(J,W,g,fora,r=.40,k=1.):
    """membro de gente: músculo e articulação no contorno, dobra macia; g=escala em cada junta, fora=lado externo (-1/1 na tela)"""
    a,b,c=[np.array(p,float) for p in J];la,lb=max(1.,np.linalg.norm(b-a)),max(1.,np.linalg.norm(c-b));ua,uc=(b-a)/la,(c-b)/lb;e=r*min(la,lb);P=[];U=[]
    for x in np.linspace(0,1-e/la,12): P.append(a+ua*la*x);U.append(x)
    for x in np.linspace(0,1,11)[1:-1]: P.append((1-x)**2*(b-ua*e)+2*x*(1-x)*b+x*x*(b+uc*e));U.append(1-e/la+(e/la+e/lb)*x)
    for x in np.linspace(e/lb,1,14): P.append(b+uc*lb*x);U.append(1+x)
    P=np.array(P);U=np.array(U);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;n=np.stack([-d[:,1],d[:,0]],1);G_=np.interp(U,[0,1,2],g)*k;we=_Pc(W[:,0],W[:,1])(U)*G_;wi=_Pc(W[:,0],W[:,2])(U)*G_
    L_,R_=(we,wi) if fora<0 else (wi,we);E_=P+n*L_[:,None];D_=P-n*R_[:,None]
    m=[(P[0]-d[0]*g[0]*20*k)];p=limpa(pol([tuple(x) for x in np.vstack([m,E_,D_[::-1]])]))
    if float(-ua@uc)>.05:   # braço bem dobrado: cotovelo arredondado, sem quina
        W0=np.interp(np.linspace(0,1,81),np.linspace(0,1,len(P)),(L_+R_)/2);Pd=np.stack([np.interp(np.linspace(0,1,81),np.linspace(0,1,len(P)),P[:,j]) for j in(0,1)],1);i0,i1=[int(np.argmin(abs(np.interp(np.linspace(0,1,81),np.linspace(0,1,len(U)),U)-x))) for x in(.62,1.40)]
        a_,b_=int(np.argmin(abs(U-.66))),int(np.argmin(abs(U-1.36)));sg=lambda i,j,m_:limpa(pol([tuple(x) for x in np.vstack([m_,E_[i:j],D_[i:j][::-1]])]));p=une(sg(0,a_+1,m),sg(b_,len(P),np.zeros((0,2))))
        for i in range(i0-1,i1+2):
            v_=Pd[min(i+1,80)]-Pd[i-1];h=math.atan2(v_[1],v_[0]);ov=oval(Pd[i][0],Pd[i][1],W0[i]*1.0,W0[i]*1.0);p=une(p,ov)
    dir_=np.where((n[:,0]>0)[:,None],E_,D_);cen=P*.62+dir_*.38;som=pol([tuple(x) for x in np.vstack([cen,(P+(dir_-P)*1.6)[::-1]])]);return P,U,d,n,(L_+R_)/2,p,som
def limpa(x):
    x=skia.Path(x);x.setFillType(skia.PathFillType.kWinding)
    try: return skia.Simplify(x) or x
    except Exception: return x
def dedo_(P,w):
    k=cat(P,9);return [pol(tubo(k,w)),oval(k[-1][0],k[-1][1],w[-1]*.5,w[-1]*.52),oval(k[0][0],k[0][1],w[0]*.5,w[0]*.5)]
def mao(c,w,d,e,A,S,lado,aperta=0.,abre=0.):
    if abre<=0: return mao0(c,w,d,e,A,S,lado,aperta)
    c.save();c.translate(*w);c.rotate(math.degrees(math.atan2(d[1],d[0]))-90);c.scale(e*lado,e);F=[]
    for x,y,g,l in((-29,62,-13,56),(-10,70,-4,70),(11,69,5,66),(30,58,15,50)):
        a=math.radians(g*abre);u=np.array([math.sin(a),math.cos(a)]);q=np.array([u[1],-u[0]])*(3 if x<0 else -3);o=np.array([x,y-22.]);F+=dedo_([o,o+u*(l*.55+22)+q,o+u*(l+22)],[25,23,22,17])
    a=1.*abre;F+=dedo_([(-20,14),(-42-6*a,38),(-54-16*a,62),(-58-22*a,86)],[34,30,25,18])
    P_=cur([(-23,-20),(23,-20),(30,8),(41,40),(42,66),(28,76),(0,80),(-26,74),(-39,56),(-36,26)]);T_=une(P_,*F);forma(c,T_,A,[(cur([(14,-24),(70,-24),(74,150),(34,150),(30,70),(20,30)]),S)],1,3,0)
    if not M.aux: m=mistura(S,A,.25);traco(c,[(-30,34),(-8,46),(22,36)],m,4);traco(c,[(-14,8),(0,28),(-6,54)],m,4);[traco(c,[(x,62),(x*1.02,72)],m,4) for x in(-19,1,20)]
    c.restore()
def mao0(c,w,d,e,A,S,lado,aperta=0.):
    """mão relaxada vista de lado: dorso, dedos juntos meio dobrados, polegar por dentro"""
    c.save();c.translate(*w);c.rotate(math.degrees(math.atan2(d[1],d[0]))-90);c.scale(e*lado,e);f=1-.42*aperta;F=[]
    for x,l,z in((-15,104,-4),(0,112,-3),(15,107,1),(28,94,6)): F+=dedo_([(x,46),(x+z,46+(l-46)*.6*f),(x+z*.4-6*aperta,46+(l-46)*f)],[23,22,20,16])
    T_=une(cur([(-22,-20),(22,-20),(29,8),(37,36),(38,58),(20,70),(-14,70),(-27,54),(-28,22)]),*F);forma(c,T_,A,[(cur([(10,-24),(64,-24),(64,130),(16,130),(24,60)]),S)],1,3,0)
    q=dedo_([(-16,14),(-33,38),(-34,62),(-26,82)],[30,26,22,16]);forma(c,une(*q),A,(),1,3,0);c.drawPath(oval(-15,20,13,20),_tin(A)) if not M.aux else None
    if not M.aux: [traco(c,[(x,66),(x*1.02+1,66+(26)*f),(x*.9+1,66+40*f)],mistura(S,'#1d0e14',.5),3.6) for x in(-8,8,22)]
    c.restore()
def sapato(c,J,F,g,frente):
    """solado e couro a partir do calcanhar, do peito do pé e da ponta, já em perspectiva"""
    a,b,p=J;h=a+np.array([0,.0]);ov=lambda q,r,ry:oval(q[0],q[1]-ry*.55,r,ry);s=une(ov(h+[0,14*g],46*g,34*g),ov(b,54*g,30*g),ov(p,43*g,24*g),pol([(h[0]-46*g,h[1]),(h[0]+46*g,h[1]),(b[0]+54*g,b[1]-14*g),(p[0]+43*g,p[1]-12*g),(p[0]-43*g,p[1]-12*g),(b[0]-54*g,b[1]-14*g)]))
    q=skia.Path(s);q.offset(0,9*g);forma(c,une(q,s),'#0c0809',(),1,3,3);forma(c,s,'#553428',[(cur([(p[0]+8*g,h[1]-90*g),(p[0]+110*g,h[1]-90*g),(p[0]+110*g,p[1]+50*g),(p[0]+20*g,p[1]+50*g)]),'#1c1010')],None,1,3)
    if frente and not M.aux: c.drawPath(oval(p[0]-14*g,p[1]-22*g,15*g,5*g),tin('#d8c0a8',a=.7))
class Ator:
    def __init__(s,q,arq,a,n,x,z,gira=0.,k=8,vira=False):
        s.vira=vira;s.abre=[0,0];s.obj=[None,None];s.cg=.93;s.gc=0.
        s.q=q;s.C,s.hx,s.sx=clipe(arq,a,n);s.n=n;s.x,s.z=x,z;s.k=k;g=math.radians(gira)+(0 if vira else math.pi);s.R=np.array([[math.cos(g),0,math.sin(g)],[0,1,0],[-math.sin(g),0,math.cos(g)]])
    def pose(s,t,vaivem=0.):
        if vaivem: t=vaivem*(.5-.5*math.cos(t*math.pi/vaivem))
        f=min(s.n-1.001,max(0,t*60));i=int(f);u=f-i;m=lambda A:A[i]*(1-u)+A[i+1]*u;P=m(s.C)@s.R.T;s.P=P+[s.x,0,s.z];s.H=m(s.hx)@s.R.T;s.S=m(s.sx)@s.R.T;return s
    def fixa(s,x,y,z,mov=.6):
        """closes: cabeça no lugar do enquadramento, guardando parte do balanço real do corpo"""
        m=(s.C[:,HD]@s.R.T).mean(0)+[s.x,0,s.z];a=np.array([x,y,z])-m;d=s.P[HD]-m;s.P=s.P+a-d*(1-mov);return s
    def achata(s,k):
        """closes: braço que vem para a câmera não estica"""
        r=s.q.cam.R[2]
        for O,J in((LA,(LFA,LH,LI)),(RA,(RFA,RH,RI))):
            for j in J: d=(s.P[j]-s.P[O])@r;s.P[j]=s.P[j]-r*d*(1-k)
        return s
    def treme(s,t,q):
        if q>0: s.P=s.P+np.array([[q*3.2*math.sin(t*43+j*.02),q*2.2*math.sin(t*37+j*.02),0] for j in range(len(s.P))])
        return s
    def alcanca(s,lado,p,w=1.,cot=(.55,.9,-.1)):
        """leva a mão (lado -1 esquerda da tela, 1 direita) até o ponto p do mundo; cotovelo para fora e para baixo"""
        L1=1 if s.vira else -1;O,F,H_i,I=(LA,LFA,LH,LI) if L1==lado else (RA,RFA,RH,RI);o=s.P[O];p=s.P[H_i]*(1-w)+np.array(p,float)*w;v=p-o;l=np.linalg.norm(v);lm=sum(BR)*.985
        if l>lm: v=v*lm/l;l=lm
        l=max(l,60.);u=v/max(np.linalg.norm(v),1e-6);a=(BR[0]**2-BR[1]**2+l*l)/(2*l);h=math.sqrt(max(0,BR[0]**2-a*a));c_=s.q.cam.R[0]*lado*cot[0]+np.array([0,cot[1],cot[2]]);c_=c_-u*(c_@u);c_/=np.linalg.norm(c_)+1e-6;j=o+u*a+c_*h;m=o+u*l
        s.P[F]=s.P[F]*(1-w)+j*w;s.P[H_i]=m;s.P[I]=m+np.array([lado*8.,-96.,0])*w+(m-s.P[F])/BR[1]*96*(1-w);return s
    def sombra(s,Ls):
        """sombra do corpo no piso, projetada a partir de cada lâmpada, mais o contato debaixo de cada pé"""
        if M.aux: return
        q=s.q;P=s.P;cm=q.cam;c=q.c;OS=[((LU,LL,LF,LT),70),((RU,RL,RF,RT),70),((HP,SP,NK),185),((LA,LFA,LH),52),((RA,RFA,RH),52),((HD,HD),150)]
        for (L_,al) in Ls:
            L_=np.array(L_,float);pr=lambda p:L_+(p-L_)*(L_[1]/(L_[1]-min(p[1],-1.)));sf=skia.Path()
            for J,r in OS:
                pt=[pr(P[j]) for j in J];
                if J[0]==HD: pt[1]=pt[1]+[1,0,60]
                T_=[];B_=[]
                for i,p in enumerate(pt):
                    d=pt[min(i+1,len(pt)-1)]-pt[max(0,i-1)];d=d/(np.linalg.norm(d)+1e-6);m=np.array([-d[2],0,d[0]])*r;T_.append(p+m);B_.append(p-m)
                V=[cm.p(p) for p in T_+B_[::-1]]
                if min(v[2] for v in V)>60:
                    n_=cur([(v[0],v[1]) for v in V])
                    try: sf=skia.Op(sf,n_,skia.PathOp.kUnion_PathOp) or sf
                    except RuntimeError: sf=skia.Op(sf,pol([(round(v[0]),round(v[1])) for v in V]),skia.PathOp.kUnion_PathOp) or sf
            c.save();c.drawPath(sf,_tin('#01080a',blur=9,a=al*.55));c.drawPath(sf,_tin('#01080a',blur=3,a=al*.6));c.restore()
        for A_,T_ in((LF,LT),(RF,RT)):
            p=(P[A_]+P[T_])/2;h=max(0,-P[T_][1]-30);X,Y,Z=cm.p((p[0],0,p[2]));g=cm.f/Z;al=.85*math.exp(-h/55);[c.drawPath(oval(X,Y,r*g,r*g*.24),_tin('#000507',blur=b,a=al*o)) for r,b,o in((112,10,.6),(70,4,.8))]
    def cena(s,cab,Ls,costas=False,forca=.8,**k):
        """tudo que prende o ator ao lugar: reflexo a partir do pé, sombra, contato e corpo"""
        q=s.q
        if not M.aux:
            P=s.P;h=[math.exp(-max(0,-P[j][1]-20)/45) for j in(LT,RT)];Yp=sum(k_*q.cam.p((P[j][0],0,P[j][2]))[1] for k_,j in zip(h,(LT,RT)))/sum(h);g=q.cam.f/q.cam.p(P[HP])[2]
            m=skia.Surface(270,480);k_=q.c;q.c=m.getCanvas();q.c.scale(.25,.25);e=list(M.emi);s.desenha(cab,costas,**k);M.emi=e;q.c=k_;M.tapa=(M.tapa or [])+[(m.makeImageSnapshot().toarray()[...,3].copy(),Yp,g,forca)]
        s.sombra(Ls);s.desenha(cab,costas,**k)
    def desenha(s,cab=None,costas=False,luzes=(),aperta=(0.,0.),esp=False):
        emi0=list(M.emi);s._d(cab,costas,aperta,esp)
        if esp: M.emi=emi0
    def _d(s,cab,costas,aperta,esp):
        q=s.q;cm=q.cam;P=s.P;c=q.c;rol=math.radians(-cm.rol);cs,sn=math.cos(rol),math.sin(rol);V=[cm.v(p) for p in P]
        if V[HP][2]<150: return
        for v in V: v[2]=max(v[2],170.)
        z0=float(V[HP][2]);g0=cm.f/z0;ce=np.array(cm.p(P[HP])[:2]);inv=lambda v:(lambda d:np.array([cs*d[0]-sn*d[1],sn*d[0]+cs*d[1]])/g0)(np.array([540+cm.f*v[0]/v[2],960+cm.f*v[1]/v[2]])-ce);X=[inv(v) for v in V];G=[z0/v[2] for v in V]
        pl,cb,est,ro,_,lg=elenco.EST[s.k];A,Sk,E,Z_=_P[pl];RS=mistura(ro,'#101a4a',.52);RE=mistura(ro,'#080c2a',.78);cal={8:'#27406e',9:'#333c58',10:'#2c3f6c',11:'#4a3a56',12:'#3a5a86',13:'#3a4468',14:'#5a4a6a',15:'#4a3440',16:'#5a4636',17:'#38466a'}.get(s.k,'#27406e');uni=s.k in(8,9);CS=mistura(cal,'#060a20',.58)
        def tronco(c):
            hx,sx=cm.R@s.H,cm.R@s.S;M.z=z0-60
            nv=[(-.06,(166,136)),(.02,(174,144)),(.16,(172,150)),(.38,(182,160)),(.62,(208,166)),(.80,(218,146)),(.90,(190,118)),(.99,(120,92)),(1.07,(72,66))];L_,D_=[],[];ax=[]
            b=[X[HP],X[SP],X[NK]]
            for u,(w,d) in nv:
                m=b[0]*(1-u)*(1-2*u)+4*u*(1-u)*b[1]+b[2]*u*(2*u-1);x_=hx*(1-u)+sx*u;x_/=np.linalg.norm(x_);r=math.hypot(w*x_[0],d*x_[2]);ex=math.degrees(math.atan2(x_[1],abs(x_[0])+.2))*.0;e=np.array([math.cos(ex),math.sin(ex)+x_[1]*(1 if x_[0]>0 else -1)*.8]);L_.append(m-e*r);D_.append(m+e*r);ax.append((m,x_,w,d))
            F=cur([tuple(p) for p in L_+D_[::-1]])
            def pt(u,th):   # ponto na barriga/peito, em ângulo; acompanha o giro do tronco
                m=[np.interp(u,[a[0] for a in nv],[a_[0][i] for a_ in ax]) for i in(0,1)];xx=np.array([np.interp(u,[a[0] for a in nv],[a_[1][i] for a_ in ax]) for i in range(3)]);w=np.interp(u,[a[0] for a in nv],[a_[2] for a_ in ax]);d=np.interp(u,[a[0] for a in nv],[a_[3] for a_ in ax]);sg=-1 if costas else 1;yw=math.atan2(xx[2],xx[0]) if not costas else math.atan2(-xx[2],-xx[0]);yw=(yw+math.pi/2)%math.pi-math.pi/2;return (float(m[0]+w*math.sin(math.radians(th)+yw)),float(m[1]+xx[1]*(1 if xx[0]>0 else -1)*w*math.sin(math.radians(th))*.8))
            lx=1;som=[(cur([pt(1.05,18),pt(.85,34),pt(.6,28),pt(.3,36),pt(.0,24),(D_[0][0]+90,D_[0][1]+60),(D_[3][0]+90,D_[3][1]),(D_[5][0]+90,D_[5][1]-60)]),RS),(cur([pt(.86,62),pt(.5,54),pt(.0,58),(D_[0][0]+90,D_[0][1]+60),(D_[4][0]+90,D_[4][1])]),RE)][:2 if uni else 1]
            forma(c,F,ro,som,1,4,0)
            if M.aux: return
            c.save();c.clipPath(F,skia.ClipOp.kIntersect,True)
            if costas: traco(c,[pt(.84,-60),pt(.80,0),pt(.84,60)],RS,8);traco(c,[pt(.78,0),pt(.4,2),pt(.1,0)],RS,6)
            elif not uni:
                g_=[pt(1.03,x) for x in(-60,-30,0,30,60)];traco(c,[pt(.985,-64),pt(.93,-34),pt(.90,0),pt(.93,34),pt(.985,64)],RS,7);[traco(c,[pt(a_,b_),pt(a_-.06,b_*.55),pt(a_-.05,b_*.1)],RS,6) for a_,b_ in((.52,-58),(.34,52))]
            else:
                traco(c,[pt(1.02,2),pt(.6,2),pt(.3,2),pt(.02,2)],RS,7);[c.drawPath(oval(*pt(u,-1),8,8),_tin(RE)) for u in(.8,.62,.44,.26)]
                for a0,a1 in((-46,-17),(17,46)): forma(c,pol([pt(.78,a0),pt(.78,a1),pt(.58,a1),pt(.58,a0)]),mistura(ro,'#0a1030',.16),[(pol([pt(.78,a0),pt(.78,a1),pt(.73,a1),pt(.73,a0)]),mistura(ro,'#0a1030',.42))],1,2.4,4)
                forma(c,pol([pt(.755,20),pt(.755,42),pt(.67,42),pt(.67,20)]),'#e6e2d2',[(pol([pt(.755,20),pt(.755,42),pt(.728,42),pt(.728,20)]),'#b02a2a')],1,2,3)
            uni and [traco(c,[pt(a_,b_),pt(a_-.05,b_*.7),pt(a_-.07,b_*.4)],RS,7) for a_,b_ in((.2,-70),(.12,-66),(.18,70),(.92,-62),(.92,62))]
            if not uni:
                traco(c,[pt(.075,x) for x in(-88,-45,0,45,88)],RS,7);[traco(c,[pt(.06,x),pt(-.03,x)],RS,5) for x in range(-72,73,16)];c.restore();return
            cv=cur([pt(.055,x) for x in(-88,-45,0,45,88)]+[pt(-.035,x) for x in(88,45,0,-45,-88)]);forma(c,cv,'#2a1a18',(),1,3,2)
            if not costas: forma(c,pol([pt(.06,-9),pt(.06,9),pt(-.04,9),pt(-.04,-9)]),'#d0a040',(),1,2.4,4)
            c.restore()
        def perna(c,U,K_,F_,T_,E_):
            M.z=float(V[K_][2])-20;sapato(c,(X[F_],X[T_],X[E_]),0,G[F_],not costas);fo=-1 if X[U][0]<X[HP][0] else 1;tz=X[F_]+[0,14*G[F_]];P_,U_,d_,n_,w_,p,som=anat((X[U]+[0,-30],X[K_],tz),PERNA_,(G[U],G[K_],G[F_]),fo);forma(c,p,cal,[(som,CS)],1,4,0)
            if not M.aux:
                g=G[K_];at_=lambda u,s_:(lambda i:P_[i]+n_[i]*w_[i]*s_)(int(np.argmin(abs(U_-u))));traco(c,[at_(.93,.8),at_(.99,.2),at_(.97,-.25)],CS,6*g);traco(c,[at_(1.09,-.85),at_(1.07,-.2),at_(1.12,.2)],CS,5*g);[traco(c,[at_(u,-.9),at_(u+.03,0),at_(u-.01,.85)],CS,5*g) for u in(1.86,1.94)];traco(c,[at_(.10,.1),at_(.5,.14),at_(.85,.10)],mistura(cal,CS,.5),4*g)
        def braco(c,O,C_,Mn,I_,lado,ap):
            M.z=float(V[C_][2])-(30 if V[C_][2]<z0 else -30);g=G[C_];o,j,m=X[O],X[C_],X[Mn];d=X[I_]-m;d=d/(np.linalg.norm(d)+1e-6);a=(m-j)/(np.linalg.norm(m-j)+1e-6);d=a*.6+d*.4;d=d/np.linalg.norm(d);i_=0 if lado<0 else 1
            forma(c,pol(tubo(np.array([m-a*26,m+a*8,m+d*16]),[50*G[Mn],47*G[Mn],50*G[Mn]])),A,(),1,3,0);mao(c,m+a*6,d,G[Mn]*1.02,A,Sk,lado,ap,s.abre[i_]);s.obj[i_] and (c.save(),c.translate(float(m[0]),float(m[1])),c.scale(G[Mn],G[Mn]),s.obj[i_](c),c.restore())
            o2=o+(X[NK]-o)*.10+np.array([0,6*g]);P_,U_,d_,n_,w_,p,som=anat((o2,j,m-a*2),BRACO,(G[O],g,G[Mn]),lado);forma(c,p,ro,[(som,RS)],1,4,0)
            if M.aux: return
            at_=lambda u,s_:(lambda i:P_[i]+n_[i]*w_[i]*s_)(int(np.argmin(abs(U_-u))));b_=float(np.cross(np.append(j-o,0),np.append(m-j,0))[2]);q=1 if b_>0 else -1
            ds=float((j-o)@(j-m))/(np.linalg.norm(j-o)*np.linalg.norm(j-m)+1e-6)>.05
            if ds: e_=P_[int(np.argmin(abs(U_-1)))];f_=(o+m)/2-e_;f_=f_/(np.linalg.norm(f_)+1e-6);t_=np.array([-f_[1],f_[0]]);[traco(c,[e_+f_*(z*g)+t_*(-20*g),e_+f_*((z+7)*g),e_+f_*(z*g)+t_*(22*g)],RS,5*g) for z in(8,24)]
            else: traco(c,[at_(.90,.95*q),at_(.98,.35*q),at_(.94,-.1*q)],RS,6*g);traco(c,[at_(1.12,.95*q),at_(1.06,.3*q),at_(1.10,-.2*q)],RS,5*g)
            traco(c,[at_(.70,-.85*q),at_(.62,-.2*q)],RS,5*g)
            traco(c,[at_(1.86,-.95),at_(1.87,0),at_(1.86,.95)],RS,6*g);[traco(c,[at_(1.90,z),at_(1.99,z)],RS,4*g) for z in(-.6,-.2,.2,.6)]
            # o ombro nasce do tronco: a linha da raiz do braço some por dentro
            q_=o+(X[NK]-o)*.42+np.array([0,34*G[O]]);R_=104*G[O]
            if min(np.linalg.norm(m-q_),np.linalg.norm((j+m)/2-q_))>190*G[O]:
                c.saveLayer(None,None);z_=M.z;tronco(c);M.z=z_;k_=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kDstIn,Shader=skia.GradientShader.MakeRadial((float(q_[0]),float(q_[1])),float(R_),[skia.Color(0,0,0,255),skia.Color(0,0,0,255),skia.Color(0,0,0,0)],[0,.90,1.]));c.drawPaint(k_);c.restore()
        def ombro(c,O,lado):   # costura some: mesma cor por cima da linha entre manga e tronco
            if M.aux: return
            o=X[O];i=X[NK]*.20+o*.80;k,p=tubos([o+(X[LFA if O==LA else RFA]-o)*.04,i+[0,6]],[38,30],7);c.drawPath(p,_tin(ro if o[0]<X[NK][0] else RS))
        def cabeca(c):
            yy=-1 if esp else 1
            M.z=float(V[HD][2])-70;nb,hb=X[NK],X[HD];forma(c,cur([(nb[0]-62,nb[1]+26*yy),(nb[0]-58,nb[1]-80*yy),(hb[0]-52,hb[1]+130*yy),(hb[0]+52,hb[1]+130*yy),(nb[0]+58,nb[1]-80*yy),(nb[0]+62,nb[1]+26*yy),(nb[0],nb[1]+(64 if not costas else 30)*yy)]),A,[(cur([(nb[0]-70,nb[1]-96*yy),(nb[0]+90,nb[1]-120*yy),(nb[0]+90,nb[1]+70*yy),(nb[0]+4,nb[1]+76*yy),(nb[0]-30,nb[1]-20*yy)]),Sk)],1,3,0)
            if not costas: [forma(c,cur([(nb[0]+z*56,nb[1]-34*yy),(nb[0]+z*108,nb[1]+2*yy),(nb[0]+z*84,nb[1]+76*yy),(nb[0]+z*20,nb[1]+92*yy),(nb[0]+z*30,nb[1]+30*yy)]),ro if z<0 else mistura(ro,RS,.5),(),1,3,0) for z in(-1,1)]
            v=hb-nb;c.save();c.translate(float(hb[0]),float(hb[1]));c.rotate(math.degrees(math.atan2(v[0],-v[1]))*.7 if not esp else -math.degrees(math.atan2(v[0],v[1]))*.7+s.gc);g=G[HD]*s.cg;c.scale(g,-g if esp else g);cab(c);c.restore()
        pt_=[(float(V[LL][2]),lambda c:perna(c,LU,LL,LF,LT,LE)),(float(V[RL][2]),lambda c:perna(c,RU,RL,RF,RT,RE_))];pt_.sort(key=lambda a:-a[0]);L1=1 if s.vira else -1;br=[(float(V[LH][2]+V[LFA][2])/2,lambda c:(braco(c,LA,LFA,LH,LI,L1,aperta[0]),),LA),(float(V[RH][2]+V[RFA][2])/2,lambda c:braco(c,RA,RFA,RH,RI,-L1,aperta[1]),RA)];br.sort(key=lambda a:-a[0])
        M.lift=0.;M.esc=1.;c.save();c.translate(*map(float,ce));c.rotate(cm.rol);c.scale(g0,g0);M.z=z0
        if not M.aux: c.saveLayer(None,None)
        [f(c) for _,f in pt_];zt=z0-10;[f(c) for z,f,_ in br if z>zt];tronco(c)
        for z,f,o in br:
            if z<=zt: f(c)
        cabeca(c)
        if not M.aux:   # a luz do lugar pinta o corpo: esverdeado em cima, escuro e frio perto do piso, contraluz na borda
            a=dict(mode=skia.BlendMode.kSrcATop);y0,y1=X[HD][1]-250,float(max(X[LF][1],X[RF][1]))+70
            c.drawPaint(skia.Paint(BlendMode=skia.BlendMode.kSrcATop,Shader=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[C('#0a2a2c',.0),C('#062026',.08),C('#031216',.30)],[0,.45,1.])))
            c.restore()
        c.restore()

def pisadas(arq,a,n,r=1.):
    """instantes em que cada pé encosta no chão"""
    C_=clipe(arq,a,n)[0];o=[]
    for j in(LF,RF):
        v=np.linalg.norm(np.gradient(C_[:,j],axis=0),axis=1)*60;k=v<v.max()*.16;o+=[i/60/r for i in range(1,n) if k[i] and not k[i-1]]
    return [x for i,x in enumerate(sorted(o)) if i==0 or x-sorted(o)[i-1]>.15]

def nuca(c,t,k=8):
    """cabeça de costas"""
    pl,cb,est,ro,_,lg=elenco.EST[k];A,S,E,Z=_P[pl];cb='#77757c' if k==9 else cb
    if est==7:
        [forma(c,oval(s*154*lg,10,26,40),A,(),1,3,0) for s in(-1,1)];CS=mistura(cb,'#000000',.5);forma(c,cur([(-150,-60),(150,-60),(150,60),(118,176),(60,214),(-60,214),(-118,176),(-150,60)]),A,[(cur([(30,-70),(190,-60),(190,230),(60,230)]),S)],1,5,0)
        forma(c,cur([(0,-262),(70,-268),(124,-216),(162*lg,-124),(160*lg,0),(134,84),(70,108),(0,112),(-70,108),(-134,84),(-160*lg,0),(-162*lg,-124),(-124,-216),(-60,-250)]),cb,[(cur([(40,-290),(230,-260),(230,140),(60,150),(110,0)]),CS)],1,5,0);M.aux or [traco(c,[(x*.8,-230+abs(x)*.3),(x,-120),(x*1.02,20)],mistura(cb,'#c89a80',.2),5) for x in(-110,-66,-22,22,66,110)];return
    if est==6:
        [forma(c,oval(s*154*lg,10,26,40),A,(),1,3,0) for s in(-1,1)];CS=mistura(cb,'#000000',.5);r=random.Random(5);forma(c,cur([(0,-302),(96,-282),(166,-222),(196,-120),(186,10),(158,110),(104,176),(50,160),(0,186),(-50,160),(-104,176),(-158,110),(-186,10),(-196,-120),(-166,-222),(-96,-282)]),cb,[(cur([(50,-320),(250,-260),(250,300),(70,330),(130,40)]),CS)],1,5,0)
        if not M.aux:
            for i in range(34): x,y=r.uniform(-150,150),r.uniform(-250,130);e=r.uniform(18,28);traco(c,[(x+e*math.cos(j*.95+i)*(1-j*.1),y+e*.8*math.sin(j*.95+i)*(1-j*.1)) for j in range(6)],mistura(cb,'#c89a80',.24),5)
        return
    if est==5:
        [forma(c,oval(s*154*lg,10,26,40),A,(),1,3,0) for s in(-1,1)];CS=mistura(cb,'#000000',.5);forma(c,cur([(0,-292),(84,-280),(150,-214),(180,-100),(172,40),(140,130),(92,196),(40,176),(0,206),(-44,178),(-96,194),(-142,128),(-172,40),(-180,-100),(-150,-214),(-84,-280)]),cb,[(cur([(50,-300),(240,-240),(240,300),(70,330),(120,40)]),CS)],1,5,0);[traco(c,[(x*.5,-236),(x+14*math.sin(i*2.),-110),(x*.95-12,20),(x*.9+8,140)],mistura(cb,'#c89a80',.22),7) for i,x in enumerate((-120,-66,-8,52,108))];return
    [forma(c,oval(s*154*lg,10,26,40),A,(),1,3,0) for s in(-1,1)];forma(c,cur([(0,-236),(112,-196),(164,-60),(150,90),(96,180),(0,196),(-96,180),(-150,90),(-164,-60),(-112,-196)]),cb,[(cur([(40,-240),(240,-200),(240,300),(60,330),(110,40)]),mistura(cb,'#000000',.5))],1,5,0);[traco(c,[(x,-150),(x*1.2,-20),(x*1.1,110)],mistura(cb,'#9ad4d0',.25),6) for x in(-80,-20,50)]
