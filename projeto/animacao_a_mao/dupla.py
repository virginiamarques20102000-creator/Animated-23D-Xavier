"""dupla.py — o homem de antes do pacto (gordo, bêbado) e o Exu, no mesmo esqueleto desenhado à mão do rico"""
from rico import *
_h=cv2.imread(B+'x_lado_h1.png');_x=cv2.imread(B+'x_lado_e1.png')
# casaco do Exu: azul -> cinza ardósia do vídeo
_c=_x.astype(np.float32);_w=np.clip((_c[...,0]-_c[...,2]-14)/22,0,1)[...,None];_l=_c.mean(2,keepdims=True);_x=np.clip(_c*(1-_w)+(_l*np.array([.94,.80,.74]))*_w,0,255).astype(np.uint8)
_g=((_x.max(2)-_x.min(2).astype(int))<26)&(_x.max(2)>70)&(np.mgrid[0:_x.shape[0],0:_x.shape[1]][0]>560*D)&(np.mgrid[0:_x.shape[0],0:_x.shape[1]][0]<1000*D);_x[_g]=(_x[_g]*.80).astype(np.uint8)
CAS=tuple(int(v) for v in np.median(_x[330*2:350*2,250*2:290*2].reshape(-1,3),0));CASS=tuple(int(v*.72) for v in CAS)
CAM=(226,240,238);CAMS=(178,196,200);CAH=(146,172,196);CAHS=(106,128,150);PH=(74,96,168);PHS=(50,66,126);CX=(84,82,86);CXS=(56,54,60);SEM=(255,255,255)
def _tela(im): t=Tela.__new__(Tela);t.c=im;t.a=np.zeros(im.shape[:2],np.uint8);t.o=np.zeros(2);return t
def _tro(im,m,t,f,y): return im,np.maximum(m*np.maximum(sem_fundo(im,f,10,26),(np.mgrid[0:im.shape[0],0:im.shape[1]][0]>y*D)*1.),t.a.astype(np.float32)/255)
def _ph():
    f=_h[20,20];P={}
    q=[(351,1242),(356,1204),(365,1196),(400,1214),(425,1202),(440,1189),(468,1194),(488,1214),(502,1224),(536,1222),(553,1236),(560,1254),(561,1268),(535,1283),(480,1286),(440,1280),(415,1271),(395,1275),(353,1269)];P['sap']=(_h,masc(_h,np.array(q)*D)*sem_fundo(_h,f,10,26))
    q=[(280,30),(452,30),(456,110),(452,160),(458,176),(468,192),(478,214),(480,246),(464,272),(420,286),(375,282),(338,262),(318,232),(300,200),(284,150)];P['cab']=(_h,masc(_h,np.array(q)*D)*sem_fundo(_h,f,10,26))
    im=_h.copy();t=_tela(im);t.poli([(296,176),(330,235),(362,262),(390,292),(420,312),(436,290),(470,262),(474,222),(440,170)],PHS,False)
    esq=spl([(276,194),(236,214),(200,236),(182,268),(184,330),(186,420),(188,500),(196,566)]);t.poli(np.vstack([[(230,250),(262,300),(262,400),(250,470),(236,520),(226,560)],esq[::-1][:46]]),CAM)
    dr=spl([(476,221),(505,238),(528,268),(540,330),(544,410),(560,460),(569,510),(567,560),(556,584)]);t.poli(np.vstack([[(500,240),(520,300),(528,420),(540,470)],dr[::-1][24:]]),CAM)
    t.poli([(204,470),(236,480),(240,560),(214,566),(196,556),(192,480)],CAMS);t.lin(esq,7);t.lin(dr,7)
    m=masc(im,np.vstack([[(284,150),(300,160),(440,170),(470,215)],dr,[(556,612),(500,632),(440,642),(330,626),(240,604),(198,590)],esq[::-1]])*D);P['tro']=_tro(im,m,t,f,300)
    q=[(133,682),(150,664),(176,656),(204,660),(236,688),(251,734),(240,743),(224,728),(224,760),(230,788),(212,804),(186,800),(146,786),(131,752),(129,715)];h=_h.copy();P['mao']=(h,masc(h,np.array(q)*D));return P
