# ================= LUZ DA MEGA DA VIRADA
LJ=CI.LJ;SEG=(0,.17,.60);DOU=(.20,.86,1.75);DOC=(.55,1.25,1.9)
CEUN=lambda d,T:ceu8(d,T)*.85
def cn(T,P,q='vovo',trem=0.,mao=1.,canto=0.,f=1.,ouro=0.,per=.55,tv=1.):
    s=_cena(T,P,q,trem,mao,CEUN if q not in('estu','lote','pulm') else (lambda d,T_:np.zeros(d.shape,np.float32)+SB([.035,.008,.016])),(-.45,.62,-.64),canto);s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,ceu8(_ED,T_)*2.,SB([.05,.05,.07]))*1.
    j=int((T-.55)/per);u=(T-.55)-j*per;c=FCOR[int(_fo[(j*7)%400][4]*6)][::-1];fg=np.array([float(x) for x in c])*math.exp(-max(u,0)*4.5);fl=1+.10*math.sin(T*17)+.08*math.sin(T*29+1);g=lambda *a:tuple(np.array(a)*f*(.78 if q=='lote' else 1.)*(1-.45*canto))
    if q=='vovo':
        s.l=[((1.15,1.22,.72),g(2.5,1.45,.62),.12,0),((0,1.35,-3.2),tuple(np.array((1.35,1.5,2.5))*fl*tv),.25,0),(nor3((.25,.38,.9)),tuple(.25+1.1*fg),.15,1),(nor3((-.75,.45,-.30)),g(1.15,.78,.42),.15,1),(nor3((.5,.5,-.7)),(.30,.26,.30),.35,1)];s.am=(.072,.055,.058);s.fog=0.;s.fill=(.20,.17,.19);s.dof=1.3
    elif q=='estu':
        h=lambda q_:np.clip(np.abs((T*.35+q_+np.array([0,2/3,1/3]))%1*6-3)-1,.15,1);s.l=[((-1.6,4.6,-1.4),(6.2,5.0,4.0),.2,0),((2.2,4.4,-.8),(5.2,4.,3.6),.2,0),((-3.6,2.5,2.4),tuple(4.5*h(0)),.3,0),((3.6,2.5,2.4),tuple(4.5*h(.5)),.3,0),(nor3((.1,.35,-.9)),(.55,.5,.6),.4,1)];s.am=(.035,.024,.05);s.fog=0.;s.fill=(.22,.18,.25);s.dof=1.1
    elif q=='lote':
        s.l=[((0,2.85,-2.2),g(2.9,2.6,2.1),.35,0),((0,2.85,.2),g(3.3,2.9,2.25),.35,0),((0,2.85,2.4),g(2.9,2.5,1.95),.35,0),((0,2.3,.7),(.3,.95,.5),.3,0),(nor3((.3,.3,-.9)),(.30,.30,.36),.4,1)];s.am=(.048,.050,.054);s.fog=0.;s.fill=(.22,.22,.24);s.dof=1.2
    elif q=='pulm': b=.75+.35*max(0,math.sin(T*7.5))**3;s.l=[((0,1.6,5.5),(9*b,5.2*b,1.3*b),.3,0),((.3,2.2,-1.),(2.2*b,.9*b,.8*b),.3,0),((-.4,.9,2.4),(3.4*b,1.9*b,.4*b),.2,0)];s.am=(.07,.02,.025);s.fog=.05;s.fill=(.2,.1,.1);s.dof=.9
    else:
        x=cpos6(s)[0];xs=sorted([v_+8 for v_ in range(-112,113,14)],key=lambda v_:abs(v_-x))[:3];c_=cpos6(s);s.l=[((a,5.0,6.7),(17.,11.5,5.8),.12,0) for a in xs]+[(nor3((-.3,.55,-.78)),tuple(np.array((.15,.20,.38))+.55*fg),.05,1),(nor3((.35,.35,.85)),(.42,.26,.15),.25,1),(tuple(c_+VI(-.9,.9,.3)),(2.4,1.9,1.35),.2,0)];s.am=(.034,.032,.062);s.fog=0.;s.fill=(.22,.20,.24);s.dof=.5;s.d+=[(v_+F([0,0,24.,0,0,0,0,0]),m_) for v_,m_ in mar7(T)]
    s.ex=1.05;neb=None
    if q in('orla','vovo'):
        def neb(O,Z):
            z=np.minimum(Z,9e5)*.001
            if q=='vovo' and cpos6(s)[2]<2.7: far=cv2.GaussianBlur((z>7.).astype(np.float32),(0,0),.8)[...,None];O=O*(1-far)+far*(O*.13*SB([1.5,1.0,.8])+np.clip(O-.55,0,3)*SB([.5,.6,.7]))
            if q=='orla':
                R,_=CI.eixos(s.cm);zm=cpos6(s)[2]+z*(R[2,2]+R[0,2]*(_rx-540)/s.cm.f-R[1,2]*(_ry-960)/s.cm.f);fa=((zm>23.3)&(Z<9e5)).astype(np.float32)[...,None];O=O*(1-fa)+fa*(O*.30*SB([1.35,1.,.9])+np.clip(O-.42,0,3)*SB([.5,.75,.9]))
            a=((1-np.exp(-np.maximum(z-20,0)/170))*(Z<9e5)*.8)[...,None].astype(np.float32);return O*(1-a)+a*SB([.085,.045,.040])
    if ouro>.02: s.am=tuple(np.array(s.am)+np.array((.09,.055,.008))*ouro);s.fx.append(lambda O,Z:O+((1-np.exp(-np.minimum(Z,2.6e4 if q=='orla' else 4.5e3)*.001*.06*ouro))*(1-.75*(Z>9e5)))[...,None].astype(np.float32)*SB([.05,.30,.62]))
    return _fecha(s,T,neb)
