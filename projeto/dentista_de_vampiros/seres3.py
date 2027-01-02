"""seres3.py — o demônio devorador de mundos (rosto vira para -z; 1 unidade ~ meia cabeça)"""
from molda import *
import random
r_=random.Random(7)
def _cranio():
    P=[eli((0,.42,.34),(.60,.60,.78)),eli((0,.02,.10),(.46,.40,.55)),cap((0,.20,-.40),(0,-.12,-.60),.11,.09),cap((-.20,-.20,-.52),(.20,-.20,-.52),.10),cap((0,.75,-.32),(0,.30,-.46),.10,.13)]
    for s in(-1,1): P+=[cap((s*.09,.24,-.52),(s*.36,.44,-.36),.105,.12),cap((s*.36,.44,-.36),(s*.60,.62,-.04),.12,.10),cap((s*.56,.12,-.16),(s*.24,-.10,-.50),.12,.10),cap((s*.56,.12,-.16),(s*.62,.30,.25),.11,.12),cap((s*.52,.02,-.05),(s*.52,-.22,.15),.10,.10),cap((s*.20,-.20,-.52),(s*.44,-.20,-.18),.09,.10),cap((s*.13,.72,-.34),(s*.20,1.02,-.02),.07,.05),cap((s*.32,.80,-.22),(s*.44,1.02,.10),.06,.05)]
    S=[eli((0,-.50,-.30),(.33,.25,.55))]
    for s in(-1,1): S+=[eli((s*.265,.165,-.56),(.165,.115,.24)),eli((s*.055,-.05,-.72),(.032,.075,.12)),eli((s*.44,-.05,-.52),(.10,.13,.12))]
    return molda(P,S,185,.10,.035,uv=.9,rug=.030,marg=.08,sem=1)
def _queixo():
    """mandíbula com a articulação na origem"""
    P=[cap((0,-.50,-.62),(0,-.66,-.60),.10,.05)]
    for s in(-1,1): P+=[cap((s*.50,.0,.02),(s*.47,-.30,-.22),.095,.105),cap((s*.47,-.30,-.22),(s*.22,-.44,-.56),.10,.095),cap((s*.22,-.44,-.56),(0,-.46,-.62),.095,.10),cap((s*.36,-.44,-.42),(s*.44,-.66,-.40),.06,.015),cap((s*.16,-.52,-.60),(s*.20,-.78,-.58),.06,.012),cap((s*.48,-.30,-.18),(s*.62,-.46,-.10),.06,.012)]
    P+=[eli((0,-.36,-.26),(.36,.07,.34))]
    return molda(P,(),130,.07,uv=.9,rug=.024,marg=.08,sem=9)
CRA=guardado('cranio',_cranio);QUE=guardado('queixo',_queixo);JU=np.array([0,-.06,.10])
def _chifres():
    R=[]
    for s in(-1,1):
        for (a,b,c,d,r) in (((.50,.72,.10),(.86,1.02,.16),(1.08,1.62,.02),(.92,2.25,-.30),.17),((.34,.92,.16),(.56,1.42,.30),(.58,1.98,.22),(.40,2.50,-.02),.125),((.58,.50,.28),(1.04,.62,.42),(1.42,1.00,.36),(1.52,1.52,.10),.135),((.56,.26,.34),(.98,.18,.52),(1.36,.32,.50),(1.62,.66,.28),.10)):
            q=suave([(s*x,y,z) for x,y,z in(a,b,c,d)],54);k=np.linspace(0,1,54);w=r*(1-k)**.8*(1+.10*np.abs(np.sin(k*46)))+.006;v,_=tubo3(q,w,CHI,16,1.2,1.);R.append(v)
    for i in range(3): z=.25+i*.28;v,_=tubo3(suave([(0,.92-.05*i,z),(0,1.25-.05*i,z+.12),(0,1.52-.08*i,z+.34)],14),np.linspace(.09,.004,14),CHI,10,1.2);R.append(v)
    return np.concatenate(R)