def _pe():
    f=_x[20,20];P={}
    q=[(367,1240),(369,1222),(400,1226),(438,1218),(462,1212),(480,1226),(500,1236),(522,1240),(532,1252),(534,1270),(510,1280),(470,1284),(438,1278),(418,1270),(400,1274),(369,1266)];P['sap']=(_x,masc(_x,np.array(q)*D)*sem_fundo(_x,f,10,26))
    q=[(250,20),(490,20),(486,130),(446,150),(444,190),(458,220),(466,250),(462,300),(440,320),(405,336),(370,326),(335,306),(310,270),(304,225),(286,190),(256,160)];P['cab']=(_x,masc(_x,np.array(q)*D)*sem_fundo(_x,f,10,26))
    im=_x.copy();t=_tela(im);t.poli([(316,250),(455,250),(452,300),(430,335),(404,340),(368,335),(338,318),(318,290)],(60,52,56),False)
    esq=spl([(318,252),(270,272),(224,292),(206,308),(216,370),(228,450),(236,530),(238,612)]);t.poli(np.vstack([[(236,300),(256,360),(268,480),(280,612)],esq[::-1][:46]]),CAS)
    dr=spl([(456,256),(488,272),(506,300),(512,370),(514,460),(520,540),(530,612)]);t.poli(np.vstack([[(476,290),(490,360),(496,480),(500,612)],dr[::-1][:36]]),CAS);t.lin(esq,6);t.lin(dr,6)
    m=masc(im,np.vstack([[(330,240),(450,240)],dr,[(462,612),(458,588),(434,602),(404,570),(374,602),(346,588),(338,612)],esq[::-1]])*D);P['tro']=_tro(im,m,t,f,320);P['mao']=PC['mao'];P['mao2']=PC['mao2'];return P
PH_,PE_=_ph(),_pe()
def rosto_(t,M,q,pis=0.,ox=0.,med=0.,boca=0.,sono=0.):
    A=lambda P:np.stack([M[0][0]*np.asarray(P)[:,0]*D+M[0][1]*np.asarray(P)[:,1]*D+M[0][2],M[1][0]*np.asarray(P)[:,0]*D+M[1][1]*np.asarray(P)[:,1]*D+M[1][2]],1);k=np.linspace(0,2*np.pi,28);el=lambda x,y,a,b:np.stack([x+a*np.cos(k),y+b*np.sin(k)],1)
    if q=='h':
        t.poli(A([(371,122),(380,110),(394,109),(413,120),(416,128),(405,138),(390,143),(374,138)]),PH,False);t.poli(A([(424,126),(436,116),(446,112),(447,126),(444,141),(432,141)]),PH,False);t.lin(A([(441,96),(446,112),(449,124),(446,141)]),4,al=False)
        ab=max(0,(1-pis)*(1-.52*sono)*(1+.5*med))
        for x,y,a,b in((393,131,12.5,7.4),(435.5,132,7.6,7.)):
            if ab<.14: t.lin(A(bez((x-a,y+1),(x,y+5),(x+a,y+1))),4,al=False);continue
            E_=el(x,y,a,b*min(1.35,ab+.35*sono));t.poli(A(E_),(216,230,246) if sono>.2 else (238,243,246),False);ix=x+ox*a*.5;r=min(4.7,b*ab*.95);t.poli(A(el(ix,y+1.4*sono,r*.94,r)),(22,20,24),False);t.poli(A(el(ix+1.3,y-1.4+1.4*sono,1.2,1.2)),SEM,False)
            if sono>.1 and pis<.5: yl=y-b+2*b*(.42*sono);t.poli(A(np.vstack([el(x,y,a+1,b+1)[14:],[(x+a,yl),(x-a,yl)]])),PH,False);t.lin(A([(x-a-1,yl+1),(x,yl-1),(x+a+1,yl+1)]),4.6,al=False);t.lin(A(E_[1:14]),2,al=False)
            else: t.lin(A(E_[14:]),4.6,al=False);t.lin(A(E_[2:13]),2,al=False)
        m=med*6-3*sono;t.lin(A(bez((374,119+m*.7),(390,107-m*.2),(415,117-m*1.4))),11,al=False,fino=True);t.lin(A(bez((422,117-m*1.4),(434,108-m*.4),(449,113+m*.5))),9,al=False,fino=True)
        if boca>.05: h=5+15*boca;t.poli(A(el(414,186+h*.25,21,4+h*.62)),(36,26,58),False);t.poli(A([(399,184-h*.2),(429,184-h*.2),(425,184+h*.06),(403,184+h*.06)]),(236,240,242),False);t.poli(A(el(414,186+h*.66,11,h*.2)),(86,82,176),False);t.lin(A(el(414,186+h*.25,21,4+h*.62)),3,al=False);t.lin(A(bez((386,186),(414,165),(442,180))),15,al=False,fino=True)
    else:
        if pis>.4:
            t.poli(A(el(376,174,17,11)),PH,False);t.poli(A(el(416,172,10,10)),PH,False);t.lin(A(bez((360,173),(376,184),(392,172))),5,al=False);t.lin(A(bez((407,171),(416,181),(425,170))),4,al=False);t.lin(A(bez((358,163),(376,158),(394,166))),4,al=False,fino=True)
        if boca>.05: h=5+15*boca;t.poli(A(el(399,236+h*.35,15,4+h*.6)),(34,24,54),False);t.poli(A([(388,234-h*.12),(410,234-h*.12),(407,234+h*.1),(391,234+h*.1)]),(232,238,240),False);t.poli(A(el(399,237+h*.72,8,h*.18)),(84,80,170),False);t.lin(A(el(399,236+h*.35,15,4+h*.6)),3,al=False)
