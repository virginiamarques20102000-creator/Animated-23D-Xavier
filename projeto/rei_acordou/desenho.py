"""desenho.py — closes desenhados à mão (arte da parte 1): rei acordado e a moça, com olhos, boca e virada de cabeça"""
import cv2,numpy as np,math,os,sys
B_='/tmp/claude-0/s/651813703852/scratchpad'
sys.path.append(B_+'/k3')
TINTA=(24,17,21)
def _curva(P,n=26):
    P=np.array(P,float);t=np.linspace(0,len(P)-1,n);k=np.arange(len(P));C=np.polyfit(k,P[:,0],3),np.polyfit(k,P[:,1],min(3,len(P)-1));return np.stack([np.polyval(C[0],t),np.polyval(C[1],t)],1)
def _pol(m,P,v): cv2.fillPoly(m,[np.round(np.array(P)*16).astype(np.int32)],v,cv2.LINE_AA,4)
def _lin(m,P,v,l0,l1=None):
    """pincelada: engrossa no meio"""
    P=np.array(P);n=len(P);l1=l1 or l0
    for i in range(n-1): u=i/(n-1);cv2.line(m,tuple(int(x*16) for x in P[i]),tuple(int(x*16) for x in P[i+1]),v,max(1,int(round(l0*.45+(l1-l0*.45)*math.sin(math.pi*min(1,u*1.1+.05))))),cv2.LINE_AA,4)
def olho(o,inf,sup,ab,gx,gy,iris,r,brilho=0.):
    """abre o olho entre a linha de baixo e o arco de cima"""
    if ab<.04: return
    lo=_curva(inf);hi=_curva(sup);up=lo+(hi-lo)*ab;m=np.zeros(o.shape[:2],np.uint8);_pol(m,np.r_[up,lo[::-1]],255);a=m[...,None].astype(np.float32)/255;e=o.copy();c=(lo.mean(0)+hi.mean(0))/2;w=np.ptp(lo[:,0]);e[:]=(218,232,240);x,y=c[0]+gx*w*.24,c[1]+gy*r*.5+r*.12
    q=lambda X,Y,R_,v:cv2.circle(e,(int(X*16),int(Y*16)),int(R_*16),v,-1,cv2.LINE_AA,4)
    q(x,y,r*1.12,TINTA);q(x,y,r*.94,iris);q(x,y+r*.25,r*.60,tuple(min(255,int(v*1.25)) for v in iris));q(x,y,r*.42,TINTA);q(x-r*.34,y-r*.36,r*.22,(250,252,255))
    s=cv2.GaussianBlur(m,(0,0),1)[...,None]/255.;sh=np.clip((np.mgrid[:o.shape[0],:o.shape[1]][1]*0+1),0,1);o[:]=np.where(a>0,o*(1-a)+e*a,o);_lin(o,up,TINTA,9,17);_lin(o,lo,TINTA,4,8)
class Desenho:
    def __init__(s,arq,a): s.i=cv2.imread(arq);s.a=a
