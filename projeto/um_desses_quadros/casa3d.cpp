// casa3d.cpp - luz traçada por raio (Embree) sobre textura de foto: sombra suave, luz rebatida, reflexo, vidro, feixe de luz e acúmulo no tempo
#include <embree4/rtcore.h>
#include <vector>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <algorithm>
#include <functional>
#include <thread>
#include <atomic>
using namespace std;
struct V{float x,y,z;V(float a=0):x(a),y(a),z(a){}V(float a,float b,float c):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V operator*(V a,float k){return V(a.x*k,a.y*k,a.z*k);}static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline float len(V a){return sqrtf(dot(a,a));}static inline V nor(V a){return a*(1.f/(len(a)+1e-12f));}
static inline float cl(float x,float a=0,float b=1){return x<a?a:(x>b?b:x);}static inline V mix(V a,V b,float t){return a+(b-a)*t;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float hsh(uint32_t x,uint32_t y,uint32_t s){uint32_t h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435769u;return(h>>8)/16777216.f;}
static float vn(float x,float y){float fx=floorf(x),fy=floorf(y);int i=fx,j=fy;float a=x-fx,b=y-fy;a=a*a*(3-2*a);b=b*b*(3-2*b);float p=hsh(i,j,7),q=hsh(i+1,j,7),r=hsh(i,j+1,7),s=hsh(i+1,j+1,7);return (p+(q-p)*a)*(1-b)+(r+(s-r)*a)*b;}
struct Tex{int w,h,n;vector<vector<uint8_t>> m;};
struct Mat{int d,n,r,tipo;float c[3],ru,me,nf,em,re;}; // tipo 0 normal 1 vidro 2 brasa 3 pano 4 pele 5 céu; re=reflexo
struct Luz{float p[3],r,c[3];int dir;};
struct Par{float o[3],R[9],f,cz,T,raio,fog;float amb[3];int nl,W,H,k,zera;Luz l[4];float vol,ch;};
static vector<Tex> TX;static vector<Mat> MT;static float LG[256];
struct Mesh{vector<float> v;vector<int> m;RTCGeometry g=0;};
static Mesh E,G,D;static RTCDevice dev;static RTCScene sE,sG,sD;static Par P,A;static const uint8_t*CARD;static bool dn=false,cardon=false;
static int NT=1;
static void par(int n,function<void(int,int)> f){if(NT<2){f(0,n);return;}atomic<int> a{0};int b=max(1,n/(NT*6));vector<thread> t;for(int i=0;i<NT;i++)t.emplace_back([&]{int s;while((s=a.fetch_add(b))<n)f(s,min(n,s+b));});for(auto&x:t)x.join();}
static RTCScene faz(Mesh&M,bool rap){RTCScene s=rtcNewScene(dev);if(rap)rtcSetSceneBuildQuality(s,RTC_BUILD_QUALITY_LOW);else rtcSetSceneBuildQuality(s,RTC_BUILD_QUALITY_HIGH);int n=M.m.size();if(n){RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);M.v.resize(n*24+16);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,M.v.data(),0,32,n*3);unsigned*ix=(unsigned*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,n);for(int i=0;i<n*3;i++)ix[i]=i;rtcCommitGeometry(g);rtcAttachGeometry(s,g);rtcReleaseGeometry(g);}rtcCommitScene(s);return s;}
extern "C" void ini(int nt){NT=nt;dev=rtcNewDevice("threads=1");for(int i=0;i<256;i++){float x=i/255.f;LG[i]=x<=.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}}
extern "C" int textura(const uint8_t*p,int w,int h,int n){Tex t;t.w=w;t.h=h;t.n=n;t.m.emplace_back(p,p+w*h*n);int a=w,b=h;while(a>4&&b>4){auto&q=t.m.back();int c=a/2,d=b/2;vector<uint8_t> r(c*d*n);for(int y=0;y<d;y++)for(int x=0;x<c;x++)for(int k=0;k<n;k++)r[(y*c+x)*n+k]=(q[(y*2*a+x*2)*n+k]+q[(y*2*a+x*2+1)*n+k]+q[((y*2+1)*a+x*2)*n+k]+q[((y*2+1)*a+x*2+1)*n+k]+2)/4;t.m.push_back(move(r));a=c;b=d;}TX.push_back(move(t));return TX.size()-1;}
extern "C" void materiais(const Mat*m,int n){MT.assign(m,m+n);}
extern "C" void malha(int q,const float*v,const int*m,int n){Mesh&M=q==0?E:q==1?G:D;M.v.assign(v,v+n*24);M.m.assign(m,m+n);RTCScene&s=q==0?sE:q==1?sG:sD;if(s)rtcReleaseScene(s);s=faz(M,q==2);if(q==2)dn=n>0;}
static inline void bil(const Tex&t,int l,float u,float v,float*o){l=min(l,(int)t.m.size()-1);int w=t.w>>l,h=t.h>>l;const uint8_t*q=t.m[l].data();u=(u-floorf(u))*w-.5f;v=(v-floorf(v))*h-.5f;int x=floorf(u),y=floorf(v);float a=u-x,b=v-y;int x1=(x+1)%w,y1=(y+1)%h;x=(x+w)%w;y=(y+h)%h;int n=t.n;const uint8_t*p0=q+(y*w+x)*n,*p1=q+(y*w+x1)*n,*p2=q+(y1*w+x)*n,*p3=q+(y1*w+x1)*n;float A_=(1-a)*(1-b),B_=a*(1-b),C_=(1-a)*b,D_=a*b;for(int k=0;k<n;k++)o[k]=p0[k]*A_+p1[k]*B_+p2[k]*C_+p3[k]*D_;}
static inline void le(int i,float u,float v,float lod,float*o){const Tex&t=TX[i];lod=max(0.f,lod);int l=lod;float f=lod-l,a[4],b[4];bil(t,l,u,v,a);if(f<.02f){for(int k=0;k<t.n;k++)o[k]=a[k];return;}bil(t,l+1,u,v,b);for(int k=0;k<t.n;k++)o[k]=a[k]+(b[k]-a[k])*f;}
static inline V lin(const float*c){auto g=[](float x){int i=x;float f=x-i;return LG[i]+(LG[min(255,i+1)]-LG[i])*f;};return V(g(c[0]),g(c[1]),g(c[2]));}
struct H{float t;const Mesh*M;int i;float u,v;V ng;};
static inline bool tra(RTCScene s,V o,V d,float tn,float&tf,int&pr,float&u,float&v,V&ng){RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.mask=-1;r.ray.flags=0;r.ray.time=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(s,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;tf=r.ray.tfar;pr=r.hit.primID;u=r.hit.u;v=r.hit.v;ng=V(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z);return true;}
static inline bool acha(V o,V d,float tn,float tf,H&h){h.t=tf;h.M=0;if(tra(sE,o,d,tn,h.t,h.i,h.u,h.v,h.ng))h.M=&E;if(dn&&tra(sD,o,d,tn,h.t,h.i,h.u,h.v,h.ng))h.M=&D;if(!h.M)return false;h.ng=nor(h.ng);if(dot(h.ng,d)>0)h.ng=h.ng*-1;return true;}
// silhueta do personagem: plano paralelo à tela na profundidade cz
static inline bool carta(V o,V d,float tn,float tf,float*c,float&t){if(!cardon)return false;V fw(P.R[6],P.R[7],P.R[8]);float dz=dot(d,fw);if(fabsf(dz)<1e-4f)return false;V q=o-V(P.o[0],P.o[1],P.o[2]);t=(P.cz-dot(q,fw))/dz;if(t<tn||t>tf)return false;q=q+d*t;float x=dot(q,V(P.R[0],P.R[1],P.R[2]))*P.f/P.cz+540,y=-dot(q,V(P.R[3],P.R[4],P.R[5]))*P.f/P.cz+960;int i=x*.5f,j=y*.5f;if(i<0||j<0||i>=540||j>=960)return false;const uint8_t*p=CARD+(j*540+i)*4;if(p[3]<128)return false;c[0]=p[2];c[1]=p[1];c[2]=p[0];return true;}
static inline float occ1(RTCScene s,V o,V d,float tn,float tf){RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=tn;r.tfar=tf;r.mask=-1;r.flags=0;r.time=0;rtcOccluded1(s,&r);return r.tfar<0;}
static inline float livre(V o,V d,float tf){if(occ1(sE,o,d,.002f,tf))return 0;float c[4],t;if(carta(o,d,.03f,tf,c,t))return 0;if(dn&&occ1(sD,o,d,.002f,tf))return 0;return 1;}
struct S{V p,n,ng,c,e;float ru,me,re;int tipo;};
static void ceu(V d,V&c){float y=cl(d.y*1.6f+.25f);c=mix(V(.030f,.052f,.095f),V(.008f,.014f,.034f),y)*(1+9*P.raio);float n=vn(d.x*7+P.T*.1f,d.y*11)*.6f+vn(d.x*17,d.y*23)*.4f;c=c*(.55f+.9f*n);
 // galhos secos lá fora
 float b=0;for(int i=0;i<5;i++){float x0=-.42f+i*.21f,w=.012f*(1-d.y*.8f);float x=d.x-x0-.05f*sinf(d.y*9+i*2.1f+.10f*sinf(P.T*1.7f+i))-.12f*(i-2)*d.y;b=max(b,1-ss(w*.6f,w,fabsf(x)));float x2=fabsf(fmodf(d.x*6+d.y*(i%2?5.f:-6.f)+i*.37f+40,1.f)-.5f);b=max(b,(1-ss(.012f,.03f,x2))*ss(.16f,.02f,fabsf(x)));}c=c*(1-.86f*b);}
static void sup(const H&h,V o,V d,float px,S&s){int i=h.i;const float*v=&h.M->v[i*24];const Mat&m=MT[h.M->m[i]];float w=1-h.u-h.v;s.p=o+d*h.t;V n0(v[3],v[4],v[5]),n1(v[11],v[12],v[13]),n2(v[19],v[20],v[21]);V n=nor(n0*w+n1*h.u+n2*h.v);if(dot(n,h.ng)<0)n=n*-1;s.ng=h.ng;s.n=n;float tu=v[6]*w+v[14]*h.u+v[22]*h.v,tv=v[7]*w+v[15]*h.u+v[23]*h.v;s.tipo=m.tipo;s.c=V(m.c[0],m.c[1],m.c[2]);s.ru=m.ru;s.me=m.me;s.re=m.re;s.e=V(0);
 V a(v[8]-v[0],v[9]-v[1],v[10]-v[2]),b(v[16]-v[0],v[17]-v[1],v[18]-v[2]);float u1=v[14]-v[6],v1=v[15]-v[7],u2=v[22]-v[6],v2=v[23]-v[7],de=u1*v2-u2*v1;float ar=len(cross(a,b))+1e-12f;float dens=sqrtf(fabsf(de)/ar);float co=max(.12f,fabsf(dot(h.ng,d)));float fp=h.t*px/sqrtf(co)*dens;float q[4];
 if(m.d>=0){le(m.d,tu,tv,log2f(fp*TX[m.d].w+1e-6f)-.35f,q);s.c=s.c*lin(q);}
 if(m.r>=0){le(m.r,tu,tv,log2f(fp*TX[m.r].w+1e-6f),q);s.ru=cl(q[1]/255*m.ru,.05f,1);if(m.me>0)s.me=q[2]/255*m.me;float ao=q[0]/255;if(m.me>0)s.c=s.c*(.35f+.65f*ao);}
 if(m.n>=0&&fabsf(de)>1e-12f){le(m.n,tu,tv,log2f(fp*TX[m.n].w+1e-6f),q);float nx=(q[0]/127.5f-1)*m.nf,ny=(q[1]/127.5f-1)*m.nf;V T=nor((a*v2-b*v1)*(de>0?1.f:-1.f));T=nor(T-n*dot(T,n));V B=nor((b*u1-a*u2)*(de>0?1.f:-1.f));B=nor(B-n*dot(B,n)-T*dot(B,T));s.n=nor(n+T*nx-B*ny);if(dot(s.n,d)>-.02f)s.n=nor(s.n-d*(dot(s.n,d)+.02f));}
 if(m.em>0)s.e=s.c*m.em;if(m.tipo==5){ceu(nor(s.p-V(0,1.3f,3)),s.e);s.c=V(0);}}
static inline V atl(const Luz&l,V p,V&L,float&D){if(l.dir){L=V(l.p[0],l.p[1],l.p[2]);D=30;return V(l.c[0],l.c[1],l.c[2]);}L=V(l.p[0],l.p[1],l.p[2])-p;D=len(L);L=L*(1/D);return V(l.c[0],l.c[1],l.c[2])*(1/(D*D+.02f));}
static V simples(const S&s){V c=s.e;if(s.tipo==2||s.tipo==5)return c;for(int i=0;i<P.nl;i++){V L;float D;V k=atl(P.l[i],s.p,L,D);float nl=dot(s.n,L);if(nl<=0||max(k.x,max(k.y,k.z))*nl<.002f)continue;if(livre(s.p+s.ng*.004f,L,D-.06f)>0)c=c+s.c*k*nl;}return c+s.c*V(P.amb[0],P.amb[1],P.amb[2]);}
static V olha(V o,V d,float tf){H h;V c(0);float q[4],t;bool a=acha(o,d,.004f,tf,h);if(carta(o,d,.05f,a?h.t:tf,q,t))return lin(q)*.8f;if(!a){ceu(d,c);return c;}S s;sup(h,o,d,.004f,s);return simples(s);}
static inline float ggx(float nh,float r){float a=r*r;a*=a;float d=nh*nh*(a-1)+1;return a/(3.14159f*d*d+1e-7f);}
static inline V hemi(V n,float a,float b){float r=sqrtf(a),f=6.28318f*b;V t=fabsf(n.y)<.9f?V(0,1,0):V(1,0,0);V x=nor(cross(t,n)),y=cross(n,x);return nor(x*(r*cosf(f))+y*(r*sinf(f))+n*sqrtf(max(0.f,1-a)));}
static const int NC=10;struct Hp{V p,n;float t;};struct Hv{float c[NC];};
static vector<S> GB;static vector<float> GT,GV;static vector<V> GR;static vector<Hp> h0,h1;static vector<Hv> a0,a1,a2_;static vector<float> tH;static vector<V> cor,cH;static vector<uint8_t> mk;
static inline bool proj(const Par&q,V p,int W,int H,float&x,float&y,float&z){V d=p-V(q.o[0],q.o[1],q.o[2]);z=dot(d,V(q.R[6],q.R[7],q.R[8]));if(z<.05f)return false;float s=W/1080.f;x=(dot(d,V(q.R[0],q.R[1],q.R[2]))*q.f/z+540)*s;y=(-dot(d,V(q.R[3],q.R[4],q.R[5]))*q.f/z+960)*s;return x>=0&&y>=0&&x<W&&y<H;}
extern "C" void quadro(float*O,float*Z,const Par*pp,const uint8_t*card){P=*pp;CARD=card;cardon=card!=0;int W=P.W,Hh=P.H,w=W/2,h=Hh/2,N=W*Hh;bool nv=(int)GT.size()!=N;if(nv){GB.resize(N);GT.resize(N);GR.resize(N);GV.resize(N);h0.resize(w*h);h1.resize(w*h);a0.resize(w*h);a1.resize(w*h);a2_.resize(w*h);tH.assign(w*h,0);cor.resize(N);cH.resize(N);mk.resize(N);}bool ze=nv||P.zera;
 float k0=1080.f/W;V co(P.o[0],P.o[1],P.o[2]);float jx=fmodf(P.k*.7548777f,1.f),jy=fmodf(P.k*.5698403f,1.f);float px=k0/P.f;
 auto raio=[&](float x,float y,float&dz){float X=(x*k0-540)/P.f,Y=(y*k0-960)/P.f;V d(P.R[0]*X-P.R[3]*Y+P.R[6],P.R[1]*X-P.R[4]*Y+P.R[7],P.R[2]*X-P.R[5]*Y+P.R[8]);dz=1/len(d);return d*dz;};
 par(Hh,[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){int i=y*W+x;float dz;V d=raio(x+jx,y+jy,dz);H q;S&s=GB[i];GR[i]=d;GV[i]=dz;if(acha(co,d,.02f,60,q)){GT[i]=q.t;sup(q,co,d,px,s);mk[i]=1;}else{GT[i]=60;s.p=co+d*60;s.n=s.ng=d*-1;s.c=V(0);s.tipo=5;s.ru=1;s.me=0;s.re=0;ceu(d,s.e);mk[i]=0;}}});
 // meia resolução: visibilidade de cada luz, luz rebatida e reflexo borrado
 int fx=P.k&1,fy=(P.k>>1)&1;
 par(h,[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<w;x++){int j=y*w+x,i=(y*2+fy)*W+x*2+fx;const S&s=GB[i];Hp&u=h1[j];u.p=s.p;u.n=s.ng;u.t=GT[i];Hv&a=a1[j];for(int k=0;k<NC;k++)a.c[k]=0;if(!mk[i]||s.tipo==2||s.tipo==5){tH[j]=0;continue;}
   float r1=fmodf(hsh(x,y,1)+P.k*.61803f,1.f),r2=fmodf(hsh(x,y,2)+P.k*.75488f,1.f),r3=fmodf(hsh(x,y,3)+P.k*.56984f,1.f);V o=s.p+s.ng*(.003f+GT[i]*.0004f);
   for(int k=0;k<P.nl;k++){const Luz&l=P.l[k];V L;float D;if(l.dir){L=nor(V(l.p[0],l.p[1],l.p[2])+V(r1-.5f,r2-.5f,r3-.5f)*l.r);D=30;}else{V q=V(l.p[0],l.p[1],l.p[2])+V(r1-.5f,r2-.5f,r3-.5f)*(2*l.r);L=q-o;D=len(L);L=L*(1/D);}if(dot(s.ng,L)<=(s.tipo==4?-.25f:0))continue;V K;V L2;float D2;K=atl(l,s.p,L2,D2);if(max(K.x,max(K.y,K.z))<.0015f)continue;a.c[k]=livre(o,L,D-(l.dir?0:.07f));}
   {V d=hemi(s.ng,r1,fmodf(r2+.37f,1.f));V c=olha(o,d,9);float m=max(c.x,max(c.y,c.z));if(m>2.2f)c=c*(2.2f/m);a.c[4]=c.x;a.c[5]=c.y;a.c[6]=c.z;}
   if(s.re>0&&s.ru<.62f){V d=GR[i];V r=d-s.n*(2*dot(d,s.n));V t=hemi(s.n,r3,r2);r=nor(r+(t-s.n*dot(t,s.n))*(s.ru*s.ru*.9f));if(dot(r,s.ng)<.02f)r=nor(r+s.ng*(.03f-dot(r,s.ng)));V c=olha(o,r,14);float m=max(c.x,max(c.y,c.z));if(m>3.f)c=c*(3.f/m);a.c[7]=c.x;a.c[8]=c.y;a.c[9]=c.z;}
 }});
 // acúmulo no tempo
 static vector<float> tN;tN.assign(w*h,1.f);
 par(h,[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<w;x++){int j=y*w+x;const Hp&u=h1[j];Hv&a=a1[j];a2_[j]=a;if(ze)continue;float X,Y,Z_;if(!proj(A,u.p,w,h,X,Y,Z_))continue;X-=.5f;Y-=.5f;int xi=floorf(X),yi=floorf(Y);float fa=X-xi,fb=Y-yi,sw=0,tt=0;float c[NC]={0};for(int k=0;k<4;k++){int xx=xi+(k&1),yy=yi+(k>>1);if(xx<0||yy<0||xx>=w||yy>=h)continue;int q=yy*w+xx;const Hp&v=h0[q];if(dot(v.n,u.n)<.8f||fabsf(dot(v.p-u.p,u.n))>.012f+.006f*u.t)continue;float g=((k&1)?fa:1-fa)*((k>>1)?fb:1-fb)+1e-4f;sw+=g;tt+=tH[q]*g;for(int m=0;m<NC;m++)c[m]+=a0[q].c[m]*g;}if(sw<.05f)continue;tt=min(tt/sw+1,20.f);tN[j]=tt;float al=max(1/tt,.05f),av=max(1/tt,.16f);for(int m=0;m<NC;m++){float g=(m<4||m>6)?av:al;a2_[j].c[m]=c[m]/sw*(1-g)+a.c[m]*g;}}});
 tH=tN;a0=a2_;h0=h1;
 // filtro guiado por profundidade e direção
 for(int ps=0;ps<4;ps++){int st=1<<ps;auto&I=ps%2?a1:a2_;auto&J=ps%2?a2_:a1;par(h,[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<w;x++){int j=y*w+x;const Hp&u=h1[j];float sw=1;Hv s=I[j];float ex=tN[j]<6?1.f:(ps==3?.25f:1.f);for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){if(!a&&!b)continue;int xx=x+a*st,yy=y+b*st;if(xx<0||yy<0||xx>=w||yy>=h)continue;int q=yy*w+xx;const Hp&v=h1[q];float g=dot(v.n,u.n);if(g<.86f)continue;float dp=fabsf(dot(v.p-u.p,u.n));g=(a&&b?.35f:.6f)*ex*max(0.f,1-dp/(.01f+.004f*u.t*st));if(g<=0)continue;sw+=g;for(int m=0;m<NC;m++)s.c[m]+=I[q].c[m]*g;}for(int m=0;m<NC;m++)J[j].c[m]=s.c[m]/sw;}});}
 auto&F=a2_;
 // sombreamento final em resolução cheia
 V am(P.amb[0],P.amb[1],P.amb[2]);
 par(Hh,[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){int i=y*W+x;const S&s=GB[i];V d=GR[i],c=s.e;if(mk[i]&&s.tipo!=2&&s.tipo!=5){float X=(x-fx)*.5f,Y=(y-fy)*.5f;int xi=floorf(X),yi=floorf(Y);float fa=X-xi,fb=Y-yi;Hv v;memset(&v,0,sizeof v);float sw=0;for(int k=0;k<4;k++){int xx=min(w-1,max(0,xi+(k&1))),yy=min(h-1,max(0,yi+(k>>1)));int q=yy*w+xx;const Hp&u=h1[q];float g=(((k&1)?fa:1-fa)*((k>>1)?fb:1-fb)+.02f)*(max(0.f,dot(u.n,s.ng)-.6f)+1e-3f)/(1+fabsf(dot(u.p-s.p,s.ng))*90/(.3f+GT[i]*.3f));sw+=g;for(int m=0;m<NC;m++)v.c[m]+=F[q].c[m]*g;}for(int m=0;m<NC;m++)v.c[m]/=sw;
    V f0=mix(V(.04f),s.c,s.me);V df=s.c*(1-s.me);float nv=max(.02f,-dot(s.n,d));V gi(v.c[4],v.c[5],v.c[6]);c=c+df*(gi+am);
    for(int k=0;k<P.nl;k++){const Luz&l=P.l[k];if(v.c[k]<.004f&&s.tipo!=4)continue;V L;float D;V K=atl(l,s.p,L,D);float nl=dot(s.n,L);if(s.tipo==4){float wr=cl((nl+.35f)/1.35f);V sc(wr*wr*1.f,cl(nl*.92f+.10f)*.9f+wr*.05f,cl(nl));c=c+df*K*sc*(v.c[k]);}else if(s.tipo==3)c=c+df*K*((max(0.f,nl)+.0f)*v.c[k]);else if(nl>0)c=c+df*K*(nl*v.c[k]);if(nl>0){V hh=nor(L-d);float ru=cl(s.ru+(l.dir?0:l.r/D*.6f),.07f,1);float a=ru*ru,G1=1/(4*max(.08f,(nl*(1-a*.5f)+a*.5f)*(nv*(1-a*.5f)+a*.5f)));float fr=powf(1-max(0.f,dot(hh,L)),5);c=c+(f0+(V(1)-f0)*fr)*K*min(24.f,ggx(max(0.f,dot(s.n,hh)),ru)*G1*nl)*v.c[k];}}
    if(s.re>0){float fr=powf(1-nv,5);V Fk=f0+(V(max(1-s.ru,.04f))-f0)*fr;Fk=V(max(Fk.x,f0.x),max(Fk.y,f0.y),max(Fk.z,f0.z));V r(v.c[7],v.c[8],v.c[9]);if(s.ru>=.55f)r=r*(1-ss(.55f,.62f,s.ru))+gi*ss(.55f,.62f,s.ru);c=c+r*Fk*s.re;}else c=c+gi*f0*.6f;}
   // vidro na frente
   {float tf=GT[i];int pr;float u,vv;V ng;if(sG&&tra(sG,co,d,.02f,tf,pr,u,vv,ng)){const Mat&m=MT[G.m[pr]];const float*q=&G.v[pr*24];ng=nor(ng);if(dot(ng,d)>0)ng=ng*-1;V p=co+d*tf;float ww=1-u-vv,tu=q[6]*ww+q[14]*u+q[22]*vv,tv=q[7]*ww+q[15]*u+q[23]*vv;float po=0;V n=ng;if(m.ru>.5f){ // janela com chuva
      float g=0;for(int k=0;k<3;k++){float e=26+k*17;float cx=floorf(tu*e),vx=tu*e-cx-.5f;float sp=.35f+.8f*hsh(cx,k,5);float yy=tv*4+P.T*sp+hsh(cx,k,9)*9;float ry=yy-floorf(yy);float wv=.18f*sinf(tv*30+cx);float dx=vx-wv;float dr=(1-ss(.0f,.20f,len(V(dx,(ry-.12f)*2.6f,0))))+.28f*(1-ss(.04f,.13f,fabsf(dx)))*ss(1.f,.12f,ry)*(ry>.12f);g+=dr*(hsh(cx,floorf(yy),k)>.35f);n=n+V(dx*dr*2.2f,(ry-.12f)*dr*2,0);}c=c*(1-.35f*cl(g))+V(.10f,.16f,.26f)*(cl(g)*(.35f+7*P.raio));n=nor(n);po=.02f;}
      else{po=vn(p.y*70,p.z*70)*.4f+.6f*vn(p.y*9,p.z*13+4);}
      V r=d-n*(2*dot(d,n));V o=p+ng*.004f;V R=olha(o,r,14);float fr=.05f+.95f*powf(1-max(0.f,-dot(ng,d)),5);c=c*(1-fr)+R*fr*m.re;for(int k=0;k<P.nl;k++){V L;float D;V K=atl(P.l[k],p,L,D);V hh=nor(L-d);float nl=dot(n,L);if(nl<=0)continue;float g=ggx(max(0.f,dot(n,hh)),.10f+.05f*po);if(g>.05f&&livre(o,L,D-.07f)>0)c=c+K*min(g*fr*nl*.5f,14.f)*m.re;c=c+K*(po*.010f*nl);}}}
   cor[i]=c;}});
 // névoa e feixe de luz (1/4)
 {int a=W/4,b=Hh/4;static vector<V> f0,f1;f0.assign(a*b,V(0));if(P.fog>0){par(b,[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<a;x++){int i=(y*4+2)*W+x*4+2;V d=GR[i];float tm=min(GT[i],14.f);if(!mk[i]){if(d.z>0&&co.z>0)tm=min(tm,(9.f-co.z)/d.z);if(d.x<0&&co.z<0)tm=min(tm,(-2.8f-co.x)/d.x);}const int N_=14;float j=fmodf(hsh(x,y,4)+P.k*.618f,1.f);V s(0);for(int k=0;k<N_;k++){float t=tm*(k+j)/N_;V p=co+d*t;float de=P.fog*(.55f+.9f*vn(p.x*1.7f+P.T*.12f,p.y*1.6f+p.z*1.3f-P.T*.07f));for(int l=0;l<P.nl;l++){V L;float D;V K=atl(P.l[l],p,L,D);if(!P.l[l].dir)K=K*((D*D+.02f)/(D*D+.14f));if(max(K.x,max(K.y,K.z))*de<.0008f)continue;if(livre(p,L,D-.07f)>0)s=s+K*(de*tm/N_*(P.l[l].dir?P.vol:1.f));}}f0[y*a+x]=s;}});
   f1=f0;for(int ps=0;ps<3;ps++){int st=1<<ps;auto&I=ps%2?f1:f0;auto&J=ps%2?f0:f1;par(b,[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<a;x++){V s=I[y*a+x];float sw=1;float t0=GT[(y*4+2)*W+x*4+2];for(int q=-1;q<2;q++)for(int r=-1;r<2;r++){int xx=x+r*st,yy=y+q*st;if((!q&&!r)||xx<0||yy<0||xx>=a||yy>=b)continue;float g=1/(1+fabsf(GT[(yy*4+2)*W+xx*4+2]-t0)*1.5f);s=s+I[yy*a+xx]*g;sw+=g;}J[y*a+x]=s*(1/sw);}});}
   auto&I=f1;par(Hh,[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){float X=cl((x-1.5f)*.25f,0,a-1.001f),Y=cl((y-1.5f)*.25f,0,b-1.001f);int xi=X,yi=Y;float u=X-xi,v=Y-yi;V s=(I[yi*a+xi]*(1-u)+I[yi*a+xi+1]*u)*(1-v)+(I[(yi+1)*a+xi]*(1-u)+I[(yi+1)*a+xi+1]*u)*v;int i=y*W+x;cor[i]=cor[i]*expf(-P.fog*.55f*min(GT[i],14.f))+s;}});}}
 // antisserrilhado no tempo
 static vector<V> sai;sai.resize(N);
 par(Hh,[&](int y0,int y1){auto tm=[](V c){return c*(1/(1+max(c.x,max(c.y,c.z))));};auto it=[](V c){return c*(1/max(.02f,1-max(c.x,max(c.y,c.z))));};for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){int i=y*W+x;V c=tm(cor[i]);if(ze){sai[i]=c;continue;}V m1(0),m2(0);float mt=1e9;int bi=i;for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int xx=min(W-1,max(0,x+a)),yy=min(Hh-1,max(0,y+b));int j=yy*W+xx;V q=tm(cor[j]);m1=m1+q;m2=m2+q*q;if(GT[j]<mt){mt=GT[j];bi=j;}}m1=m1*(1/9.f);m2=m2*(1/9.f);V sd(sqrtf(max(0.f,m2.x-m1.x*m1.x)),sqrtf(max(0.f,m2.y-m1.y*m1.y)),sqrtf(max(0.f,m2.z-m1.z*m1.z)));
   float X,Y,Zz;V pw=co+raio(x+.5f,y+.5f,Zz)*GT[bi];if(!proj(A,pw,W,Hh,X,Y,Zz)){sai[i]=c;continue;}X-=.5f;Y-=.5f;int xi=floorf(X),yi=floorf(Y);float fa=X-xi,fb=Y-yi;auto cr=[](float t,float*o){o[0]=t*(-.5f+t*(1-.5f*t));o[1]=1+t*t*(-2.5f+1.5f*t);o[2]=t*(.5f+t*(2-1.5f*t));o[3]=t*t*(-.5f+.5f*t);};float wx[4],wy[4];cr(fa,wx);cr(fb,wy);V hi(0);for(int b=0;b<4;b++){int yy=min(Hh-1,max(0,yi-1+b));for(int a=0;a<4;a++){int xx=min(W-1,max(0,xi-1+a));hi=hi+cH[yy*W+xx]*(wx[a]*wy[b]);}}
   float g=1.35f;auto cp=[&](float h,float m,float s){return cl(h,m-g*s-.002f,m+g*s+.002f);};hi=V(max(0.f,cp(hi.x,m1.x,sd.x)),max(0.f,cp(hi.y,m1.y,sd.y)),max(0.f,cp(hi.z,m1.z,sd.z)));float mv=len(V(X+.5f-x-.5f,Y+.5f-y-.5f,0));float al=.10f+.10f*cl(mv/40);sai[i]=mix(hi,c,al);}
  for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){int i=y*W+x;V c=it(sai[i]);O[i*3]=c.z;O[i*3+1]=c.y;O[i*3+2]=c.x;Z[i]=GT[i]*GV[i]*1000;}});
 cH=sai;A=P;}
