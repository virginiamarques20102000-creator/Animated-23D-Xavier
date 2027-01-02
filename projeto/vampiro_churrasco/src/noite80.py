_ST=(lambda r:r)(np.random.default_rng(9).random((512,1024)));LUA_D=un_((-.42,.50,.76));LUA_L=un_((-.45,.70,-.55))
def ceu8(d,T):
    """noite do Rio: azul fundo, estrelas, lua, clarão da cidade no horizonte e nuvem fina"""
    y=d[...,1:2];C_=SB([.105,.042,.022])*np.clip(1.-y*.7,.35,1)+SB([.13,.085,.10])*np.exp(-np.maximum(y,0)*7.)+SB([.05,.07,.12])*np.exp(-np.maximum(y,0)*16.)
    u=(np.arctan2(d[...,0],d[...,2])/(2*np.pi)*4096)%4096;v=np.clip(np.arccos(np.clip(d[...,1],-1,1))/np.pi*2048,0,2047);iu,iv=u.astype(int)//4%1024,(v.astype(int)//4)%512;s=_ST[iv,iu];fu,fv=(u/4)%1-.5,(v/4)%1-.5;e=(s>.9965)*np.exp(-(fu**2+fv**2)*22)*(.6+.4*np.sin(T*3+s*9000))*np.clip(d[...,1]*6,0,1);C_=C_+(e*2.2)[...,None]*SB([1.1,1.,.9])
    q=1/np.maximum(np.abs(d[...,1])+.10,.06);a,b=d[...,0]*q*130+T*4,d[...,2]*q*130;n=.65*_am(a,b,1.)+.35*_am(a+300,b+90,2.6);n=np.clip((n-.52)/.30,0,1)[...,None]*np.clip(y*5,0,1);C_=C_*(1-.35*n)+n*SB([.115,.080,.075])
    mu=np.clip(d@SB(LUA_D),0,1);m=np.clip((mu-.99915)*9000,0,1);C_=C_+(m*2.6+mu**900*.55+mu**60*.10)[...,None]*SB([1.,.93,.82]);return C_.astype(np.float32)
def neb8(O,Z,k=1.):
    z=np.minimum(Z,9e5)*.001;a=((1-np.exp(-np.maximum(z-22,0)/520*k))*(Z<9e5)*.72)[...,None].astype(np.float32);return O*(1-a)+a*SB([.105,.060,.050])
def vl(T,P,trem=0.,mao=1.,canto=0.,barato=0.,ouro=0.):
    """a rua e a laje à noite; barato = laje chapada; ouro = luz de campeão no portão"""
    s=S_(T,cam6(T,P,trem,mao),'vila',tuple(LUA_L),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;s.p['ceuf']=ceu8;s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,ceu8(_ED,T_)*2.2+.02,SB([.05,.045,.05]))*1.;s.esc=0.
    f=1+.05*math.sin(T*13)+.03*math.sin(T*31);b=barato;h=lambda q:np.clip(np.abs((T*.45+q+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)
    s.l=[(tuple(LUA_L),(.75,1.05,1.85),.02,1),((3.9,6.7,6.8),(34.,21.5,11.),.12,0),((0,2.55+.0*b,16.1),tuple(np.array((5.2,3.3,1.6))*(1+2.4*ouro)),.10,0),((3.4,LY+2.55,17.9),tuple(np.array((7.2,4.7,2.5))*(1-.6*b)+7*b*h(0)),.25,0),((GRX,LY+1.15,GRZ-.6),(2.7*f,.95*f,.20*f),.12,0),((6.6,LY+2.6,20.6),tuple(np.array((6.2,4.,2.1))*(1-.6*b)+7*b*h(.45)),.25,0)]
    _c=cpos6(s)
    if _c[2]<9.5 and _c[1]<3.2: s.l.append(((1.1,3.0,6.3),(5.2,3.9,2.9),.25,0))
    if canto>.02:
        for g_,dr in((T*1.1,(-.8,.35,-.5)),(T*1.1+.5,(.8,.25,-.45))): s.l.append((nor3(dr),tuple(2.6*canto*np.clip(np.abs((g_+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)),.2,1))
    s.am=(.050,.060,.095);s.fill=(.20,.21,.26);s.ex=1.05;s.fog=.0;s.p['quente']=.02
    def an(O,Z,T_,t_):
        O=neb8(O,Z)
        for f_ in s.fx: O=f_(O,Z)
        return O
    s.fx=[];s.p['antes']=an;s.p['semchao']=1;return s
