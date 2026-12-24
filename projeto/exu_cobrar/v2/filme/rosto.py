"""rosto.py — anima o próprio desenho do rosto: pisca, arregala, fala, vira, respira, treme (coordenadas do desenho 768 x 2)"""
from quadro import *
from functools import lru_cache
TI=(16,12,16)
F=dict(
 exu=dict(arq='exu_1',sem=[(10,10),(750,10),(20,600),(750,600)],tol=14,olhos=[(332,568,26),(494,567,25)],boca=(413,826,64),c=(830,1140),r=(340,640),nariz=(820,1300),pesc=1750),
 homem=dict(arq='h7b',sem=[(10,10),(750,10),(10,500),(755,60)],tol=24,olhos=[(427,482,34),(629,485,34)],boca=(522,731,88),c=(950,1000),r=(470,850),nariz=(1080,1160),pesc=2150),
 rico=dict(arq='rico_1',sem=[(10,10),(750,10),(20,600),(750,500)],tol=11,olhos=[(339,353,34),(487,353,34)],boca=(411,538,58),c=(820,800),r=(330,620),nariz=(820,880),pesc=1330),
 grito=dict(arq='grito_1',sem=[(10,10),(750,10)],tol=11,olhos=[],boca=None,c=(768,900),r=(400,700),nariz=(768,950),pesc=1700),
 esposa=dict(arq='esposa_1',sem=[(10,10),(750,10)],tol=11,olhos=[],boca=None,c=(768,700),r=(300,500),nariz=(768,750),pesc=1200),
 filha=dict(arq='filha_1',sem=[(10,10),(750,10)],tol=11,olhos=[],boca=None,c=(768,800),r=(350,500),nariz=(768,850),pesc=1300))
@lru_cache(None)
def base(n): f=F[n];return carrega(f['arq'],f['sem'],f['tol'],**f.get('kw',{}))
def rosto(n,t=0,pisca=0.,medo=0.,fala=0.,yaw=0.,pit=0.,ang=0.,vida=1.,chora=0.,k=62):
    f=F[n];i,a=base(n);h,w=a.shape;u=np.clip(i,0,255).astype(np.uint8)
    if f['boca'] and fala>.03:                      # queixo desce e abre a boca
        cx,cy,l=[2*v for v in f['boca']];d=fala*l*.62;x0,x1,y0,y1=max(0,int(cx-l*3.2)),min(w,int(cx+l*3.2)),int(cy),min(h,int(cy+l*5));yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);q=np.clip((yy-cy)/(1+d*.6),0,1)*np.clip((y1-yy)/((y1-y0)*.75),0,1)**1.3*np.exp(-((xx-cx)/(l*1.9))**4)
        o=u.copy();o[y0:y1,x0:x1]=cv2.remap(u,xx,yy-d*q,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);c=(int(cx*16),int((cy+d*.38)*16));ex=(int(l*(.98-.10*fala)*16),int((3+d*.58)*16))
        cv2.ellipse(o,c,ex,0,0,360,(30,18,44),-1,cv2.LINE_AA,4);m=np.zeros((h,w),np.uint8);cv2.ellipse(m,c,ex,0,0,360,255,-1,cv2.LINE_AA,4);li=o.copy();cv2.ellipse(li,(c[0],int((cy+d*.95)*16)),(int(l*.55*16),int(d*.38*16)),0,0,360,(74,62,170),-1,cv2.LINE_AA,4);o[m>127]=li[m>127];cv2.ellipse(o,c,ex,0,0,360,TI,9,cv2.LINE_AA,4);u=o
    for cx,cy,r in f['olhos']:
        cx,cy,r=2*cx,2*cy,2*r
        if medo>.03:                                 # arregala: estica o olho desenhado e levanta a sobrancelha
            R=int(r*2.6);x0,x1,y0,y1=max(0,cx-R),min(w,cx+R),max(0,cy-R),min(h,cy+R);yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);g=np.exp(-(((xx-cx)/(r*1.5))**4+((yy-cy)/(r*1.15))**4));s=1/(1+.85*medo*g);u[y0:y1,x0:x1]=cv2.remap(u,(cx+(xx-cx)*(1-.10*medo*g)),(cy+(yy-cy)*s+medo*r*.34*np.exp(-((yy-cy+r*1.1)/(r*.8))**2)*np.exp(-((xx-cx)/(r*1.7))**4)).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        if pisca>.06:
            p=min(1,pisca);ry=r*(.60+.40*medo);pe=np.median(u[int(cy+ry+10):int(cy+ry+34),cx-20:cx+20].reshape(-1,3),0) if 0 else np.median(u[max(0,int(cy-r*.95)):int(cy+r*2.2),cx-r:cx+r].reshape(-1,3),0);m=np.zeros((h,w),np.uint8);cv2.ellipse(m,(cx,cy),(int(r*1.10),int(ry)),0,0,360,255,-1,cv2.LINE_AA);lim=int(cy-ry+2*ry*p*.86);m[lim:]=0;b=cv2.GaussianBlur(m,(0,0),1.2)[...,None].astype(np.float32)/255;u=(u*(1-b)+pe*.93*b).astype(np.uint8)
            xs=np.linspace(-1.08,1.08,24);yc=cy-ry+2*ry*p*.86;P=np.stack([cx+xs*r,yc-(1-xs**2)*r*(.30-.55*p)*1.],1);cv2.polylines(u,[np.round(P*16).astype(np.int32)],False,TI,10,cv2.LINE_AA,4)
    o=u.astype(np.float32);yy,xx=np.mgrid[:h,:w].astype(np.float32)
    # vira com volume + inclina no pescoço + respira, num remap só
    br=.012*math.sin(t*2.2)*vida*np.clip((yy-f['pesc'])/600,0,1);X=xx-(xx-w/2)*br;Y=yy+br*340
    py=f['pesc'];hh=420;q=1-np.clip((yy-(py-hh))/hh,0,1);q=q*q*(3-2*q);an=ang+.010*math.sin(t*1.3)*vida;c,s=math.cos(an),math.sin(an);px=w/2;Xr=(X-px)*c+(Y-py)*s+px;Yr=-(X-px)*s+(Y-py)*c+py;X=X*(1-q)+Xr*q;Y=Y*(1-q)+Yr*q
    C,r_,nz=f['c'],f['r'],f['nariz'];d=np.sqrt(np.clip(1-((X-C[0])/r_[0])**2-((Y-C[1])/r_[1])**2,0,1))+.55*np.exp(-(((X-nz[0])/85)**2+((Y-nz[1])/150)**2));d=cv2.resize(cv2.GaussianBlur(cv2.resize(d,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),1.3),(w,h));yw=yaw+.10*math.sin(t*.9)*vida
    X=X-yw*k*d;Y=Y-pit*k*d;X=X.astype(np.float32);Y=Y.astype(np.float32);return cv2.remap(o,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.remap(a,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
if __name__=='__main__':
    import time;L=[]
    for n in sys.argv[1:]:
        for k in(dict(),dict(pisca=1.),dict(pisca=.5,yaw=-1),dict(medo=1.,yaw=1.),dict(fala=.5),dict(fala=1.,medo=.6,ang=.06)):
            u=time.time();i,a=rosto(n,0,**k);v=time.time()-u;a=a[...,None];L.append(cv2.resize(i*a+np.array([120,110,90])*(1-a),(400,700),interpolation=cv2.INTER_AREA))
    print(v);cv2.imwrite(B_+'/p6/m.jpg',np.vstack([np.hstack(L[j:j+6]) for j in range(0,len(L),6)]))
