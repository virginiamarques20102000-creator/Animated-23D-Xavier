import cv2,numpy as np
D='/caminho/do/projeto/baixa_h/ara/package/assets/textures/';O='/caminho/do/projeto/nv/k49/g3/'
rd=lambda f:cv2.imread(D+f,-1);F=np.float32;rng=np.random.default_rng(4)
def nz(n,s):
    a=sum(cv2.resize(rng.random((max(2,int(n/k)),)*2).astype(F),(n,n),interpolation=cv2.INTER_CUBIC)*w for k,w in((s,.5),(s/2,.3),(s/5,.2)));return np.clip(a,0,1)
def pele(f,sat,cor,br):
    a=rd(f).astype(F)/255;g=a.mean(2,keepdims=True);a=(g+(a-g)*sat)*F(cor)*br;return np.clip(a,0,1)
v=pele('skin_young_caucasian_male_bare.jpg',.60,(1.05,.99,1.0),1.08);cv2.imwrite(O+'pele_v.jpg',v*255,[1,94])
n=nz(2048,120)[...,None];n2=nz(2048,26)[...,None];q=np.clip((n-.50)/.09,0,1)*(.45+.55*n2);cv2.imwrite(O+'pele_q.jpg',np.clip(v*.92*(1-.78*q)+F([.13,.125,.12])*.78*q,0,1)*255,[1,94])
cv2.imwrite(O+'pele_m.jpg',pele('skin_young_caucasian_female_bare.jpg',1.0,(1.03,.99,1.04),1.06)*255,[1,94])
# terno: tecido quase preto vinho, camisa branca, gravata vermelha
a=rd('outfit_toigo_suit_with_jacket_and_bowtie.png');h=1024;b=a[...,:3].astype(F)/255;y,x=np.mgrid[0:h,0:h];pano=x<720;g=b.mean(2,keepdims=True)
r=np.where(pano[...,None],np.clip(g/.22,0,1.6)*F([.060,.045,.070]),b);cam=(x>770)&(y<240);r[cam]=F([.90,.92,.93])*(.93+.07*nz(h,9)[...,None])[cam];gr=(x>800)&(y>=240)&(y<460);r[gr]=(F([.05,.03,.62])*(.75+.5*g)*(.9+.2*nz(h,6)[...,None]))[gr]
cv2.imwrite(O+'terno.png',np.clip(r,0,1)*255);n=nz(h,70)[...,None];q=np.clip((n-.42)/.16,0,1);cv2.imwrite(O+'terno_q.png',np.clip(r*(.42+.50*(1-q))+F([.030,.030,.032])*q,0,1)*255)
# vestido: cetim verde-esmeralda
d=rd('outfit_toigo_halter_dress_with_fluted_skirt_solid.jpg');d=d if d.ndim==3 else cv2.cvtColor(d,8);g=d.astype(F).mean(2,keepdims=True)/255;cv2.imwrite(O+'vestido.jpg',np.clip(F([.16,.42,.03])*(.55+.6*g),0,1)*255,[1,95])
def cab(f,o,cor,g0=1.):
    a=rd(f);g=a[...,:3].astype(F).mean(2,keepdims=True)/255;c=np.clip(g**g0*F(cor),0,1)*255;cv2.imwrite(O+o,np.dstack([c,a[...,3]]).astype(np.uint8))
cab('hair_short04_dye.png','cab_v.a.png',(.115,.095,.10),1.6);cab('hair_long01_dye.png','cab_m.a.png',(.05,.13,.60),1.3)
for i,o,c in(('eyebrows_eyebrow006.png','sob_v.a.png',(.04,.035,.04)),('eyebrows_eyebrow009.png','sob_m.a.png',(.05,.10,.30)),('eyelashes_eyelashes01.png','cil_v.a.png',(.02,.02,.03)),('eyelashes_eyelashes02.png','cil_m.a.png',(.01,.01,.02))):
    a=rd(i);a=cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA);al=np.clip(a[...,3].astype(F)*1.25,0,255);cv2.imwrite(O+o,np.dstack([np.zeros((512,512,3),F)+F(c)*255,al]).astype(np.uint8))
def olho(f,o,M):
    a=rd(f)[...,:3].astype(F)/255;g=a.mean(2,keepdims=True);s=(a.max(2)-a.min(2));e=a.copy();yy,xx=np.mgrid[0:1024,0:1024]
    for cx,cy in((722,305),(300,726)):
        r=np.hypot(xx-cx,yy-cy);k=np.clip((122-r)/8,0,1)[...,None];p=np.clip((40-r)/6,0,1)[...,None];iris=np.clip(g*1.55,0,1)**1.1*F(M);e=e*(1-k)+iris*k;e=e*(1-p);a2=np.clip((r-112)/10,0,1)*np.clip((132-r)/10,0,1);e*=(1-.8*a2)[...,None]
    w=np.clip((np.minimum(np.hypot(xx-722,yy-305),np.hypot(xx-300,yy-726))-124)/10,0,1)[...,None];m=e.mean(2,keepdims=True);e=e*(1-w)+np.clip((m+(e-m)*.6)*1.22,0,1)*w;cv2.imwrite(O+o,e*255,[1,95])
olho('eyes_ice.png','olho_v.jpg',(.10,.10,1.25));olho('eyes_green.png','olho_m.jpg',(.55,1.7,.55))
t=rd('teeth_teeth_base.png');cv2.imwrite(O+'dente.jpg',np.clip(cv2.resize(t[...,:3],(1024,1024)).astype(F)*1.05,0,255),[1,94]);cv2.imwrite(O+'lingua.jpg',rd('tongue_tongue01.jpg'))
cv2.imwrite(O+'sap.jpg',rd('outfit_shoes04.jpg'))

