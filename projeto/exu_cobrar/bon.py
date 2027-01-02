"""bon.py — bonecos desenhados de "O Exu veio cobrar": olhos, boca, virada de cabeça. Coordenadas do desenho em 768 x 2"""
import sys,os,cv2,numpy as np,math
B_='/tmp/claude-0/s/651813703852/scratchpad';sys.path[:0]=[B_+'/p3',B_+'/p2',B_+'/k3']
os.chdir(B_+'/ia')
import desenho as DS
from desenho import olho,_curva,_lin,_pol,TINTA
from filme import vira,cabeca,respira_
import folha as FO;FO.A=B_+'/p3/a/'
A=B_+'/p3/a/';_C={};GG={}
def grade(s):
    if s not in GG: GG[s]=np.mgrid[:s[0],:s[1]].astype(np.float32)
    return GG[s]
def base(n):
    if n not in _C:
        f=A+f'l_{n}.png';x=A+f'x_l_{n}.png';a=cv2.imread(x) if os.path.exists(x) else cv2.resize(cv2.imread(f),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);m=cv2.imread(A+f'l_{n}_m.png',0);h,w=a.shape[:2];_C[n]=a,np.clip(cv2.GaussianBlur(cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC),(0,0),1.6).astype(np.float32)/255*1.3-.2,0,1)
    return _C[n]
P2=lambda L:[(x*2,y*2) for x,y in L]
def pele(o,P,cor=None):
    """apaga o olho antigo com a cor da pele em volta"""
    P=np.array(P2(P),np.int32);m=np.zeros(o.shape[:2],np.uint8);cv2.fillPoly(m,[P],255,cv2.LINE_AA)
    k=cv2.GaussianBlur(m,(0,0),1.5)[...,None].astype(np.float32)/255;o[:]=(o*(1-k)+np.array(cor,np.float32)*k).astype(np.uint8)
def queixo(o,cx,cy,r,d,alt,larg,dente=False,cor=(38,24,52)):
    """abre a boca: o queixo desce d px a partir da linha cy"""
    x0,x1,y0,y1=int(cx-r*1.7),int(cx+r*1.7),int(cy),int(cy+alt);h=y1-y0;yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);w=np.clip((yy-cy)/(1+d),0,1)*np.clip((y1-yy)/(alt*.55),0,1)*np.exp(-((xx-cx)/r)**4);o[y0:y1,x0:x1]=cv2.remap(o,xx,yy-d*w,cv2.INTER_CUBIC)
    c=(int(cx*16),int((cy+d*.42)*16));q=(int(larg*(1-.12*d/60)*16),int((2+d*.52)*16));cv2.ellipse(o,c,q,0,0,360,cor,-1,cv2.LINE_AA,4)
    if dente and d>10: cv2.ellipse(o,(c[0],int((cy+d*.12)*16)),(int(larg*.72*16),int(d*.16*16)),0,0,360,(226,234,238),-1,cv2.LINE_AA,4)
    cv2.ellipse(o,c,q,0,0,360,TINTA,7,cv2.LINE_AA,4)
def homem(t,ab=.6,gx=0.,gy=0.,fala=0.,medo=0.,yaw=0.,pit=0.,ang=0.,vida=1.):
    i,a=base('homem');o=i.copy();c=(134,172,238)
    if medo>0:
        y0,y1,x0,x1=700,860,460,1240;yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);w=np.exp(-((xx-840)/230)**4)*np.clip((yy-y0)/40,0,1)*np.clip((y1-yy)/50,0,1);o[y0:y1,x0:x1]=cv2.remap(o,xx,yy+20*medo*w,cv2.INTER_CUBIC)
    pele(o,[(288,417),(352,415),(372,428),(396,442),(388,458),(340,462),(300,458)],c);pele(o,[(474,428),(492,420),(530,418),(562,436),(562,456),(530,466),(490,462)],c)
    k=8*medo
    L=((294,443),(312,455),(337,458),(362,453),(388,447));U=((292,441),(312,426-k*.6),(337,418-k*.7),(364,426-k*.4),(390,446));L2=((476,447),(495,460),(522,464),(545,459),(560,450));U2=((474,445),(492,430-k*.5),(520,421-k*.7),(546,429-k*.6),(562,449))
    for l,u in((L,U),(L2,U2)):
        if ab>.06: olho(o,P2(l),P2(u),ab,gx,gy,(52,78,120),27-5*medo)
        else: _lin(o,_curva(P2(l)),TINTA,9,14)
    if fala>.03: queixo(o,860,1484,210,58*fala,640,140,False)
    i,a=vira(o,a,yaw+.16*vida*DO(t),pit-.10*fala+.10*vida*DO(t,2),c=(800,1000),r=(350,640),nariz=(860,1180),k=60);i,a=cabeca(i,a,ang+.012*vida*DO(t,4),0,0,1950,560);return respira_(i,t,1700,.014,2.3+1.4*medo),respira_(a,t,1700,.014,2.3+1.4*medo)
