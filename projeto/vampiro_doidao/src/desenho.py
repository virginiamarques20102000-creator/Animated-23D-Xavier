"""desenho.py — pinta os personagens como desenho 2D com forma: cor chapada limpa, dobras de tecido, mechas, gola de cetim, sombra de contato"""
import numpy as np,cv2,ctypes as C
B='/caminho/do/projeto/nv/';G=B+'k52/g3/';F=np.float32;A=C.CDLL(B+'k52/ao.so');pt=lambda a:a.ctypes.data_as(C.c_void_p)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lin=lambda c:np.power(np.array(c,float),2.2)
un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def nor(v,t):
    _,iv=np.unique(np.round(v*2e4).astype(int),axis=0,return_inverse=True);iv=iv.ravel();c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N=np.zeros((iv.max()+1,3));[np.add.at(N,iv[t[:,k]],c) for k in range(3)];return un(N)[iv]
def bake(z,k,S,at):
    """mapa por textura: posição, normal, tangentes e atributos por vértice"""
    v,t,tu,uv=z[k+'_v'].astype(float),z[k+'_t'],z[k+'_tu'],z[k+'_uv'].astype(float)%1.;n=nor(v,t);Q=np.concatenate([v,n]+[a[:,None] for a in at],1);R=np.zeros((S,S,Q.shape[1]+6),F);M=np.zeros((S,S),np.uint8)
    for a,b in zip(t,tu):
        p=uv[b]*S-.5;x0,y0=np.maximum(np.floor(p.min(0)).astype(int)-1,0);x1,y1=np.minimum(np.ceil(p.max(0)).astype(int)+2,S)
        if x1<=x0 or y1<=y0: continue
        e1,e2=p[1]-p[0],p[2]-p[0];de=e1[0]*e2[1]-e1[1]*e2[0]
        if abs(de)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1)-p[0,0],np.arange(y0,y1)-p[0,1]);u=(X*e2[1]-Y*e2[0])/de;w=(Y*e1[0]-X*e1[1])/de;g=.9/max(1e-6,min(abs(de)**.5,99));q=(u>-g)&(w>-g)&(u+w<1+g)
        d1,d2=v[a[1]]-v[a[0]],v[a[2]]-v[a[0]];T=(d1*e2[1]-d2*e1[1])/de;Bt=(d2*e1[0]-d1*e2[0])/de
        dentro=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6);q&=dentro|(M[y0:y1,x0:x1]<2)
        val=Q[a[0]]*(1-u-w)[...,None]+Q[a[1]]*u[...,None]+Q[a[2]]*w[...,None];R[y0:y1,x0:x1][q]=np.concatenate([val,np.broadcast_to(np.r_[T,Bt],(*u.shape,6))],-1)[q];mm=M[y0:y1,x0:x1];mm[q&~dentro]=np.maximum(mm[q&~dentro],1);mm[dentro]=2
    return R,M>0
def oclui(z,n,R=.16,N=96):
    V=[];T_=[];o=0
    for k in('corpo','roupa','cabelo','sapato'):
        if k+'_v' in z: V.append(z[k+'_v']);T_.append(z[k+'_t']+o);o+=len(V[-1])
    V=np.concatenate(V).astype(F);T_=np.concatenate(T_).astype(np.uint32);r={}
    for k in('corpo','roupa','cabelo'):
        v=z[k+'_v'].astype(F);m=nor(v.astype(float),z[k+'_t']).astype(F);out=np.zeros(len(v),F)
        if ((v-v.mean(0))*m).sum()<0: m=-m
        A.ao(pt(V),len(V),pt(T_),len(T_),pt(v.copy()),pt(m.copy()),len(v),C.c_float(R),N,pt(out));r[k]=out
    return r
def relevo(h,P,N,T,Bt,e=.0016):
    """normal desenhada a partir de uma altura h(posição) em metros"""
    g=np.stack([(h(P+d)-h(P-d))/(2*e) for d in np.eye(3)*e],-1);N=un(N);T=un(T-N*(T*N).sum(-1,keepdims=True));Bt=un(Bt-N*(Bt*N).sum(-1,keepdims=True)-T*(Bt*T).sum(-1,keepdims=True));return -(g*T).sum(-1),(g*Bt).sum(-1)
def grava(nome,nx,ny,ao,ru,ex):
    k=1/np.maximum(1,np.hypot(nx,ny)/.95);im=np.stack([np.zeros_like(nx),ny*k,nx*k],-1);im=np.clip(im*127.5+127.5,0,255);im[...,0]=255;cv2.imwrite(G+nome+'_n.png',im.astype(np.uint8));cv2.imwrite(G+nome+'_o.png',np.clip(np.stack([ex,ru,ao],-1)*255,0,255).astype(np.uint8))
