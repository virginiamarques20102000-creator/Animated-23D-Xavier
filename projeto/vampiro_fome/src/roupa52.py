"""roupa52.py — veste o vampiro para o calor: regata, bermuda e chinelo (corta a malha CC0 do MakeHuman e pinta por posição)"""
import sys;sys.path.insert(0,'k60');import numpy as np,cv2,json
import monta52 as M,desenho as D
F=np.float32;OUT='k60/g3/';com=[('olho','eyes_high-poly',0),('dente','teeth_teeth_base',0),('lingua','tongue_tongue01',0),('corpo','corpo',0)]
ss=D.ss;ip=np.interp
def comp(v,t):
    _,iv=np.unique(np.round(v*2e4).astype(int),axis=0,return_inverse=True);iv=iv.ravel();import scipy.sparse as S,scipy.sparse.csgraph as G;q=iv[t];n=iv.max()+1;A=S.coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),(n,n));return G.connected_components(A,False)[1][iv]
def f_cam(p):
    """>0 onde a regata existe"""
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2];r=ip(y,[1.28,1.315,1.36,1.42,1.50,1.60],[.24,.180,.158,.148,.142,.138])-x;k=np.clip((z+.075)/.09,0,1);k=k*k*(3-2*k);rx=.076+.006*k;ry=.10+.065*k;g=(1-np.sqrt((x/rx)**2+((y-1.60)/ry)**2))*.09;return np.minimum(r,-g)
f_ber=lambda p:p[:,1]-.585
def corta(v,W,t,tu,uv,f):
    """recorta triângulos em f=0, interpolando tudo"""
    d=f(v);V=[*v];Ws=[*W];UV=[*uv];T=[];TU=[];ch={}
    def meio(i,j,a,b):
        k=(i,j,a,b)
        if k not in ch: s=d[i]/(d[i]-d[j]);V.append(v[i]+(v[j]-v[i])*s);Ws.append(W[i]+(W[j]-W[i])*s);UV.append(uv[a]+(uv[b]-uv[a])*s);ch[k]=(len(V)-1,len(UV)-1)
        return ch[k]
    for q,u in zip(t,tu):
        P=[]
        for a in range(3):
            b=(a+1)%3;i,j=q[a],q[b]
            if d[i]>0: P.append((i,u[a]))
            if (d[i]>0)!=(d[j]>0): P.append(meio(i,j,u[a],u[b]))
        for k in range(1,len(P)-1): T.append([P[0][0],P[k][0],P[k+1][0]]);TU.append([P[0][1],P[k][1],P[k+1][1]])
    return np.array(V,F),np.array(Ws,F),np.array(T),np.array(TU),np.array(UV,F)
def subdiv(v,W,t,tu,uv):
    """divide cada triângulo em 4 com curvatura (tesselação de Phong), costurando emendas por posição"""
    _,iv=np.unique(np.round(v*2e4).astype(int),axis=0,return_inverse=True);iv=iv.ravel();c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N=np.stack([np.bincount(iv[t].ravel(),np.repeat(c[:,k],3),iv.max()+1) for k in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;n=N[iv]
    def ar(q): e=np.sort(np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]),1);u,i=np.unique(e,axis=0,return_inverse=True);return u,i.reshape(3,-1).T
    e,i=ar(t);a,b=e.T;m=(v[a]+v[b])/2;p=lambda k:m-n[k]*((m-v[k])*n[k]).sum(1,keepdims=True);al=.65*(1-ss(1.08,1.22,m[:,1:2]));m=m*(1-al)+al*(p(a)+p(b))/2;eu,iu=ar(tu);o,ou=len(v),len(uv);f=lambda t,i,o:np.concatenate([np.stack([t[:,0],i[:,0]+o,i[:,2]+o],1),np.stack([i[:,0]+o,t[:,1],i[:,1]+o],1),np.stack([i[:,2]+o,i[:,1]+o,t[:,2]],1),i+o])
    return np.r_[v,m].astype(F),np.r_[W,(W[a]+W[b])/2].astype(F),f(t,i,o),f(tu,iu,ou),np.r_[uv,(uv[eu[:,0]]+uv[eu[:,1]])/2].astype(F)
