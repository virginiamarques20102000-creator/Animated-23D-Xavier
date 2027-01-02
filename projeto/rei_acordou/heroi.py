"""heroi.py — personagens realistas: pele, barba, cabelo e olhos MakeHuman (CC0) + roupa por código com tecido; deformação em numpy (Gente)"""
import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/k3')
import gente as g
from gente import *
def pano(n,c,c2=None,esc=26,brilho=.62,padrao=.0,bump=.5,corte=None):
    """tecido desenhado: cor chapada, estampa simples e riscos de dobra a nanquim"""
    if n in g._M: return g._M[n]
    risco='z' if n.startswith('hak') else None
    m=g.mat(n,c,risco);nt=m.node_tree;N=nt.nodes.new;L=nt.links.new;d=[q for q in nt.nodes if q.type=='BSDF_DIFFUSE'][0];a=N('ShaderNodeAttribute');a.attribute_name='rest'
    def M(op,x,y=0.):
        q=N('ShaderNodeMath');q.operation=op;[setattr(q.inputs[k],'default_value',float(w)) if isinstance(w,(int,float)) else L(w,q.inputs[k]) for k,w in enumerate((x,y))];return q.outputs[0]
    if c2 and padrao>.3:
        v=N('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=esc*.62;v.inputs['Randomness'].default_value=.25;L(a.outputs['Vector'],v.inputs['Vector']);x=N('ShaderNodeMix');x.data_type='RGBA';L(M('ADD',M('LESS_THAN',v.outputs[0],.13),M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',v.outputs[0],.27)),.028)),x.inputs[0]);old=d.inputs[0].links[0].from_socket if d.inputs[0].links else None
        L(old,x.inputs[6]) if old else setattr(x.inputs[6],'default_value',(*cor(c),1));x.inputs[7].default_value=(*cor(c2),1);L(x.outputs[2],d.inputs[0])
    if corte:
        zV,zg=map(float,corte);sp=N('ShaderNodeSeparateXYZ');L(a.outputs['Vector'],sp.inputs[0]);den=M('MULTIPLY',M('LESS_THAN',M('SUBTRACT',M('ABSOLUTE',sp.outputs[0]),M('MULTIPLY',M('SUBTRACT',sp.outputs[2],zV),.062/(zg-zV))),0.),M('LESS_THAN',sp.outputs[1],.015));t=N('ShaderNodeBsdfTransparent');s_=N('ShaderNodeMixShader');o=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0];L(den,s_.inputs[0]);L(d.outputs[0],s_.inputs[1]);L(t.outputs[0],s_.inputs[2]);L(s_.outputs[0],o.inputs[0])
    return m