def DO(t,s=0.): return .5*math.sin(t*1.13+s)+.3*math.sin(t*2.07+s*2.3)+.2*math.sin(t*3.3+s*1.7)
OLE=((716,576),(870,570))
def exu(t,br=1.,fala=0.,riso=0.,yaw=0.,pit=0.,ang=0.,pisca=0.,vida=1.):
    """br = brasa dos olhos"""
    i,a=base('exu');o=i.astype(np.uint8).copy();y0,y1,x0,x1=520,620,640,930
    if 'e' not in _C:
        s=i[y0:y1,x0:x1];m=((s.min(2)>105)).astype(np.float32);_C['e']=cv2.GaussianBlur(m,(0,0),1.)[...,None]
    m=_C['e'];q=np.array([40,95,255],np.float32)*(.25+.75*br);
    if pisca: m=m*(1-pisca);o[y0:y1,x0:x1]=(o[y0:y1,x0:x1]*(1-_C['e'])+np.array([26,22,24])*_C['e']).astype(np.uint8)
    o[y0:y1,x0:x1]=(o[y0:y1,x0:x1]*(1-m)+q*m).astype(np.uint8)
    if riso>.02:
        y0,y1,x0,x1=690,830,690,900;yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);w=np.clip(np.abs(xx-797)/70,0,1)**2*np.exp(-((yy-752)/34)**2)*np.clip((103-np.abs(xx-795))/30,0,1);o[y0:y1,x0:x1]=cv2.remap(o,xx+np.sign(xx-797)*-6*riso*w,yy+20*riso*w,cv2.INTER_CUBIC)
    if fala>.03: queixo(o,797,758,95,30*fala,260,54-6*fala,True)
    i,a=vira(o,a,yaw+.12*vida*DO(t),pit-.08*fala+.08*vida*DO(t,2),c=(795,560),r=(170,330),nariz=(797,680),k=26);i,a=cabeca(i,a,ang+.010*vida*DO(t,4),0,0,930,220);return respira_(i,t,1000,.010,1.5),respira_(a,t,1000,.010,1.5)
def mulher(t,ab=1.,gx=0.,gy=0.,fala=0.,yaw=0.,pit=0.,ang=0.):
    i,a=base('mulher');o=i.copy();c=(112,146,206)
    pele(o,[(274,428),(290,412),(320,405),(350,412),(368,436),(368,452),(330,464),(288,456)],c);pele(o,[(428,444),(436,424),(462,408),(496,410),(516,426),(514,448),(480,462),(440,456)],c)
    for l,u in((((279,435),(295,448),(318,454),(345,452),(364,444)),((277,433),(295,418),(318,413),(342,420),(366,443))),(((436,441),(450,450),(475,454),(498,446),(509,434)),((434,439),(450,422),(472,414),(495,419),(511,432)))):
        if ab>.06: olho(o,P2(l),P2(u),ab,gx,gy,(34,44,74),32)
        else: _lin(o,_curva(P2(l)),TINTA,9,14)
    if fala>.03: queixo(o,798,1232,120,44*fala,300,88-14*fala,True,(40,26,70))
    i,a=vira(o,a,yaw+.12*DO(t),pit-.10*fala+.08*DO(t,2),c=(800,1000),r=(300,470),nariz=(800,1080),k=50);i,a=cabeca(i,a,ang+.012*DO(t,3),0,0,1500,420);return respira_(i,t,1500,.010,2.),respira_(a,t,1500,.010,2.)
def prepara_():
    for n in('homem','exu','mulher'):
        o,k=FO.pega(n);cv2.imwrite(A+f'l_{n}.png',o.astype(np.uint8));cv2.imwrite(A+f'l_{n}_m.png',k*255)
if __name__=='__main__':
    os.chdir(B_);prepara_() if not os.path.exists(A+'l_exu.png') or 'p' in sys.argv else None;_C.clear();R=[]
    f=np.array([70,52,40])
    for g,ks in((homem,(dict(ab=.6),dict(ab=1,medo=1,fala=.9,yaw=.7),dict(ab=0,yaw=-.8,gx=-.5))),(exu,(dict(),dict(fala=.9,yaw=.6),dict(riso=1.,yaw=-.7,br=.5))),(mulher,(dict(),dict(fala=.8,yaw=.7,gx=.5),dict(ab=0,fala=.3)))):
        for k in ks: i,a=g(1.,**k);v=i*a[...,None]+f*(1-a[...,None]);v=v[250:1950,100:1480] if g is not exu else v[150:1000,450:1140];R.append(cv2.resize(v.astype(np.float32),(420,517),interpolation=cv2.INTER_AREA))
    cv2.imwrite('p3/m.jpg',np.vstack([np.hstack(R[:3]),np.hstack(R[3:6]),np.hstack(R[6:])]))
