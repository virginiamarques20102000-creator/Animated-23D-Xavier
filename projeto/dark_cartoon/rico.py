"""rico.py — homem rico em três quartos: anda, corre, para, olha em volta"""
from lado import *
import sys
_i=cv2.imread(B+'x_lado_r1.png');_e=cv2.imread(B+'x_lado_e1.png');D=2.   # px por unidade nos desenhos
PAL=(150,178,195);PALS=(112,136,156);CAL=(98,106,118);CALS=(70,76,88);PELE=(71,95,167);PELS=(50,68,128);BR=(248,250,250)
LEG=(314,314);ARM=(168,160);CHAO=0.
def _pecas():
    f=_i[20,20];P={}
    # sapato
    q=[(364,1205),(372,1212),(400,1222),(438,1214),(458,1196),(500,1226),(545,1230),(560,1245),(562,1266),(520,1274),(470,1276),(438,1270),(410,1270),(366,1272)];P['sap']=(_i,masc(_i,np.array(q)*D)*np.maximum(sem_fundo(_i,f,10,26),0))
    # cabeça + pescoço
    q=[(280,30),(450,30),(450,120),(432,128),(425,215),(412,238),(384,240),(366,253),(356,246),(322,214),(312,206),(304,170),(286,140)];P['cab']=(_i,masc(_i,np.array(q)*D)*sem_fundo(_i,f,10,26))
    # tronco sem braços: laterais refeitas a nanquim
    im=_i.copy();t=Tela.__new__(Tela);t.c=im;t.a=np.zeros(im.shape[:2],np.uint8);t.o=np.zeros(2)
    esq=spl([(296,210),(262,236),(222,258),(204,280),(208,330),(222,400),(226,470),(214,560),(204,640),(200,668)]);bar=spl([(200,668),(236,680),(276,668),(296,640)]);fr=spl([(296,640),(318,590),(322,545),(338,470),(346,430)]);aba=np.vstack([[(206,276),(250,320),(262,380),(250,470),(246,520)],[(300,520),(322,540)],fr[:len(fr)//2][::-1],bar[::-1],esq[::-1]])
    t.poli(np.vstack([[(212,290),(240,302),(262,350),(268,380),(262,430),(270,470),(262,520),(292,520),(322,528)],[(322,560),(296,640)],bar[::-1],esq[::-1][:60]]),PAL)
    dr=spl([(464,274),(474,330),(468,420),(470,500),(484,580),(488,640)]);t.poli(np.vstack([[(452,300),(446,440),(452,500)],[(456,560),(452,628)],[(488,640)],dr[::-1]]),PAL)
    t.lin(esq,6);t.lin(bar,6);t.lin(spl([(296,640),(318,590),(326,540),(340,480)]),6);t.lin(dr,6);t.lin(spl([(488,640),(468,640),(452,628),(454,560),(450,490)]),6)
    t.lin(spl([(262,350),(256,430),(262,520),(250,600)]),4,fino=True);t.lin(spl([(236,560),(262,556),(292,560)]),4,fino=True);t.lin(spl([(236,560),(238,574),(292,576)]),3,fino=True);t.lin(spl([(214,520),(232,500),(252,470)]),7,fino=True)
    m=masc(im,np.vstack([[(306,190),(316,216),(360,250),(378,250),(392,236),(400,238),(440,256),(462,262)],dr,[(468,640),(452,628),(456,560),(452,522),(326,532)],[(318,590),(296,640)],bar[::-1],esq[::-1]])*D)
    P['tro']=(im,np.maximum(m*np.maximum(sem_fundo(_i,f,10,26),(np.mgrid[0:im.shape[0],0:im.shape[1]][0]>320*D)*1.),t.a.astype(np.float32)/255*(np.mgrid[0:im.shape[0],0:im.shape[1]][0]>205*D)))
    q=[(194,668),(203,652),(222,646),(243,647),(257,659),(273,668),(278,676),(276,700),(286,722),(277,731),(265,726),(258,716),(255,735),(263,765),(259,777),(246,778),(236,770),(222,768),(205,755),(193,741),(195,720),(191,712),(192,680)];h=_e.copy();sk=cv2.cvtColor(h,cv2.COLOR_BGR2HSV);w=((h[...,0]>h[...,2]+8.)&(h.max(2)>80));h[w]=(30,24,28);h=np.where((h.max(2)>95)[...,None],np.clip(h*np.array([.93,.90,.93]),0,255),h).astype(np.uint8);P['mao']=(h,masc(h,np.array(q)*D))
    q=[(581,612),(583,596),(597,584),(612,582),(652,592),(660,608),(676,622),(683,652),(682,663),(672,667),(662,656),(664,672),(656,680),(634,682),(624,672),(612,674),(602,664),(600,648),(586,630)];P['mao2']=(h,masc(h,np.array(q)*D));return P
PC=_pecas()
def herm(x,X,Y):
    X=np.array(X,float);Y=np.array(Y,float);m=np.zeros(len(X));d=np.diff(Y)/np.diff(X)
    for i in range(1,len(X)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    m[0]=d[0];m[-1]=d[-1];i=int(np.clip(np.searchsorted(X,x)-1,0,len(X)-2));h=X[i+1]-X[i];t=(x-X[i])/h;return (1+2*t)*(1-t)**2*Y[i]+t*(1-t)**2*h*m[i]+t*t*(3-2*t)*Y[i+1]+t*t*(t-1)*h*m[i+1]
R_=math.radians
CALC=np.array([-40,57.]);BOLA=np.array([92,57.])        # calcanhar e bola do pé a partir do tornozelo
def rot(v,a): c,s=math.cos(a),math.sin(a);return np.array([c*v[0]-s*v[1],s*v[0]+c*v[1]])
def pe(f,passo,ap=.60):
    """tornozelo (relativo ao quadril em x, chão em y=0) e giro do pé na fase f; o ponto de apoio nunca escorrega"""
    f%=1;C=2*passo;X=lambda f:passo*.50-C*f            # calcanhar plantado, no referencial do corpo
    def apoio(f):
        g=R_(herm(f,[0,.07,.36,.50,ap],[-19,0,0,20,54]))
        if f<.36: q=np.array([X(f)-40,0.]);return q-rot(CALC,g),g
        q=np.array([X(f)+92,0.]);return q-rot(BOLA,g),g
    if f<=ap: return apoio(f)
    a,ga=apoio(ap);b,gb=apoio(0.);u=(f-ap)/(1-ap);va=(apoio(ap)[0]-apoio(ap-.004)[0])/.004*(1-ap);vb=(apoio(.004)[0]-apoio(0)[0])/.004*(1-ap);va[1]*=.8
    p=(2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*va+(3*u*u-2*u**3)*b+(u**3-u*u)*vb;p[1]-=10*math.sin(math.pi*u)**2;g=R_(herm(u,[0,.18,.45,.75,.92,1],[54,62,34,-8,-21,-19]))
    s=min((p+rot(v,g))[1] for v in(CALC,BOLA,np.array([150,50.])));p[1]-=max(0,s+6*math.sin(math.pi*u));return p,g
def pec(f,passo,ap=.36):
    """corrida: apoio curto, calcanhar sobe atrás, os dois pés no ar entre os passos"""
    f%=1;C=2*passo;X=lambda f:passo*.30-C*f
    def apoio(f):
        g=R_(herm(f,[0,.06,.16,.27,ap],[-9,0,0,26,62]))
        if f<.16: q=np.array([X(f)-40,0.]);return q-rot(CALC,g),g
        q=np.array([X(f)+92,0.]);return q-rot(BOLA,g),g
    if f<=ap: return apoio(f)
    a,ga=apoio(ap);b,gb=apoio(0.);u=(f-ap)/(1-ap);p=np.array([herm(u,[0,.16,.42,.72,.90,1],[a[0],a[0]-70,-40,b[0]+30,b[0]+42,b[0]]),herm(u,[0,.16,.42,.72,.90,1],[a[1],a[1]-120,-330,-215,-105,b[1]])]);g=R_(herm(u,[0,.2,.45,.75,1],[62,92,70,8,-9]));return p,g
def olhos(t,M,pis=0.,ox=0.,med=0.,boca=0.):
    """rosto: olhos que olham e piscam, sobrancelha de medo, boca; tudo desenhado, sempre o mesmo rosto"""
    A=lambda P:(np.asarray(P,float)@np.array(M)[:,:2].T/D*1.)+np.array(M)[:,2]
    A=lambda P:np.stack([M[0][0]*np.asarray(P)[:,0]*D+M[0][1]*np.asarray(P)[:,1]*D+M[0][2],M[1][0]*np.asarray(P)[:,0]*D+M[1][1]*np.asarray(P)[:,1]*D+M[1][2]],1)
    t.poli(A([(357,134),(362,124),(372,121),(400,124),(402,140),(396,152),(372,155),(358,148)]),PELE,False);t.poli(A([(407,127),(424,123),(426,134),(419,142),(419,150),(409,150),(406,140)]),PELE,False);t.lin(A([(421.5,118),(424,130),(421,141),(420,152)]),3.6,al=False)
    ab=(1-pis)*(1+.45*med)
    for cx,cy,rx,ry in((379,143,12.5,7.),(413,143,7.2,6.6)):
        if ab>.12:
            k=np.linspace(0,2*np.pi,28);E_=np.stack([cx+rx*np.cos(k),cy+ry*ab*np.sin(k)*np.where(np.sin(k)<0,1.05,.85)],1);t.poli(A(E_),(236,242,246),False);ix=cx+ox*rx*.55;r=min(4.6,ry*ab*.92);t.poli(A(np.stack([ix+r*.92*np.cos(k),cy+r*np.sin(k)],1)),(22,20,24),False);t.poli(A(np.stack([ix+1.2+1.3*np.cos(k),cy-1.6+1.3*np.sin(k)],1)),(250,250,250),False);t.lin(A(E_[14:]),4.2,al=False);t.lin(A(E_[2:13]),1.6,al=False)
        else: t.lin(A(bez((cx-rx,cy+1),(cx,cy+5),(cx+rx,cy+1))),4,al=False)
    m=med*6;t.lin(A(bez((359,133+m*.5),(374,122-m*.3),(399,130-m*1.4))),9,al=False,fino=True);t.lin(A(bez((406,129-m*1.4),(414,124-m*.5),(425,131+m*.3))),7.5,al=False,fino=True)
    if med>.2: t.lin(A(bez((372,112),(388,107),(408,111))),2.4,al=False,fino=True)
    if boca>.05:
        h=4+13*boca;t.poli(A([(366,184),(380,190),(410,188),(413,199),(400,207),(374,204)]),PELE,False);k=np.linspace(0,2*np.pi,30);O=np.stack([391+17*np.cos(k),195+h*.62*np.sin(k)],1);t.poli(A(O),(38,28,60),False);t.poli(A([(377,195-h*.42),(405,195-h*.42),(402,195-h*.12),(380,195-h*.12)]),(240,244,246),False);t.lin(A(O),3,al=False);t.lin(A(bez((368,193),(388,178),(411,188))),8,al=False,fino=True);t.lin(A(bez((381,195+h*.62+5),(392,195+h*.62+8),(402,195+h*.62+5))),2.4,al=False,fino=True)
def ricos(f,passo=400,med=0.,pis=0.,ox=0.,boca=0.,braco=1.,inc=3.5,cab=0.,tela=None,modo='anda',pes=None,maos=None,dy=0.,extra=None):
    """um quadro do homem andando na fase f. x=0 é o quadril; chão em y=0 (pé de longe) e 26 (pé de perto)"""
    t=tela or Tela(1300,1400,560,1340);c2=math.cos(4*math.pi*(f-.045));hy=-(57+607-15*c2);hx=5*math.sin(4*math.pi*f);PRO=26;ln=R_(inc+1.2*math.cos(4*math.pi*(f+.10)))
    corre=modo=='corre';F_=pec if corre else pe
    if corre: c3=math.cos(4*math.pi*(f-.17));hy=-(57+545-26*c3);hx=0;ln=R_(inc+13)
    if pes: hy=-(57+612)+dy;hx=extra or 0;ln=R_(inc-2)
    (n,gn),(l,gl)=pes if pes else (F_(f,passo),F_(f+.5,passo));n,l=np.array(n,float),np.array(l,float);tw=0 if pes else math.cos(2*math.pi*(f-.02))      # +1: perna de perto à frente
    qn=np.array([hx-30+13*tw,hy+10+PRO*.5]);ql=np.array([hx+42-13*tw,hy+PRO*.1]);n=n+[-20,PRO];l=l+[20,0];jn,nn=ik(qn,n,*LEG,1);jl,ll=ik(ql,l,*LEG,1);t.solto=max(np.hypot(*(nn-n)),np.hypot(*(ll-l)))
    t.pes=[(l[0],0,-l[1]-57),(n[0],26,-n[1]-31)]
    def sapato(p,g,esc):
        im,a=PC['sap'];t.cola(im if not esc else (im*np.array([.74,.70,.68])).astype(np.uint8),a,gira(410*D,1215*D,g,p[0],p[1],1/D))
    def perna(q,j,p,g,c,s): t.g=g;pb=p+rot(np.array([-2,14.]),g*.5);tubo(q,j,pb,128,90,84,c,t,s,ponta=False);u=(pb-j)/np.linalg.norm(pb-j);v=np.array([-u[1],u[0]]);B0,B1=pb-v*42,pb+v*42;t.poli([B0-u*30,B1-u*30,B1,B0],c,False);t.lin(bez(B0,pb+u*7,B1),6);t.lin(bez(B0-u*30,pb-u*24,B1-u*30),3.4,al=False)
    # tronco: base gira no quadril
    piv=np.array([380.,560.]);tx,ty=hx+4,hy-46;ce=lambda P,a=ln,dx=0:np.array([tx+dx,ty])+rot(np.array(P,float)-piv,a)
    os_=ce((452,316))+[7*tw,0];on=ce((226,306))+[-9*tw,0]
    def braco_(o,s,fren,cor,som,mao,k):
        a=R_(-5+braco*23*fren);fa=a+R_(12+braco*11*max(0,k+.25))
        if corre: a=R_(-12+46*fren);fa=a+R_(92+16*k)
        if maos: a,fa=[R_(v) for v in maos[0 if s[0]==1 else 1]]
        cv=o+168*np.array([math.sin(a),math.cos(a)]);p=cv+150*np.array([math.sin(fa),math.cos(fa)]);u=(p-cv)/np.linalg.norm(p-cv);h=fa-R_(4)+R_(9)*(-k)
        im,al=PC['mao'];cM=(im*np.array(s)).astype(np.uint8);hp=p+u*8;t.cola(cM,al,gira(226*D,660*D,-h,hp[0],hp[1],.80/D));v=np.array([-u[1],u[0]]);t.poli([p-u*8-v*25,p-u*8+v*25,p+u*13+v*24,p+u*13-v*24],[c*s[0] for c in BR]);t.lin([p-u*8-v*25,p+u*13-v*24,p+u*13+v*24,p-u*8+v*25],5)
        tubo(o,cv,p,86,72,60,cor,t,som,traz=1,e=6);
        w0=np.array([-(cv-o)[1],(cv-o)[0]])/168;d0=(cv-o)/168;k=np.linspace(0,np.pi,16);K=np.array([o+w0*43*math.cos(q)-d0*30*math.sin(q) for q in k]);t.poli(np.vstack([K,[o-w0*43+d0*6,o+w0*43+d0*6]]),cor);t.lin(np.vstack([o+w0*43+d0*14,K,o-w0*43+d0*14]),6);return o
    kl=math.cos(2*math.pi*(f-.02-.05))
    braco_(os_,(.72,.70,.72),tw,PALS,(88,106,124),0,kl)
    perna(ql,jl,l,gl,CALS,(52,57,68));sapato(l,gl,1)
    # quadril
    pv=lambda P:np.array([hx,hy])+rot(np.array(P,float)-[380,606],ln*.4)
    t.poli([pv(p) for p in spl([(292,512),(470,512),(484,580),(452,640),(390,660),(310,664),(284,600)],6,True)],CAL);t.lin([pv(p) for p in spl([(470,512),(482,570),(474,610)])],6)
    t.lin([pv(p) for p in spl([(286,560),(286,612),(312,662),(352,664)])],6)
    sapato(n,gn,0);perna(qn,jn,n,gn,CAL,CALS);t.poli([qn+rot(np.array(p,float),0) for p in((-50,-60),(50,-60),(50,0),(30,22),(-10,30),(-50,6))],CAL,False)
    im,a=PC['tro'];tr=ce(piv);t.cola(im,a,gira(piv[0]*D,piv[1]*D,ln,tr[0],tr[1],1/D))
    # cabeça estabilizada
    pc=ce((345,232));gc=ln*.35+R_(1.3*math.sin(4*math.pi*(f-.12)))+cab;im,a=PC['cab'];M=gira(345*D,232*D,gc,pc[0],pc[1],1/D);t.cola(im,a,M);olhos(t,M,pis,ox,med,boca)
    braco_(on,(1,1,1),-tw,PAL,PALS,0,-kl);A=ce((205,272));t.poli([on+rot(np.array(p,float),ln) for p in((2,-24),(30,-20),(36,14),(20,20),(0,2))],PAL,False);return t
def junto(t,fundo=(150,150,150)): a=t.a[...,None]/255.;return (t.c*a+np.array(fundo)*(1-a)).astype(np.uint8)
if __name__=='__main__':
    L=[];mx=0;m_=sys.argv[1] if len(sys.argv)>1 else 'anda'
    for i in range(8):
        t=ricos(i/8,med=.6,ox=.3) if m_=='anda' else ricos(i/8,560,med=1,modo='corre',boca=.5) if m_=='corre' else ricos(0,pes=(((-46,-57),0.),((60,-57),0.)),maos=[(-6+i*2,20+i*18),(6,30)],med=.6,boca=i/7);mx=max(mx,t.solto);L.append(cv2.resize(junto(t)[:, 300:2300],(480,672),interpolation=cv2.INTER_AREA))
    print('solto',mx);cv2.imwrite('/tmp/claude-0/s/651813703852/scratchpad/p6/m.jpg',np.vstack([np.hstack(L[:4]),np.hstack(L[4:])]))
