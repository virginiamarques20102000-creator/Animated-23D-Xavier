s=''
def tr(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a[:120]);s=s.replace(a,b)
p='k50/gente.cpp';s=open(p).read()
tr("struct S{V p,n,ng,c,e;float ru,me,re;int tipo;};","struct S{V p,n,ng,c,e,tg;float ru,me,re,ao;int tipo;};static inline bool des(int t){return t==4||(t>=11&&t<=14);}")
tr("float aor;};","float aor;float lk[4];};")
tr("s.ru=m.ru;s.me=m.me;s.re=m.re;s.e=V(0);","s.ru=m.ru;s.me=m.me;s.re=m.re;s.e=V(0);s.ao=1;s.tg=V(0,1,0);")
tr("float ao=q[0]/255;if(m.me>0)","float ao=q[0]/255;if(des(m.tipo))s.ao=ao;if(m.me>0)")
# tangente do fio de cabelo
tr(" if(m.n>=0&&fabsf(de)>1e-12f){"," if(m.tipo==12&&fabsf(de)>1e-12f)s.tg=nor((b*u1-a*u2)*(de>0?1.f:-1.f));\n if(m.n>=0&&fabsf(de)>1e-12f){")
# sombreamento desenhado
a="    V f0=mix(V(.04f),s.c,s.me);V df=s.c*(1-s.me);"
tr(a,"""    if(des(s.tipo)){ // ---- desenho 2D com forma: luz do cenário vira cor; a forma vem de tons marcados
      V E(v.c[8],v.c[9],v.c[10]);E=E*1.1f+am*1.6f;for(int k=0;k<P.nl;k++){const Luz&l=P.l[k];V L;float D;V K=atl(l,s.p,L,D);if(l.dir==1)E=E+K*(v.c[k]*max(0.f,dot(s.ng,L))*.8f);else E=E+K*(.16f+.20f*v.c[k]*max(0.f,dot(s.ng,L)));}
      float lu=max(1e-4f,E.x*.3f+E.y*.55f+E.z*.15f);float al=.20f+.86f*lu/(lu+.42f);V tin=mix(V(1),E*(1/lu),.42f);V lz=tin*al;
      V Lk(P.lk[0],P.lk[1],P.lk[2]);float nk=dot(s.n,Lk),nv=max(0.f,-dot(s.n,d));float oc=(1-s.ao);float t=nk-oc*(s.tipo==4?1.05f:1.25f);
      auto deg=[&](float lim,float w){return ss(lim-w,lim+w,t);};V b=s.c;
      if(s.tipo==13)c=b*lz*1.25f;
      else{V sb,s2,hi;if(s.tipo==4){sb=V(.70f,.47f,.50f);s2=V(.47f,.27f,.34f);hi=V(1.13f,1.10f,1.06f);}else if(s.tipo==12){sb=V(.52f,.40f,.50f);s2=V(.26f,.18f,.27f);hi=V(1.35f,1.30f,1.25f);}else{sb=V(.50f,.45f,.60f);s2=V(.25f,.21f,.33f);hi=V(1.40f,1.36f,1.32f);}
        float w=s.tipo==4?.055f:.045f;V k=mix(s2,sb,deg(-.52f,w*1.6f));k=mix(k,V(1),deg(.10f,w));k=mix(k,hi,deg(.74f,w*1.3f));k=k*(.90f+.14f*cl(nk*.5f+.5f));c=b*k*lz;
        V hh=nor(Lk-d);float nh=max(0.f,dot(s.n,hh));
        if(s.tipo==12){V T=nor(s.tg+s.n*(.10f*sinf(dot(s.p,V(31,7,23))*9)));float th=dot(T,hh);float sp=sqrtf(max(0.f,1-th*th));float g=ss(.965f,.985f,sp)*ss(.0f,.25f,nk+.15f)*s.ao;c=c+(b*2.2f+V(.10f,.09f,.11f))*lz*(g*.55f);}
        else if(s.ru<.45f){float g=ss(.90f,.93f,nh)*s.ao;c=c+(b*.9f+V(.05f))*lz*(g*.75f);}
        else if(s.tipo==4){float g=ss(.972f,.984f,nh)*s.ao;c=c+V(.16f,.15f,.14f)*lz*(g*.6f);}
        float bo=ss(.60f,.72f,1-nv)*ss(-.05f,.25f,-dot(s.n,Lk)+.35f)*(.35f+.65f*s.ao);c=c+(V(.10f,.14f,.24f)+b*V(.35f,.42f,.65f))*(bo*(.35f+.65f*al));}
      // traço de dentro: onde uma parte passa na frente da outra
      float r_=max(1.f,W/1080.f*1.6f),dm=0;int R_=(int)(r_+.5f);static const int ox[8]={1,-1,0,0,1,1,-1,-1},oy[8]={0,0,1,-1,1,-1,1,-1};for(int k=0;k<8;k++){int xx=x+ox[k]*R_,yy=y+oy[k]*R_;if(xx<0||yy<0||xx>=W||yy>=Hh)continue;int j=yy*W+xx;if(!des(GB[j].tipo))continue;dm=max(dm,(GT[j]-GT[i])-GT[i]*.004f/max(.12f,-dot(s.ng,d)));}
      if(s.tipo!=13&&s.tipo!=14)c=c*(1-.90f*ss(.012f,.022f,dm));
    }else{
"""+a)
i=s.index("else c=c+gi*f0*.6f;}\n");s=s[:i]+"else c=c+gi*f0*.6f;}}\n"+s[i+len("else c=c+gi*f0*.6f;}\n"):]
open(p,'w').write(s)
p='k50/c4.py';s=open(p).read()
tr("('aor',C.c_float)]","('aor',C.c_float),('lk',C.c_float*4)]")
tr("p.aor=1.1\n","p.aor=1.1;r_=np.array(p.R[:3]);u_=np.array(p.R[3:6]);f_=np.array(p.R[6:9]);lk=r_*.72*float(np.clip(r_[0]*2.5,-1,1))+u_*.52-f_*.46;p.lk[:3]=lk/np.linalg.norm(lk)\n")
open(p,'w').write(s)
p='k50/gente3d.py';s=open(p).read()
i=s.index("PELE=dict(");j=s.index("class Corpo:");s=s[:i]+'''CON=mat('contorno3',c=(.012,.008,.014),nf=1.,tipo=9);CONV=mat('contorno3v',c=(.012,.008,.014),nf=1.,tipo=9)
mp=lambda nome,d,n=None,o=None,t=11,**k:mat(nome,G+d,n and G+n,o and G+o,tipo=t,**(dict(ru=1.)|k))
MT=dict(vampiro=dict(corpo=mp('pv','pele_vd.png',None,'pele_vd_o.png',4),roupa=mp('tv','terno_d.png','terno_n.png','terno_o.png'),sapato=mp('sv','sap.jpg',c=(.30,.26,.34),ru=.3),cabelo=mp('cv','cab_vd.a.png','cab_vd_n.png','cab_vd_o.png',12),cilio=mp('lv','cil_v.a.png',t=14),olho=mp('ov','olho_v.jpg',t=13),dente=mp('dv','dente.jpg',t=13),lingua=mp('gv','lingua.jpg',t=14)),
 moca=dict(corpo=mp('pm','pele_md.png',None,'pele_md_o.png',4),roupa=mp('tm','vestido_d.png','vestido_n.png','vestido_o.png'),cabelo=mp('cm','cab_md.a.png','cab_md_n.png','cab_md_o.png',12),cilio=mp('lm','cil_m.a.png',t=14),olho=mp('om','olho_m.jpg',t=13),dente=mp('dm3','dente.jpg',t=13),lingua=mp('gm3','lingua.jpg',t=14)))
MQ=dict(MT['vampiro'],corpo=mp('pq','pele_qd.png',None,'pele_qd_o.png',4),roupa=mp('tq','terno_qd.png','terno_n.png','terno_o.png'),cabelo=mp('cq','cab_vd.a.png','cab_vd_n.png','cab_vd_o.png',12,c=(1.3,1.2,1.2)))
FANG=mat('presa',c=(.95,.93,.88),ru=1.,tipo=13);OURO=mat('ouro3',c=(1.,.62,.20),ru=.22,me=1.,re=1.);PRATA=mat('prata3',c=(.20,.22,.27),ru=.24,me=.25,re=1.8);CAPE=mat('capa_e',c=(.030,.020,.050),ru=.8,tipo=11);CAPD=mat('capa_d',c=(.48,.012,.022),ru=.40,tipo=11)
PET=mat('petala',c=(.62,.010,.025),ru=.8,tipo=11);CAU=mat('caule',c=(.05,.22,.03),ru=.8,tipo=11);PAO=mat('pao3',c=(.72,.40,.13),ru=.8,tipo=11);ALHO=mat('alho3',c=(.92,.82,.42),ru=.8,tipo=11);VIN=mat('vinho3',c=(.30,.004,.02),ru=.06,re=.9);CRIS=C3.CRS;TELA=mat('tela3',c=(.55,.80,1.),em=2.2,tipo=2);PRE=mat('preto3',c=(.02,.02,.025),ru=.8,tipo=11)
'''+s[j:]
tr("        s.olho=(s.h[s.b['eye.L']]+s.h[s.b['eye.R']])/2\n","""        for k,p in s.p.items():   # vizinhança para alisar a direção da superfície (sombra de desenho, limpa)
            if k in('corpo','roupa','cabelo'):
                a=np.concatenate([p['ti'][:,[0,1]],p['ti'][:,[1,2]],p['ti'][:,[2,0]]]);a=np.concatenate([a,a[:,::-1]]);W_=SP.csr_matrix((np.ones(len(a),F),(a[:,0],a[:,1])),(p['nk'],p['nk']));g=np.asarray(W_.sum(1)).ravel();p['al']=(SP.diags((1/np.maximum(g,1)).astype(F))@W_).tocsr();p['un']=np.unique(p['iv'],return_index=True)[1]
        s.olho=(s.h[s.b['eye.L']]+s.h[s.b['eye.R']])/2
""")
tr("import numpy as np,math,cv2","import numpy as np,math,cv2,scipy.sparse as SP")
tr("N=-c.nor(p,q);X=np.concatenate([q[p['t']],N[p['t']],p['uvt']],-1).astype(F)","""N=-c.nor(p,q);Na=N
        if 'al' in p:
            z_=N[p['un']]
            for _ in range(ALISA[k]): z_=z_*.4+(p['al']@z_)*.6
            z_=z_/(np.linalg.norm(z_,axis=1,keepdims=True)+1e-9);Na=z_[p['iv']]
        X=np.concatenate([q[p['t']],Na[p['t']],p['uvt']],-1).astype(F)""")