seno=lambda x:np.sin(x)
def crista(x): return (1-np.abs(np.sin(x)))**1.6     # dobra: crista fina, vale largo
if __name__=='__main__':
    # ================= vampiro
    z=np.load(G+'vampiro.npz');o=oclui(z,'v');h_=dict(zip(z['bones'],z['heads'].astype(float)));S=2048
    R,M=bake(z,'roupa',S,[o['roupa']]);P,N,ao,T,Bt=R[...,:3].astype(float),R[...,3:6].astype(float),R[...,6],R[...,7:10].astype(float),R[...,10:13].astype(float);u,vv=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S)
    man=((u>.31)&(u<.54)&(vv>.14)&(vv<.46))|((u>.49)&(u<.72)&(vv>.56));cal=((u>.53)&(u<.72)&(vv<.53))|((u>.30)&(u<.49)&(vv>.46)&~man);cam=(u>.74);frente=(u<.31)&(vv>.13)&(vv<.52);tron=~(man|cal|cam)
    def h(p):
        x,y,w=np.abs(p[...,0]),p[...,1],p[...,2];r=np.zeros_like(x)
        # manga: anéis inclinados no cotovelo e na axila
        a,b,c=h_['upperarm01.L'],h_['lowerarm01.L'],h_['wrist.L'];q=np.stack([x,y,w],-1);t1=((q-a)@un(b-a));t2=((q-b)@un(c-b));l1=np.linalg.norm(b-a)
        rm=.0075*crista(t2*62+q[...,2]*26+.8*seno(q[...,1]*40))*np.exp(-((t2-.0)/.075)**2)+.006*crista(t1*48+w*34+1)*np.exp(-((t1-.05)/.06)**2)+.0045*crista(t2*70-w*30)*np.exp(-((t2-.21)/.045)**2)
        r=np.where(man,rm,r)
        # calça: vinco passado, joelho, barra
        k=h_['lowerleg01.L'];rc=.0065*crista((y-k[1])*46+x*20+.7*seno(w*30))*np.exp(-((y-k[1])/.10)**2)+.0060*crista(y*44+x*30)*np.exp(-((y-.12)/.07)**2)+.007*crista((y-1.)*30+x*42)*np.exp(-((y-.95)/.07)**2)+.004*np.exp(-np.abs(x-(k[0]*.98+(y-.547)*-.075))/.006)*(w>.02)
        r=np.where(cal,rc,r)
        # paletó: dobras que saem do botão e da axila
        fr=w>.035;rad=np.hypot(x,(y-1.13));an=np.arctan2(y-1.13,x+1e-6);rt=.0055*crista(an*7.5+rad*6)*np.exp(-((rad-.10)/.07)**2)*fr+.006*crista((x-.17)*50+(y-1.36)*34)*np.exp(-(((x-.18)/.05)**2+((y-1.36)/.08)**2))+.005*crista(y*52+x*16)*np.exp(-((y-1.14)/.07)**2)*(~fr)
        ed=np.interp(y,[1.13,1.24,1.30,1.36,1.42,1.48,1.54,1.60],[.0,.007,.028,.047,.055,.063,.069,.085]);lw=np.interp(y,[1.16,1.22,1.40,1.47,1.50,1.60],[.0,.022,.066,.080,.040,.034]);d=x-ed-lw;lap=(y>1.15)&fr
        rt=rt*(1-.8*((d<.01)&lap))+.0040*(1-ss(-.0015,.0015,d))*lap
        rt=rt+.0030*ss(-.002,.002,.058-np.abs(x-.140))*(1-ss(-.0015,.0015,np.abs(y-.995)-.024))*fr
        return np.where(tron,rt,r)
    nx,ny=relevo(h,P,N,T,Bt);x,y,w=np.abs(P[...,0]),P[...,1],P[...,2];ed=np.interp(y,[1.13,1.24,1.30,1.36,1.42,1.48,1.54,1.60],[.0,.007,.028,.047,.055,.063,.069,.085]);lw=np.interp(y,[1.16,1.22,1.40,1.47,1.50,1.60],[.0,.022,.066,.080,.040,.034]);fr=w>.035
    lap=((x-ed-lw<0)&(y>1.16)&fr&frente)|((vv<.13)&(u<.52));linha=np.zeros((S,S),bool)
    a=np.ones((S,S,3),F)*F([.150,.088,.105])*1.0          # azul-noite arroxeado (BGR)
    a[lap]=F([.235,.135,.165]);trd=np.abs(x-ed-lw)<.0016;linha|=trd&(y>1.16)&fr&frente;linha|=(np.abs(np.abs(y-.995)-.024)<.0013)&(np.abs(x-.140)<.058)&fr&frente;linha|=(np.abs(np.abs(x-.140)-.058)<.0013)&(np.abs(y-.995)<.024)&fr&frente;linha|=(np.abs(y-1.335-.10*(x-.12))<.0016)&(np.abs(P[...,0]-.128)<.045)&fr&frente
    a[linha]=F([.03,.015,.02]);v0=cv2.resize(cv2.imread(G+'terno.png').astype(F)/255,(S,S));cs=u>.70;a[cs]=v0[cs]
    br=cs&(v0.min(-1)>.6);a[br]=F([.93,.92,.95]);vm=cs&(v0[...,2]>.4)&(v0[...,1]<.2);a[vm]=F([.06,.04,.74])
    lenco=(np.abs(P[...,0]-.128)<.030)&(y>1.337+.10*(x-.12))&(y<1.362+.018*np.abs(np.sin((P[...,0]-.128)*105)))&fr&frente;a[lenco]=F([.05,.03,.68])
    cv2.imwrite(G+'terno_d.png',np.clip(a,0,1)*255);grava('terno',np.where(M,nx,0),np.where(M,ny,0),np.where(M,ao,1.),np.where(lap,.30,.70),np.zeros((S,S)))
    q=cv2.resize(cv2.imread(G+'terno_q.png').astype(F)/255,(S,S)).mean(-1);ru_=cv2.GaussianBlur(np.random.default_rng(2).random((S,S)).astype(F),(0,0),22);ru_=(ru_-ru_.min())/(ru_.max()-ru_.min());k=ss(.60,.64,ru_)[...,None]*(~vm)[...,None];cv2.imwrite(G+'terno_qd.png',np.clip(a*(1-k)+a*k*.35+k*F([.03,.03,.035]),0,1)*255)
    # ================= moça
    z2=np.load(G+'moca.npz');o2=oclui(z2,'m');S=1536;R,M=bake(z2,'roupa',S,[o2['roupa']]);P,N,ao,T,Bt=R[...,:3].astype(float),R[...,3:6].astype(float),R[...,6],R[...,7:10].astype(float),R[...,10:13].astype(float)
    def h(p):
        x,y,w=p[...,0],p[...,1],p[...,2];an=np.arctan2(x,w+.03);k=ss(.95,.45,y);r=(.006+.016*k)*crista(an*(6.5)+.55*seno(y*5+1)+.3*seno(an*3))*ss(1.02,.80,y);d=np.abs(x);dv=np.hypot(d+.02,y-1.09);aa=np.arctan2(y-1.09,d+.03)
        r=r+.0055*crista(aa*6.0+.4*seno(dv*20))*np.exp(-((dv-.10)/.065)**2)+.0045*crista(y*50+d*22)*np.exp(-((y-1.08)/.045)**2);r=r+.004*crista(d*75+(y-1.3)*18)*np.exp(-((y-1.30)/.05)**2)*np.exp(-(d/.07)**2)*(w>0);return r
    nx,ny=relevo(h,P,N,T,Bt);y=P[...,1];a=np.ones((S,S,3),F)*F([.22,.50,.05]);cv2.imwrite(G+'vestido_d.png',np.clip(a,0,1)*255);grava('vestido',np.where(M,nx,0),np.where(M,ny,0),np.where(M,ao,1.),np.full((S,S),.28),np.zeros((S,S)))
    # ================= pele: cor limpa de desenho, só o que é traço fica
    for nm,zz,oo,alvo,sai in(('pele_v',z,o,F([.77,.76,.86]),'pele_vd'),('pele_m',z2,o2,F([.60,.72,.93]),'pele_md'),('pele_q',z,o,F([.77,.76,.86]),'pele_qd')):
        im=cv2.imread(G+nm+'.jpg').astype(F)/255;S=im.shape[0];b=im.reshape(-1,3);base=np.median(im[int(S*.35):int(S*.6),int(S*.70):int(S*.98)].reshape(-1,3),0) if 0 else np.median(im[int(S*.15):int(S*.5),int(S*.25):int(S*.5)].reshape(-1,3),0)
        s_=cv2.bilateralFilter(im,9,.12,7);g=cv2.GaussianBlur(im,(0,0),60);df=np.abs(s_/np.maximum(g,.05)-1).max(-1);k=ss(.16,.34,df) if nm!='pele_q' else ss(.10,.26,np.abs(s_-base).max(-1))
        face=np.zeros((S,S),F);Rk,Mk=bake(zz,'corpo',1024,[oo['corpo']]);Pk=cv2.resize(Rk[...,:3],(S,S));ey=zz['heads'][list(zz['bones']).index('eye.L')]
        perto=(Pk[...,2]>.04)&(np.abs(Pk[...,1]-ey[1]+.03)<.12)&(np.abs(Pk[...,0])<.09);k=k*(perto if nm!='pele_q' else 1);k=cv2.GaussianBlur(k.astype(F),(0,0),.8)[...,None]
        k=np.maximum(k,((im.max(-1)<.30)&((Pk[...,1]>ey[1]+.0)|(nm!='pele_m'))&(nm!='pele_q')).astype(F)[...,None])
        if nm=='pele_q': rr=cv2.GaussianBlur(np.random.default_rng(4).random((S,S)).astype(F),(0,0),26);rr=(rr-rr.min())/(rr.max()-rr.min());k=np.maximum(ss(.10,.26,np.abs(s_-base).max(-1))*ss(.52,.56,rr),(perto&(ss(.10,.3,np.abs(cv2.imread(G+'pele_v.jpg').astype(F)/255-base).max(-1))>.5)).astype(F));k=np.maximum(k,(im.max(-1)<.12)*(Pk[...,1]>ey[1]));k=cv2.GaussianBlur(k.astype(F),(0,0),1.)[...,None]
        if nm=='pele_m': vd=((im[...,1]<.12)&(im[...,2]<.12)&(Pk[...,1]>1.2)&(Pk[...,1]<1.5))[...,None]
        out=alvo*(1-k)+np.clip(s_*alvo/np.maximum(base,.05),0,1)*k
        if nm=='pele_m': vd=cv2.GaussianBlur(vd.astype(F),(0,0),1.5).reshape(S,S,1);out=out*(1-vd)+F([.20,.45,.05])*vd
        if nm!='pele_q':   # bochecha e ponta do nariz em cor
            c=F([-.10,-.16,.02] if nm=='pele_m' else [-.03,-.05,-.03]);X,Y=np.abs(Pk[...,0]),Pk[...,1]-ey[1];e=np.exp(-(((X-.045)/.016)**2+((Y+.040)/.011)**2))*(Pk[...,2]>.04);out=out+cv2.GaussianBlur(e.astype(F),(0,0),2)[...,None]*c
        cv2.imwrite(G+sai+'.png',np.clip(out,0,1)*255)
        mk=Mk.astype(F);aa=np.where(Mk,Rk[...,6],0.);aa=cv2.GaussianBlur(aa,(0,0),7)/np.maximum(cv2.GaussianBlur(mk,(0,0),7),1e-3);aa=np.where(Mk,aa,1.);grava(sai,np.zeros((1024,1024)),np.zeros((1024,1024)),aa,np.full((1024,1024),.5),np.zeros((1024,1024)))
    # ================= cabelo: mechas
    for nm,cor,luz in(('cab_v',F([.115,.060,.070]),9),('cab_m',F([.045,.085,.62]),7)):
        im=cv2.imread(G+nm+'.a.png',-1).astype(F)/255;S=im.shape[0];g=im[...,:3].mean(-1);u,vv=np.meshgrid(np.arange(S)/S,np.arange(S)/S);rg=np.random.default_rng(5);r=rg.random(400).astype(F)
        if nm=='cab_v': g=cv2.GaussianBlur(g,(0,0),2.2);g=(g-cv2.GaussianBlur(g,(0,0),14));f=g/(np.abs(g).std()*3+1e-6);x_=np.where(u<.5,u,1-u);me=np.sin((x_*1.4+vv*.9)*62+3*np.sin(vv*7))
        else: x_=u+.012*np.sin(vv*9+u*20)+.006*np.sin(vv*23);me=.6*np.sin(x_*150+2*np.sin(x_*37))+.4*np.sin(x_*330);f=me*.4
        H_=cv2.GaussianBlur((me*.8+f*.35).astype(F),(0,0),1.5);nx=-np.gradient(H_,axis=1)*(9 if nm=='cab_m' else 7);ny=np.gradient(H_,axis=0)*7*(nm=='cab_v')
        k=(.80+.30*ss(-.5,.8,H_))[...,None];ink=(1-ss(-1.05,-.80,H_))[...,None];al=ss(.35,.55,im[...,3]);out=cor*k*(1-.72*ink)
        cv2.imwrite(G+nm+'d.a.png',np.dstack([np.clip(out,0,1)*255,al*255]).astype(np.uint8));Rk,Mk=bake(z if nm=='cab_v' else z2,'cabelo',1024,[(o if nm=='cab_v' else o2)['cabelo']]);grava(nm+'d',np.clip(nx,-.8,.8),np.clip(ny,-.8,.8),np.where(Mk,Rk[...,6],1.),np.full((S,S),.3),np.zeros((S,S)))
    print('ok')
