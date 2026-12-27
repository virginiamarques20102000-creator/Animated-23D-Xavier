import re
s=open('k31/espaco.cpp').read()
def tr(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:70];s=s.replace(a,b) if n==0 else s.replace(a,b,n)
s=re.sub(r'(\bl|P\.l\[\w\])\.dir',r'(\1.dir==1)',s)
tr('float seco,lim;}','float seco,lim;float agua,ab[3],ne[3],cd[3],c0,c1,kau,topo;float on[4];}')
# luz na água: absorção, cone da lanterna, desenho de luz da superfície
i=s.index('static inline V atl(');j=s.index('static V simples(')
s=s[:i]+r'''static inline V ext(float t){return V(expf(-P.ab[0]*t),expf(-P.ab[1]*t),expf(-P.ab[2]*t));}
static inline float kaus(V p,V L){float k=(P.topo-p.y)/max(.2f,L.y);float x=p.x+L.x*k,z=p.z+L.z*k;float wx=.5f*vn(x*.35f+P.T*.21f,z*.35f),wz=.5f*vn(x*.35f+9,z*.35f-P.T*.17f);float a=fabsf(vn((x+wx)*.95f+P.T*.30f,(z+wz)*.95f)-.5f),b=fabsf(vn((x-wz)*1.35f-P.T*.24f+7,(z+wx)*1.35f+3)-.5f);float c=1-ss(0.f,.30f,a+b*.75f);return .22f+2.9f*c*c;}
static inline V atl(const Luz&l,V p,V&L,float&D){if(l.dir==1){L=V(l.p[0],l.p[1],l.p[2]);D=P.lim;V c(l.c[0],l.c[1],l.c[2]);if(P.agua>.5f&&L.y>.05f&&p.y<P.topo){D=(P.topo-p.y)/L.y+.1f;if(P.kau>0)c=c*(1-P.kau+P.kau*kaus(p,L));}return c;}L=V(l.p[0],l.p[1],l.p[2])-p;D=len(L);L=L*(1/D);V c(l.c[0],l.c[1],l.c[2]);c=c*(1/(D*D+.02f));if(P.agua>.5f)c=c*ext(D*.55f);if(l.dir==2){float a=-(L.x*P.cd[0]+L.y*P.cd[1]+L.z*P.cd[2]);float k=ss(P.c0,P.c1,a);k=k*(.55f+.45f*ss(.0f,.35f,fabsf((1-a)/(1-P.c0)-.55f)));c=c*k;}return c;}
'''+s[j:]
# névoa: marcha dentro da água
tr('float tm=min(GT[i],14.f);const int N_=14;','bool ag=P.agua>.5f&&P.agua<1.5f;float tm=min(GT[i],ag?20.f:14.f);const int N_=16;')
tr('if(livre(p,L,D-.07f)>0)s=s+K*(de*tm/N_*','if(ag)K=K*ext(t);if(livre(p,L,D-.07f)>0)s=s+K*(de*tm/N_*')
tr('cor[i]=cor[i]*expf(-P.fog*.55f*min(GT[i],14.f))+s;','if(P.agua>.5f&&P.agua<1.5f){V e=ext(GT[i]);V d=GR[i];V ne=V(P.ne[0],P.ne[1],P.ne[2])*(.22f+.95f*ss(-.55f,.95f,d.y)*(.75f+.5f*vn(d.x*3+P.T*.05f,d.y*3)));cor[i]=cor[i]*e+ne*(V(1)-e)+s;}else cor[i]=cor[i]*expf(-P.fog*.55f*min(GT[i],14.f))+s;')
# superfície vista de cima (material tipo 7 no vidro)
tr('float po=0;V n=ng;if(m.ru>.5f){','float po=0;V n=ng;if(m.tipo==7){auto hh=[&](float x,float z){float h=.030f*vn(x*.9f+P.T*.35f,z*.9f+P.T*.2f)+.012f*vn(x*2.7f-P.T*.6f,z*2.4f)+.0035f*vn(x*8+P.T*.9f,z*8-P.T);for(int k=0;k<4;k++){float t=P.T-P.on[2]-k*.16f;if(t<=0)continue;float r=sqrtf((x-P.on[0])*(x-P.on[0])+(z-P.on[1])*(z-P.on[1]));float u=r-t*.75f;h+=.018f*expf(-u*u*90)*expf(-t*.55f)*sinf(u*26);}return h;};float e=.02f;float h0_=hh(p.x,p.z);n=nor(V(-(hh(p.x+e,p.z)-h0_)/e,1,-(hh(p.x,p.z+e)-h0_)/e));float ci=max(.02f,-dot(n,d));float F=.02f+.98f*powf(1-ci,5);float et=.75f;float k2=1-et*et*(1-ci*ci);V rf=nor(d*et+n*(et*ci-sqrtf(max(0.f,k2))));V rl=nor(d+n*(2*ci));if(rl.y<.02f)rl.y=.02f;H qh;V u_(0);float L_=60;if(acha(p-V(0,.01f,0),rf,.01f,200,qh)){S sq;sup(qh,p,rf,.004f,sq);u_=simples(sq);L_=qh.t;}V ex=ext(L_);u_=u_*ex+V(P.ne[0],P.ne[1],P.ne[2])*(V(1)-ex);/* luz espalhada em volta das lâmpadas */for(int k=0;k<P.nl;k++)if(P.l[k].dir!=1){V q=V(P.l[k].p[0],P.l[k].p[1],P.l[k].p[2])-p;float b=dot(q,rf);if(b>0){V w=q-rf*b;float r2=dot(w,w);V ce=ext(b);u_=u_+V(P.l[k].c[0],P.l[k].c[1],P.l[k].c[2])*ce*(P.fog*1.6f/(sqrtf(r2)+.25f));}}V sk;ceu(rl,sk,p);V sp(0);for(int k=0;k<P.nl;k++)if(P.l[k].dir==1){V Lq(P.l[k].p[0],P.l[k].p[1],P.l[k].p[2]);float a_=max(0.f,dot(rl,Lq));sp=sp+V(P.l[k].c[0],P.l[k].c[1],P.l[k].c[2])*(powf(a_,900)*60+powf(a_,60)*.8f);}c=u_*(1-F)+(sk+V(.010f,.016f,.028f)+sp)*F;cor[i]=c;continue;}if(m.ru>.5f){')
open('k32/agua.cpp','w').write(s)
c=open('k31/c3.py').read()
def tc(a,b):
    global c
    assert a in c,a[:60];c=c.replace(a,b,1)