def compacta(v,W,t,tu,uv): u,iv=np.unique(t,return_inverse=True);return v[u],W[u],iv.reshape(t.shape),tu,uv,u
if __name__=='__main__':
    # guarda pesos inteiros
    M.W4=lambda W:(np.zeros((len(W),4),np.int16),W);M.OUT='k60/x/';ap={}
    M.monta('solto0',M.vamp,com+[('roupa','outfit_male_casualsuit04',0)],1.72);z=np.load('k60/x/solto0.npz')
    M2=M.pack;M.pack=lambda f:(lambda m,a:(m,{**a,'deleteVerts':np.array([],int)}))(*M2(f));M.monta('solto1',M.vamp,com+[('roupa','outfit_male_casualsuit04',0)],1.72);z1=np.load('k60/x/solto1.npz')
    dv=M2('proxies/outfit_male_casualsuit04.pack')[1]['deleteVerts'].astype(int)
    v,W,t,tu,uv=[z['roupa_'+k] for k in('v','w','t','tu','uv')];c=comp(v,t);mn={k:v[c==k,1].min() for k in np.unique(c)};cal=np.array([mn[k]<.5 for k in c]);print('partes',{int(k):(round(float(a),2),int((c==k).sum())) for k,a in mn.items()})
    n=D.nor(v.astype(float),t);n*=np.sign(((v-v.mean(0))*n).sum());G=[]
    # bermuda larga: abre em volta de cada perna
    vv=v.copy();x=v[:,0];sx=np.sign(x);eix=np.stack([sx*ip(v[:,1],[.5,.95],[.135,.085]),v[:,1],0*x+.0],1);r=v-eix;r[:,1]=0;r/=np.linalg.norm(r,axis=1,keepdims=True)+1e-6;ab=ss(.92,.58,v[:,1])
    r[:,0]=np.where(np.abs(x)<.045,r[:,0]*.2,r[:,0]);vv=np.where(cal[:,None],vv+n*.006+r*(.010*ab)[:,None],vv+n*(.007+.010*ss(1.15,.98,v[:,1]))[:,None]);pt_=[]
    for sel,f in((cal,f_ber),(~cal,f_cam)):
        q=sel[t].all(1);A_=subdiv(vv.astype(F),W,t[q],tu[q],uv);A_=subdiv(*A_) if f is f_cam else A_;pt_.append(corta(*A_,f))
    a,b=pt_;o=len(a[0]);ou=len(a[4]);R=compacta(np.r_[a[0],b[0]],np.r_[a[1],b[1]],np.r_[a[2],b[2]+o],np.r_[a[3],b[3]+ou],np.r_[a[4],b[4]]);qc=(np.arange(o+len(b[0]))<o)[R[5]]
    # corpo: apaga só o que fica bem coberto
    B,BW,bt,btu,buv,reg=[z1['corpo_'+k] for k in('v','w','t','tu','uv','reg')];cob=np.isin(reg,dv);y=B[:,1];cb=cob&np.where(y<1.0,f_ber(B)>.05,f_cam(B)>.035);ok=~cb[bt].all(1);u,iv=np.unique(bt[ok],return_inverse=True)
    S=dict(np.load('k50/g3/vampiro.npz'));S={k:x for k,x in S.items() if not k.startswith(('corpo','roupa','sapato'))}
    def w4(W,n=4): i=np.argsort(-W,1)[:,:n];q=np.take_along_axis(W,i,1);return i.astype(np.int16),(q/(q.sum(1,keepdims=True)+1e-9)).astype(F)
    def poe(k,v,W,t,tu,uv): S[k+'_v']=v.astype(F);S[k+'_wi'],S[k+'_w']=w4(W,8 if k=='roupa' else 4);S[k+'_t']=t.astype(np.int32);S[k+'_tu']=tu.astype(np.int32);S[k+'_uv']=uv.astype(F)
    poe('corpo',B[u],BW[u],iv.reshape(-1,3),btu[ok],buv);S['corpo_m']=z1['corpo_m'][:,u];poe('roupa',*R[:5])
    # chinelo: sola pelo contorno do pé, tiras em Y
    bo=list(S['bones']);CV,CW,CT,CTU=[],[],[],[];CUV=np.array([[.25,.5],[.75,.5]],F);off=0
    def malha(Q,osso,cor,fecha=False):
        global off
        h,w=Q.shape[:2];q=Q.reshape(-1,3);w_=np.zeros((len(q),len(bo)),F);w_[:,osso]=1;i=np.arange(h*w).reshape(h,w);a,b,c_,d=i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1];T=np.concatenate([np.stack([a,b,c_],-1).reshape(-1,3),np.stack([a,c_,d],-1).reshape(-1,3)]);CV.append(q);CW.append(w_);CT.append(T+off);CTU.append(np.full(T.shape,cor));off+=len(q)
    for s_,l in((1,'L'),(-1,'R')):
        p=B[(y<.07)&(B[:,0]*s_>0)];zs=np.linspace(p[:,2].min()-.012,p[:,2].max()+.014,22);osso=bo.index('foot.'+l);E=[]
        for zz in zs:
            q=p[np.abs(p[:,2]-np.clip(zz,p[:,2].min()+.012,p[:,2].max()-.012))<.014];E.append((q[:,0].min(),q[:,0].max()))
        E=np.array(E);E=cv2.GaussianBlur(E.astype(F),(1,5),1.);k=np.linspace(-1,1,22);fe=np.sqrt(np.clip(1-np.abs(k)**5,0,1));ce=E.mean(1);la=(E[:,1]-E[:,0])/2+.009;yb=p[:,1].min()
        an=np.linspace(0,1,13);lado=np.cos(an*np.pi);topo=np.stack([ce[:,None]+la[:,None]*fe[:,None]*lado[None],np.full((22,13),yb+.004),np.repeat(zs[:,None],13,1)],-1);bai=topo-[0,.024,0];malha(topo,osso,0);malha(np.stack([topo[:,0],bai[:,0]],1),osso,0);malha(np.stack([topo[:,-1],bai[:,-1]],1),osso,0);malha(np.stack([topo[-1],bai[-1]],0),osso,0);malha(np.stack([topo[0],bai[0]],0),osso,0)
        # tiras: do vão do dedão até os lados, por cima do peito do pé
        zf=p[:,2].max();ap=np.array([ce[18]-s_*.016,yb+.02,zf-.052])
        for sd in(-1,1):
            fim=np.array([ce[9]+sd*(la[9]-.004),yb+.006,zs[9]]);C_=[]
            for h in np.linspace(0,1,12):
                q=ap*(1-h)+fim*h;m=B[(np.hypot(B[:,0]-q[0],B[:,2]-q[2])<.014)&(B[:,1]<.16)];q[1]=max(q[1],(m[:,1].max() if len(m) else 0)+.006) if h<.86 else q[1];C_.append(q)
            C_=np.array(C_);C_=np.stack([np.convolve(np.pad(C_[:,k_],2,'edge'),np.ones(5)/5,'valid') for k_ in range(3)],1);C_[0]=ap-[0,.012,0];tg=np.gradient(C_,axis=0);wd=np.cross(tg,[0,1.,0]);wd/=np.linalg.norm(wd,axis=1,keepdims=True)+1e-9;L_=.006+.004*np.linspace(0,1,12);malha(np.stack([C_-wd*L_[:,None]-[0,.003,0],C_-wd*L_[:,None]*.6+[0,.003,0],C_+wd*L_[:,None]*.6+[0,.003,0],C_+wd*L_[:,None]-[0,.003,0]],1),osso,1)
    poe('sapato',np.concatenate(CV),np.concatenate(CW),np.concatenate(CT),np.concatenate(CTU),CUV);np.savez(OUT+'solto.npz',**S);print({k:S[k].shape for k in S if k[-2:]=='_t'})
    im=np.zeros((16,32,3),np.uint8);im[:,:16]=(190,120,20);im[:,16:]=(60,205,250);cv2.imwrite(OUT+'chinelo.png',im)
    # ---------- pintura
    D.G=OUT;o_=D.oclui(S,'v');Sz=2048;at=qc.astype(float);Rk,Mk=D.bake(S,'roupa',Sz,[o_['roupa'],at]);P,N,ao,cl=Rk[...,:3].astype(float),Rk[...,3:6].astype(float),Rk[...,6],Rk[...,7]>.5;T,Bt=Rk[...,8:11].astype(float),Rk[...,11:14].astype(float);print('cobre',Mk.mean())
    def h(p):
        x,y,w=p[...,0],p[...,1],p[...,2];ax=np.abs(x);cr=D.crista;be=.010*cr(np.arctan2(ax-.12,w+.001)*3.2+.6*np.sin(y*14))*ss(.95,.62,y)+.006*cr((y-.93)*38+ax*30)*np.exp(-((y-.93)/.05)**2)
        ca=.0030*cr(x*330)*0+.008*cr(y*34+ax*17+.8*np.sin(x*11))*np.exp(-((y-1.10)/.07)**2)+.006*cr((ax-.10)*46+(y-1.25)*24)*np.exp(-((y-1.27)/.09)**2)*np.exp(-((ax-.13)/.05)**2);return np.where(cl,be,ca)
    nx,ny=D.relevo(h,P,N,T,Bt);x,y,w=P[...,0],P[...,1],P[...,2];a=np.ones((Sz,Sz,3),F)*F([.93,.95,.97]);vi=.0  # regata branca
    ca=f_cam(P.reshape(-1,3)).reshape(Sz,Sz);bor=(ca<.013)&~cl;a[bor]=F([.10,.08,.62]);a[(np.abs(ca-.013)<.0014)&~cl]=F([.03,.02,.10])
    a[~cl&~bor]*=(1-.10*(np.abs(np.sin(x*420))>.93)[~cl&~bor])[:,None]
    a[cl]=F([.075,.055,.66]);
    def morcego(u,v):   # u,v em -1..1
        au=np.abs(u);asa=(v<.42-.35*(au-.55)**2*3)&(v>-.10+.26*np.abs(np.sin(au*np.pi*1.5))-.16*au)&(au<.98);co=(au<.15)&(v>-.40)&(v<.36);ore=(np.abs(au-.10)<.055*(1-(v-.32)/.26))&(v>=.32)&(v<.58);return asa|co|ore
    for sg in(1,-1):   # estampa na bermuda, enrolada na perna
        q=cl&(np.sign(x)==sg);an=np.arctan2(x-sg*.115,w)*.105;gu,gv=an/.098,(y-.02)/.088;li=np.floor(gv);uu=((gu+.5*(li%2))%1-.5)*2/.78;vv=(gv%1-.5)*2/.62;a[q&morcego(uu,vv)&(y<.965)]=F([.10,.72,.98]);
    a[cl&(np.abs(y-.602)<.0016)]=F([.03,.02,.30]);cos=cl&(y>.975);a[cos]=F([.92,.92,.95])
    # morcego vermelho no peito da regata
    a[~cl&~bor&(w>.02)&morcego(x/.082,(y-1.255)/.082)]=F([.10,.06,.72])
    cv2.imwrite(OUT+'solto_d.png',np.clip(a,0,1)*255);D.grava('solto',np.where(Mk,nx,0),np.where(Mk,ny,0),np.where(Mk,ao,1.),np.full((Sz,Sz),.75),np.zeros((Sz,Sz)))
    g=np.random.default_rng(6);f=lambda k:cv2.resize(g.random((k,k)).astype(F),(Sz,Sz),interpolation=cv2.INTER_CUBIC);ru=.6*f(14)+.4*f(40);k=np.maximum(ss(.52,.60,ru),ss(.05,.0,np.where(cl,y-.585,ca)+(.5-ru)*.05))[...,None];q=a*(1-k)+a*k*.10+k*F([.035,.035,.04]);bz=(np.abs(ru-.525)<.012)[...,None];q=np.where(bz,F([.12,.30,.62]),q);cv2.imwrite(OUT+'solto_qd.png',np.clip(q,0,1)*255)
    # pele: sombra de contato nova; pele clara igual nas pernas
    Rb,Mb=D.bake(S,'corpo',1024,[o_['corpo']]);mk=Mb.astype(F);aa=cv2.GaussianBlur(np.where(Mb,Rb[...,6],0.),(0,0),7)/np.maximum(cv2.GaussianBlur(mk,(0,0),7),1e-3);aa=np.where(Mb,aa,1.);D.grava('pele_sd',np.zeros((1024,1024)),np.zeros((1024,1024)),aa,np.full((1024,1024),.5),np.zeros((1024,1024)))
    print('ok')
