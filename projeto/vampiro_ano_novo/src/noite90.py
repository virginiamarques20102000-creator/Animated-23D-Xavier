_VIA=cv2.imread(B+'k31/terra/night-sky.png').astype(np.float32)/255
def ceuE(d,T):
    """espaço: via láctea, estrelas nítidas e nebulosa colorida"""
    h,w=_VIA.shape[:2];u=((np.arctan2(d[...,0],d[...,2])/(2*np.pi)+.12)%1*(w-1)).astype(np.float32);v=(np.arccos(np.clip(d[...,1]*.86+d[...,0]*.5,-1,1))/np.pi*(h-1)).astype(np.float32);C_=cv2.remap(_VIA,u,v,cv2.INTER_LINEAR)**1.5*1.5
    a,b=d[...,0]*260+d[...,2]*120+T*1.2,d[...,1]*260-d[...,2]*90;n=.6*_am(a,b,1.)+.4*_am(a+200,b+70,2.7);m=.6*_am(a+500,b+300,.8)+.4*_am(a+90,b+430,2.2);n=np.clip((n-.42)/.4,0,1)[...,None]**1.6;m=np.clip((m-.44)/.4,0,1)[...,None]**1.6;C_=C_+n*SB([.34,.06,.20])*.75+m*SB([.22,.17,.03])*.75+SB([.020,.010,.012])
    u=(np.arctan2(d[...,0],d[...,2])/(2*np.pi)*4096)%4096;v=np.clip(np.arccos(np.clip(d[...,1],-1,1))/np.pi*2048,0,2047);s=_ST[(v.astype(int)//4)%512,u.astype(int)//4%1024];fu,fv=(u/4)%1-.5,(v/4)%1-.5;e=(s>.993)*np.exp(-(fu**2+fv**2)*24)*(.6+.4*np.sin(T*3+s*9000));return (C_+(e*2.4)[...,None]*SB([1.1,1.,.95])).astype(np.float32)
SOLE=un_((-.52,.46,-.72))
def es(T,P,trem=0.,mao=1.,canto=0.,quente=0.):
    """cena no espaço"""
    s=S_(T,cam6(T,P,trem,mao),'esp',tuple(SOLE),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;s.p['ceuf']=ceuE;s.p['env']=lambda T_:ceuE(_ED,T_)*1.6+SB([.06,.045,.05]);s.esc=0.
    s.l=[(tuple(SOLE),(3.5,3.05,2.35),.02,1),(nor3((.75,.25,-.60)),(.38,.52,1.10),.25,1),(nor3((.15,.35,.95)),(1.25,.55,1.05),.15,1)]
    if canto>.02:
        for g_,dr in((T*1.1,(-.8,.35,-.5)),(T*1.1+.5,(.8,.25,-.45))): s.l.append((nor3(dr),tuple(2.8*canto*np.clip(np.abs((g_+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)),.2,1))
    s.am=(.085,.075,.125);s.fill=(.22,.21,.28);s.ex=1.02;s.fog=0.;s.p['quente']=.03+quente
    def an(O,Z,T_,t_):
        for f_ in s.fx: O=f_(O,Z)
        return O
    s.fx=[];s.p['antes']=an;s.p['semchao']=1;return s
_fd=(lambda i:np.stack([np.cos(i*2.39996)*np.sqrt(1-(1-2*(i+.5)/120)**2),1-2*(i+.5)/120,np.sin(i*2.39996)*np.sqrt(1-(1-2*(i+.5)/120)**2)],1))(np.arange(120))
FCOR=SB([[.35,.75,2.6],[.5,2.0,2.5],[2.4,1.0,.5],[1.7,.5,2.3],[.8,2.3,.7],[1.9,1.8,2.0]])
def estouro(O,s,Z,u,p,R=6.,c=0,f=1.,dur=1.7,forma=None):
    """flor de fogos; u = tempo desde a explosão (pode andar para trás)"""
    if u<0 or u>dur: return O
    D=_fd if forma is None else forma;P=[];I=[];r=[];C_=[];n=len(D);z=max(1.,float(np.linalg.norm(np.array(p,float)-cpos6(s))))
    for k,a in enumerate((0,.05,.11,.18)):
        v=max(0,u-a);q=R*(1-math.exp(-3.4*v));P.append(np.array(p)+D*q-np.array([0,.16*R*v*v,0]));cin=.55+.45*np.sin(u*40+np.arange(n)*2.1)*(u>dur*.5);I.append(f*(2.0,1.1,.6,.3)[k]*(1-u/dur)**.9*cin);r.append(np.full(n,max(.018*R,z*.0011)*(1,.85,.7,.6)[k]));C_.append(np.tile(FCOR[c%6]*(1 if k else 1.25)+(.5 if k==0 else 0),(n,1)))
    O=O+cv2.resize(CI.bolas(s.cm,Z,np.concatenate(P),np.concatenate(r),np.concatenate(C_),np.concatenate(I),None),(W,H));return lampejo(O,s.cm,np.array(p,float),f*.7*math.exp(-u*10),tuple(FCOR[c%6]*.8),.10*R)
_fo=np.random.default_rng(77).random((400,6))
def fogos_ceu(O,s,Z,T,per=.42,f=1.,lado=1,x0=3.,perto=1.):
    """céu de Réveillon inteiro; lado 1 = atrás da laje, -1 = do lado da rua"""
    j1=int(T/per)
    for j in range(j1-6,j1+1):
        a=_fo[(j*7+(0 if lado>0 else 150))%400];u=T-j*per-.55;p=(x0-20+44*a[0],13+15*a[1],(46+26*a[2]) if lado>0 else -(26+26*a[2]))
        if -.55<u<0: q=np.array(p)-[0,(-u/.55)**1.6*(p[1]-3),0];O=lampejo(O,s.cm,q,.5*f,(.4,1.1,1.9),.07)
        elif u>=0: O=estouro(O,s,Z,u,p,(4.5+4.5*a[3])*perto,int(a[4]*6),.95*f)
    return O
def luz_fogos(s,T,per=.42,f=1.):
    j=int((T-.55)/per);u=(T-.55)-j*per;c=FCOR[int(_fo[(j*7)%400][4]*6)][::-1];s.l.append((nor3((.3*math.sin(j),.55,.45)),tuple(float(x)*.55*f*math.exp(-u*6) for x in c),.15,1));return s
def noite9(T,P,f=1.,**k):
    s=vl(T,P,**k);luz_fogos(s,T,f=f);return s
# todo mundo de branco
for _i,_m in enumerate(G3.MH): _m['roupa']=mat(f'rb9{_i}',None,G3.G+'solto_n.png',G3.G+'solto_o.png',c=((.95,.94,.92),(.93,.95,.97),(.97,.94,.86),(.95,.95,.95),(.96,.93,.90),(.94,.94,.95))[_i%6],ru=1.,tipo=11)
G3.MT['moca'].update(roupa=mat('rm9',None,G3.G+'vestido_n.png',G3.G+'vestido_o.png',c=(.97,.95,.92),ru=1.,tipo=11),cabelo=mat('cm9',G3.G+'cab_md.a.png',G3.G+'cab_md_n.png',G3.G+'cab_md_o.png',c=(.13,.32,.55),ru=1.,tipo=12))
EOY=float(G3.corpo('vampiro').olho[1])
def sentado(s,T,p,rumo=0.,quem='vampiro',ch='v',pit=0.,rol=0.,solto=0.,cad=True,dy=.50,rc=-.03,**kw):
    """na cadeira de praia; p = pé da cadeira"""
    p=np.array(p,float);a=math.radians(rumo);fr_=VI(math.sin(a),0,-math.cos(a));o=p+VI(0,1.72-dy,0)-fr_*rc;fy=p[1]-(o[1]-EOY)+.085;w=T*1.9;k=dict(modo='senta',incl=-9,pes=((.15,fy+solto*(.10+.05*math.sin(w)),.60+.1*solto),(-.15,fy+solto*(.06+.05*math.sin(w+1.4)),.55+.1*solto)),me=(-300,455,170),md=(300,455,170),ab=.5);k.update(kw)
    if cad: s.d+=cadeira(p,-rumo,pit,rol)
    s.g3(quem,tuple(o),T,rumo,.2,ch=ch,**k);return o
def beck9(s,T,L=.60,ch='v',aceso=1.,dl=(.30,-.10,.95),rumo=0.):
    """baseado no canto da boca"""
    p=s.pt[ch];a=math.radians(rumo);w=VI(dl[0]*math.cos(a)+dl[2]*math.sin(a),dl[1],dl[0]*math.sin(a)-dl[2]*math.cos(a));d=un_(w);M_,e=bomba(p['boca']-d*.015,d,L,aceso,0.,T);s.d+=M_;p['pt']=e;return e
