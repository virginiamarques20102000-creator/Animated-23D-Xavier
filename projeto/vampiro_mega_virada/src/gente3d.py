"""gente3d.py — vampiro e caçadora de corpo inteiro em 3D: esqueleto, pele que deforma, expressão, fala, mãos e objetos.
Eixos do corpo: x = direita da tela com ele de frente, y para cima, z = para onde ele olha. rumo 0 = olhando para -z (câmera)."""
import numpy as np,math,cv2,scipy.sparse as SP
import c4 as C3
from c4 import B,mat
F=np.float32;v3=lambda *a:np.array(a,float);un=lambda v:v/(np.linalg.norm(v)+1e-9);sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1.,max(0.,(x-a)/(b-a))))
G='k61/g3/'
def rot(e,g):
    e=un(np.array(e,float));a=math.radians(g);c,s=math.cos(a),math.sin(a);x,y,z=e;return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
RX=lambda g:rot((1,0,0),g);RY=lambda g:rot((0,1,0),g);RZ=lambda g:rot((0,0,1),g)
def fr(a,n): a=un(a);n=un(n-a*(n@a));return np.stack([a,n,np.cross(a,n)],1)
def lig(a,b):
    """menor giro que leva a em b"""
    a,b=un(a),un(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-6 else rot(c,math.degrees(math.atan2(s,a@b)))
def torc(R,e):
    """quanto R gira em volta do próprio eixo e (graus)"""
    e=un(e);q=np.trace(R);w=math.sqrt(max(1e-9,1+q))/2;x=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(4*w);g=math.degrees(2*math.atan2(x@e,w));return (g+180)%360-180
CON=mat('contorno3',c=(.012,.008,.014),nf=1.,tipo=9);CONV=mat('contorno3v',c=(.012,.008,.014),nf=1.,tipo=9)
mp=lambda nome,d,n=None,o=None,t=11,**k:mat(nome,G+d,n and G+n,o and G+o,tipo=t,**(dict(ru=1.)|k))
MT=dict(vampiro=dict(corpo=mp('pv','pele_vd.png',None,'pele_sd_o.png',4),roupa=mp('tv','solto_d.png','solto_n.png','solto_o.png'),sapato=mp('sv','chinelo.png',ru=.6),cabelo=mp('cv','cab_vd.a.png','cab_vd_n.png','cab_vd_o.png',12),cilio=mp('lv','cil_v.a.png',t=14),olho=mp('ov','olho_v.jpg',t=13),dente=mp('dv','dente.jpg',t=13),lingua=mp('gv','lingua.jpg',t=14)),
 moca=dict(corpo=mp('pm','pele_md.png',None,'pele_md_o.png',4),roupa=mp('tm','vestido_d.png','vestido_n.png','vestido_o.png'),cabelo=mp('cm','cab_md.a.png','cab_md_n.png','cab_md_o.png',12),cilio=mp('lm','cil_m.a.png',t=14),olho=mp('om','olho_m.jpg',t=13),dente=mp('dm3','dente.jpg',t=13),lingua=mp('gm3','lingua.jpg',t=14)))
MQ=dict(MT['vampiro'],corpo=mp('pq','pele_qd.png',None,'pele_sd_o.png',4),roupa=mp('tq','solto_qd.png','solto_n.png','solto_o.png'),cabelo=mp('cq','cab_vd.a.png','cab_vd_n.png','cab_vd_o.png',12,c=(1.3,1.2,1.2)))
MR=dict(MT['vampiro'],corpo=mp('pr','pele_vd.png',None,'pele_sd_o.png',4,c=(.80,.88,1.12)),roupa=mp('tr6','solto_d.png','solto_n.png','solto_o.png',c=(.10,.16,.42)),cabelo=mp('cr6','cab_vd.a.png','cab_vd_n.png','cab_vd_o.png',12,c=(1.4,1.7,2.8)),sapato=mp('sr6','chinelo.png',ru=.6,c=(.4,.5,1.)))
MH=[dict(MT['vampiro'],corpo=mat(f'ph{k}',f'k61/t/pele_h{k}.png',None,G+'pele_sd_o.png',ru=1.,tipo=4),roupa=mat(f'th{k}',f'k61/t/roupa_h{k}.png',G+'solto_n.png',G+'solto_o.png',ru=1.,tipo=11),sapato=mp(f'sh{k}','chinelo.png',ru=.6,c=q)) for k,q in enumerate(((1.6,.5,.4),(.6,1.4,.5),(1.4,1.2,.4)))];CHAP=[mat(f'chap{k}',c=c,ru=.8,tipo=11) for k,c in enumerate(((.95,.16,.10),(.10,.30,.85),(.95,.75,.10)))]
FANG=mat('presa',c=(.95,.93,.88),ru=1.,tipo=13);OURO=mat('ouro3',c=(1.,.62,.20),ru=.22,me=1.,re=1.);PRATA=mat('prata3',c=(.20,.22,.27),ru=.24,me=.25,re=1.8);CAPE=mat('capa_e',c=(.030,.020,.050),ru=.8,tipo=11);CAPD=mat('capa_d',c=(.48,.012,.022),ru=.40,tipo=11)
PET=mat('petala',c=(.62,.010,.025),ru=.8,tipo=11);CAU=mat('caule',c=(.05,.22,.03),ru=.8,tipo=11);PAO=mat('pao3',c=(.72,.40,.13),ru=.8,tipo=11);ALHO=mat('alho3',c=(.92,.82,.42),ru=.8,tipo=11);VIN=mat('vinho3',c=(.30,.004,.02),ru=.06,re=.9);CRIS=C3.CRS;TELA=mat('tela3',c=(.55,.80,1.),em=2.2,tipo=2);PRE=mat('preto3',c=(.02,.02,.025),ru=.8,tipo=11)
class Corpo:
    def __init__(s,nome):
        z=np.load(B+G+('solto' if nome=='vampiro' else nome)+'.npz');s.nome=nome;s.omb=.024 if nome=='vampiro' else .014;s.h=z['heads'].astype(float);s.pai=z['pai'];s.b={n:i for i,n in enumerate(z['bones'])};s.exp={n:i for i,n in enumerate(z['exp'])};s.p={}
        s.ordem=[];falta=set(range(len(s.pai)))
        while falta:
            for i in list(falta):
                if s.pai[i]<0 or s.pai[i] not in falta: s.ordem.append(i);falta.discard(i)
        for k in MT[nome]: s.p[k]={q:z[f'{k}_{q}'] for q in('v','wi','w','t','tu','uv')}|({'m':z[k+'_m']} if k+'_m' in z else {})
        for k,p in s.p.items():   # normal de repouso, costurada por posição
            _,iv=np.unique(np.round(p['v']*2e4).astype(int),axis=0,return_inverse=True);p['iv']=iv.ravel();p['nk']=int(iv.max())+1;p['ti']=p['iv'][p['t']];p['uvt']=p['uv'][p['tu']].astype(F)
            n=s.nor(p,p['v'])
            if k=='roupa' and nome=='moca': p['v']=(p['v']+n*.0045).astype(F)
        for k,p in s.p.items():   # vizinhança para alisar a direção da superfície (sombra de desenho, limpa)
            if k in('corpo','roupa','cabelo'):
                a=np.concatenate([p['ti'][:,[0,1]],p['ti'][:,[1,2]],p['ti'][:,[2,0]]]);a=np.concatenate([a,a[:,::-1]]);W_=SP.csr_matrix((np.ones(len(a),F),(a[:,0],a[:,1])),(p['nk'],p['nk']));g=np.asarray(W_.sum(1)).ravel();p['al']=(SP.diags((1/np.maximum(g,1)).astype(F))@W_).tocsr();p['un']=np.unique(p['iv'],return_index=True)[1]
        s.olho=(s.h[s.b['eye.L']]+s.h[s.b['eye.R']])/2
        t=s.p['dente']['v'];yb=np.median(t[:,1]);s.can=[]
        for g in(-1,1): c=t[(np.abs(t[:,0]-g*.0165)<.0035)&(t[:,1]>yb)&(t[:,2]>t[:,2].max()-.022)];s.can.append(np.array([g*.0165,c[:,1].min()+.002 if len(c) else yb,c[:,2].max()-.004 if len(c) else t[:,2].max()-.01]))
        s.mb=s.h[s.b['finger3-1.L']]
        # mão: direção dos dedos e lado da palma, em repouso
        s.mao={}
        for q in 'LR': w=s.h[s.b['wrist.'+q]];d=un(s.h[s.b['finger3-1.'+q]]-w);l=s.h[s.b['finger2-1.'+q]]-s.h[s.b['finger5-1.'+q]];n=np.cross(d,l);n=un(n)*(1 if q=='R' else -1);s.mao[q]=(d,n)
    def desc(s,n):
        r=[];k=s.b[n]
        for i in s.ordem:
            j=i
            while j>=0 and j!=k: j=s.pai[j]
            if j==k: r.append(i)
        return r
    def nor(s,p,v):
        a=v[p['t'][:,0]];c=np.cross(v[p['t'][:,1]]-a,v[p['t'][:,2]]-a);N=np.stack([np.bincount(p['ti'].ravel(),np.repeat(c[:,k],3),p['nk']) for k in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;return N[p['iv']]
_co={}
def corpo(n):
    if n not in _co: _co[n]=Corpo(n)
    return _co[n]
DED=['1','2','3','4','5']
CURL=dict(solta=(18,22,26,30,34),aberta=(4,3,2,4,8),aponta=(48,2,72,80,84),segura=(40,62,66,70,74),pinca=(38,48,52,58,62),punho=(48,84,88,90,90))
def pose(c,P):
    """devolve matrizes (3x4) de cada osso, já no mundo do corpo"""
    h=c.h;b=c.b;L={};g=P.get
    inc,lat,tor=g('incl',0.),g('lat',0.),g('tor',0.)
    for i in range(1,6): L['spine0%d'%i]=RY(tor/5)@RX(inc/5)@RZ(-lat/5)
    y,p_,r=g('cy',0.),g('cp',0.),g('cr',0.)
    for n,k in(('neck01',.18),('neck02',.16),('neck03',.16),('head',.5)): L[n]=RY(y*k)@RX(p_*k)@RZ(-r*k)
    for q,s_ in(('L',1),('R',-1)): L['eye.'+q]=RY(g('oy_',0.)+s_*g('ves',0.))@RX(g('op_',0.))
    n=len(h);Gm=np.zeros((n,3,3));H=np.zeros((n,3));R0=g('R0',np.eye(3));piv=h[b['root']]
    fix={}
    def fk(ids):
        for i in ids:
            j=c.pai[i];nm=nomes[i];l=L.get(nm,np.eye(3))
            if j<0: Gm[i]=R0@l;H[i]=np.array(g('q0',(0,0,0)))+piv
            else:
                Gm[i]=fix[nm] if nm in fix else Gm[j]@l;H[i]=Gm[j]@(h[i]-h[j])+H[j]
                if nm[:8]=='shoulder': H[i]=H[i]+Gm[j]@v3(-c.omb if nm[-1]=='L' else c.omb,-.004,0)
    nomes=list(b);fk(c.ordem)
    # ---- braços
    Wm={}
    for q,sx in(('L',1),('R',-1)):
        T=np.array(g('m'+q),float) if g('m'+q) is not None else None
        if T is None: continue
        ia,ie,iw=b['upperarm01.'+q],b['lowerarm01.'+q],b['wrist.'+q];C_=Gm[b['spine01']]
        S=H[ia];d=T-S;loc=C_.T@un(d);el=max(0.,loc[1]+.25);L['clavicle.'+q]=RZ(sx*(min(26,24*el)-(7 if el==0 else 0)))@RY(-sx*12*max(0.,loc[2]*.8));fk([b['clavicle.'+q],b['shoulder01.'+q],ia]);S=H[ia]
        l1=np.linalg.norm(h[ie]-h[ia]);l2=np.linalg.norm(h[iw]-h[ie]);d=T-S;D=np.linalg.norm(d);D2=min(D,(l1+l2)*.995);D2=max(D2,abs(l1-l2)+.03);u=d/(D+1e-9);W=S+u*D2
        pole=np.array(g('c'+q,C_@v3(sx*.55,-.8,-.42)),float);pp=un(pole-u*(pole@u));a=(l1*l1-l2*l2+D2*D2)/(2*D2);hh=math.sqrt(max(1e-8,l1*l1-a*a));E=S+u*a+pp*hh;nn=-np.cross(u,pp)
        a0=h[ie]-h[ia];f0=h[iw]-h[ie];n0=np.cross(un(a0+f0),v3(0,0,1.));Ga=fr(E-S,nn)@fr(a0,n0).T;Gf=fr(W-E,nn)@fr(f0,n0).T
        base_=Gm[b['shoulder01.'+q]];sw=lig(base_@un(a0),un(E-S))@base_;tw=torc(sw.T@Ga,a0);fix['upperarm01.'+q]=sw@rot(a0,tw*.5);fix['upperarm02.'+q]=Ga
        d0,p0=c.mao[q];fd=un(W-E);md=g('d'+q);mp=g('p'+q)   # dedos e palma pedidos
        nat=Gf
        if md is None: Gw=nat@rot(np.cross(d0,p0),-6)
        else:
            md=un(np.array(md,float));k=md@fd
            if k<.30: pr=un(md-fd*k);md=un(fd*.30+pr*.95)
            mp=np.array(mp if mp is not None else nat@p0,float);Gw=fr(md,mp)@fr(d0,p0).T
        tw=torc(Gf.T@(lig(Gw@un(f0),fd)@Gw),f0);fix['lowerarm01.'+q]=Gf@rot(f0,tw*.25);fix['lowerarm02.'+q]=Gf@rot(f0,tw*.75);fix['wrist.'+q]=Gw
        cu=g('f'+q,CURL['solta'])
        for j,(k,cv) in enumerate(zip(DED,cu)):
            for s_ in(1,2,3):
                nm=f'finger{k}-{s_}.{q}';i=b[nm];i2=b.get(f'finger{k}-{s_+1}.{q}');dd=un((h[i2]-h[i]) if i2 is not None else (h[i]-h[b[f'finger{k}-{s_-1}.{q}']]));e=np.cross(dd,p0)
                if k=='1': e=np.cross(dd,un(p0*.55+un(h[b['finger3-1.'+q]]-h[i])*.9))
                L[nm]=rot(e,cv*(1. if s_<3 else .75)*(1 if k!='1' else (.55,.8,1.)[s_-1]))
    # ---- pernas
    for q,sx in(('L',1),('R',-1)):
        T=g('t'+q)
        if T is None: continue
        ia,ie,iw=b['upperleg01.'+q],b['lowerleg01.'+q],b['foot.'+q];S=H[ia];d=np.array(T,float)-S;l1=np.linalg.norm(h[ie]-h[ia]);l2=np.linalg.norm(h[iw]-h[ie]);D=np.linalg.norm(d);D2=max(abs(l1-l2)+.05,min(D,(l1+l2)*.998));u=d/(D+1e-9);W=S+u*D2
        pole=np.array(g('j'+q,Gm[b['root']]@v3(sx*.12,0,1.)),float);pp=un(pole-u*(pole@u));a=(l1*l1-l2*l2+D2*D2)/(2*D2);hh=math.sqrt(max(1e-8,l1*l1-a*a));E=S+u*a+pp*hh;nn=-np.cross(u,pp);a0=h[ie]-h[ia];f0=h[iw]-h[ie];n0=-np.cross(un(a0+f0),v3(0,0,1.))
        Ga=fr(E-S,nn)@fr(a0,n0).T;Gf=fr(W-E,nn)@fr(f0,n0).T;base_=Gm[b['pelvis.'+q]];sw=lig(base_@un(a0),un(E-S))@base_;tw=torc(sw.T@Ga,a0);fix['upperleg01.'+q]=sw@rot(a0,tw*.5);fix['upperleg02.'+q]=Ga;fix['lowerleg01.'+q]=Gf;fix['lowerleg02.'+q]=Gf
        pf=g('pf'+q,0.);fix['foot.'+q]=g('Rf',Gm[b['root']])@RY(sx*8)@RX(pf)
    fk(c.ordem)
    if not hasattr(c,'dhead'): c.dhead=c.desc('head')
    e=g('cabeca',1.12);hh0=b['head'];Gm=Gm.copy()
    for i in c.dhead: Gm[i]*=e;H[i]=H[hh0]+(H[i]-H[hh0])*e
    t=H-np.einsum('nij,nj->ni',Gm,h);return np.concatenate([Gm,t[...,None]],2),Gm,H
def tubo(P,r,n=8):
    P=np.array(P,float);r=np.broadcast_to(r,len(P));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;up=v3(0,0,1.) if abs(T[0][2])<.9 else v3(1.,0,0);A=np.cross(T,up);A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-9;Bn=np.cross(T,A);a=np.linspace(0,2*np.pi,n+1);N=A[:,None]*np.cos(a)[None,:,None]+Bn[:,None]*np.sin(a)[None,:,None];return grade(P[:,None]+N*r[:,None,None],N)
def grade(Q,N=None,uv=None):
    if N is None: N=np.cross(np.gradient(Q,axis=1),np.gradient(Q,axis=0));N=N/(np.linalg.norm(N,axis=-1,keepdims=True)+1e-9)
    G_=np.concatenate([Q,N,np.zeros((*Q.shape[:2],2)) if uv is None else uv],-1);a,b,c,d=G_[:-1,:-1],G_[:-1,1:],G_[1:,1:],G_[1:,:-1];return np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2).reshape(-1,3,8).astype(F)
# ---- objetos na mão: y = eixo do cabo, saindo da mão
def flor_():
    R=[(tubo([(0,-.10,0),(.002,.05,0),(0,.20,.004)],.0032,6),CAU)];o=v3(0,.215,.004)
    for i in range(16):
        k=i/16;a=i*2.4;rr=.008+.030*k;hh=.040-.012*k;u=np.linspace(-1,1,6);w=np.linspace(0,1,6);U,W=np.meshgrid(u,w);op=.25+1.0*k;R_=rr*(.45+W*op*.8);A=a+U*(1.1-.35*k);Q=np.stack([np.cos(A)*R_,W*hh*(1-.35*k*W)-.008,np.sin(A)*R_],-1)+o;R.append((grade(Q),PET))
    for a in(.6,3.4): t=np.linspace(0,1,6);w_=np.sin(t*np.pi)*.016;P_=np.stack([np.cos(a)*t*.06,.07+t*.03,np.sin(a)*t*.06],1);sd=v3(-math.sin(a),0,math.cos(a));R.append((grade(np.stack([P_-sd*w_[:,None],P_+[0,.004,0],P_+sd*w_[:,None]],1)),CAU))
    return R
def garfo_():
    R=[(tubo([(0,-.09,0),(0,0,0),(0,.055,.004),(0,.075,.003)],[.0045,.003,.0028,.004],8),PRATA)]
    for x in(-.0105,-.0035,.0035,.0105): R.append((tubo([(0,.07,.003),(x,.085,-.001),(x,.105,-.002),(x,.128,.004)],[.004,.0022,.0018,.0007],6),PRATA))
    return R
def taca_():
    f=lambda P,m,n=30:(C3.lat(P,n),m);return [(C3.lat([(.1235,.0326),(.1255,.0338),(.1265,.0326)],26),PRATA),f([(-.075,.033),(-.071,.031),(-.067,.005),(.010,.0042),(.020,.018),(.046,.036),(.085,.039),(.125,.033)],CRIS),f([(.0205,.017),(.046,.0368),(.078,.0398),(.079,.0385),(.0791,.0)],VIN)]
def pao_():
    t=np.linspace(-1,1,12);r=.030*np.sqrt(np.clip(1-t**6,0,1))+.002;P=np.stack([t*0,.03+t*.080,0*t],1);R=[(tubo(P,r,12)*F([1,1,1.35,1,1,1,1,1]),PAO)]
    P=np.stack([t*0,.03+t*.070,0*t-.015],1);R.append((tubo(P,r*.78,12)*F([1,1,1.5,1,1,1,1,1]),ALHO));return R
def fone_():
    R=[]
    for (a,b_),m in(((-.037,-.045,-.004),(.037,.108,.004)),PRE),(((-.034,-.040,.0042),(.034,.103,.0048)),TELA): R.append((C3.caixa(a,b_,m,so=True),m))
    return R
PAPQ=mat('papq',c=(.93,.88,.78),ru=.8,tipo=11);BRQ=mat('brq',c=(1.,.26,.03),em=9.,tipo=2);LATQ=mat('latq',c=(.92,.60,.20),ru=.25,me=.6,re=1.4);VERQ=mat('verq',c=(.85,.05,.05),ru=.3,re=.8);CHQ=mat('chq',c=(1.,.62,.16),em=10.,tipo=2);OLHC=mat('olhc','k61/t2/olho_ch.jpg',tipo=13)
def isq_g(ch=0): return [(v*F([1.35]*3+[1]*5)+F([0,.03,0,0,0,0,0,0]),m) for v,m in isq_(ch)]
def beck_(): return [(tubo([(0,-.012,0),(0,.02,0),(0,.075,0),(0,.088,0)],[.0042,.0050,.0072,.0070],10),PAPQ),(tubo([(0,.088,0),(0,.094,0),(0,.097,0)],[.0072,.0060,.001],10),BRQ)]
def isq_(ch=0): return [(C3.caixa((-.013,-.04,-.007),(.013,.035,.007),VERQ,1.,so=True),VERQ),(C3.caixa((-.012,.035,-.0065),(.012,.052,.0065),LATQ,1.,so=True),LATQ)]+([(tubo([(0,.052,0),(0,.066,0),(0,.085,0),(0,.112,0)],[.003,.009,.007,.0006],10),CHQ)] if ch else [])
def chav_():
    a=np.linspace(0,6.283,22);R=[(tubo([(0,-.02,0),(0,.13,0)],.0075,10),LATQ),(tubo(np.stack([.033*np.cos(a),-.055+.033*np.sin(a),0*a],1),.0085,9),LATQ)]
    for y,l in((.100,.034),(.123,.028)): R.append((C3.caixa((0,y-.006,-.005),(l,y+.006,.005),LATQ,1.,so=True),LATQ))
    return R
CNU=[mat('cn0',c=(.95,.95,.95),ru=.3,re=.6,tipo=11),mat('cn1',c=(.92,.05,.10),ru=.3,re=.6,tipo=11)]
def canu_(): return [(tubo([(0,-.10+i*.07,0),(0,-.03+i*.07,0)],.011,9),CNU[i%2]) for i in range(8)]
COXI=mat('coxi','k61/t/crosta.jpg','k61/t/crosta_n.png',c=(1.5,1.4,1.3),ru=.8,tipo=11);RECH=mat('rech',c=(.95,.80,.55),ru=.8,tipo=11)
def coxa_(): t=np.linspace(0,1,20);r=np.interp(t,[0,.06,.2,.35,.55,.75,.9],[0.001,.030,.045,.044,.034,.020,.012])*(t<.72)+.0005;y=np.minimum(t,.72)*.14-.03;return [(tubo(np.stack([t*0,y,t*0],1),r,16),COXI),(tubo([(0,.066,0),(0,.0715,0),(0,.075,0)],[.021,.017,.001],12),RECH)]
OBJ=dict(coxa=coxa_,canudo=canu_,beck=beck_,isq=isq_g,isqa=lambda:isq_g(1),chave=chav_,flor=flor_,garfo=garfo_,taca=taca_,pao=pao_,fone=fone_);_ob={}
def afim(v,R,t):
    w=np.array(v,F);w[...,:3]=v[...,:3]@F(R).T+F(t);w[...,3:6]=v[...,3:6]@F(R).T;return w
def capa_(c,M,H,Gm,T,vento=0.,s=0.):
    """capa: gola alta e pano pesado que balança"""
    b=c.b;S=Gm[b['spine01']];n0=c.h[b['neck01']];p0=H[b['spine01']]+S@(n0-c.h[b['spine01']]);u=np.linspace(-1,1,33);v=np.linspace(0,1,20);U,V_=np.meshgrid(u,v)
    a=U*(1.95-.55*V_);sh=np.exp(-((V_-.06)/.10)**2);rx=.115+.15*np.clip(V_/.10,0,1)**.7+.13*V_+.012*np.sin(U*17+T*1.2+V_*2)*(V_*1.6+.1);rz=.085+.075*np.clip(V_/.12,0,1)+.18*V_+.012*np.cos(U*17+T*1.2)*(V_*1.6+.1);Y=.035-.075*np.clip(V_/.10,0,1)**1.5-1.28*V_;Q=np.stack([np.sin(a)*rx,Y,-np.cos(a)*rz+.005],-1)
    w=V_**1.6;Q[...,2]-=w*(.05+vento*(.55+.15*np.sin(T*5+U*2)))+w*.025*np.sin(T*1.7+U*3+s);Q[...,0]+=w*.03*np.sin(T*1.3+V_*3);Q[...,1]+=w*vento*.45
    k=np.clip(V_*1.6,0,1)[...,None];Q=(Q@S.T)*(1-k)+(Q@Gm[b['root']].T)*k+p0
    vg=np.linspace(0,1,6);U2,V2=np.meshgrid(u,vg);a=U2*2.1;C_=np.stack([np.sin(a)*(.110+.055*V2),.02+V2*(.155-.05*np.abs(U2)**3),-np.cos(a)*(.080+.06*V2)+.005],-1)@S.T+p0;R=[]
    for q in(Q,C_):
        g=grade(q);n=g[...,3:6]
        R+=[(g,CAPE)];d=g.copy();cen=F(p0);out=np.sign(((g[...,:3]-cen)*F([1,0,1])*n).sum(-1,keepdims=True)+1e-6);d[...,:3]-=n*out*.006;d[...,3:6]=-n*out;g[...,3:6]=n*out;R+=[(d,CAPD)]
    return R
DIN=[0];ALISA=dict(corpo=7,roupa=26,cabelo=8);OLHAO=.34
def ator(quem,o,T,rumo=0.,rol=0.,arf=0.,yawt=0.,modo='pe',cam=None,olha=None,me=None,md=None,mE='solta',mD='solta',oE=None,oD=None,boca=0.,sorri=0.,ab=1.,medo=0.,mau=0.,grito=0.,treme=0.,incl=0.,tor=0.,lat=0.,cab=(0.,0.,0.),queim=0,capa=0,vento=0.,fase=0.,passo=.0,pes=None,cont=1.,pE=None,pD=None,cot=None,q0=(0,0,0),bico=0.,sobe=0.,gola=0,bk=0,upO=None):
    """monta o ator. o = onde ficam os olhos em pé (m). mãos: (x,y[,z]) mm a partir dos olhos em repouso, y para baixo, z para a frente. devolve dict com malhas e pontos."""
    c=corpo('moca' if quem=='cacadora' else 'vampiro');b=c.b;h=c.h;o=np.array(o,float);eo=c.olho;n=lambda f,s_:math.sin(T*f*6.283+s_)
    resp=n(.24,0);P=dict(incl=incl+1.2*resp+treme*2*n(9,0),lat=lat+1.0*n(.13,1),tor=tor+1.2*n(.11,2));root=h[b['root']];q0=np.array(q0,float)
    xf=v3(math.sin(math.radians(rumo)),0,-math.cos(math.radians(rumo)));xe=v3(math.cos(math.radians(rumo)),0,math.sin(math.radians(rumo)));A=np.stack([xe,v3(0,1,0),xf],1);piso=o-v3(0,eo[1],0)-xf*eo[2]
    wl=lambda p:A.T@(np.array(p,float)-piso)
    if modo=='senta': dz=.50*(eo[1]/1.72);sen=o[1]-eo[1];q0=q0+v3(0,0,0)
    # pernas
    fL,fR=h[b['foot.L']].copy(),h[b['foot.R']].copy();fL[0]*=.62;fR[0]*=.62
    if modo in('anda','corre'):
        A_=passo or (.32 if modo=='anda' else .55);lv=.10 if modo=='anda' else .28;q0=q0+v3(0,-.03-.018*math.cos(fase*2) if modo=='anda' else -.06+.03*math.cos(2*fase),0);P['incl']+=2 if modo=='anda' else 14;P['tor']+=5*math.sin(fase)
        for f_,q,ph in((fL,'L',0),(fR,'R',math.pi)): u=fase+ph;f_[2]+=A_*math.cos(u);f_[1]+=lv*max(0,-math.sin(u));P['pf'+q]=(-16*max(0,math.cos(u))+38*max(0,-math.cos(u))*(math.sin(u)<.3))*(1 if modo=='anda' else 1.5)
    elif modo=='senta':
        piso_y=-piso[1];hz=h[b['root']];fL[:]=(.125,piso_y+h[b['foot.L']][1],.46);fR[:]=(-.125,piso_y+h[b['foot.R']][1],.42);P['jL']=v3(.10,.9,.6);P['jR']=v3(-.10,.9,.6)
    elif modo=='cai':
        k=T*7.5;fL[:]=(.26+.06*math.sin(k*.7),.32+.24*math.sin(k),.18+.24*math.cos(k));fR[:]=(-.26+.05*math.sin(k*.8),.32-.24*math.sin(k),.18-.24*math.cos(k));P['pfL']=P['pfR']=35;P['incl']+=-10+8*math.sin(k*.5)
    elif modo=='boia': fL[:]=(.22,.16+.02*n(.3,0),.10);fR[:]=(-.24,.12+.02*n(.27,1),.14);P['pfL']=P['pfR']=30
    else: q0=q0+v3(.012*n(.09,0),-.004,.0)
    if pes is not None: fL,fR=[np.array(p,float) for p in pes]
    P['tL'],P['tR']=fL,fR
    # corpo inteiro girado (queda): em volta do quadril
    R0=RZ(-rol)@RX(arf)@RY(yawt);P['R0']=R0;P['q0']=q0
    if rol or arf or yawt:
        cc=root+v3(0,.12,0)
        P['q0']=q0+cc+R0@(root-cc)-root
        for q in 'LR': P['t'+q]=cc+R0@(P['t'+q]-cc);P['j'+q]=R0@np.array(P.get('j'+q,v3(.12 if q=='L' else -.12,0,1.)))
        P['Rf']=R0
    # mãos (na tela: me = esquerda = braço R dele)
    tr=lambda p:p if not(rol or arf or yawt) else cc+R0@(p-cc)
    dR=lambda v:R0@np.array(v,float)
    for q,m,sx,md_ in(('R',me,-1,mE),('L',md,1,mD)):
        ob=(oE if q=='R' else oD)
        if m is None:
            if modo in('anda','corre'): u=fase+(0 if q=='R' else math.pi);z=math.cos(u);m=(sx*(235-20*abs(z)),(735-90*abs(z)) if modo=='anda' else (520-140*z),60+(230 if modo=='anda' else 330)*z)
            else: m=(sx*250,790+6*resp,60+15*n(.17,sx))
        x,y=m[0],m[1];z=m[2] if len(m)>2 else (60 if y>650 else 330-.10*abs(x) if y>250 else 200)
        tg=eo+v3(x,-y,z)/1000
        if treme: tg=tg+v3(n(23,sx),n(27,sx*2),0)*.006*treme
        P['m'+q]=tr(tg)+(P['q0'] if modo not in('senta',) and not(rol or arf or yawt) else 0)
        if cot is not None: P['c'+q]=dR(cot[0 if q=='R' else 1])
        elif y<260: P['c'+q]=dR(v3(sx*.75,-.75,-.12))
        cu=CURL['segura' if ob in('garfo',) else 'pinca' if ob else md_ if md_ in CURL else 'solta'];P['f'+q]=tuple(a+2.5*n(.21,i+sx) for i,a in enumerate(cu))
        if ob=='canudo': P['d'+q]=dR(v3(-sx*.75,-.05,.62));P['p'+q]=dR(v3(-sx*.55,.0,-.80))
        elif ob in('coxa','flor','garfo','taca','pao','fone','isq','isqa','chave'): P['d'+q]=dR(v3(-sx*.55,.12,.80) if ob!='fone' else v3(-sx*.35,.75,.3));P['p'+q]=dR(v3(-sx*.80,.0,-.50) if ob!='fone' else v3(-sx*.1,.1,-.95))
        elif md_=='aberta': P['d'+q]=dR(v3(sx*.10,.95,.30));P['p'+q]=dR(v3(-sx*.1,-.25,.95))
        elif md_=='aponta': dd=tg-(eo+v3(sx*.17,-.22,0));P['d'+q]=dR(un(dd));P['p'+q]=dR(v3(-sx*.35,-.9,.1))
        elif md_=='mesa': P['d'+q]=dR(v3(-sx*.35,-.04,.93));P['p'+q]=dR(v3(0,-1,0))
    # olhar: cabeça e olhos miram no alvo
    cy,cp,cr=cab;ey=ep=0.
    if olha is not None:
        t=R0.T@(wl(olha)-tr(eo)-q0);ay=math.degrees(math.atan2(t[0],t[2]));ap=-math.degrees(math.atan2(t[1],math.hypot(t[0],t[2])));ay=max(-105,min(105,ay));ap=max(-50,min(50,ap));cy+=max(-66,min(66,ay*.80))-P['tor'];cp+=ap*.62-P['incl'];ey=max(-30,min(30,ay-cy-P['tor']));ep=max(-22,min(22,ap-cp-P['incl']))
    else: cp-=P['incl']*.8
    sac=.8*math.sin(math.floor(T*1.3)*12.9);P.update(cy=cy+1.4*n(.19,3)+treme*3*n(11,1),cp=cp+1.0*n(.23,4)+(4*boca if boca else 0)*n(2.1,0),cr=cr+1.2*n(.15,5),oy_=ey+sac,op_=ep+.5*sac)
    M,Gm,H=pose(c,P)
    # rosto
    pk=(T+(.7 if quem=='cacadora' else 1.6))%3.4;pis=max(0.,1-abs(pk-.09)/.09) if ab>.15 else 0.;fec=max(pis,min(1.,max(0.,(.80-ab)/.78)));A_=min(1.05,(.62 if quem=='vampiro' else .46)*boca+.85*grito);w=dict(pisE=fec,pisD=fec,abreE=max(0,ab-1)*4+.7*medo+.5*grito,abreD=max(0,ab-1)*4+.7*medo+.5*grito,siE=.9*medo+sobe*.6,siD=.9*medo+sobe*.6,stE=.45*sobe+.3*grito,stD=.45*sobe+.3*grito,sbE=.9*mau+.35*grito,sbD=.9*mau+.35*grito,A=A_,sorri=.95*sorri,dentes=.55*sorri*(sorri>.5)+.45*grito+.45*boca,estica=.45*medo*(boca<.1)+.4*grito+.12*boca,semiE=.35*sorri+.3*mau,semiD=.35*sorri+.3*mau,narE=.5*grito,narD=.5*grito,bico=bico,triste=.35*medo*(sorri<.2),ri=.25*boca)
    if fec>.05: w['abreE']=w['abreD']=0
    we=np.zeros(len(c.exp),F)
    for k,x in w.items(): we[c.exp[k]]=x
    mats=dict(MH[queim-3] if queim>=3 else MR if queim==2 else MQ if queim else MT[c.nome]);mats.update(olho=OLHC) if c.nome=='vampiro' and queim!=2 else None;out=[];At=F(A.T)
    MW=np.concatenate([np.einsum('ij,njk->nik',A,M[...,:3]),(M[...,3]@A.T+piso)[...,None]],2).astype(F)
    for k,p in c.p.items():
        v=p['v']
        if 'm' in p: v=v+np.tensordot(we,p['m'],1)
        if k in('corpo','olho','cilio'):   # olho de desenho: um pouco maior, pálpebra junto
            for q_ in 'LR': e_=F(h[b['eye.'+q_]]);d_=v-e_;r_=np.sqrt((d_[:,:2]**2).sum(1));f_=OLHAO*np.clip(1-(r_/.034)**2,0,1)**2*(d_[:,2]>-.02);v=v+d_*F([1,1,.25])*f_[:,None]
        if k=='cabelo' and queim==1: d_=v-F(h[b['head']]+[0,.05,.0]);an=np.arctan2(d_[:,0],d_[:,2]);rr=(.5+.5*np.cos(an*9))**2.2*(.6+.4*np.sin(an*4+1))*np.clip(d_[:,1]/.09,0,1)**1.5;v=v+F(rr*.050)[:,None]*F([0,1,-.25])+d_*F(rr*.22)[:,None]
        if k=='cabelo' and c.nome=='moca':
            t_=np.clip((1.56-v[:,1])/.24,0,1);v=v+t_[:,None]*F([.022*n(.45,0)-.0008*(cy),0,-.012*n(.31,1)])
        q=np.zeros_like(v);m=MW[p['wi']]
        q=np.einsum('nk,nkij,nj->ni',p['w'],m[...,:3],v,optimize=True)+np.einsum('nk,nki->ni',p['w'],m[...,3])
        N=-c.nor(p,q);Na=N
        if 'al' in p:
            z_=N[p['un']]
            for _ in range(ALISA[k]): z_=z_*.4+(p['al']@z_)*.6
            z_=z_/(np.linalg.norm(z_,axis=1,keepdims=True)+1e-9);Na=z_[p['iv']]
        X=np.concatenate([q[p['t']],Na[p['t']],p['uvt']],-1).astype(F)
        if k=='cabelo' and queim>=3 and MH[queim-3].get('estilo')!='cabelo': continue
        out.append((X,mats[k]))
        if cont and k in('corpo','roupa','sapato') and cam is not None:
            dd=np.linalg.norm(q-F(cam),axis=1);e=np.clip(dd*.0019*cont,.0014,.014)
            if k=='corpo': e=e*np.clip(np.linalg.norm(q-F(A@(H[b['jaw']]+0)+piso),axis=1)/.13,.35,1)
            Y=X.copy();Y[...,:3]=(q+N*e[:,None])[p['t']];out.append((Y,CONV if c.nome=='vampiro' else CON))
    Wd=lambda p:A@np.array(p,float)+piso;hd=Gm[b['head']];Hh=H[b['head']];cabp=lambda p:Wd(hd@(np.array(p,float)-h[b['head']])+Hh)
    if c.nome=='vampiro' and queim>=3 and MH[queim-3].get('estilo') not in('cabelo','careca'):   # boné
        t_=np.linspace(0,np.pi/2,12);a_=np.linspace(0,2*np.pi,29);T_,A_2=np.meshgrid(t_,a_,indexing='ij');Q_=np.stack([.092*np.cos(T_)*np.sin(A_2),.118*np.sin(T_),.116*np.cos(T_)*np.cos(A_2)],-1)+v3(0,eo[1]+.043,eo[2]-.083);u_=np.linspace(-1,1,15);w_=np.linspace(0,1,6);U_,W_=np.meshgrid(u_,w_);P_=np.stack([.080*U_*(1-.12*W_**2),-.004-.018*W_*(1+U_**2)+.004,.112*np.sqrt(np.clip(1-(U_*.86)**2,0,1))+.085*W_*np.sqrt(np.clip(1-(U_*.9)**2,0,1))],-1)+v3(0,eo[1]+.043,eo[2]-.083);Rc=A@hd;tc_=cabp(v3(0,0,0))
        if MH[queim-3].get('estilo')=='touca': Q_=(Q_-v3(0,eo[1]+.043,eo[2]-.083))*v3(1.06,1.02,1.06)+v3(0,eo[1]+.030,eo[2]-.085)
        for Q2 in((Q_,) if MH[queim-3].get('estilo')=='touca' else (Q_,P_)): v_=grade(Q2);cen=F(v3(0,eo[1]+.0,eo[2]-.083));v_[...,3:6]*=np.sign(((v_[...,:3]-cen)*v_[...,3:6]).sum(-1).mean());v_=afim(v_,Rc,tc_);o_=v_.copy();o_[...,:3]+=o_[...,3:6]*.004;out+=[(v_,CHAP[queim-3]),(o_,CONV)]
    if c.nome=='vampiro' and queim<3:
        for g_,k0 in zip((-1,1),c.can): out.append((tubo([cabp(k0+v3(0,.004,.001)),cabp(k0+v3(0,-.004,.003)),cabp(k0+v3(-g_*.0008,-.0165,.0005))],[.0036,.0030,.0003],8),FANG))
    pt={}
    for q in 'LR':
        i=b['wrist.'+q];mc=(h[b['finger3-1.'+q]]*.62+h[i]*.38);d0,p0=c.mao[q];pt['m'+q]=Wd(H[i]+Gm[i]@(mc-h[i]+p0*.035))
        ob=oD if q=='L' else oE
        if ob in OBJ:
            if ob not in _ob: _ob[ob]=OBJ[ob]()
            sx=1 if q=='L' else -1;up=np.array(upO,float) if upO is not None else dR(dict(canudo=v3(-sx*.1,-1.,.35),coxa=v3(-sx*.10,.95,.25),flor=v3(sx*.10,.95,.25),garfo=v3(-sx*.25,.90,-.35),taca=v3(0,1,.0),pao=v3(-sx*.55,.75,.1),fone=v3(-sx*.05,1,.1),beck=v3(-sx*.12,.10,1.),isq=v3(0,1,0),isqa=v3(0,1,0),chave=v3(-sx*.05,.05,1.))[ob]);fz=dR(v3(0,1.,0) if ob in('beck','chave') else v3(0,.3,1.) if ob!='fone' else v3(0,.1,-1));Bz=un(fz-up*(fz@un(up)));R_=np.stack([np.cross(un(up),Bz),un(up),Bz],1);p_=H[i]+Gm[i]@(mc-h[i]+p0*(.036 if ob!='fone' else .026)+d0*.012);pt['o'+q]=Wd(p_+R_@v3(0,.10,0))
            for v_,m_ in _ob[ob]: out.append((afim(v_,A@R_,A@p_+piso),m_))
    if bk:   # cigarro pendurado no canto da boca
        dq=un(v3(.30,-.10-.16*boca,1.));p0_=v3(.017,eo[1]-.0745-.010*boca,eo[2]+.010);Rq=fr(dq,v3(0,1,.1))[:,[1,0,2]]
        if 'beck' not in _ob: _ob['beck']=beck_()
        Hm=afim(np.zeros((1,3,8)),np.eye(3),v3(0,0,0));Rw=A@hd@Rq
        for v_,m_ in _ob['beck']: out.append((afim(v_,Rw,cabp(p0_)),m_))
        pt['oB']=cabp(p0_+dq*.095)
    if c.nome=='moca':   # cinto, brincos, colar com cruz, grampo de prata
        for sx in(-1,1): e=cabp((sx*.0745,eo[1]-.062,.030));out.append((tubo([e,e-[0,.012,0],e-[0,.030,0],e-[0,.036,0]],[.0012,.0015,.0052,.0008],8),OURO))
        g0=v3(0,eo[1]+.030,-.060);out.append((tubo([cabp(g0+v3(-.078,.035,0)),cabp(g0+v3(.078,.02,0))],.0030,7),PRATA));out.append((tubo([cabp(g0+v3(-.078,.035,0)),cabp(g0+v3(-.094,.039,0))],[.0085,.004],8),PRATA))
    if capa:
        for X,m in capa_(c,M,H,Gm,T,vento): X=X.copy();X[...,:3]=X[...,:3]@At+F(piso);X[...,3:6]=X[...,3:6]@At;out.append((X,m))
    bp=lambda n_,d=(0,0,0):Wd(H[b[n_]]+Gm[b[n_]]@np.array(d,float))
    pt['Rcab']=A@hd;pt['pcab']=cabp;pt['eo']=eo;pt.update(mE=pt['mR'],mD=pt['mL'],olhos=cabp(eo+v3(0,0,.02)),boca=cabp(v3(0,eo[1]-.072,eo[2]+.012)),topo=cabp(eo+v3(0,.14,-.08)),orE=cabp(v3(-.08,eo[1],.02)),orD=cabp(v3(.08,eo[1],.02)),peito=bp('spine01',(0,-.05,.08)),quadril=bp('root',(0,0,.08)),omE=bp('upperarm01.R'),omD=bp('upperarm01.L'),coE=bp('lowerarm01.R'),coD=bp('lowerarm01.L'),joE=bp('lowerleg01.R'),joD=bp('lowerleg01.L'),peE=bp('foot.R'),peD=bp('foot.L'),frente=xf,lado=xe)
    return out,pt

OCULTOS=[]
def espelha(x0,y0,y1,z0,z1):
    import ctypes as C;i=(C.c_int*len(OCULTOS))(*OCULTOS);C3.L.oculta(i,len(OCULTOS),*[C.c_float(q) for q in(x0,y0,y1,z0,z1)])
