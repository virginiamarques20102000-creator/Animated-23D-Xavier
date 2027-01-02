"""Samurai e ninjas em 3D: corpo MakeHuman no esqueleto das capturas (UAL, CC0), roupa por código com balanço próprio; tudo deformado em numpy."""
import sys,os,math
sys.path[:0]=['/home/user/Animated-23D-Xavier/projeto/pavio','/home/user/Animated-23D-Xavier/projeto/ceu']
from zumbi import *
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def cor(h): h=h.lstrip('#');return tuple(((int(h[i:i+2],16)/255)**2.2) for i in(0,2,4))
_M={}
def mat(n,c,dobra=None,gola=None):
    """cor chapada + riscos de dobra (dobra = eixo comprido do risco) + decote pintado (gola = zV,zg,pele,cor)"""
    if n in _M: return _M[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new;d=N('ShaderNodeBsdfDiffuse');o=N('ShaderNodeOutputMaterial');L(d.outputs[0],o.inputs[0]);m.pass_index=len(_M)+1;_M[n]=m
    def M(op,a,b=0.):
        q=N('ShaderNodeMath');q.operation=op
        for k,v in enumerate((a,b)): (setattr(q.inputs[k],'default_value',v) if isinstance(v,(int,float)) else L(v,q.inputs[k]))
        return q.outputs[0]
    def X(f,a,b):
        q=N('ShaderNodeMix');q.data_type='RGBA'
        for k,v in((0,f),(6,a),(7,b)): (setattr(q.inputs[k],'default_value',v if isinstance(v,(int,float)) else (*v,1)) if isinstance(v,(int,float,tuple)) else L(v,q.inputs[k]))
        return q.outputs[2]
    k=cor(c);T=(.008,.006,.009);at=N('ShaderNodeAttribute');at.attribute_name='rest'
    if dobra:
        def no(esc,off,e2=1.):
            mp=N('ShaderNodeMapping');s=[esc]*3;s['xyz'.index(dobra)]=esc*.16;mp.inputs['Scale'].default_value=s;mp.inputs['Location'].default_value=(off,off*.7,off*1.3);L(at.outputs['Vector'],mp.inputs[0]);q=N('ShaderNodeTexNoise');q.inputs['Scale'].default_value=1;q.inputs['Detail'].default_value=1.2;L(mp.outputs[0],q.inputs[0]);return q.outputs[0]
        for esc,off,wd,li in((13,0,.011,.52),(20,5,.009,.55)): f=M('MULTIPLY',M('SUBTRACT',M('MULTIPLY',no(esc*.5,off+9),1.),li),.35);k=X(M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',no(esc,off),.5)),M('MINIMUM',f,wd)),k,T)
    if gola:
        zV,zg,pe,cg=gola;sp=N('ShaderNodeSeparateXYZ');L(at.outputs['Vector'],sp.inputs[0]);x,y,z=sp.outputs;fr=M('LESS_THAN',y,-.012)
        def lado(sg,ab): return M('SUBTRACT',M('MULTIPLY',x,sg),M('MULTIPLY',M('SUBTRACT',z,ab),.078/(zg-zV)))  # <0 = dentro do V
        a=lado(1,zV);b=lado(-1,zV);d1=M('MAXIMUM',a,b)
        def fx(q,lo,hi): return M('MULTIPLY',M('GREATER_THAN',q,lo),M('LESS_THAN',q,hi))
        # gola direita por baixo, esquerda por cima cruzando até a faixa
        k=X(M('MULTIPLY',fr,M('LESS_THAN',d1,0)),k,cor(pe))
        for sg,q,ot in((-1,b,a),(1,a,b)):
            li=M('MULTIPLY',fr,M('MULTIPLY',fx(q,-.004,.040),M('GREATER_THAN',M('MULTIPLY',x,sg),-.075)));  li=M('MULTIPLY',li,M('GREATER_THAN',ot,-9.)) if sg>0 else M('MULTIPLY',li,M('LESS_THAN',ot,.0))if False else li
            k=X(li,k,T);k=X(M('MULTIPLY',fr,M('MULTIPLY',fx(q,.001,.0355),M('GREATER_THAN',M('MULTIPLY',x,sg),-.075))),k,cor(cg))
    pl=N('ShaderNodeAttribute');pl.attribute_name='pele';k=X(M('GREATER_THAN',pl.outputs['Fac'],.0),k,cor('#eab79c'));ti=N('ShaderNodeAttribute');ti.attribute_name='tinta';k=X(M('GREATER_THAN',ti.outputs['Fac'],.75),k,T)
    (setattr(d.inputs[0],'default_value',(*k,1)) if isinstance(k,tuple) else L(k,d.inputs[0]));return m
def tubo(aneis,fecha=(0,0)):
    """aneis: lista de matrizes (k,3) -> vértices e faces"""
    k=len(aneis[0]);V=np.concatenate(aneis);F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(aneis)-1) for j in range(k)]
    if fecha[0]: F.append(tuple(range(k-1,-1,-1)))
    if fecha[1]: F.append(tuple(range((len(aneis)-1)*k,len(aneis)*k)))
    return V,F