def garrafa(t,p,a,cheio=.5):
    u=np.array([math.sin(a),math.cos(a)]);v=np.array([u[1],-u[0]]);q=lambda x,y:p+(v*x+u*y)*1.42;c=[q(*z) for z in((-9,-62),(9,-62),(9,-24),(24,4),(25,92),(-25,92),(-24,4),(-9,-24))];t.poli(c,(78,120,52));t.poli([q(-21,40),q(21,40),q(22,88),q(-22,88)],(120,190,214),False);t.poli([q(14,2),q(20,8),q(20,34),q(14,34)],(170,214,150),False);t.poli([q(-10,-70),q(10,-70),q(10,-58),q(-10,-58)],(60,84,120));t.lin(c+[c[0]],6);t.lin([q(-24,40),q(24,40)],4,al=False);t.lin([q(-10,-70),q(10,-70),q(10,-58),q(-10,-58),q(-10,-70)],4)
def mao_(t,P,n,p,h,piv,e,s=1.): im,al=P[n];t.cola(im if s==1. else (im*np.array([s,s*.97,s])).astype(np.uint8),al,gira(piv[0]*D,piv[1]*D,-h,p[0],p[1],e/D))
def pernas_(t,cfg,f,passo,pes,hx,hy,tw,PRO):
    (n,gn),(l,gl)=pes if pes else (pe(f,passo),pe(f+.5,passo));n=np.array(n,float)+[-20,PRO];l=np.array(l,float)+[20,0];qn=np.array([hx+cfg['qn']+12*tw,hy+10+PRO*.5]);ql=np.array([hx+cfg['ql']-12*tw,hy+PRO*.1]);jn,_n=ik(qn,n,*cfg['leg'],1);jl,_l=ik(ql,l,*cfg['leg'],1);t.solto=max(np.hypot(*(_n-n)),np.hypot(*(_l-l)));t.pes=[(l[0],0,-l[1]-57),(n[0],26,-n[1]-31)];return n,gn,l,gl,qn,ql,jn,jl