def _rei():
    a=cv2.imread(f'{B_}/ia/rei/x_r_a.png');h,w=a.shape[:2];u=cv2.medianBlur(a,5);ff=np.zeros((h+2,w+2),np.uint8);ff[1:-1,1:-1]=cv2.dilate((u.max(2)<95).astype(np.uint8),np.ones((5,5)))
    for x,y in((60,300),(200,1000),(1400,300),(1300,900),(60,1200),(760,60),(330,700),(1200,700)):
        if ff[y+1,x+1]==0: cv2.floodFill(u.copy(),ff,(x,y),0,(26,)*3,(26,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(2<<8))
    k=(ff[1:-1,1:-1]!=2).astype(np.uint8);p=np.zeros((h,w),np.uint8);cv2.fillPoly(p,[np.array([(138,185),(330,68),(420,68),(562,143),(545,380),(575,425),(556,640),(614,655),(614,730),(655,722),(768,848),(768,1344),(0,1344),(0,836),(85,722),(150,712),(170,676),(150,450),(196,425),(196,370),(138,240)])*2],1);k=cv2.morphologyEx(k*p,cv2.MORPH_OPEN,np.ones((9,9)));n,l,st,_=cv2.connectedComponentsWithStats(k);k=(l==1+np.argmax(st[1:,4])).astype(np.uint8);k=cv2.erode(k,np.ones((3,3)));return a,cv2.GaussianBlur(k.astype(np.float32),(0,0),1.3)
_C={}
def rei(ab=1.,gx=0.,gy=0.,fala=0.,medo=0.):
    if 'rei' not in _C: _C['rei']=_rei()
    i,a=_C['rei'];o=i.copy();O_=np.array([380,780])
    if medo>0:   # sobrancelhas sobem no meio
        yy,xx=np.mgrid[740:1010,480:1080].astype(np.float32);w=np.exp(-(((xx-775)/170)**4))*np.exp(-((yy-820)/75)**2);o[740:1010,480:1080]=cv2.remap(o,xx,yy+30*medo*w,cv2.INTER_CUBIC)
    olho(o,np.array([(200,208),(240,222),(290,220),(330,202),(354,172)])+O_,np.array([(200,204),(226,140-22*medo),(275,96-26*medo),(326,104-20*medo),(354,166)])+O_,ab,gx,gy,(40,150,226),31-5*medo)
    olho(o,np.array([(494,165),(520,188),(560,197),(600,190),(628,180)])+O_,np.array([(492,160),(512,104-20*medo),(556,82-24*medo),(604,104-20*medo),(630,174)])+O_,ab,gx,gy,(40,150,226),28-5*medo)
    if fala>.02:   # queixo e barba descem; a boca abre escura por dentro
        d=62*fala;yy,xx=np.mgrid[1380:2250,380:1230].astype(np.float32);ce=1448-.00065*(xx-790)**2*-1;w=np.clip((yy-ce)/(1+d),0,1)*np.exp(-np.clip((yy-1650)/420,0,9)**2)*np.exp(-((xx-790)/300)**4);n=cv2.remap(o,xx,yy-d*w,cv2.INTER_CUBIC);o[1380:2250,380:1230]=n
        m=np.zeros(o.shape[:2],np.uint8);cv2.ellipse(m,(790*16,int((1450+d*.45)*16)),(int(88*16),int((8+d*.52)*16)),0,0,360,255,-1,cv2.LINE_AA,4);cv2.ellipse(o,(790*16,int((1450+d*.45)*16)),(int(88*16),int((8+d*.52)*16)),0,0,360,(38,24,52),-1,cv2.LINE_AA,4);t=np.zeros_like(m);cv2.ellipse(t,(790,int(1450+d*1.0)),(56,int(6+d*.34)),0,0,360,255,-1,cv2.LINE_AA);q=(np.minimum(m,t)[...,None]/255.);o[:]=o*(1-q)+np.array([92,86,196])*q;cv2.ellipse(o,(790*16,int((1450+d*.45)*16)),(int(88*16),int((8+d*.52)*16)),0,0,360,TINTA,9,cv2.LINE_AA,4)
    return o.astype(np.float32),a
def _moca():
    q=f'{B_}/p2/a/x_moca_61.png';a=cv2.imread(q if os.path.exists(q) else f'{B_}/p2/a/moca_61.png');a=cv2.resize(a,(1536,2688),interpolation=cv2.INTER_CUBIC) if a.shape[1]!=1536 else a;h,w=a.shape[:2];u=cv2.medianBlur(a,5);ff=np.zeros((h+2,w+2),np.uint8)
    for x,y in((40,60),(w-40,60),(60,900),(w-60,900),(w-30,1700),(20,2000),(230,860)):
        if ff[y+1,x+1]==0: cv2.floodFill(u.copy(),ff,(x,y),0,(20,)*3,(20,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(2<<8))
    fd=(ff[1:-1,1:-1]==2);bg=np.median(u[:300,:200].reshape(-1,3),0);bu=(np.abs(u.astype(np.float32)-bg).max(2)<24)&~fd;bu[1000:]=0;bu=cv2.dilate(cv2.morphologyEx(bu.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5))),np.ones((5,5)));k=cv2.erode((~fd).astype(np.uint8),np.ones((3,3)));n,l,st,_=cv2.connectedComponentsWithStats(k);k=(l==1+np.argmax(st[1:,4])).astype(np.float32);k[bu>0]=0
    f=a.astype(np.float32);hs=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);H_,S_,V_=[hs[...,i].astype(int) for i in range(3)];m=(((H_<9)|(H_>168))&(S_>25)&(S_<115)&(V_>115)).astype(np.float32);m[:int(h*.29)]=0
    for P in(((690,700),(895,700),(880,800),(870,870),(700,800)),((600,1730),(850,1590),(1148,1580),(1148,1760),(600,1760)),((425,2125),(560,2105),(640,2350),(640,2450))): cv2.fillPoly(m,[np.array(P,np.int32)],0)
    m=cv2.medianBlur(m.astype(np.uint8),9).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1.2)[...,None];M_=f.max(2,keepdims=True);f=f*(1-m)+np.clip(M_/222*np.array([238,232,232]),0,255)*m
    t=((H_>80)&(H_<100)&(S_>70)&(V_>90)).astype(np.float32);t=cv2.GaussianBlur(t,(0,0),1.2)[...,None];f=f*(1-t)+np.array([60,36,150])*(M_/170)*t;z=np.zeros((h,w),np.uint8);cv2.fillPoly(z,[np.array([(560,1745),(840,1590),(1150,1575),(1150,1765),(800,1785)],np.int32)],1);z=((z>0)&(f.max(2)>95)).astype(np.float32);z=cv2.GaussianBlur(z,(0,0),1.)[...,None];f=f*(1-z)+np.array([54,34,168])*z
    return np.clip(f,0,255).astype(np.uint8),cv2.GaussianBlur(k,(0,0),1.2)
