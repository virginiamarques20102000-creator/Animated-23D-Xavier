c=open('k61/cenas61.py').read();i=c.index("# ================= CENAS (v2)");h=c[:i]
a=h.index("def rio(");b=h.index("# ---------------- ele e o baseadão");h=h[:a]+'''def av(T,P,trem=0.,q=.35,mao=1.,forno=0.,canto=0.,R=0.,n=None,c0=0.,mar=True):
    """a avenida ao meio-dia com tudo ligado; devolve a cena"""
    s=S_(T,cam6(T,P,trem,mao),'rua',tuple(SOLD),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;sky=ceu61(0.);s.p['ceuf']=sky;s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,sky(_ED,T_),SB([.42,.50,.56]))*1.;s.esc=0.
    s.l=[(tuple(SOLD),(6.6,5.7,4.3),.010,1),(nor3((.42,.50,-.76)),(.95,.94,.92),.25,1),(nor3((-.80,.35,-.35)),(.32,.42,.58),.35,1)]
    if forno: s.l+=[((0,2.75,16.1),(4.6*forno,3.3*forno,1.9*forno),.25,0)]
    s.am=(.125,.135,.155);s.fill=(.35,.36,.38);s.ex=.70;s.fog=.0;s.p['quente']=.05
    if mar: s.d+=mar7(T)
    if canto>.02:
        for g_,dr in((T*1.1,(-.8,.35,-.5)),(T*1.1+.5,(.8,.25,-.45))): s.l.append((nor3(dr),tuple(5.5*canto*np.clip(np.abs((g_+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)),.2,1))
    def an(O,Z,T_,t_):
        O=neblina(O,Z,0.,.45);O=calor(O,Z,T,q) if q else O
        for f_ in s.fx: O=f_(O,Z)
        return O
    s.fx=[];s.p['antes']=an;s.p['semchao']=1;return s
'''+h[b:]
k=c.index("VV=v0;SBR");e=c.index("A_=0.;A2=1.62");h+=c[k:e]
open('k80/cab80.py','w').write(h.replace("k61/","k61/"))
f=open('k61/filme_a.py').read()
f=f.replace("_B+'k61',","_B+'k80',_B+'k61',").replace("from lugar61 import","from lugar80 import").replace("K='k61/'","K='k80/'").replace("VELS=dict(","VELS=dict(p=1.,").replace("fv('v05')+1.55","fv('p03')+1.15")
a=f.index("SEQ=[('n01'");b=f.index("\n",a);f=f[:a]+open('k80/seq.txt').read().strip()+f[b:]
open('k80/filme_a.py','w').write(f);open('k80/filme_z.py','w').write(open('k61/filme_z.py').read())
open('k80/cab80.py','a').write('\n'+open('k80/noite80.py').read())