tc("k31/espaco.so","k32/agua.so");tc("('lim',C.c_float)]","('lim',C.c_float),('agua',C.c_float),('ab',C.c_float*3),('ne',C.c_float*3),('cd',C.c_float*3),('c0',C.c_float),('c1',C.c_float),('kau',C.c_float),('topo',C.c_float),('on',C.c_float*4)]")
tc("lim=4000.):","lim=4000.,agua=0.,ab=(.15,.07,.06),ne=(.004,.03,.04),cone=((0,0,1),20.,9.),kau=1.,topo=16.,onda=(0,0,1e9),card=None):")
tc("p.lim=lim","p.lim=lim;p.agua=agua;p.ab[:]=ab;p.ne[:]=ne;cd=np.array(cone[0],float);cd/=np.linalg.norm(cd);p.cd[:]=cd;p.c0=math.cos(math.radians(cone[1]));p.c1=math.cos(math.radians(cone[2]));p.kau=kau;p.topo=topo;p.on[:3]=onda[:3]")
tc("if card" if "if card" in c else "L.quadro(ptr(O),ptr(Z),C.byref(p),None)","p.cz=(card[1] if card else 1e6);L.quadro(ptr(O),ptr(Z),C.byref(p),ptr(card[0]) if card else None)")
c=c.replace("k31/t/","k32/t/");open('k32/c4.py','w').write(c)
