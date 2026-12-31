"""monta61.py — v2: cabeça das cenas (céu de foto) + cenas novas (cenas61b.py)"""
c=open('k61/v1bk/cenas61.py').read();i=c.index('# ================= CENAS');h=c[:i]
def u(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:80]);h=h.replace(a,b)
u("def ceu61(R=0.,esc=0.,n=None,c0=0.,raio=0.):",'''# céu de fotografia (HDRI), girado para o sol ficar no lugar certo
_H=cv2.imread(B+'ph/tx/kloofendal_48d_partly_cloudy_puresky.hdr',-1)[:1040];_l=_H.mean(2);_az0=214.19/360*4096;_H=np.minimum(_H,1.25);_m=_H.mean(2,keepdims=True);_H=np.maximum(_m+(_H-_m)*1.30,0)*np.float32([1.10,1.12,.98])*1.18;_H=_H.astype(np.float32);_ES=math.degrees(math.asin(SOLD[1]));_AS=math.atan2(SOLD[0],SOLD[2])
def foto(d,T):
    el=np.degrees(np.arcsin(np.clip(d[...,1],-1,1)));eh=np.where(el<_ES,np.maximum(el,.25)*47.9/_ES,47.9+(el-_ES)*(90-47.9)/(90-_ES));a=(np.arctan2(d[...,0],d[...,2])-_AS)/(2*np.pi)*4096+_az0+T*1.2;return cv2.remap(_H,(a%4095.).astype(np.float32),np.clip((90-eh)/180*2048,0,1036).astype(np.float32),cv2.INTER_LINEAR)
def tapete(d,T,C_):
    """mar de nuvens visto de cima"""
    y=d[...,1];q=26/np.maximum(-y,.004);u,v=d[...,0]*q,d[...,2]*q;w=np.clip(1-np.log2(np.maximum(q/260,1))*.35,0,1);no=lambda a,b:.58*_am(a*5,b*5,1.)+.27*_am(a*13+91,b*13,1.)+.15*_am(a*37,b*37+40,1.)*w;N=no(u,v);N2=no(u+SOLD[0]*7,v+SOLD[2]*7);re=np.clip(.62+(N-N2)*2.6+.55*(N-.5),0,1)[...,None];cl=SB([.62,.50,.42])*(1-re)+SB([1.55,1.50,1.46])*re;mu=np.clip(d[...,0]*SOLD[0]+d[...,2]*SOLD[2],0,1)[...,None]**6;cl=cl+mu*re*SB([.30,.42,.50]);hz=np.clip(np.exp(y*16),0,1)[...,None];cl=cl*(1-.8*hz)+.8*hz*SB([1.30,1.22,1.14]);k=np.clip((.012-y)*90,0,1)[...,None];return C_*(1-k)+cl*k
def ceu61(R=0.,esc=0.,n=None,c0=0.,raio=0.,alto=0.):''')
a=h.index("y=d[...,1];mu=");b=h.index("        C_=C_+(np.clip((mu-.9990)")
h=h[:a]+"y=d[...,1];mu=np.clip(d@SB(SOLD),0,1);h=np.exp(-np.maximum(y,0)*7.)[...,None];C_=foto(d,T);C_=C_*(1-.30*h)+.30*h*SB([.98,.90,.80])\n        if alto: C_=tapete(d,T,C_*SB([1.,.93,.88]))\n"+h[b:]
u("np.clip((mu-.9990)*2600,0,1)*26+mu**700*4.+mu**60*.75+mu**9*.22","np.clip((mu-(.9990-.0050*alto))*2600,0,1)*26+mu**(700-450*alto)*1.6*(1+2*alto)+mu**60*(.16+.6*alto)+mu**9*.04")
u("chuva=0.,varal=True,seco=False):","chuva=0.,varal=True,seco=False,alto=0.,agua=.33,ferve=0.,canto=0.):")
u("'lajem' if m else 'laje'","'alto' if alto else 'lajem' if m else 'laje'")
u("R,esc,n,c0,raio);s.p['ceuf']","R,esc,n,c0,raio,alto);s.p['ceuf']")
u("(8.2*k,7.1*k,5.4*k) if n is None else (8.2,7.1,5.4)","(8.4*k,7.1*k,5.2*k) if n is None else (8.4,7.1,5.2)")
u("(1.15*k+.62*esc,1.12*k+.74*esc,1.05*k+1.0*esc)","(.92*k+.62*esc,.90*k+.74*esc,.86*k+1.0*esc)")
u("(.40*k+.30*esc,.52*k+.42*esc,.70*k+.62*esc)","(.30*k+.30*esc,.40*k+.42*esc,.56*k+.62*esc)")
u("s.am=tuple(SB((.15,.17,.20))*k","s.am=tuple(SB((.115,.13,.155))*k")
u("s.d+=mar(T)\n","s.d+=(mar(T)+agua_(T,agua,ferve)) if not alto else []\n    if canto>.02:\n        for g_,dr in((T*1.1,(-.8,.35,-.5)),(T*1.1+.5,(.8,.25,-.45))): s.l.append((nor3(dr),tuple(5.5*canto*np.clip(np.abs((g_+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)),.2,1))\n")
u("if varal: s.d+=roupas","if varal and not alto: s.d+=roupas")
u("O=neblina(O,Z,esc)\n        if esc<.5:","O=neblina(O,Z,esc,.45)\n        if esc<.5 and not alto:")
u("    if esc<.5 and R<20: s.d+=pipas(T)\n","    if alto: s.p['semchao']=1\n")
open('k61/cenas61.py','w').write(h+open('k61/cenas61b.py').read())