tr("        if 'm' in p: v=v+np.tensordot(we,p['m'],1)\n","""        if 'm' in p: v=v+np.tensordot(we,p['m'],1)
        if k in('corpo','olho','cilio'):   # olho de desenho: um pouco maior, pálpebra junto
            for q_ in 'LR': e_=F(h[b['eye.'+q_]]);d_=v-e_;r_=np.sqrt((d_[:,:2]**2).sum(1));f_=OLHAO*np.clip(1-(r_/.034)**2,0,1)**2*(d_[:,2]>-.02);v=v+d_*F([1,1,.25])*f_[:,None]
""")
tr("DIN=[0]\n","DIN=[0];ALISA=dict(corpo=5,roupa=4,cabelo=8);OLHAO=.34\n")
tr("np.clip(dd*.00135*cont,.0010,.012)","np.clip(dd*.0019*cont,.0014,.014)")
open(p,'w').write(s)
p='k50/desenho.py';s=open(p).read()
tr("ss(.47,.52,ru_)","ss(.60,.64,ru_)");tr("        if nm=='pele_m': vd=((im","        k=np.maximum(k,((im.max(-1)<.30)&((Pk[...,1]>ey[1]+.0)|(nm!='pele_m'))&(nm!='pele_q')).astype(F)[...,None])\n        if nm=='pele_q': rr=cv2.GaussianBlur(np.random.default_rng(4).random((S,S)).astype(F),(0,0),26);rr=(rr-rr.min())/(rr.max()-rr.min());k=np.maximum(ss(.10,.26,np.abs(s_-base).max(-1))*ss(.52,.56,rr),(perto&(ss(.10,.3,np.abs(cv2.imread(G+'pele_v.jpg').astype(F)/255-base).max(-1))>.5)).astype(F));k=np.maximum(k,(im.max(-1)<.12)*(Pk[...,1]>ey[1]));k=cv2.GaussianBlur(k.astype(F),(0,0),1.)[...,None]\n        if nm=='pele_m': vd=((im")
open(p,'w').write(s)
