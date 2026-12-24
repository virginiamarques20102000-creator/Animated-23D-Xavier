"""corpo.py — corpos inteiros no traço do rei: o próprio desenho recortado em peças, com a cabeça grande (que pisca, fala e arregala) encaixada"""
from rosto import *
_av=sys.argv;sys.argv=_av[:1]
from boneco import Boneco,Parte
from elenco import curva,poli,linha
sys.argv=_av
fl=lambda a:cv2.GaussianBlur(a,(0,0),.8).astype(np.float32)/255
def mira(a,ax): return cv2.warpAffine(a,np.float32([[-1,0,ax],[0,1,0]]),(768,1344),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE if a.ndim==3 else cv2.BORDER_CONSTANT)
def dupla(im): return cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
class Cabeca(Parte):
    """cabeça grande encaixada no corpo pequeno: P = contorno no desenho grande, (gx,gy)->(cx,cy) ponto de encaixe, e = escala"""
    def __init__(s,n,P,g,c,e,passo=60):
        s.n=n;s.m=np.zeros(base(n)[1].shape,np.uint8);cv2.fillPoly(s.m,[np.array(P,np.int32)],255);s.m=cv2.GaussianBlur(s.m,(0,0),2).astype(np.float32)/255;s.e=e;s.g=np.array(g,float);s.c=np.array(c,float);s.k={};x0,y0=np.maximum(0,np.min(P,0)-90);x1,y1=np.minimum([1536,2688],np.max(P,0)+90);s.cx=(int(x0),int(y0),int(x1),int(y1))
        gx=np.linspace(0,(x1-x0)//2-1,9);gy=np.linspace(0,(y1-y0)//2-1,13);X,Y=np.meshgrid(gx,gy);s.Q=np.stack([X.ravel(),Y.ravel()],1);s.V=(s.Q*2+[x0,y0]-s.g)*e+s.c;s.o=np.array([0,0.]);T=[]
        for j in range(12):
            for i in range(8): a=j*9+i;T+=[(a,a+1,a+9),(a+1,a+10,a+9)]
        s.T=np.array(T,np.int64);s.im=np.zeros((4,4,4),np.float32)
    def pinta(s,P,W,H):
        i,a=rosto(s.k.get('n',s.n),vida=0,**{k:v for k,v in s.k.items() if k!='n'});a=a*s.m;x0,y0,x1,y1=s.cx;q=np.concatenate([i*a[...,None],a[...,None]*255],2)[y0:y1,x0:x1];w,h=(x1-x0)//2,(y1-y0)//2;f=max(1.,s.e*2*s.esc);s.im=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA)
        if s.e*2*s.esc<.5: s.im=cv2.GaussianBlur(s.im,(0,0),.5/(s.e*2*s.esc)*.55)
        return Parte.pinta(s,P,W,H)
    esc=1.
class Corpo(Boneco):
    def cara(s,**k): s.p['cabeca'].k=k
    def desenha(s,W,H,x,y,e,giro=0.,solo=None): s.p['cabeca'].esc=e;return Boneco.desenha(s,W,H,x,y,e,giro)
def _im(n): return cv2.imread(A6+n+'.png')
def homem():
    im=_im('corpo_h2');cl=cv2.GaussianBlur(np.clip((im.min(2).astype(np.float32)-165)/25,0,1),(0,0),1)[...,None];al0=im;im=np.clip(im*(1-cl)+im*np.array([.80,.83,.85])*cl,0,255).astype(np.uint8);al=recorta(al0,[(10,10),(750,10),(10,1000),(750,1000),(384,1200),(384,1000)],14);AX=757;S=lambda P:[(AX-x,y) for x,y in P];cam_=tuple(int(v) for v in im[580,300]);cal=tuple(int(v) for v in im[1000,250]);pele=tuple(int(v) for v in im[600,60])
    # tronco: camisa sem os braços
    t=im.copy();poli(t,[(250,120),(510,120),(470,250),(384,350),(290,250)],pele);lado=[(256,150),(196,178),(168,240),(162,330),(158,420),(130,500),(121,560),(122,610),(140,662)];b=[(140,662),(190,696),(260,712),(384,722)];L=curva(lado+b[1:]);R=np.array(S(L));f=np.zeros(al.shape,np.uint8);poli(f,np.vstack([L,R[::-1],[(470,128),(290,128)]]),(255,))
    poli(t,[(150,200),(200,190),(196,470),(120,520),(120,430)],cam_);poli(t,S([(150,200),(200,190),(196,470),(120,520),(120,430)]),cam_)
    for q in([(196,250),(190,300),(200,360)],[(150,470),(180,480),(214,476)],[(150,500),(176,516),(200,516)]): linha(t,curva(q),5);linha(t,curva(S(q)),5)
    for q in(L,R): linha(t,q,9);linha(f,q,9,255)
    linha(t,curva([(150,668),(200,696),(280,712),(384,718),(480,712),(560,696),(612,668)]),14);linha(f,curva([(150,668),(200,696),(280,712),(384,718),(480,712),(560,696),(612,668)]),14,255)
    # braço
    BR=curva([(236,176),(150,186),(90,240),(44,320),(10,400),(18,440),(16,520),(38,600),(60,680),(38,770),(44,840),(66,900),(110,860),(128,860),(142,780),(134,700),(134,655),(116,590),(128,510),(150,474),(168,420),(200,340),(226,250)]).tolist();bi=im.copy();ba=np.zeros_like(f);poli(ba,BR,(255,));ba=fl(ba)*al;linha(bi,curva([(222,190),(204,280),(176,390),(150,470)]),5)
    # pernas
    pi=im.copy();pa=al.copy();poli(pi,[(150,640),(608,640),(626,760),(130,760)],cal);pa[640:760]=0;poli_=np.zeros_like(f);poli(poli_,[(152,660),(606,660),(622,760),(136,760)],(255,));pa=np.maximum(pa,fl(poli_));linha(pi,[(384,700),(384,905)],5)
    PR=[(136,640),(384,640),(384,906),(388,930),(380,1060),(330,1170),(322,1260),(310,1330),(120,1330),(130,1240),(170,1190),(195,1100),(170,1000),(136,900),(134,800),(140,700)];PL=[(622,640),(384,640),(384,906),(388,930),(392,1060),(440,1170),(446,1260),(456,1330),(660,1330),(650,1240),(600,1190),(570,1100),(600,1000),(626,900),(630,800),(618,700)]
    P=dict(tronco=[(0,0),(767,0),(767,760),(0,760)]);P['braco.R']=BR;P['braco.L']=S(BR);P['perna.R']=PR;P['perna.L']=PL
    J=dict(hips=(384,760),meio=(384,560),neck=(384,250),head=(384,215));J.update({'ombro.R':(150,262),'cotovelo.R':(72,490),'pulso.R':(96,682),'mao.R':(86,800),'coxa.R':(262,800),'joelho.R':(268,1050),'pe.R':(262,1230),'ponta.R':(215,1305),'coxa.L':(500,800),'joelho.L':(500,1050),'pe.L':(504,1230),'ponta.L':(560,1305)})
    for k in('ombro','cotovelo','pulso','mao'): J[k+'.L']=(AX-J[k+'.R'][0],J[k+'.R'][1])
    b=Corpo(im,al,J,P,abre=.12,barriga=((384,600),170,120),fonte={'tronco':(t,fl(f)),'braco.R':(bi,ba),'braco.L':(mira(bi,AX),mira(ba,AX)),'perna.R':(pi,pa),'perna.L':(pi,pa)},larg=60)
    b.p['cabeca']=Cabeca('homem',[(1536,0),(0,0),(0,880),(300,880),(330,1330),(330,1560),(370,1760),(470,1960),(660,2060),(860,2130),(1040,2110),(1210,2010),(1390,1960),(1440,1800),(1500,1500),(1536,1100)],(900,1700),(384,228),.158);return b
def exu():
    im=_im('corpo_e1');al=recorta(im,[(10,10),(750,10),(20,900),(750,900),(20,1330),(750,1330),(382,1090)],14);AX=800;S=lambda P:[(AX-x,y) for x,y in P];cas=tuple(int(v) for v in im[760,250]);cas2=tuple(int(v) for v in im[420,300]);cal=(30,25,28)
    t=im.copy();f=np.zeros(al.shape,np.uint8)
    poli(t,[(446,470),(520,440),(560,440),(560,640),(456,640),(440,560)],cas);poli(t,[(430,480),(446,470),(446,560),(420,556)],tuple(int(v) for v in im[450,400]));poli(t,[(340,540),(456,540),(456,640),(340,640)],cal);poli(t,[(350,500),(446,500),(440,552),(420,556),(400,528),(386,564),(352,552)],tuple(int(v) for v in im[450,400]));linha(t,[(350,552),(386,564),(400,530),(420,556),(442,550)],5)
    e_=curva([(262,262),(280,300),(280,420),(278,520),(276,640)]);d_=curva([(520,262),(508,300),(508,420),(514,520),(520,640)]);poli(t,np.vstack([d_,[(620,640),(620,240),(520,250)]]),cas2);linha(t,curva([(446,300),(444,420),(452,520),(460,640)]),6);linha(t,curva([(348,300),(352,420),(344,520),(340,640)]),6)
    poli(f,np.vstack([[(340,215),(262,262)],e_,d_[::-1],[(520,262),(455,215)]]),(255,));linha(t,e_,7);linha(t,d_,7);linha(f,e_,7,255);linha(f,d_,7,255)
    # abas do casaco
    A1=curva([(278,540),(262,680),(236,820),(221,940)]).tolist()+[(228,968),(274,1010)]+curva([(276,1000),(296,900),(326,780),(342,660),(344,540)]).tolist();A2=curva([(452,540),(462,680),(466,820),(470,988)]).tolist()+[(556,966)]+curva([(556,966),(544,820),(532,680),(516,540)]).tolist();c2=im.copy();cb=np.zeros_like(f)
    for A in(A1,A2): poli(c2,A,cas);poli(cb,A,(255,))
    for A in(A1,A2): linha(c2,A,8);linha(cb,A,8,255)
    for q in([(300,640),(284,760),(262,900)],[(500,640),(508,780),(520,930)],[(486,700),(490,800),(492,900)]): linha(c2,curva(q),4)
    # forro escuro atrás
    c1=np.zeros_like(im);c1[:]=(40,24,40);ca=np.zeros_like(f);V=curva([(290,540),(262,800),(250,960)]).tolist()+[(540,950)]+curva([(540,950),(530,800),(506,540)]).tolist();poli(ca,V,(255,));linha(c1,V,8)
    # pernas
    pi=im.copy();poli(pi,[(322,540),(396,540),(390,900),(300,900)],cal);poli(pi,[(388,540),(474,540),(470,900),(388,900)],(24,20,23));esc_=((im.max(2)<96)&(np.mgrid[0:1344,0:768][0]>600)).astype(np.float32);esc_=cv2.GaussianBlur(esc_,(0,0),1)[...,None];pi=np.ascontiguousarray((pi*(1-esc_)+im*esc_).astype(np.uint8));m1=np.zeros_like(f);m2=np.zeros_like(f)
    LR=curva([(322,560),(306,760),(296,900),(290,1040),(284,1140),(278,1200)]).tolist()+[(282,1240),(228,1290),(232,1316),(322,1312),(334,1286),(356,1280)]+curva([(356,1280),(358,1180),(370,1020),(384,880),(392,740),(396,560)]).tolist();LL=curva([(476,560),(472,760),(470,900),(462,1050),(454,1160)]).tolist()+[(452,1200),(470,1230),(518,1262),(516,1286),(440,1286),(372,1270)]+curva([(372,1270),(372,1180),(384,1050),(392,900),(388,740),(384,560)]).tolist()
    for M_,Q in((m1,LR),(m2,LL)): poli(M_,Q,(255,));linha(pi,Q,6)
    BR=curva([(286,240),(248,262),(222,340),(216,390),(180,460),(174,560),(168,660),(172,680),(134,760),(116,830),(140,858),(176,830),(192,770),(238,772),(236,740),(222,680),(228,640),(238,560),(252,510),(282,430),(290,330)]).tolist();bi=im.copy();ba=np.zeros_like(f);poli(ba,BR,(255,));poli(bi,[(172,765),(196,752),(196,860),(170,860)],tuple(int(v) for v in im[720,190]));linha(bi,curva([(284,300),(280,430),(254,506),(238,560),(228,640)]),6);ba=fl(ba)*np.maximum(al,(np.mgrid[0:1344,0:768][0]<660)*1.)
    P=dict(tronco=[(0,0),(767,0),(767,650),(0,650)],forro=[(0,540),(767,540),(767,1100),(0,1100)],abas=[(0,540),(767,540),(767,1100),(0,1100)]);P['braco.R']=BR;P['braco.L']=S(BR);P['perna.R']=[(0,0),(767,0),(767,1343),(0,1343)];P['perna.L']=P['perna.R']
    J=dict(hips=(396,640),meio=(396,470),neck=(396,235),head=(396,215));J.update({'ombro.R':(258,300),'cotovelo.R':(214,490),'pulso.R':(196,668),'mao.R':(160,790),'coxa.R':(346,680),'joelho.R':(336,960),'pe.R':(318,1225),'ponta.R':(262,1300),'coxa.L':(432,680),'joelho.L':(424,960),'pe.L':(412,1225),'ponta.L':(480,1285)})
    for k in('ombro','cotovelo','pulso','mao'): J[k+'.L']=(AX-J[k+'.R'][0],J[k+'.R'][1])
    b=Corpo(im,al,J,P,abre=.06,fonte={'tronco':(t,fl(f)),'braco.R':(bi,ba),'braco.L':(mira(bi,AX),mira(ba,AX)),'perna.R':(pi,fl(m1)),'perna.L':(pi,fl(m2)),'forro':(c1,fl(ca)),'abas':(c2,fl(cb))},larg=44);b.pano=560
    b.p['cabeca']=Cabeca('exu',[(1536,0),(0,0),(0,1000),(250,1060),(270,1330),(430,1380),(470,1600),(545,1800),(700,2010),(860,2070),(1010,2030),(1090,1850),(1110,1560),(1180,1350),(1300,1000),(1536,800)],(800,1700),(392,222),.128);return b
def rico():
    im=_im('corpo_r1');al=recorta(im,[(10,10),(750,10),(10,1000),(750,1000),(385,1000),(400,1300)],14);AX=788;S=lambda P:[(AX-x,y) for x,y in P];hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int);pal=((hsv[...,0]>12)&(hsv[...,0]<24)&(hsv[...,1]>70)&(hsv[...,2]>150))
    m=cv2.GaussianBlur(pal.astype(np.float32),(0,0),.7)[...,None];im=np.clip(im*(1-m)+(im*np.array([1.20,.94,.86]))*m,0,255).astype(np.uint8);pano=tuple(int(v) for v in im[420,470]);pele=tuple(int(v) for v in im[105,345]);cal=tuple(int(v) for v in im[800,300]);pp=tuple(int(v) for v in im[665,215])
    t=im.copy();f=np.zeros(al.shape,np.uint8);poli(t,[(340,120),(440,120),(436,200),(384,236),(350,205)],pele);poli(t,[(346,250),(386,228),(428,250),(400,330),(350,440),(338,360)],(226,236,240))
    for q in([(352,205),(362,245),(384,232)],[(384,232),(402,262),(436,190)]): poli(t,[*q],(250,252,254));linha(t,[*q,q[0]],5)
    linha(t,curva([(384,262),(378,340),(352,436)]),4)
    for w_,c in((12,(16,12,16)),(6,(60,170,225))): cv2.polylines(t,[curva([(352,236),(360,300),(376,338),(396,300),(418,232)]).astype(np.int32)],False,c,w_,cv2.LINE_AA)
    cv2.circle(t,(376,348),17,(16,12,16),-1,cv2.LINE_AA);cv2.circle(t,(376,348),12,(50,165,228),-1,cv2.LINE_AA)
    e_=curva([(278,246),(292,300),(302,380),(300,470),(286,560),(272,664)]);d_=curva([(500,226),(498,290),(502,400),(484,470),(480,550),(488,632)]);poli(t,np.vstack([e_[:60],[(240,664),(240,240)]]),pano);poli(t,np.vstack([d_,[(640,632),(640,200),(500,222)]]),pano);poli(t,[(470,560),(500,560),(500,640),(470,640)],pano)
    poli(f,np.vstack([[(348,170),(348,205),(320,224)],e_,[(278,676),(306,686),(330,672),(352,590),(372,574),(430,632),(460,624)],d_[::-1],[(446,196),(436,170)]]),(255,))
    for q in(e_,d_,[(272,664),(280,680),(306,688),(330,672),(352,585)],[(372,574),(400,612),(430,634),(460,624),(488,612)]): linha(t,np.array(q),7);linha(f,np.array(q),7,255)
    BR=curva([(300,232),(276,248),(262,310),(262,350),(246,420),(226,500),(218,560),(200,606),(202,628),(186,672),(212,718),(258,712),(258,694),(242,660),(250,624),(270,570),(290,500),(304,430),(310,340),(312,270)]).tolist();bi=im.copy();ba=np.zeros_like(f);poli(bi,[(290,240),(320,240),(320,560),(276,560),(296,480),(304,380)],pano);poli(ba,BR,(255,));linha(bi,curva([(308,300),(304,420),(290,500),(270,572),(252,622)]),6);ba=fl(ba)*np.maximum(al,(np.mgrid[0:1344,0:768][0]<620)*1.)
    pi=im.copy();poli(pi,[(272,600),(380,600),(376,760),(268,760)],cal);poli(pi,[(376,600),(490,600),(490,700),(376,760)],cal);linha(pi,curva([(376,640),(372,720),(368,800)]),6);m1=np.zeros_like(f);m2=np.zeros_like(f)
    poli(m1,[(278,600),(384,600),(382,780),(352,880),(354,950),(372,1040),(368,1100),(374,1190),(376,1286),(300,1294),(262,1312),(176,1304),(176,1274),(274,1226),(290,1100),(250,920),(256,700)],(255,));poli(m2,[(368,600),(486,600),(494,700),(498,920),(518,1030),(506,1140),(516,1190),(516,1330),(470,1343),(420,1335),(434,1250),(426,1200),(430,1090),(402,990),(374,800)],(255,));pa1=fl(m1)*np.maximum(al,(np.mgrid[0:1344,0:768][0]<700)*1.);pa2=fl(m2)*np.maximum(al,(np.mgrid[0:1344,0:768][0]<700)*1.)
    P=dict(tronco=[(0,0),(767,0),(767,720),(0,720)]);P['braco.R']=BR;P['braco.L']=S(BR);P['perna.R']=[(0,0),(767,0),(767,1343),(0,1343)];P['perna.L']=P['perna.R']
    J=dict(hips=(384,650),meio=(384,470),neck=(388,225),head=(388,205));J.update({'ombro.R':(292,278),'cotovelo.R':(268,450),'pulso.R':(226,616),'mao.R':(214,690),'coxa.R':(326,690),'joelho.R':(310,940),'pe.R':(322,1225),'ponta.R':(225,1290),'coxa.L':(438,690),'joelho.L':(452,950),'pe.L':(464,1235),'ponta.L':(468,1325)})
    for k in('ombro','cotovelo','pulso','mao'): J[k+'.L']=(AX-J[k+'.R'][0],J[k+'.R'][1])
    b=Corpo(im,al,J,P,abre=.08,fonte={'tronco':(t,fl(f)),'braco.R':(bi,ba),'braco.L':(mira(bi,AX),mira(ba,AX)),'perna.R':(pi,pa1),'perna.L':(pi,pa2)},larg=42)
    b.p['cabeca']=Cabeca('rico',[(0,0),(1536,0),(1536,700),(1240,700),(1190,920),(1120,970),(1092,1130),(1010,1190),(960,1330),(860,1436),(750,1430),(680,1330),(610,1190),(530,1090),(505,920),(420,880),(400,640),(0,600)],(820,1380),(388,226),.172);return b