def desl(P,o): o=np.array(o,float);return [[(t,tuple(np.array(c)+o),tuple(np.array(a)+o),r,f) for t,c,a,r,f in K_2] for K_2 in P]
def fd(s,T,Z,O,p,f=1.,n=36,alt=.9,r=.06,vel=(0,0,0),dur=1.6,sd=0,cl=0.):
    """fumaça dourada com miolo claro e poeira de ouro"""
    if f<.03: return O
    O=fum(s,T,Z,O,p,n,alt,r,DOU,f,vel,dur,sd);return fum(s,T,Z,O,p,n//2,alt*1.05,r*.6,DOC,f*.7,vel,dur,sd+11)
def po(O,s,Z,T,p,f=1.,R=1.,n=60,sd=0,rr=.007):
    """poeira de ouro brilhando em volta de p"""
    a=_po[sd:sd+n];P=np.array(p,float)+np.stack([(a[:,0]-.5)*2*R+.06*np.sin(T*1.3+a[:,3]*9),((a[:,1]+T*.10*(.5+a[:,3]))%1-.5)*2*R,(a[:,2]-.5)*2*R],1);I=f*1.5*np.clip(np.sin(T*(3+4*a[:,3])+a[:,0]*20),0,1)**2;return O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(n,rr),np.tile(SB([.35,1.2,2.1]),(n,1)),I,None),(W,H))
_po=np.random.default_rng(31).random((400,4))
def fogos(O,s,Z,T,lado=1,f=1.,per=.42,x0=3.,perto=1.): return fogos_ceu(O,s,Z,T+4.,per,f,lado,x0,perto)
def brasao(O,s,T,e,f=1.): k=1+.25*math.sin(T*13)+.15*math.sin(T*31);return lampejo(O,s.cm,e,.050*f*k,(.16,.95,2.3),.034)
def boqui(s,T,L,dl,aceso=1.,ch='v',rumo=0.,g=1.25,tx=None):
    """baseado do bilhete na boca"""
    p=s.pt[ch];a=math.radians(rumo);w=VI(dl[0]*math.cos(a)+dl[2]*math.sin(a),dl[1],dl[0]*math.sin(a)-dl[2]*math.cos(a));d=un_(w);M_,e=rolob(p['boca']-d*.015,d,L,aceso,0.,T,g,tx);s.d+=M_;p['dir']=d;aceso*=.35 if tx else 1;s.l.insert(0,(tuple(e),(1.0*aceso,.50*aceso,.10*aceso),.03,0));return e
def maoq(s,T,L=.30,dl=(-.35,.85,.45),q='mE',ch='v',rumo=0.,aceso=1.,g=.85):
    """baseado do bilhete na mão, entre os dedos"""
    p=s.pt[ch];a=math.radians(rumo);d=un_(VI(dl[0]*math.cos(a)+dl[2]*math.sin(a),dl[1],dl[0]*math.sin(a)-dl[2]*math.cos(a)));M_,e=rolob(p[q]-d*L*.30+VI(0,.03,0)+p['frente']*.02,d,L,aceso,0.,T,g);s.d+=M_;return e

def livre(L,c,f,r=.30,mi=.14):
    """abre o dinheiro para não tampar o rosto: empurra para longe da linha câmera-rosto"""
    c=np.array(c,float);f=np.array(f,float);d=f-c;n=np.linalg.norm(d);d=d/n;O=[]
    for q in L:
        x=q[0]-c;z=float(x@d);y=x-z*d;m=float(np.linalg.norm(y))+1e-6;R_=r*max(0.,z)/n if z<n+.1 else r*.55
        O.append((c+z*d+y/m*math.sqrt(m*m+R_*R_),)+tuple(q[1:]))
    return [q[:4]+(q[4]*float(sm(mi,mi+.25,np.linalg.norm(q[0]-c))),) for q in O if np.linalg.norm(q[0]-c)>mi]
def fagulha(O,s,Z,T,e,f=1.,n=40,sub=.9,r=.0016):
    """fagulhas subindo da brasa, em caracol"""
    a=_po[:n];u=(T*(.5+.5*a[:,0])+a[:,1])%1;g=a[:,2]*6.28+u*5;q=.02+.20*u*(.4+a[:,3]);P=np.array(e,float)+np.stack([q*np.cos(g),sub*u**1.1*(.5+.6*a[:,0]),q*np.sin(g)],1);return O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(n,r),np.tile(SB([.12,.75,2.6]),(n,1)),2.6*f*(1-u)*np.minimum(1,u*8),None),(W,H))
