import cv2,numpy as np
B='/tmp/claude-0/s/651813703852/scratchpad/nv/k32/';W,H=2160,3240;g=np.random.default_rng(2)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);I=np.zeros((H,W,3),np.float32);h=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)],np.float32)
ag=lambda y0,y1:np.clip((Y-y0)/(y1-y0),0,1)[...,None]
fund=h('#1c6a86')*(1-ag(0,H))+h('#041420')*ag(0,H)
for a,l in((.16,190),(.30,120),(.52,230),(.70,140),(.9,200)): d=np.abs(X-(W*a+(Y)*.22-300));fund+=(np.exp(-(d/l)**2)*np.clip(1-Y/2600,0,1)**1.5)[...,None]*h('#4fb8d0')*.30
po=np.zeros((H,W),np.float32)
for _ in range(420): x,y,r=g.uniform(0,W),g.uniform(0,H),g.uniform(2,7);cv2.circle(po,(int(x),int(y)),int(r),float(g.uniform(.1,.4)),-1)
fund+=cv2.GaussianBlur(po,(0,0),2.2)[...,None]*h('#9fe0ea')
cz=h('#e0a050')*np.exp(-(((X-1640)/760)**2+((Y-520)/900)**2))[...,None]+h('#3a1c12');m=np.clip((X-1085)/3,0,1)[...,None]*np.clip((1700-Y)/3,0,1)[...,None];cz*=1-.10*((np.abs((X)%180-90)>86)|(np.abs(Y%180-90)>86))[...,None];chao=np.clip((Y-1540)/3,0,1)[...,None];cz=cz*(1-chao)+(h('#5a2c18')*(1+.25*np.exp(-((X-1640)/500)**2))[...,None])*chao;I=fund*(1-m)+cz*m
b=(np.abs(X-1085)<7)&(Y<1700)|(np.abs(Y-1700)<7);I[b]=h('#07090e');b=np.abs(Y-2440)<7;I[b&(X<0)]=0
def cola(n,cx,cy,k,ax,ay,som=None):
    C=np.load(B+n+'.npy');C=cv2.resize(C,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);x,y=int(cx-ax*k),int(cy-ay*k)
    if som: I[:]*=1-(.6*np.exp(-(((X-cx)/som)**2+((Y-cy)/34)**2)**1.2))[...,None]
    y0,y1,x0,x1=max(0,y),min(H,y+C.shape[0]),max(0,x),min(W,x+C.shape[1]);C=np.clip(C[y0-y:y1-y,x0-x:x1-x],0,1);I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-C[...,3:])+C[...,:3]
cola('caio_pe',600,1610,.80,740,1930);cola('avo_pe',1660,1610,.80,560,1930,230);cola('caio_nada',1040,2200,1.0,900,560)
np.clip(I,0,1,out=I);cv2.imwrite(B+'Caio_e_a_Avo.jpg',(I[:2560,:,::-1]*255).astype(np.uint8),[1,93])
I=fund.copy()[:1800]*.55;X,Y=X[:1800],Y[:1800];H=1800;I+=(np.exp(-(((X-1080)/800)**2+((Y-800)/800)**2)))[...,None]*h('#1d6470')*.8;cola('avo_fundo',1080,900,1.30,550,600);I*=(.16+1.12*np.exp(-(((X-1080)/640)**2+((Y-880)/660)**2)))[...,None];cv2.imwrite(B+'Avo_no_fundo.jpg',(np.clip(I,0,1)[...,::-1]*255).astype(np.uint8),[1,93])