OLM=((826,496),(992,498))
def moca(ab=0.,fala=0.,brilha=0.,t=0.,gy=0.):
    if 'moca' not in _C:
        _C['moca']=_moca();b=_C['moca'][0].copy();m=np.zeros(b.shape[:2],np.uint8);cv2.fillPoly(m,[np.array([(772,474),(884,478),(884,516),(840,520),(785,512)],np.int32)],255);cv2.fillPoly(m,[np.array([(946,488),(1010,484),(1030,472),(1033,520),(975,520)],np.int32)],255);_C['moca_o']=cv2.inpaint(b,m,5,cv2.INPAINT_TELEA)
    i,a=_C['moca'];o=(_C['moca_o'] if ab>.12 else i).copy()
    if ab>.12:
        c=tuple(int(x) for x in np.array([44,122,196])*(1-brilha)+np.array([120,215,255])*brilha)
        olho(o,[(782,494),(806,508),(838,513),(866,504),(877,492)],[(780,490),(800,470),(832,458),(862,468),(878,490)],ab,.12,gy,c,17);olho(o,[(952,494),(972,509),(1000,512),(1020,502),(1029,488)],[(950,490),(966,469),(994,460),(1018,468),(1029,486)],ab,.05,gy,c,16);_lin(o,_curva([(780,490),(768,482),(760,472)]),TINTA,8)
    if fala>.03:
        d=30*fala;yy,xx=np.mgrid[655:900,700:1080].astype(np.float32);k=np.clip((yy-667)/(1+d),0,1)*np.clip((892-yy)/90,0,1)*np.exp(-((xx-900)/115)**4);o[655:900,700:1080]=cv2.remap(o,xx,yy-d*k,cv2.INTER_CUBIC)
        E_=lambda c_,r_,co,l:cv2.ellipse(o,(int(c_[0]*16),int(c_[1]*16)),(int(r_[0]*16),int(r_[1]*16)),-3,0,360,co,l,cv2.LINE_AA,4);r_=(50-8*fala,2+d*.50);E_((900,668+d*.42),r_,(36,22,58),-1)
        if d>12: E_((900,668+d*.10),(28,d*.12),(222,232,238),-1)
        E_((900,668+d*.42),r_,TINTA,5)
    if t is not None:   # cabelo solto balança; o peito respira
        yy,xx=np.mgrid[:2688,:1536].astype(np.float32);w=np.clip((690-xx)/330,0,1)*np.clip((yy-330)/500,0,1)*np.clip((1420-yy)/200,0,1)*np.clip((a<2)*1.,0,1);dx=w*(20*np.sin(t*1.9+yy/210)+9*np.sin(t*3.1+yy/120));dy=5*math.sin(t*1.9)*np.clip((yy-800)/500,0,1);o=cv2.remap(o,(xx-dx).astype(np.float32),(yy-dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);a=cv2.remap(a,(xx-dx).astype(np.float32),(yy-dy).astype(np.float32),cv2.INTER_LINEAR)
    return o.astype(np.float32),a
# --- cabeças soltas, para colar no corpo que se mexe
POLI=dict(rei=[(270,60),(1140,60),(1140,420),(1110,900),(1100,1290),(1200,1370),(1165,1480),(1120,1570),(1165,1760),(1060,1950),(1050,2110),(960,2190),(870,2230),(700,2180),(600,2080),(480,1920),(410,1700),(410,1580),(385,1490),(350,1420),(400,1300),(300,900),(320,740),(390,740),(270,420)],
 moca=[(100,20),(1130,20),(1130,560),(1060,850),(990,860),(930,800),(885,850),(840,850),(780,810),(690,775),(550,790),(480,915),(320,1010),(262,1110),(272,1170),(240,1330),(120,1330),(120,640)],
 sam=[(430,10),(1105,10),(1090,1010),(975,1060),(890,1230),(820,1350),(660,1350),(615,1165),(560,1010),(460,920)])
OLHO=dict(rei=(800,955),moca=(906,498),sam=(735,652));PM=dict(rei=3300.,moca=1950.,sam=2700.);BASE=dict(rei=0.,moca=.30,sam=.10)
def _sam(ab,gx):
    from filme import rosto
    return rosto(0,0,ab,gx,0,0,0,0,0,yaw=0,pit=0)
def cabeca_solta(n,est):
    """(img, alfa, olho) em meia resolução; est = expressão"""
    k=(n,)+tuple(est)
    if k not in _C:
        ab,gx,fala,medo=est;i,a=rei(ab,gx,0,fala,medo) if n=='rei' else moca(ab,fala,t=None) if n=='moca' else _sam(ab*.5,gx);m=np.zeros(i.shape[:2],np.uint8);cv2.fillPoly(m,[np.array(POLI[n],np.int32)],255,cv2.LINE_AA);a=a*(m/255.);q_,l_,s_,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8));a=np.where((l_==1+np.argmax(s_[1:,4]))|(l_==0),a,0);_C[k]=cv2.resize(i,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(a.astype(np.float32),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    return _C[k]
if __name__=='__main__':
    os.chdir(B_+'/ia')
    r=[];cor_=np.array([120,80,50])
    for n in('rei','moca','sam'): i,a=cabeca_solta(n,(1.,0.,0.,0.) if n!='moca' else (0,0,0,0));r.append(cv2.resize((i*a[...,None]+cor_*(1-a[...,None]))[:1150],(400,599)))
    for k in(dict(ab=0,fala=.9,t=1.),dict(ab=1,brilha=0),dict(ab=1,brilha=1)): i,a=moca(**k);v=i*a[...,None]+cor_*(1-a[...,None]);r.append(cv2.resize(v[:1150,130:1300],(610,599),interpolation=cv2.INTER_AREA))
    cv2.imwrite(f'{B_}/p2/m.jpg',np.hstack(r))