def pano_real(n,c,c2=None,esc=26,brilho=.62,padrao=.0,bump=.5,corte=None):
    """tecido: trama, variação de tom, dobras em relevo e estampa discreta"""
    if n in g._M: return g._M[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;m.pass_index=len(g._M)+1;g._M[n]=m;nt=m.node_tree;N=nt.nodes.new;L=nt.links.new;p=nt.nodes['Principled BSDF'];a=N('ShaderNodeAttribute');a.attribute_name='rest'
    def no(s,det=4,st=(1,1,1)): mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;L(a.outputs['Vector'],mp.inputs[0]);q=N('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=det;L(mp.outputs[0],q.inputs[0]);return q.outputs[0]
    def rg(x,u,v,lo,hi): q=N('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';L(x,q.inputs[0]);[setattr(q.inputs[k+1],'default_value',w) for k,w in enumerate((u,v,lo,hi))];return q.outputs[0]
    def mx(f,x,y,bt='MIX'):
        q=N('ShaderNodeMix');q.data_type='RGBA';q.blend_type=bt
        for k,w in((0,f),(6,x),(7,y)): (setattr(q.inputs[k],'default_value',(*w,1) if isinstance(w,tuple) else w) if isinstance(w,(tuple,int,float)) else L(w,q.inputs[k]))
        return q.outputs[2]
    k=mx(rg(no(5,1),.35,.7,0,.45),cor(c),tuple(q*.45 for q in cor(c)))
    if c2:
        v=N('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=esc;v.inputs['Randomness'].default_value=.35;L(a.outputs['Vector'],v.inputs['Vector']);k=mx(rg(v.outputs[0],.30,.24,0,padrao),k,cor(c2));w=N('ShaderNodeMath');w.operation='ABSOLUTE';s_=N('ShaderNodeMath');s_.operation='SUBTRACT';s_.inputs[1].default_value=.42;L(v.outputs[0],s_.inputs[0]);L(s_.outputs[0],w.inputs[0]);k=mx(rg(w.outputs[0],.035,.02,0,padrao*.8),k,cor(c2))
    L(k,p.inputs['Base Color']);p.inputs['Roughness'].default_value=brilho;p.inputs['Sheen Weight'].default_value=.0
    b=N('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.022;L(no(9,1.5,(1,1,.22)),b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
    if corte:   # decote com borda limpa: some dentro do V
        zV,zg=map(float,corte);sp=N('ShaderNodeSeparateXYZ');L(a.outputs['Vector'],sp.inputs[0])
        def M(op,x,y):
            q=N('ShaderNodeMath');q.operation=op;[setattr(q.inputs[k],'default_value',w) if isinstance(w,(int,float)) else L(w,q.inputs[k]) for k,w in enumerate((x,y))];return q.outputs[0]
        den=M('LESS_THAN',M('SUBTRACT',M('ABSOLUTE',sp.outputs[0],0.),M('MULTIPLY',M('SUBTRACT',sp.outputs[2],zV),.062/(zg-zV))),0.);L(M('SUBTRACT',1.,M('MULTIPLY',den,M('LESS_THAN',sp.outputs[1],.015))),p.inputs['Alpha'])
    return m
def metal(n,c,ro=.28):
    return g.mat(n,c)
def metal_real(n,c,ro=.28):
    if n in g._M: return g._M[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;m.pass_index=len(g._M)+1;g._M[n]=m;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*cor(c),1);p.inputs['Metallic'].default_value=.45;p.inputs['Roughness'].default_value=ro;return m
class Heroi(Gente):
    def __init__(s,nome,tipo,cab=None,tomcab=(.55,.5,.45),extra=(),**k):
        z=s.z=Zumbi(nome,vivo=True,cabelo=cab,**k);s.r=z.r;s.tipo=tipo;s.nome=nome;s.nomes=z.nomes;s.P={b:(np.array(a),np.array(c)) for b,(a,c) in s.r.P.items()};s.R0={b:np.linalg.inv(np.array(s.r.o.data.bones[b].matrix_local)) for b in s.nomes};s.pecas=[]
        for x in extra: D=J(f'proxies/hair/{x}/{x}.json');z.prox(x,D,mat_img(x+nome,MHD+f'proxies/hair/{x}/'+D['materials'][0]['mapDiffuse'],tipo='cabelo',tom=tomcab[:3]))
        for m in bpy.data.materials:
            if m.name=='cab_'+nome or any(m.name==x+nome for x in('eyebrow010',*extra)):   # cor do cabelo
                nt=m.node_tree;p=nt.nodes['Principled BSDF'];l=p.inputs['Base Color'].links[0].from_socket;h=nt.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=tomcab[3] if len(tomcab)>3 else 1;h.inputs['Value'].default_value=tomcab[4] if len(tomcab)>4 else 1;nt.links.new(l,h.inputs['Color']);nt.links.new(h.outputs[0],p.inputs['Base Color'])
            if m.name=='pele_'+nome: m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=0
        for m in bpy.data.materials:   # ruídos muito finos não aparecem no quadro final e custam caro
            if m.name.endswith('_'+nome) and m.node_tree:
                for q in m.node_tree.nodes:
                    if q.type=='TEX_NOISE': q.inputs['Detail'].default_value=min(q.inputs['Detail'].default_value,1.5)
        for m in bpy.data.materials:
            if m.name.startswith('dente_z'): q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.62,.52,.40,1);q.inputs['Roughness'].default_value=.55
            if m.name=='pele_'+nome:
                for q in m.node_tree.nodes:
                    if q.type=='BUMP': q.inputs['Strength'].default_value=0.
        s.nat=[]
        for o in z.obs:
            me=o.data;n=len(me.vertices);V=np.empty(n*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);U=np.zeros((n,len(s.nomes)));gi={q.index:s.nomes.index(q.name) for q in o.vertex_groups}
            for v in me.vertices:
                for q in v.groups: U[v.index,gi[q.group]]+=q.weight
            U/=np.maximum(U.sum(1,keepdims=True),1e-9);alt={}
            if me.shape_keys:
                for kb in me.shape_keys.key_blocks[1:]: A=np.empty(n*3);kb.data.foreach_get('co',A);alt[kb.name]=A.reshape(-1,3)-V
                o.shape_key_clear()
            o.parent=None
            for m in list(o.modifiers):
                if m.type=='ARMATURE': o.modifiers.remove(m)
            o.pass_index=len(s.pecas)+1
            for m in me.materials: m.pass_index=m.pass_index or 200+len(s.pecas)
            p=dict(o=o,V=V,V0=V.copy(),U=U,mole=None,grav=0,x=None,colide=False,alt=alt);s.pecas.append(p);s.nat.append(p);p['nat']=o.name
            if 'cabelo' in o.name and cab and 'long' in cab: zt=s.P['DEF-neck'][0][2];p['mole']=ss(zt+.12,zt-.16,V[:,2])*.8;p['grav']=.15
        F=[f[0] for f in faces(J("models/human_full_size.json")) if f[2]==0];s.F4=np.array([list(f)+[f[2]]*(4-len(f)) for f in F]);us=np.unique(s.F4);mp=np.full(len(z.O),-1);mp[us]=np.arange(len(us));s.F4=mp[s.F4];s.O=z.O[us];s.U=z.U[us];s.N=normais(s.O,s.F4);s.us=us;s.H=s.w('head','neck');s.top=s.O[:,2].max()
        if tipo=='rei': s.manto('#b4463f','#d89a34','#f0a52e','#8a2430',.2,coroa=True)
        elif tipo=='moca': s.manto('#e8e2e4','#8fa6bb','#f1eced','#b3202c',.2,esc=13)
        else: s.manto('#566690','#3c5f92','#6d7ba4','#c8262c',.20,espada=True)
    def sem_cabeca(s):
        """tira a cabeça 3D: no lugar entra a cabeça desenhada"""
        co=dict(rei='#e58d84',moca='#f3dac2',sam='#f0a38f')[s.tipo];nt=bpy.data.materials['pele_'+s.nome].node_tree;q=nt.nodes['Principled BSDF'].inputs['Base Color']
        for l in list(q.links): nt.links.remove(l)
        q.default_value=(*cor(co),1);ol=np.mean([np.array(x) for x in s.z.olhos],0);s.fora=[p for p in s.pecas if p['o'].name.split('.')[0][len(s.nome):].startswith(('_Eye','_eye','_olhos','_dentes','_cabelo','_Full','_Mous','coroa','pt','jo','bb','coque','sob'))]
        if s.tipo=='rei':
            nt=bpy.data.materials['cab_rei'].node_tree;h_=nt.nodes['Principled BSDF'].inputs['Base Color'];[nt.links.remove(l) for l in list(h_.links)];h_.default_value=(*cor('#c3c8ce'),1)
        p=s.nat[0];hz=s.P['DEF-head'][0][2];w=np.clip((p['V0'][:,2]-hz)/.03,0,1)[:,None]*(p['V0'][:,2]>hz)[:,None];c_=ol+np.array([0,.07,-.02]);p['V0']=p['V0']*(1-w)+(c_+(p['V0']-c_)*.16)*w;s.olho=ol+np.array([0,.055,0])
    def arregaca(s,l,f=1.):
        """manga escorrega para o cotovelo (f<1) e mostra a mão"""
        p=next(p for p in s.pecas if p['o'].name.split('.')[0]==s.nome+'manga'+l);p.setdefault('Vm',p['V'].copy());V=p['Vm'].copy();xe=abs(s.P['DEF-forearm.'+l][0][0])-.03;x=np.abs(V[:,0]);V[:,0]=np.sign(V[:,0])*np.where(x>xe,xe+(x-xe)*f,x);p['V']=V
    def cara(s,**k):
        for p in s.nat:
            if p['alt']: p['V']=p['V0']+sum((p['alt'][n]*v for n,v in k.items() if n in p['alt'] and v),np.zeros_like(p['V0']))
    def manto(s,c,c2,cg,cf,pad,coroa=False,espada=False,esc=26):
        O=s.O;n=s.nome;P=s.P;zg=P['DEF-neck'][0][2];m=pano('pano'+n,c,c2,esc,padrao=pad);mg=pano('gola_m'+n,cg,brilho=.5);mf=pano('faixa_m'+n,cf,brilho=.45);mi=pano('dentro'+n,cg,brilho=.8)
        T=s.w('hips','spine.001','spine.002','spine.003','shoulder.L','shoulder.R','upper_arm.L','upper_arm.R','neck')>.55;zV=zg-.17;xl=abs(P['DEF-upper_arm.L'][0][0])+.10
        lim=lambda q:.040*np.clip((q-zV)/(zg-zV),0,1);tun=T&(O[:,2]>.88)&(O[:,2]<zg+.035)&(np.abs(O[:,0])<xl);tp=s.pele('tunica',tun,pano('tun'+n,c,c2,esc,padrao=pad,corte=(zV,zg)),.022,alisa=22);W_=tp['V'];f_=(W_[:,1]<-.01)&(np.abs(W_[:,0])<.17)&(W_[:,2]<zg-.03);Y0=W_[:,1].copy()
        for i in np.nonzero(f_)[0]: q=np.nonzero(f_&((W_[:,0]-W_[i,0])**2+((W_[:,2]-W_[i,2])*.8)**2<.085**2))[0];W_[i,1]=np.sort(Y0[q])[:max(3,len(q)//6)].mean()
        for _ in range(3):
            Y1=W_[:,1].copy()
            for i in np.nonzero(f_)[0]: q=(W_[:,0]-W_[i,0])**2+(W_[:,2]-W_[i,2])**2<.03**2;q&=W_[:,1]<0;W_[i,1]=Y1[q].mean()
        bl=(1-ss(.10,.17,np.abs(W_[:,0])))*(1-ss(zg-.09,zg-.03,W_[:,2]));W_[:,1]=np.where(f_,Y0+(np.minimum(W_[:,1],Y0)-Y0)*bl,W_[:,1])
        ax=P['DEF-upper_arm.L'][0];q_=1-.34*ss(.165,.27,np.abs(W_[:,0]));W_[:,1]=ax[1]+(W_[:,1]-ax[1])*q_;W_[:,2]=np.where(np.abs(W_[:,0])>.165,ax[2]+(W_[:,2]-ax[2])*q_,W_[:,2]);g._M['tun'+n].pass_index=g._M['dentro'+n].pass_index=m.pass_index   # ombro entra na manga sem rasgo
        tp['o'].data.vertices.foreach_set('co',W_.astype(np.float32).ravel());pt_=W_[W_[:,1]<.03]
        for sx,inf in((-1,.010),(1,.017)):
            A=[];N=26
            fr=(s.w('spine.001','spine.002','spine.003','neck','shoulder.L','shoulder.R')>.4)&(O[:,1]<.03);Q=O[fr]
            for q in np.linspace(0,1,N):
                if q<.64: u=q/.64;x=sx*(-.060+.126*u);z_=zV-.12+(zg+.018-zV+.12)*u;d=(Q[:,0]-x)**2+(Q[:,2]-z_)**2;d=(pt_[:,0]-x)**2+(pt_[:,2]-z_)**2;y=pt_[np.argsort(d)[:6],1].min()-inf
                else: u=(q-.64)/.36;an=u*math.pi/2;x=sx*.072*math.cos(an);yy=A[int(.64*N)-1][1];y=yy+(.095-yy)*math.sin(an);z_=zg+.018+.035*u
                A.append([x,y,z_])
            A=np.array(A)
            for _ in range(4): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
            nr=np.stack([A[:,0]*3,np.where(np.arange(N)<N*.64,-1,np.linspace(-1,1,N)),np.full(N,.2)],1);s.tira(f'gola{sx}',A,.027,mg,lambda V:s.uni(V,{'spine.003':ss(zV,zV+.12,V[:,2]),'spine.002':1-ss(zV,zV+.12,V[:,2])}),nor=nr)
        s.pele('forro',T&(O[:,2]>.90)&(O[:,2]<zg-.01)&(np.abs(O[:,0])<xl-.05)&~((O[:,2]>zV-.01)&(np.abs(O[:,0])<.055)&(O[:,1]<.02)),m,.009)
        import bmesh
        cp=s.nat[0];me=cp['o'].data;bm=bmesh.new();bm.from_mesh(me);xb=abs(P['DEF-upper_arm.L'][0][0])+.04;fora=[f for f in bm.faces if all(.25<v.co.z<zV-.03 and abs(v.co.x)<xb-.07 for v in f.verts)];bmesh.ops.delete(bm,geom=fora,context='FACES_ONLY');bm.to_mesh(me);bm.free()
        for l in 'LR': s.manga(l,m,x1=.90,r0=.066,ini=.012,r1=(.075,.200) if not espada else (.075,.15),cai=.075)
        if espada: s.saia('hakama',.99,.12,(.165,.135),(.25,.22),pano('hak'+n,'#55657a',brilho=.75),pregas=11,amp=.07,k=220,nz=18);s.saia('aba',1.02,.62,(.172,.142),(.255,.215),m,k=64,nz=10,abre=.30,amp=.02,pregas=5,perna=.5)
        else: s.saia('veste',1.02,.05,(.172,.142),(.255,.235),m,pregas=6,amp=.045,k=128,nz=24,mole=1.)
        s.faixa('obi',.955 if coroa or espada else .97,1.10 if coroa or espada else 1.17,.040,mf);y0,zc=s.cint
        s.boca_sob(g.mat('cab_'+n if coroa else 'sobr','#d9d4cc' if coroa else '#17121a'),ang=.30 if n!='moca' else .05,g=.0040 if n!='moca' else .0016)
        if coroa:
            b=np.array(s.z.boca);br=pano('barba'+n,'#dcd7d0',brilho=.7,bump=1.);R_=np.random.RandomState(3)
            for i in range(46):
                t=R_.uniform(-1,1);d=R_.uniform(0,1);q=np.linspace(0,1,7);L_=(.15-.075*abs(t)**1.5)*R_.uniform(.75,1.1);x0=t*.050;y0_=b[1]+.012+.030*abs(t)**2+d*.018;z0_=b[2]-.034+.018*abs(t)**2;P_=np.stack([x0*(1-.55*q)+.004*np.sin(q*7+i),y0_-.020*np.sin(q*2.2)+.012*q,z0_-L_*q],1);s.tira(f'bb{i}',P_,.0075*(1-q)**.7+.0006,br,lambda V:s.uni(V,{'head':np.ones(len(V))}),mole=q*.35,grav=.05,nor=(t*.8,-1,.1))
            ou=metal('ouro','#e0a93a',.24);h=(s.w('head')>.7);zt=s.top-.062;q=O[h&(abs(O[:,2]-zt)<.012)];cx,cy=q[:,0].mean(),(q[:,1].min()+q[:,1].max())/2;rx,ry=np.ptp(q[:,0])/2+.016,np.ptp(q[:,1])/2+.018;k=120;th=np.linspace(0,2*np.pi,k,endpoint=False);pt=.030+.052*np.abs(np.cos(th*4))**5+.012*np.abs(np.sin(th*4))**8;A=[]
            for r_,a_ in((0,0),(.004,.25),(.0,.35),(.002,1)): A.append(np.stack([cx+np.sin(th)*(rx+r_+.010*a_),cy-np.cos(th)*(ry+r_+.010*a_),zt+(pt if a_==1 else np.full(k,.022*a_/.35))],1))
            V,F=tubo(A);s.poe('coroa',V,F,s.uni(V,{'head':np.ones(len(V))}),ou,esp=.005)
            for i in range(8):
                t=i*math.pi/4;s.bola(f'pt{i}',(cx+math.sin(t)*(rx+.012),cy-math.cos(t)*(ry+.012),zt+.086),(.006,.006,.006),ou,'head',8,6);t+=math.pi/8;s.bola(f'jo{i}',(cx+math.sin(t)*(rx+.006),cy-math.cos(t)*(ry+.006),zt+.012),(.0065,.0065,.0075),metal('rubi','#a3122a',.12),'head',8,6)
        if espada:
            pre=pano('laco'+n,'#14101a',brilho=.35);s.bola('coque',(0,P['DEF-head'][0][1]+.050,s.top+.022),(.026,.036,.030),pre,'head',rot=.4);s.katana('R');s.bainha()