def braco2(o,a,fa,L): cv=o+L[0]*np.array([math.sin(a),math.cos(a)]);return cv,cv+L[1]*np.array([math.sin(fa),math.cos(fa)])
def alcanca(o,p,L): cv,p=ik(o,p,L[0],L[1],-1);return cv,p
def capa_(t,o,cv,w,cor,L,e=6): w0=np.array([-(cv-o)[1],(cv-o)[0]])/L;d0=(cv-o)/L;k=np.linspace(0,np.pi,16);K=np.array([o+w0*w/2*math.cos(q)-d0*w*.36*math.sin(q) for q in k]);t.poli(np.vstack([K,[o-w0*w/2+d0*6,o+w0*w/2+d0*6]]),cor);t.lin(np.vstack([o+w0*w/2+d0*14,K,o-w0*w/2+d0*14]),e)
CH=dict(qn=-66,ql=74,leg=(268,264));CE=dict(qn=-46,ql=50,leg=(264,262))
def homem(f=0,passo=250,inc=2.,cab=0.,pes=None,mn=None,ml=None,garr=None,dy=0.,hx=0.,braco=1.,bebe=0.,**ro):
    """mn/ml: (ângulo do braço, do antebraço) de perto/longe; garr: ângulo da garrafa na mão de longe"""
    t=Tela(1300,1420,600,1350);dy=dy-(13 if pes else 0);c2=math.cos(4*math.pi*(f-.045)) if not pes else 0;hy=-(57+512-11*c2)+dy;tw=0 if pes else math.cos(2*math.pi*(f-.02));ln=R_(inc);n,gn,l,gl,qn,ql,jn,jl=pernas_(t,CH,f,passo,pes,hx,hy,tw,26)
    def perna(q,j,p,g,c,s,pl,ps,es):
        a=p+rot(np.array([0,4.]),g);k=j+(p-j)*.70;u=(k-j)/np.linalg.norm(k-j);v=np.array([-u[1],u[0]]);im,al=PH_['sap'];t.cola(im if not es else (im*np.array([.72,.70,.70])).astype(np.uint8),al,gira(405*D,1216*D,g,p[0],p[1],1/D));tubo(k-u*30,(k+a)/2,a,58,54,50,pl,t,ps,ponta=False,vinco=False)
        tubo(q,j,k,168,136,122,c,t,s,ponta=False,e=7);B0,B1=k-v*68,k+v*68;t.poli([B0-u*20,B1-u*20,B1+u*20,bez(B1+u*20,k+u*30,B0+u*20)[7],B0+u*20],c);t.lin(np.vstack([B0-u*20,bez(B0+u*20,k+u*30,B1+u*20),B1-u*20,bez(B1-u*20,k-u*10,B0-u*20)]),6)
    piv=np.array([375.,600.]);tx,ty=hx+4,hy-60;ce=lambda P:np.array([tx,ty])+rot(np.array(P,float)-piv,ln);k_=tw;a0=ml or (-6+22*tw*braco,14+22*tw*braco+6)
    ol=ce((520,318))+[5*tw,0];cv,p=braco2(ol,R_(a0[0]),R_(a0[1]),(180,165));h=R_(a0[1])
    if bebe>0:
        bc=ce((430,186))+rot(np.array([0,0.]),0);al=bc+np.array([118,-34+46*(1-bebe)]);cv,p2=alcanca(ol,p*(1-bebe)+(al+[8,30])*bebe,(180,165));p=p2;h=math.atan2(*(p-cv))
    def pint(o,cv,p,h,c,s,pl,ps,k):
        tubo(o,cv,p,96,92,62,pl,t,ps,ponta=False,e=7);mao_(t,PH_,'mao',p-(p-cv)/165*8,h-R_(6),(170,672),.98,k);t.poli([p-(p-cv)/165*16+np.array([-(p-cv)[1],(p-cv)[0]])/165*z for z in(-26,26)]+[p+np.array([-(p-cv)[1],(p-cv)[0]])/165*z for z in(24,-24)],pl,False)
        m=o+(cv-o)*.66;tubo(o,o+(cv-o)*.35,m,124,124,122,c,t,s,ponta=False,vinco=False,e=7);u=(cv-o)/180;v=np.array([-u[1],u[0]]);q=[m-v*66-u*16,m+v*66-u*16,m+v*64+u*14,m-v*64+u*14];t.poli(q,c);t.lin(q+[q[0]],6);capa_(t,o,cv,124,c,180,7)
    perna(ql,jl,l,gl,CAHS,(76,94,112),PHS,(38,50,100),1)
    if garr is not None: garrafa(t,p+rot(np.array([6,40.]),-h),garr) if bebe<.05 else garrafa(t,p+(p-cv)/165*46,garr*(1-bebe)+bebe*math.atan2(*((p+(p-cv)/165*46)-bc)))
    pint(ol,cv,p,h,CAMS,(140,156,162),PHS,(38,50,100),.76)
    pv=lambda P:np.array([hx,hy])+rot(np.array(P,float)-[375,660],ln*.5);t.poli([pv(p) for p in spl([(222,585),(538,585),(556,640),(530,700),(400,735),(290,730),(210,690),(204,630)],6,True)],CAH);t.lin([pv(p) for p in spl([(552,604),(558,645),(546,692)])],7);t.lin([pv(p) for p in spl([(203,606),(204,655),(214,712)])],7)
    perna(qn,jn,n,gn,CAH,CAHS,PH,PHS,0);t.poli([qn+np.array(p,float) for p in((-66,-70),(76,-60),(74,-4),(44,22),(-20,30),(-66,2))],CAH,False)
    im,a=PH_['tro'];tr=ce(piv);t.cola(im,a,gira(piv[0]*D,piv[1]*D,ln,tr[0],tr[1],1/D));pc=ce((372,232));im,a=PH_['cab'];M=gira(372*D,232*D,ln*.5+cab,pc[0],pc[1],1/D);t.cola(im,a,M);rosto_(t,M,'h',**ro)
    a0=mn or (-5-22*tw*braco,12-22*tw*braco+6);on=ce((196,308))+[-7*tw,0];cv,p=braco2(on,R_(a0[0]),R_(a0[1]),(180,165));pint(on,cv,p,R_(a0[1]),CAM,CAMS,PH,PHS,1.);t.poli([on+rot(np.array(p,float),ln) for p in((6,-24),(40,-20),(52,14),(30,24),(4,4))],CAM,False);return t