CHF=_chifres()
def _dentes(cima):
    R=[];rr=random.Random(3 if cima else 5);n=17
    for fila in(0,1):
        for i in range(n-2*fila):
            u=(i-(n-1-2*fila)/2)/((n-1)/2);a=u*1.30;x=(.40-.09*fila)*math.sin(a);z=-.18-.44*math.cos(a)+.10*fila
            l=(.17+.11*rr.random()+(.17 if abs(abs(u)-.38)<.07 else 0))*(1-.45*abs(u))*(1-.25*fila);w=.036+.012*rr.random();s=-1 if cima else 1;y=-.235 if cima else -.40
            if cima is False: z+=.03
            q=suave([(x,y-s*.05,z),(x*1.03,y+s*l*.45,z-.045),(x*.96+.02*rr.uniform(-1,1),y+s*l,z+.02)],9);R.append(tubo3(q,w*np.array([.8,1.,.98,.88,.74,.58,.40,.20,.02]),DEN,9,2.)[0])
    return np.concatenate(R)
DC,DB=_dentes(True),_dentes(False)
def _pedacos():
    """restos de mundos presos nos dentes"""
    R=[]
    for i,(x,y,z,r) in enumerate(((-.21,-.38,-.60,.10),(.27,-.36,-.54,.075),(.05,-.44,-.62,.055))):
        P=[eli((0,0,0),(1,.9,1))];S=[eli((.8,.5,-.3),(.8,.8,.8)),eli((-.6,-.7,.4),(.55,.6,.6))];v=molda(P,S,46,.05,.04,uv=.8,rug=.16,marg=.3,sem=20+i);R.append(roda(v,i*70,r,(x,y,z)))
    return R
PED=_pedacos();MUN=mat('mundo','ph/tx/rock_face_03_d.jpg','ph/tx/rock_face_03_n.jpg',None,c=(1.4,.8,.5),ru=.9,em=1.4,tipo=6)
def olho3(s,T,abre=1.,px=0.,py=0.,brilho=1.):
    c=np.array([s*.262,.160,-.415]);R=[(roda(ESF,0,(.118,.082,.09),c),OLHO if brilho>.4 else PUPI)]
    # pupila em fenda
    R.append((roda(ESF,0,(.015+.004*math.sin(T*9),.066,.02),c+np.array([px*.05,py*.03,-.084])),PUPI))
    # pálpebras de pedra: duas calotas que se encontram
    for q in(1,-1): v=roda(ESF,0,(.176,.150,.150),(0,0,0));m=(v[...,1].mean(1)*q>0);v=v[m];a=(1-abre)*-4+abre*58 if q>0 else (1-abre)*-4+abre*40;w=roda(v,0,1.,(0,0,0),pit=a*q);w[...,:3]+=c.astype(np.float32)+np.float32([0,.0,.03]);w[...,6:8]*=2;R.append((w,PELE_))
    return R