# maquiagem pintada pela posição no rosto
def mapa(nome,alt=.13):
    z=np.load(O+nome+'.npz');uv=z['corpo_uv'][z['corpo_tu']]*2048;v=z['corpo_v'][z['corpo_t']];eh=(z['heads'][list(z['bones']).index('eye.L')]+z['heads'][list(z['bones']).index('eye.R')])/2;P=np.full((2048,2048,3),9.,F);ok=(v[...,1].min(1)>eh[1]-alt)&((v[...,2].max(1)>eh[2]-.12)|(alt>.2)|(nome=='moca'))
    for u,q in zip(uv[ok],v[ok]):
        x0,y0=np.floor(u.min(0)).astype(int)-1;x1,y1=np.ceil(u.max(0)).astype(int)+2
        if x1-x0>300 or y1-y0>300: continue
        yy,xx=np.mgrid[y0:y1,x0:x1];M=np.linalg.pinv(np.vstack([u.T,np.ones(3)]));b=np.einsum('ij,jhw->ihw',M,np.stack([xx,yy,np.ones_like(xx)]).astype(float));m=b.min(0)>-.08;yi,xi=np.clip(yy[m],0,2047),np.clip(xx[m],0,2047);P[yi,xi]=(b[:,m].T@(q-eh))
    return P
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def seg(X,Y,pts):
    D=np.full(X.shape,9.,F);t0=0
    for (a,b,w),(c,d,w2) in zip(pts,pts[1:]): vx,vy=c-a,d-b;t=np.clip(((X-a)*vx+(Y-b)*vy)/(vx*vx+vy*vy),0,1);D=np.minimum(D,np.hypot(X-a-t*vx,Y-b-t*vy)/(w+(w2-w)*t))
    return D
def pinta(ent,nome,sai,sob,extra):
    a=cv2.imread(O+ent).astype(F)/255;P=mapa(nome);X,Y,Z=np.abs(P[...,0]),P[...,1],P[...,2];fr=(Z>-.03)&(X<1);fio=cv2.resize(rng.random((512,512)).astype(F),(2048,2048));mx_=lambda k,c:a*(1-(k*fr)[...,None])+F(c)*(k*fr)[...,None]
    pts,cor=sob;D=seg(X,Y,pts);a=mx_((1-ss(.72,1.05,D+.35*(fio-.5)))*.95,cor);a=extra(a,X,Y,Z,fr,fio,mx_);cv2.imwrite(O+sai,np.clip(a,0,1)*255,[1,95]);return P
def ev(a,X,Y,Z,fr,fio,mx_):
    k=ss(.0,.004,Y-(.056+.036*ss(.0,.040,X))+.0025*(fio-.5))*(X<.075)*(Z>-.045);a=a*(1-k[...,None])+F([.022,.018,.022])*k[...,None]
    e=np.exp(-(((X-.034)/.021)**2+((Y+.001)/.0125)**2)**1.4);return a*(1-(e*.42*fr)[...,None]*F([.55,.95,.80]))
pinta('pele_v.jpg','vampiro','pele_v.jpg',([(.0125,.0150,.0042),(.024,.0215,.0050),(.041,.0290,.0042),(.056,.0235,.0010)],(.02,.017,.02)),ev)
pinta('pele_q.jpg','vampiro','pele_q.jpg',([(.0125,.0150,.0042),(.024,.0215,.0050),(.041,.0290,.0042),(.056,.0235,.0010)],(.01,.01,.012)),ev)
def em(a,X,Y,Z,fr,fio,mx_):
    k=ss(.0,.006,Y-(.062+.012*ss(0,.05,X)))[...,None]*(X<1)[...,None];k=np.maximum(k,((Z<-.09)&(Y>-.10)&(X<1))[...,None]);a=a*(1-k)+F([.02,.05,.24])*k
    e=np.exp(-(((X-.032)/.018)**2+((Y-.006)/.0085)**2)**1.5);a=a*(1-(e*.45*fr)[...,None]*F([.75,.80,.35]));bl=np.exp(-(((X-.043)/.017)**2+((Y+.033)/.012)**2));a=a*(1-(bl*.20*fr)[...,None]*F([.7,.9,.0]))
    m=(1-ss(.82,1.05,(X/.0238)**2.2+np.abs((Y+.0634-.0022*(X/.0238)**2+.0012*np.exp(-(X/.004)**2)*(Y>-.0634))/np.where(Y>-.0634,.0078,.0100))**1.8))*(Z>.0);m=cv2.GaussianBlur(m.astype(F),(0,0),2.);g=a.mean(2,keepdims=True);return a*(1-m[...,None]*.88)+np.clip(g*1.35,0,1)*F([.13,.07,.72])*m[...,None]*.88
pinta('pele_m.jpg','moca','pele_m.jpg',([(.0125,.0185,.0021),(.024,.0232,.0025),(.036,.0243,.0021),(.049,.0165,.0006)],(.06,.10,.24)),em)

# decote fechado: o mesmo cetim do vestido, pintado no busto
a=cv2.imread(O+'pele_m.jpg').astype(F)/255;P=mapa('moca',.75);X,Y,Z=np.abs(P[...,0]),P[...,1],P[...,2];k=(X<.088)&(Y<-.262+.03*np.clip(X/.08,0,1)**2);k=cv2.GaussianBlur(k.astype(F),(0,0),1.)[...,None];a=a*(1-k)+F([.020,.050,.008])*k;cv2.imwrite(O+'pele_m.jpg',np.clip(a,0,1)*255,[1,95])