def exu(f=0,passo=290,inc=2.,cab=0.,pes=None,mn=None,cajado=True,dy=0.,hx=0.,vento=0.,ml=None,**ro):
    t=Tela(1300,1420,600,1370);dy=dy-(13 if pes else 0);c2=math.cos(4*math.pi*(f-.045)) if not pes else 0;hy=-(57+506-12*c2)+dy;tw=0 if pes else math.cos(2*math.pi*(f-.02));at=0 if pes else math.cos(2*math.pi*(f-.12));ln=R_(inc);n,gn,l,gl,qn,ql,jn,jl=pernas_(t,CE,f,passo,pes,hx,hy,tw,26)
    def perna(q,j,p,g,c,s,es):
        im,al=PE_['sap'];t.cola((im*(.42 if es else .62)).astype(np.uint8),al,gira(402*D,1218*D,g,p[0],p[1],1/D));pb=p+rot(np.array([0,12.]),g*.5);tubo(q,j,pb,120,92,86,c,t,s)
    piv=np.array([395.,600.]);tx,ty=hx+4,hy-70;ce=lambda P:np.array([tx,ty])+rot(np.array(P,float)-piv,ln);bl=R_(8*math.sin(2*math.pi*f)) if not pes else 0
    # forro e aba de trás
    bar=lambda P:ce(P)+[-14*at-vento*14,0]
    def aba(P0,P1,H0,H1,dx0,dx1,c,s,lado):
        a,b=ce(P0),ce(P1);h0=np.array([a[0]+(H0[0]-P0[0])+dx0,ty+(H0[1]-600)]);h1=np.array([b[0]+(H1[0]-P1[0])+dx1,ty+(H1[1]-600)]);E0=bez(a,(a+h0)/2+[(-18 if lado else 8)-dx0*.2,0],h0);E1=bez(b,(b+h1)/2+[(4 if lado else 14)-dx1*.25,0],h1);bb=bez(h0,(h0+h1)/2+[0,14],h1);t.poli(np.vstack([E0,bb,E1[::-1]]),c);t.poli(np.vstack([E0,bb[:7],(E0*.62+E1*.38)[::-1]]),s,False)
        for z in(.34,.62): F=(E0*(1-z)+E1*z)[4:13];t.lin(F,5,al=False,fino=True)
        t.lin(E0,7);t.lin(E1,7);t.lin(bb,7)
    pux=lambda j,q,x0:(j[0]-q[0]-x0)
    fl=np.clip(pux(jl,ql,25)*.55,-50,95);fn=np.clip(pux(jn,qn,25)*.55,-60,90);v=-16*at-vento*22
    t.poli([ce((262,600)),ce((520,600)),ce((520,600))+[14+fl*.5+v,330],ce((262,600))+[-40+v,330]],(44,34,40));t.lin([ce((520,600))+[14+fl*.5+v,330],ce((262,600))+[-40+v,330]],6)
    perna(ql,jl,l,gl,CXS,(38,36,42),1);perna(qn,jn,n,gn,CX,CXS,0);t.poli([ce(p) for p in((330,585),(470,585),(470,690),(400,720),(330,700))],CX,False);t.lin(np.array([ce((404,590)),ce((400,690))]),4,al=False)
    # braço de longe com a bengala
    ol=ce((500,340))+[5*tw,0];L=(185,165)
    if cajado:
        if pes: tip=np.array([hx+250,18.]);mh=np.array([hx+212,hy-64])
        else:
            g=(f+.5)%1;C=2*passo;x0=235;ap=.62;tx_=x0-C*g if g<ap else herm(g,[ap,.72,.9,1],[x0-C*ap,x0-C*ap+60,x0-10,x0]);ty_=18 if g<ap else 18-46*math.sin(math.pi*(g-ap)/(1-ap));tip=np.array([hx+tx_+30,ty_]);mh=np.array([hx+168+.36*(tx_-60),hy-70+5*c2])
        u=(mh-tip)/np.linalg.norm(mh-tip);tp=mh+u*30;v_=np.array([-u[1],u[0]]);Q=[tip-v_*6,tip+v_*6,tp+v_*9,tp-v_*9];t.poli(Q,(44,62,96));t.lin(Q+[Q[0]],5);cv,p=alcanca(ol,mh+[-16,-14],L)
    else: cv,p=braco2(ol,R_((ml or (8,40))[0]),R_((ml or (8,40))[1]),L)
    def manga(o,cv,p,c,s,k,hd,e=6):
        u=(p-cv)/np.linalg.norm(p-cv);v=np.array([-u[1],u[0]]);h=math.atan2(u[0],u[1]);mao_(t,PE_,'mao',p+u*8,h+hd,(226,660),.86,k);t.poli([p-u*8-v*27,p-u*8+v*27,p+u*14+v*26,p+u*14-v*26],tuple(int(x*k) for x in BR));t.lin([p-u*8-v*27,p+u*14-v*26,p+u*14+v*26,p-u*8+v*27],5);tubo(o,cv,p,96,82,68,c,t,s,e=e);capa_(t,o,cv,96,c,L[0],e)
    aba((455,600),(529,600),(494,1000),(574,966),fl+v*.7,fl*.45+v,tuple(int(x*.86) for x in CAS),CASS,0)
    manga(ol,cv,p,CASS,tuple(int(x*.72) for x in CASS),.76,R_(-18 if cajado else -6))
    aba((239,600),(344,600),(165,972),(294,1020),v+fn*.10,v*.6+fn*.8,CAS,CASS,1)
    im,a=PE_['tro'];tr=ce(piv);t.cola(im,a,gira(piv[0]*D,piv[1]*D,ln,tr[0],tr[1],1/D));pc=ce((385,262));im,a=PE_['cab'];M=gira(385*D,262*D,ln*.4+cab,pc[0],pc[1],1/D);t.cola(im,a,M);rosto_(t,M,'e',**ro)
    a0=mn or (-6-20*tw,12-22*tw+4);on=ce((228,342))+[-7*tw,0];cv,p=braco2(on,R_(a0[0]),R_(a0[1]),L);manga(on,cv,p,CAS,CASS,1.,R_(-5));t.poli([on+rot(np.array(p,float),ln) for p in((4,-24),(30,-20),(38,12),(22,20),(2,4))],CAS,False);return t