def bengala(L=620):
    im=np.zeros((60,L,3),np.uint8);f=np.zeros((60,L),np.uint8);P=[(30,30),(L-20,30)];cv2.line(f,*P,255,22,cv2.LINE_AA);cv2.line(im,*P,(20,16,20),22,cv2.LINE_AA);cv2.line(im,(34,27),(L-24,27),(52,60,92),9,cv2.LINE_AA);cv2.circle(f,(30,30),24,255,-1,cv2.LINE_AA);cv2.circle(im,(30,30),24,(20,16,20),-1,cv2.LINE_AA);cv2.circle(im,(28,27),16,(90,190,225),-1,cv2.LINE_AA);a=f.astype(np.float32)[...,None]/255;return dict(im=np.concatenate([im*a,a*255],2).astype(np.float32),c=(46,30))
if __name__=='__main__':
    b=globals()[sys.argv[1]]();L=[]
    for q in([('A_TPose',0,1)],[('Idle_Loop',0,1)],[('Walk_Loop',.35,1)],[('Walk_Formal_Loop',.7,1)],[('Sprint_Loop',.1,1)],[('Sprint_Loop',.45,1)],[('Dance_Loop',.3,1)],[('Consume',.7,1)],[('Zombie_Walk_Fwd_Loop',.4,1)],[('Idle_No_Loop',.8,1)],[('Fixing_Kneeling',2.5,1)],[('Sitting_Idle_Loop',.5,1)]):
        b.y=0;b.lx=0;b.reini=True;b.cara(medo=.6,fala=.4);b.anda(q);i,a=b.desenha(500,760,250,730,.5);L.append(i*a[...,None]+np.array([110,130,90])*(1-a[...,None]))
    cv2.imwrite(B_+'/p6/m.jpg',np.vstack([np.hstack(L[:6]),np.hstack(L[6:])]).astype(np.uint8))
