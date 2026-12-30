"""faz_gente.py — motor com fios recortados pela transparência (cabelo, cílio) e contorno por casca virada"""
s=open('k32/agua.cpp').read()
def tr(a,b,n=1):
    global s;assert s.count(a)==n,(a,s.count(a));s=s.replace(a,b)
tr("static RTCScene faz(Mesh&M,bool rap){","""static inline bool some(const Mesh*M,int i,float hu,float hv,V d,bool som){const Mat&m=MT[M->m[i]];if(m.tipo==9){if(som)return true;const float*v=&M->v[i*24];V a(v[8]-v[0],v[9]-v[1],v[10]-v[2]),b(v[16]-v[0],v[17]-v[1],v[18]-v[2]);return dot(cross(a,b),d)*m.nf>0;}
 if(m.d>=0&&TX[m.d].n==4){const float*v=&M->v[i*24];float w=1-hu-hv,q[4];float tu=v[6]*w+v[14]*hu+v[22]*hv,tv=v[7]*w+v[15]*hu+v[23]*hv;bil(TX[m.d],0,tu,tv,q);if(som)return q[3]<120;return q[3]<20+215*fmodf(hsh((int)(tu*4096),(int)(tv*4096),3)+P.k*.618034f,1.f);}return false;}
template<bool som> static void filtro(const RTCFilterFunctionNArguments*a){if(a->valid[0]!=-1)return;const RTCRay*r=(const RTCRay*)a->ray;const RTCHit*h=(const RTCHit*)a->hit;if(some((const Mesh*)a->geometryUserPtr,h->primID,h->u,h->v,V(r->dir_x,r->dir_y,r->dir_z),som))a->valid[0]=0;}
static RTCScene faz(Mesh&M,bool rap){""")
tr("rtcCommitGeometry(g);rtcAttachGeometry(s,g);","if(rap){rtcSetGeometryUserData(g,&M);rtcSetGeometryIntersectFilterFunction(g,filtro<false>);rtcSetGeometryOccludedFilterFunction(g,filtro<true>);}rtcCommitGeometry(g);rtcAttachGeometry(s,g);")
# bil/hsh usados antes: adianta a declaração
tr("static RTCScene faz","static inline void bil(const Tex&t,int l,float u,float v,float*o);\nstatic RTCScene faz") if 0 else None
i=s.index("static inline void bil(");j=s.index("\n",i);bil=s[i:j+1];s=s[:i]+s[j+1:];k=s.index("static inline bool some(");s=s[:k]+bil+s[k:]
tr("s.tipo=m.tipo;s.c=V(m.c[0],m.c[1],m.c[2]);","s.tipo=m.tipo;s.c=V(m.c[0],m.c[1],m.c[2]);if(m.tipo==9){s.tipo=2;s.ru=1;s.me=0;s.re=0;s.e=s.c;return;}")
tr("static inline bool some(","static vector<char> OC;static float EP[5]={-99,0,0,0,0};static thread_local bool refl=false;extern \"C\" void oculta(const int*i,int n,float x,float a,float b,float c,float d){OC.assign(4096,0);for(int k=0;k<n;k++)OC[i[k]]=1;EP[0]=x;EP[1]=a;EP[2]=b;EP[3]=c;EP[4]=d;}\nstatic inline bool some(")
tr("const Mat&m=MT[M->m[i]];if(m.tipo==9)","if(refl&&OC[M->m[i]])return true;const Mat&m=MT[M->m[i]];if(m.tipo==9)")
tr("V c=olha(o,r,P.lim);float m=max(c.x,max(c.y,c.z));if(m>3.f)","refl=fabsf(s.p.x-EP[0])<.06f&&s.p.y>EP[1]&&s.p.y<EP[2]&&s.p.z>EP[3]&&s.p.z<EP[4];V c=olha(o,r,P.lim);refl=false;float m=max(c.x,max(c.y,c.z));if(m>3.f)")
tr("if(s.re>0){float fr=powf(1-nv,5);","if(EP[0]>-90&&fabsf(s.p.x-EP[0])<.06f&&s.ru<.12f&&s.p.y>EP[1]&&s.p.y<EP[2]&&s.p.z>EP[3]&&s.p.z<EP[4]){refl=true;V r=nor(d-s.n*(2*dot(d,s.n)));c=olha(s.p+s.ng*.004f,r,P.lim)*V(.80f,.82f,.80f);refl=false;}else if(s.re>0){float fr=powf(1-nv,5);")
open('k49/gente.cpp','w').write(s)