def normais(V,F4):
    n=np.zeros_like(V);a,b,c,d=F4.T;f=np.cross(V[c]-V[a],V[d]-V[b])
    for q in(a,b,c,d): np.add.at(n,q,f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
class Gente:
    def __init__(s,nome,tipo,**k):
        z=s.z=Zumbi(nome,vivo=True,**k);s.r=z.r;s.tipo=tipo;s.nome=nome;s.nomes=z.nomes;s.P={b:(np.array(a),np.array(c)) for b,(a,c) in s.r.P.items()};s.R0={b:np.linalg.inv(np.array(s.r.o.data.bones[b].matrix_local)) for b in s.nomes};s.pecas=[]
        s.brel=np.array([list(s.r.o.data.bones[b].matrix_local) for b in s.nomes])
        for o in z.obs: bpy.data.objects.remove(o)
        F=[f[0] for f in faces(J("models/human_full_size.json")) if f[2]==0];s.F4=np.array([list(f)+[f[2]]*(4-len(f)) for f in F]);us=np.unique(s.F4);mp=np.full(len(z.O),-1);mp[us]=np.arange(len(us));s.F4=mp[s.F4];s.O=z.O[us];s.U=z.U[us];s.alt={q:z.alt[q] for q in z.alt}
        s.N=normais(s.O,s.F4);s.us=us;(s.samurai if tipo=='samurai' else s.ninja)()
    # --- utilidades
    def w(s,*b): return s.U[:,[s.nomes.index('DEF-'+x) for x in b if 'DEF-'+x in s.nomes]].sum(1)
    def uni(s,V,f):
        """pesos: f devolve {osso: vetor}"""
        U=np.zeros((len(V),len(s.nomes)))
        for b,w_ in f.items(): U[:,s.nomes.index('DEF-'+b)]+=w_
        return U/np.maximum(U.sum(1,keepdims=True),1e-9)
    def poe(s,n,V,F,U,m,mole=None,grav=.0,liso_=True,colide=False,esp=0):
        me=bpy.data.meshes.new(s.nome+n);me.from_pydata(V.tolist(),[],[tuple(int(i) for i in f) for f in F]);o=bpy.data.objects.new(s.nome+n,me);C.collection.objects.link(o);me.materials.append(m);liso(o) if liso_ else None;repouso(o);o.pass_index=len(s.pecas)+1
        if esp: md=o.modifiers.new('e','SOLIDIFY');md.thickness=esp;md.offset=0
        p=dict(o=o,V=np.array(V,float),U=U,mole=mole,grav=grav,x=None,colide=colide);s.pecas.append(p);return p
    def pele(s,n,mask,m,infla=0.,alisa=0,**k):
        """pedaço da pele do corpo, inflado"""
        f=s.F4[mask[s.F4].all(1)];us=np.unique(f);mp=np.full(len(s.O),-1);mp[us]=np.arange(len(us));inf=infla[us][:,None] if isinstance(infla,np.ndarray) else infla;F=[tuple(dict.fromkeys(mp[q])) for q in f];P=s.O[us]+s.N[us]*inf
        if alisa:
            E=np.unique(np.sort(np.concatenate([mp[f][:,[a,b]] for a,b in((0,1),(1,2),(2,3),(3,0))]),1),axis=0);E=E[E[:,0]!=E[:,1]];g=np.zeros(len(us));np.add.at(g,E.ravel(),1);uq,ct=np.unique(np.sort(np.concatenate([mp[f][:,[a,b]] for a,b in((0,1),(1,2),(2,3),(3,0))]),1),axis=0,return_counts=True);bd=np.zeros(len(us),bool);bd[uq[ct==1].ravel()]=True
            for _ in range(alisa): Q=np.zeros_like(P);np.add.at(Q,E[:,0],P[E[:,1]]);np.add.at(Q,E[:,1],P[E[:,0]]);Q/=g[:,None];P=np.where(bd[:,None],P,P*.4+Q*.6)
            P=np.where(((P-s.O[us])*s.N[us]).sum(1,keepdims=True)<.008,s.O[us]+s.N[us]*.008,P)
        s.us_=us;return s.poe(n,P,F,s.U[us],m,**k)
    def saia(s,n,z0,z1,r0,r1,m,pregas=0,amp=0,k=64,nz=14,duro=.0,abre=None,cy=.02,mole=1.,esp=.006,perna=1.):
        A=[];TI=[]
        for i in range(nz):
            q=i/(nz-1);u_=0 if not abre else abre*(.25+q);th=np.linspace(u_,2*np.pi-u_,k,endpoint=False);TI.append((np.sin(th*pregas+.35)>.0)&(np.roll(np.sin(th*pregas+.35),1)<=0)&(q>.02) if pregas and not abre else np.zeros(k));rx=r0[0]+(r1[0]-r0[0])*q**.8;ry=r0[1]+(r1[1]-r0[1])*q**.8;pr=1+amp*q**.6*np.sign(np.sin(th*pregas))*np.abs(np.sin(th*pregas))**.6;A.append(np.stack([np.sin(th)*rx*pr,cy-np.cos(th)*ry*pr,np.full(k,z0+(z1-z0)*q)],1))
        V,F=tubo(A)
        if abre: F=[f for f in F if not(f[0]%k==k-1)]
        L=ss(-.09,.09,V[:,0]);h=ss(z0-.02,z0-.26,V[:,2]);kn=s.P['DEF-shin.L'][0][2];c=ss(kn+.10,kn-.10,V[:,2])*perna;U=s.uni(V,{'hips':1-h,'thigh.L':h*L*(1-c),'thigh.R':h*(1-L)*(1-c),'shin.L':h*L*c,'shin.R':h*(1-L)*c});p=s.poe(n,V,F,U,m,mole=ss(z0-.05,z1,V[:,2])*mole,colide=True,grav=.3,esp=esp);p['o'].data.attributes.new('tinta','FLOAT','POINT').data.foreach_set('value',np.concatenate(TI).astype(np.float32));return p
    def manga(s,l,m,x1=.93,r0=.076,r1=(.080,.160),cai=.055,nome='manga',ini=-.035):
        e=1 if l=='L' else -1;a=s.P['DEF-upper_arm.'+l][0];c=s.P['DEF-forearm.'+l][0];h=s.P['DEF-hand.'+l][0];xa=abs(a[0])+ini;xb=abs(c[0])+(abs(h[0])-abs(c[0]))*x1;A=[]
        for i in range(16):
            q=i/15;x=xa+(xb-xa)*q;th=np.linspace(0,2*np.pi,28,endpoint=False);ry=r0+(r1[0]-r0)*q;rz=r0+(r1[1]-r0)*q**1.3;w_=1+.03*np.sin(th*5+q*4)*q;A.append(np.stack([np.full(28,e*x),a[1]+np.sin(th)*ry*w_,a[2]-cai*q-np.cos(th)*rz*w_],1))
        V,F=tubo(A);x=np.abs(V[:,0]);k=ss(abs(c[0])-.07,abs(c[0])+.07,x);sh=1-ss(xa,xa+.07,x);U=s.uni(V,{'shoulder.'+l:sh*.7,'spine.003':sh*.3,'upper_arm.'+l:(1-sh)*(1-k),'forearm.'+l:(1-sh)*k});return s.poe(nome+l,V,F if e>0 else [f[::-1] for f in F],U,m,mole=ss(xa+.1,xb,x)*(.35+.65*ss(a[2]+.02,a[2]-cai-r1[1],V[:,2])),grav=.8,esp=.006)
    def faixa(s,n,z0,z1,inf,m,cy=None,k=48,osso='hips',osso2='spine.001'):
        """cinto que segue o corpo"""
        T=(s.w('hips','spine.001','spine.002','thigh.L','thigh.R')>.6);A=[]
        for z_ in np.linspace(z0,z1,6):
            q=s.O[T&(abs(s.O[:,2]-z_)<.03)];rx=np.abs(q[:,0]).max()+inf;y0,y1=q[:,1].min()-inf,q[:,1].max()+inf;th=np.linspace(0,2*np.pi,k,endpoint=False);bo=1+.012*math.sin((z_-z0)/(z1-z0)*math.pi);A.append(np.stack([np.sin(th)*rx*bo,(y0+y1)/2-np.cos(th)*(y1-y0)/2*bo,np.full(k,z_)+.006*np.sin(th*2+z_*40)],1))
        V,F=tubo(A);t=ss(z0-.03,z1+.05,V[:,2]);s.cint=(A[3][:,1].min(),(z0+z1)/2);return s.poe(n,V,F,s.uni(V,{osso:1-t*.7,osso2:t*.7}),m)
    def tira(s,n,P,larg,m,U,mole=None,grav=.5,nor=(0,-1,0)):
        """fita ao longo de uma linha"""
        P=np.array(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;nr=np.array(nor,float);nr=np.broadcast_to(nr,P.shape);B=np.cross(T,nr);B/=np.linalg.norm(B,axis=1,keepdims=True)+1e-9;lg=np.broadcast_to(larg,(len(P),))[:,None];V=np.concatenate([P-B*lg,P+B*lg]);k=len(P);return s.poe(n,V,[(i,i+1,k+i+1,k+i) for i in range(k-1)],U(V),m,mole=None if mole is None else np.tile(mole,2),grav=grav,esp=.008)
    def bola(s,n,c,r,m,osso,kx=14,kz=9,rot=0):
        A=[]
        for i in range(1,kz):
            f=math.pi*i/kz;th=np.linspace(0,2*np.pi,kx,endpoint=False);A.append(np.stack([np.sin(th)*r[0]*math.sin(f),-np.cos(th)*r[1]*math.sin(f),np.full(kx,-r[2]*math.cos(f))],1))
        V,F=tubo(A,(1,1));cr,sr=math.cos(rot),math.sin(rot);V=V@np.array([[1,0,0],[0,cr,-sr],[0,sr,cr]]).T+np.array(c);return s.poe(n,V,F,s.uni(V,{osso:np.ones(len(V))}),m)
    def olhos(s,iris='#3a2418',r=.0125):
        for i,e in enumerate(s.z.olhos):
            c=np.array(e);s.bola(f'olho{i}',c,(r,r,r),mat('branco','#efe6da'),'head');d=np.array([0,-1,0]);s.bola(f'iris{i}',c+d*(r*.62),(r*.52,r*.52,r*.52),mat('iris',iris),'head')
    def boca_sob(s,m,ang=.35,g=.0042):
        """sobrancelhas grossas e zangadas"""
        for i,e in enumerate(s.z.olhos):
            e=np.array(e);sx=1 if e[0]>0 else -1;P=[]
            for q in np.linspace(0,1,7):
                x=e[0]+sx*(-.020+.050*q);z_=e[2]+.014+.016*q*ang/.35-.012*max(0,q-.75);near=s.O[(s.w('head')>.5)&(s.O[:,1]<s.P['DEF-head'][0][1])];j=np.argmin((near[:,0]-x)**2+(near[:,2]-z_)**2);P.append([x,near[j,1]-.006,z_])
            s.tira(f'sob{i}',P,np.array([.6,1,1.1,1,.9,.6,.2])*g*1.5,m,lambda V:s.uni(V,{'head':np.ones(len(V))}))
    # --- figurinos
    def samurai(s):
        zg_=float(s.P['DEF-neck'][0][2]);zV_=1.16*zg_/1.49;mt=mat('tunica_m','#2f5486','z',(zV_,zg_,'#eab79c','#d9c4c0'));az,azc,ver,cin,pel,pre=mat('azul_m','#2f5486','x'),mat('azulesc','#24406b'),mat('vermelho','#c23434'),mat('hakama','#7189a0','z'),mat('pele','#eab79c'),mat('cabelo','#1b161c');O=s.O;H=s.w('head','neck');s.H=H
        kn=s.P['DEF-shin.L'][0][2];s.corpo=s.pele('corpo',~((O[:,2]<.95)&(O[:,2]>kn-.12)&(np.abs(O[:,0])<.40)),pel);hd,ht=s.P['DEF-head'];ol=np.mean([np.array(e) for e in s.z.olhos],0);top=O[:,2].max();s.top=top
        T=s.w('hips','spine.001','spine.002','spine.003','shoulder.L','shoulder.R','upper_arm.L','upper_arm.R','neck')>.55;zg=s.P['DEF-neck'][0][2];zV=1.18*zg/1.49;fr=O[:,1]<.02;tun=T&(O[:,2]>.90)&(O[:,2]<zg+.055)&(np.abs(O[:,0])<abs(s.P['DEF-upper_arm.L'][0][0])+.10);s.pele('tunica',tun,mt,.022,alisa=6)
        # gola cruzada
        def g(sx,inf):
            P=[];N=22
            for q in np.linspace(0,1,N):
                if q<.62: u=q/.62;x=sx*(-.035+(.035+.078)*u);z_=zV-.05+(zg+.045-zV+.05)*u;c=(s.w('spine.001','spine.002','spine.003','neck','shoulder.L','shoulder.R')>.4)&(O[:,1]<.03);d=(O[c][:,0]-x)**2+(O[c][:,2]-z_)**2;y=O[c][np.argsort(d)[:4],1].mean()-inf
                else: u=(q-.62)/.38;an=u*math.pi/2;x=sx*.078*math.cos(an);yy=P[int(.62*N)-0][1] if len(P)>int(.62*N) else P[-1][1];y=yy+(.085-yy)*math.sin(an);z_=zg+.045+.02*u
                P.append([x,y,z_])
            P=np.array(P);nr=np.stack([P[:,0]*3,np.where(np.arange(N)<N*.62,-1,P[:,1]*0+np.linspace(-1,1,N)),np.full(N,.2)],1)
            for _ in range(3): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
            s.tira(f'gola{sx}',P,.019,mat('gola','#d9c9c4'),lambda V:s.uni(V,{'spine.003':ss(zV,zV+.12,V[:,2]),'spine.002':1-ss(zV,zV+.12,V[:,2])}),nor=nr)
        for l in 'LR': s.manga(l,az)
        s.saia('hakama',.99,.165,(.165,.135),(.245,.215),cin,pregas=11,amp=.07,k=220,nz=18);s.saia('aba',1.02,.60,(.172,.142),(.265,.225),mat('aba_m','#2f5486','z'),k=64,nz=10,abre=.30,cy=.02,amp=.02,pregas=5,perna=.5)
        s.faixa('obi',.965,1.105,.044,ver);y0,zc=s.cint;s.bola('no',(.03,y0-.012,zc),(.038,.028,.034),ver,'hips')
        for i,(x,L) in enumerate(((.012,.34),(.055,.27))): q=np.linspace(0,1,10);s.tira(f'ponta{i}',np.stack([x+.03*q*(i*2-1),y0-.028-.035*q,zc-L*q],1),.021+.006*q,ver,lambda V:s.uni(V,{'hips':np.ones(len(V))}),mole=q**.8)
        # cabelo, coque, barba
        c=np.array([0,hd[1]+.012,ol[2]]);Q=O-c;fr=ss(.02,-.055,Q[:,1]);tmp=np.exp(-((Q[:,1]+.028)/.016)**2);lin=-.055*(1-fr)+fr*(.074-.10*np.minimum(np.abs(Q[:,0]),.06)**2*28*.35)-.055*tmp*ss(.045,.065,np.abs(Q[:,0]));cab=(H>.5)&(Q[:,2]>lin-.028)&(O[:,2]>ol[2]-.09)&~((np.abs(Q[:,0])>.068)&(np.abs(Q[:,1]-.0)<.034)&(Q[:,2]<.022));p=s.pele('cabelo',cab,mat('cabelo_m','#1b161c'),.0015+.013*ss(lin,lin+.03,Q[:,2]));p['o'].data.materials[0].pass_index=pel.pass_index;p['o'].data.attributes.new('pele','FLOAT','POINT').data.foreach_set('value',((lin-Q[:,2])[s.us_]+.004*np.sin(Q[s.us_,0]*300)).astype(np.float32));s.bola('coque',(0,c[1]+.045,top+.030),(.030,.040,.036),pre,'head',rot=.4);s.bola('laco',(0,c[1]+.036,top+.004),(.021,.021,.012),ver,'head')
        for i,(a,L) in enumerate(((-.5,.09),(.2,.11),(.7,.08))): q=np.linspace(0,1,6);s.tira(f'fio{i}',np.stack([a*.10*q,c[1]+.05+.06*q,top+.05+L*.5*np.sin(q*2.4)-.05*q*q],1),.007*(1-q)+.001,pre,lambda V:s.uni(V,{'head':np.ones(len(V))}),mole=q,grav=.2,nor=(1,0,.2))
        b=np.array(s.z.boca);s.b=b;bar=(H>.5)&(np.abs(O[:,0])<.021)&(O[:,2]<b[2]-.017)&(O[:,2]>b[2]-.055)&(O[:,1]<b[1]+.03);s.pele('barba',bar,pre,.008);A=[np.stack([np.sin(t:=np.linspace(0,2*np.pi,10,endpoint=False))*.017*(1-q)**.7,b[1]+.012-np.cos(t)*.014*(1-q)**.7+.0*q,np.full(10,b[2]-.040-.035*q)],1) for q in np.linspace(0,.97,6)];V,F=tubo(A,(1,1));s.poe('cavanhaque',V,F,s.uni(V,{'head':np.ones(len(V))}),pre)
        for sx in(-1,1): q=np.linspace(0,1,6);s.tira(f'big{sx}',np.stack([sx*(.004+.026*q),b[1]-.010+.012*q*q,b[2]+.013-.014*q*q],1),.0036*(1-q*.7),pre,lambda V:s.uni(V,{'head':np.ones(len(V))}))
        s.olhos();s.boca_sob(pre);s.katana('R');s.bainha()
    def ninja(s):
        cz,cze,cc,mr,pel=mat('n_cinza','#454850','z'),mat('n_escuro','#2b2c33'),mat('n_faixa','#6b6d75'),mat('n_cinto','#8a6a48'),mat('n_pele','#dba182');O=s.O;H=s.w('head','neck');hd,ht=s.P['DEF-head'];ol=np.mean([np.array(e) for e in s.z.olhos],0);s.top=O[:,2].max();s.corpo=s.pele('corpo',(H>.4)|(s.w(*[x+l for l in('.L','.R') for x in('hand','thumb.01','thumb.02','thumb.03','f_index.01','f_index.02','f_index.03','f_middle.01','f_middle.02','f_middle.03','f_ring.01','f_ring.02','f_ring.03','f_pinky.01','f_pinky.02','f_pinky.03')])>.3),pel)
        zg=s.P['DEF-neck'][0][2];T=s.w('hips','spine.001','spine.002','spine.003','shoulder.L','shoulder.R','upper_arm.L','upper_arm.R','neck')>.5;s.pele('tunica',T&(O[:,2]>.88)&(O[:,2]<zg+.06),cz,.020,alisa=8);fen=(np.abs(O[:,2]-ol[2]-.004)<.019)&(O[:,1]<ol[1]+.035)&(np.abs(O[:,0])<.062);s.pele('capuz',(H>.35)&~fen,cze,alisa=14,infla=.017+.012*ss(ol[2]+.02,ol[2]+.10,O[:,2])+.010*ss(ol[2]-.03,ol[2]-.10,O[:,2]))
        for l in 'LR':
            s.manga(l,cz,x1=.62,r0=.085,r1=(.080,.095),cai=.012);s.pele('punho'+l,(s.w('forearm.'+l)>.5)|((s.w('hand.'+l)>.6)),cc,.009)
            kn=s.P['DEF-shin.'+l][0];e=1 if l=='L' else -1;A=[]
            for i in range(14): q=i/13;z_=.98-(.98-.34)*q;th=np.linspace(0,2*np.pi,30,endpoint=False);r=.100+.030*math.sin(q*math.pi*.9)+(.0 if q<.92 else -.055*(q-.92)/.08);w_=1+.05*np.sin(th*6+i)*q;A.append(np.stack([kn[0]+e*.004+np.sin(th)*r*w_,.0-np.cos(th)*r*1.1*w_+.0,np.full(30,z_)],1))
            V,F=tubo(A);k=ss(kn[2]+.09,kn[2]-.09,V[:,2]);h=ss(.98,.80,V[:,2]);s.poe('calca'+l,V,F,s.uni(V,{'hips':1-h,'thigh.'+l:h*(1-k),'shin.'+l:h*k}),cz,mole=.5*np.sin(np.clip((.98-V[:,2])/.64,0,1)*math.pi),grav=.3,esp=.004);s.pele('canela'+l,(s.w('shin.'+l)>.5)|(s.w('foot.'+l,'toe.'+l)>.3),cze,.010)
        s.saia('aba',1.0,.74,(.165,.135),(.215,.18),cz,k=48,nz=8,abre=.35,perna=.3);s.faixa('cinto',.975,1.075,.026,mr);y0,zc=s.cint
        for i,(x,L) in enumerate(((-.05,.30),(-.09,.22))): q=np.linspace(0,1,9);s.tira(f'ponta{i}',np.stack([x-.03*q,y0-.02-.03*q,zc-L*q],1),.015,mr,lambda V:s.uni(V,{'hips':np.ones(len(V))}),mole=q**.8)
        for i,x in enumerate((-.03,.035)): q=np.linspace(0,1,14);s.tira(f'cach{i}',np.stack([x+x*1.5*q,hd[1]+.085+.10*q,zg+.09-.42*q],1),.026-.008*q,mat('n_verm','#8e2a2a'),lambda V:s.uni(V,{'neck':np.ones(len(V))}),mole=q**.7,grav=.4,nor=(0,1,.2))
        s.olhos('#15100e',.0125);s.boca_sob(mat('cabelo','#1b161c'),.42);s.katana('R',.62)
    def katana(s,l,L=.78):
        """lâmina presa na mão: do mindinho para o indicador"""
        a=(s.P['DEF-f_index.01.'+l][0]+s.P['DEF-f_pinky.01.'+l][0])/2;h=s.P['DEF-hand.'+l][0];d=s.P['DEF-f_index.01.'+l][0]-s.P['DEF-f_pinky.01.'+l][0];d/=np.linalg.norm(d);pal=np.array([0,0,-1.]);c=a+(h-a)*.12+pal*.028;lat=np.cross(d,pal);s.kat=(l,c,d,pal)
        def barra(n,u0,u1,w0,w1,m,cur=0,ponta=0,k=14,esp=.0045):
            A=[]
            for q in np.linspace(0,1,k): u=u0+(u1-u0)*q;f=1-max(0,(q-.93)/.07)*.98 if ponta else 1;w_=(w0+(w1-w0)*q)*f;p=c+d*u-pal*cur*q*q;A.append(np.array([p+pal*w_,p+lat*esp*f,p-pal*w_*.8,p-lat*esp*f]))
            V,F=tubo(A,(1,1));return s.poe(n,V,F,s.uni(V,{'hand.'+l:np.ones(len(V))}),m,liso_=False)
        s.esp=[barra('lam',.07,.07+L,.021,.017,mat('aco','#dfe6ee'),.035,1),barra('cabo',-.17,.06,.0135,.0135,mat('cabo','#2a2238'),esp=.011),barra('guarda',.056,.068,.036,.036,mat('ouro','#d9a441'),k=3,esp=.030)]
    def bainha(s):
        c=np.array([.175,-.02,1.03]);d=np.array([.10,.80,-.42]);d/=np.linalg.norm(d);A=[]
        for q in np.linspace(0,1,8): p=c+d*(-.10+.80*q)+np.array([0,0,.05])*q*q;up=np.array([0,.42,.80]);A.append(np.array([p+up*.02,p+np.array([.012,0,0]),p-up*.02,p-np.array([.012,0,0])]))
        V,F=tubo(A,(1,1));s.poe('bainha',V,F,s.uni(V,{'hips':np.ones(len(V))}),mat('laca','#2b1a24'),liso_=False)
    # --- movimento
    def mats(s):
        """matrizes de cada osso no mundo do boneco para a pose atual"""
        C.view_layer.update();h=s.P['DEF-neck'][0];E=np.diag([1.13,1.13,1.13,1.]);E[:3,3]=h*(1-1.13);Z=np.array([np.array(s.r.pb[b].matrix)@s.R0[b] for b in s.nomes]);i=s.nomes.index('DEF-head');Z[i]=Z[i]@E;return Z
    def pousa(s,mundo,dt=1/24,vento=(0,0,0),passos=1,solto=1.):
        """mundo: 4x4 do boneco. Deforma tudo; partes moles seguem com atraso."""
        M=np.array(mundo)@s.mats();s.Mw=M
        for p in s.pecas:
            V=np.c_[p['V'],np.ones(len(p['V']))];A=np.einsum('vb,bij->vij',p['U'],M);X=np.einsum('vij,vj->vi',A,V)[:,:3]
            if p['mole'] is not None:
                m=(p['mole']*solto)[:,None];X=X+np.array([0,0,-.05])*m*p['grav']
                if p['x'] is None: p['x']=X.copy();p['v']=np.zeros_like(X)
                n=max(1,int(round(dt*96)));h=dt/n;k=900-820*np.clip(m,0,1)**.5;c=2*np.sqrt(k)*.42;X0=p.get('t',X)
                for i in range(n): T=X0+(X-X0)*(i+1)/n;a_=(T-p['x'])*k-p['v']*c+np.array(vento)*m;p['v']+=a_*h;p['x']+=p['v']*h
                D=p['x']-X;L=np.linalg.norm(D,axis=1,keepdims=True);mx=.02+.20*m;D*=np.minimum(1,mx/np.maximum(L,1e-9));p['x']=X+D;p['t']=X;Y=np.where(m>.01,p['x'],X)
                if p['colide']:
                    for l in 'LR':
                        for b,r,(u0,u1) in(('thigh',.082,(0,1)),('shin',.066,(0,1))):
                            i=s.nomes.index(f'DEF-{b}.{l}');a,c_=[(M[i]@np.r_[q,1])[:3] for q in s.P[f'DEF-{b}.{l}']];d=c_-a;t=np.clip(((Y-a)@d)/(d@d),0,1)[:,None];q=Y-(a+t*d);L=np.linalg.norm(q,axis=1,keepdims=True);Y=Y+q/np.maximum(L,1e-6)*np.maximum(0,r-L)*np.minimum(1,m*4)
                X=Y
            p['o'].data.vertices.foreach_set('co',X.astype(np.float32).ravel());p['o'].data.update()
    def ponto(s,osso,p): return (s.Mw[s.nomes.index('DEF-'+osso)]@np.r_[p,1])[:3]
    def fio(s):
        """base e ponta da lâmina no mundo"""
        l,c,d,pal=s.kat;return s.ponto('hand.'+l,c+d*.10),s.ponto('hand.'+l,c+d*.80)
    def reinicia(s):
        for p in s.pecas: p['x']=None;p.pop('t',None)
    def mostra(s,v,nomes=None):
        for p in s.pecas:
            if nomes is None or any(n in p['o'].name for n in nomes): p['o'].hide_render=not v