def demonio(T,pos,esc=1.,yaw=0.,pit=0.,rol=0.,boca=0.,abre=1.,olho=(0,0),brilho=1.,frag=True):
    """malha do rosto; boca 0..1"""
    g=60*boca;R=[(CRA,PELE_),(CHF,CHI),(DC,DEN)];q=lambda v:(lambda w:(w.__setitem__((...,slice(0,3)),w[...,:3]+JU.astype(np.float32)),w)[1])(roda(v,0,1.,(0,0,0),pit=-g))
    v=QUE.copy();R.append((q(v),PELE_));d=DB.copy();d[...,:3]-=np.float32([0,.0,.10]);R.append((q(d),DEN))
    for s in(-1,1): R+=olho3(s,T,abre,*olho,brilho)
    if boca>.03:   # céu da boca, garganta de brasa, tiras de carne
        a=-math.radians(g);R+=[(roda(ESF,0,(.33,.14+.26*boca,.26),(0,-.36-.24*boca,.34)),LAV)]
        for i in range(9):
            u=(i-4)/4;x=.43*math.copysign(abs(u)**.45,u) if u else .02;x=.46*u;z=-.10-.34*(1-u*u)**.5;p=np.array([x,-.20,z]);b=np.array([x*1.02,-.34,z])-JU+JU*0;b=np.array([b[0],b[1]*math.cos(a)-b[2]*math.sin(a),b[1]*math.sin(a)+b[2]*math.cos(a)])+JU
            if abs(u)<.45: continue
            m=(p+b)/2+np.array([.03*math.sin(T*7+i),.0,.05+.03*math.sin(T*5+i*2)]);R.append(tubo3(suave([p,m,b],12),.016+.016*np.abs(np.linspace(-1,1,12))**1.5,PELE_,6,2.))
        if frag:
            for i,v in enumerate(PED): w=v.copy();w[...,1]-=.02*i;R.append((w,MUN))
    return [(roda(v,yaw,esc,pos,pit,rol),m) for v,m in R]
# ---------------- a mão do demônio (falanges rígidas, como placas)
def _fal(i): P=[cap((0,0,0),(0,0,1),.30,.22),cap((0,.10,.02),(0,.14,.10),.25,.22),cap((0,0,.92),(0,.03,1.),.25,.24),cap((0,.18,.3),(0,.30,.42),.10,.02),cap((0,.16,.62),(0,.26,.72),.08,.02)];return molda(P,(),84,.12,uv=.8,rug=.055,marg=.12,sem=30+i)
FAL=[guardado(f'fal{i}',lambda i=i:_fal(i)) for i in range(3)]
def _palma():
    P=[cap((0,0,-.10),(0,.0,.0),.040,.036),cap((0,.0,-.42),(0,0,-.10),.058,.038)]
    for x,z in((-.033,.095),(-.011,.10),(.011,.097),(.032,.088)): P+=[cap((x*.5,0,.0),(x,.002,z),.022,.0175),cap((x*.8,.014,.03),(x,.014,z),.008,.010)]
    P+=[cap((-.012,-.006,.0),(-.030,-.010,.034),.022,.018)]
    return molda(P,(),190,.012,uv=9.,rug=.0042,marg=.02,sem=40)
PAL=guardado('palma',_palma)
def mao_dem(T,p,di,cima,esc=1.,lado=1,fecha=.3,abre=.9,pol=.4,L_=1.95):
    f=[fecha*(1+.05*math.sin(T*1.7+i)) for i in range(4)];R=[(PAL,PELE_)]
    for i,J in enumerate(dedos(f,abre,pol,L_,(1.,))):
        for j,(a,b) in enumerate(zip(J,J[1:])):
            d=b-a;l=np.linalg.norm(d);w=((.0185,.0155,.0130) if i<4 else (.022,.018,.015))[j]/.30;up=np.array([0,1.,0]) if i<4 else np.array([-.6,.7,0]);v=FAL[(i+j)%3].copy();v[...,2]=(v[...,2])*1.;la=np.cross(up,d/l);la/=np.linalg.norm(la);u2=np.cross(d/l,la);M_=np.stack([la*w,u2*w,d],1);z=v.copy();z[...,:3]=v[...,:3]@M_.T+a;n=v[...,3:6]@np.stack([la,u2,d/l],1).T;z[...,3:6]=n;R.append((z.astype(np.float32),PELE_))
        d=J[-1]-J[-2];d/=np.linalg.norm(d);b=J[-1];dn=np.array([0,-1.,0]) if i<4 else np.array([.6,-.5,0]);R.append(tubo3(suave([b-d*.006,b+d*.014,b+d*.040+dn*.006,b+d*.064+dn*.022],12),np.array([.0125,.0135,.013,.012,.011,.0098,.0084,.0070,.0055,.0038,.0020,.0002]),GAR,9))
    return [(eixo(v,p,di,cima,esc,lado),m) for v,m in R]