PAR=(((-46,-57),0.),((60,-57),0.))
if __name__=='__main__':
    L=[];mx=0
    for i in range(6): t=homem(i/6,sono=.7,garr=R_(10+30*0),inc=2+5*math.sin(i));mx=max(mx,t.solto);L.append(cv2.resize(junto(t),(400,437),interpolation=cv2.INTER_AREA))
    for i in range(6): t=exu(i/6);mx=max(mx,t.solto);L.append(cv2.resize(junto(t),(400,437),interpolation=cv2.INTER_AREA))
    L.append(cv2.resize(junto(homem(pes=PAR,ml=(60,160),garr=R_(-60),sono=.4,cab=-.18)),(400,437),interpolation=cv2.INTER_AREA));L+=[cv2.resize(junto(x),(400,437),interpolation=cv2.INTER_AREA) for x in(homem(pes=PAR,med=1,boca=.8,mn=(20,70),ml=(20,60)),exu(pes=PAR,boca=.8,mn=(20,95)),exu(pes=PAR,pis=1,mn=(-5,20)),exu(pes=PAR,mn=(50,80),boca=.4),homem(pes=PAR,pis=1,boca=.3))]
    print('solto',mx);cv2.imwrite('/tmp/claude-0/s/651813703852/scratchpad/p6/m.jpg',np.vstack([np.hstack(L[:6]),np.hstack(L[6:12]),np.hstack(L[12:])]))
