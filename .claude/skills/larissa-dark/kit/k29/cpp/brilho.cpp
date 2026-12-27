// brilho.cpp - luz volumétrica pela persiana, luar recortado nas superfícies, halo largo e desfoque real de câmera
#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cstring>
using namespace std; typedef uint8_t u8;
static inline float cl(float x,float a=0.f,float b=1.f){return x<a?a:(x>b?b:x);}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static float hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65535.f;}
static float no(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;
 for(int u=0;u<2;u++)for(int v=0;v<2;v++)for(int w=0;w<2;w++)r+=(u?a:1-a)*(v?b:1-b)*(w?c:1-c)*hs(i+u,j+v,k+w);return r;}
struct Cam{float o[3],R[9],f;};
struct Jan{float x0,x1,y0,y1,z,d[3],per,cor[3],vol,sup,T;};
// quanto da janela o ponto P enxerga na direção da lua (persiana com borda macia que abre com a distância)
static inline float jan(const Jan&J,const float*P){float t=(P[2]-J.z)/J.d[2];if(t<0)return 0;float x=P[0]-J.d[0]*t,y=P[1]-J.d[1]*t,e=14+t*.022f;
 float a=ss(J.x0-e,J.x0+e,x)*(1-ss(J.x1-e,J.x1+e,x))*ss(J.y0-e,J.y0+e,y)*(1-ss(J.y1-e,J.y1+e,y));if(a<=0)return 0;
 float mx=(J.x0+J.x1)*.5f;a*=1-.8f*(1-ss(12,12+e,fabsf(x-mx)));float u=(y-J.y0)/J.per;u-=floorf(u);float s=e/J.per*.7f;float l=ss(.10f,.10f+.12f+s,u)*(1-ss(.72f-s,.72f+.12f,u));float mist=cl(s*1.5f);return a*(l*(1-mist)+.6f*mist);}
static inline void mundo(const Cam&C,float X,float Y,float Z,float*P){for(int i=0;i<3;i++)P[i]=C.o[i]+C.R[i]*X+C.R[3+i]*Y+C.R[6+i]*Z;}
static void bor(vector<float>&a,int w,int h,int r){vector<float>b(a.size());float k=1.f/(2*r+1);
 for(int p=0;p<2;p++){for(int y=0;y<h;y++)for(int c=0;c<3;c++){float s=0;for(int i=-r;i<=r;i++)s+=a[(y*w+min(w-1,max(0,i)))*3+c];for(int x=0;x<w;x++){b[(y*w+x)*3+c]=s*k;s+=a[(y*w+min(w-1,x+r+1))*3+c]-a[(y*w+max(0,x-r))*3+c];}}
  for(int x=0;x<w;x++)for(int c=0;c<3;c++){float s=0;for(int i=-r;i<=r;i++)s+=b[(min(h-1,max(0,i))*w+x)*3+c];for(int y=0;y<h;y++){a[(y*w+x)*3+c]=s*k;s+=b[(min(h-1,y+r+1)*w+x)*3+c]-b[(max(0,y-r)*w+x)*3+c];}}}}
extern "C" void luz(u8*I,int W,int H,const float*D,int dw,int dh,const Cam*C,const Jan*J,float halo){
 int w=W/4,h=H/4;vector<float>V(w*h*3),S(w*h);float ex=1080.f/w;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float px=((x+.5f)*ex-540)/C->f,py=((y+.5f)*ex-960)/C->f,z=D[min(dh-1,y*dh/h)*dw+min(dw-1,x*dw/w)],P[3];
  if(J->sup>0||J->vol>0){mundo(*C,px*z,py*z,z,P);P[2]-=6;S[y*w+x]=z<8000?jan(*J,P):0;
   float zz=min(z,4200.f),a=0;const int N=40;float j=hs(x,y,7);for(int i=0;i<N;i++){float q=(i+j)/N*zz;mundo(*C,px*q,py*q,q,P);float v=jan(*J,P);if(v>0)a+=v*(.35f+1.3f*no(P[0]*.0042f+J->T*.10f,P[1]*.0042f-J->T*.06f,P[2]*.0042f))*exp(-q*.00012f);}
   a*=zz/N*.00042f*J->vol;for(int c=0;c<3;c++)V[(y*w+x)*3+c]=a*J->cor[c]*255;}}
 // halo: brilho das partes claras espalhado em três larguras
 vector<float>B(w*h*3);for(int y=0;y<h;y++)for(int x=0;x<w;x++){float s[3]={0,0,0};for(int j=0;j<4;j++)for(int i=0;i<4;i++){u8*p=I+((y*4+j)*W+x*4+i)*3;for(int c=0;c<3;c++)s[c]+=p[c];}
  float m=max(s[0],max(s[1],s[2]))/16;float k=ss(120,235,m)/16;for(int c=0;c<3;c++)B[(y*w+x)*3+c]=s[c]*k;}
 int f=max(1,w/270);bor(V,w,h,2*f);vector<float>B2=B;bor(B,w,h,5*f);bor(B2,w,h,26*f);for(size_t i=0;i<V.size();i++)V[i]+=halo*(B[i]*.26f+B2[i]*.50f);
 for(int y=0;y<H;y++){float v=min(h-1.001f,max(0.f,(y+.5f)/4-.5f));int j=v;float b=v-j;for(int x=0;x<W;x++){float u=min(w-1.001f,max(0.f,(x+.5f)/4-.5f));int i=u;float a=u-i;int k=j*w+i;float k0=(1-a)*(1-b),k1=a*(1-b),k2=(1-a)*b,k3=a*b;
   float s=J->sup*(S[k]*k0+S[k+1]*k1+S[k+w]*k2+S[k+w+1]*k3);u8*p=I+(y*W+x)*3;for(int c=0;c<3;c++){float q=V[k*3+c]*k0+V[k*3+3+c]*k1+V[(k+w)*3+c]*k2+V[(k+w)*3+3+c]*k3;float o=p[c];o=o*(1+s*J->cor[c]*1.9f)+s*J->cor[c]*10;o=255-(255-min(o,255.f))*(1-cl(q/255));p[c]=(u8)(o+.5f);}}}
}
// desfoque de câmera: cada ponto anda conforme a profundidade dele
extern "C" void move(u8*I,int W,int H,const float*D,int dw,int dh,const Cam*C,const Cam*A,float ob){
 vector<u8>O(I,I+(size_t)W*H*3);float e=1080.f/W;int gw=W/4+2,gh=H/4+2;vector<float>G(gw*gh*2);float mx=0;
 for(int y=0;y<gh;y++)for(int x=0;x<gw;x++){float X=x*4.f*e,Y=y*4.f*e,z=D[min(dh-1,(int)(Y*dh/1920))*dw+min(dw-1,(int)(X*dw/1080))],P[3];mundo(*C,(X-540)/C->f*z,(Y-960)/C->f*z,z,P);float d[3]={P[0]-A->o[0],P[1]-A->o[1],P[2]-A->o[2]};
  float x1=A->R[0]*d[0]+A->R[1]*d[1]+A->R[2]*d[2],y1=A->R[3]*d[0]+A->R[4]*d[1]+A->R[5]*d[2],z1=A->R[6]*d[0]+A->R[7]*d[1]+A->R[8]*d[2],vx=0,vy=0;if(z1>30){vx=(X-(540+A->f*x1/z1))/e*ob;vy=(Y-(960+A->f*y1/z1))/e*ob;}
  float l=sqrtf(vx*vx+vy*vy),L=W*.09f;if(l>L){vx*=L/l;vy*=L/l;l=L;}mx=max(mx,l);G[(y*gw+x)*2]=vx;G[(y*gw+x)*2+1]=vy;}
 if(mx<1.2f)return;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float a=(x&3)/4.f,b=(y&3)/4.f;const float*g=&G[((y>>2)*gw+(x>>2))*2],*h=g+gw*2;float vx=(g[0]*(1-a)+g[2]*a)*(1-b)+(h[0]*(1-a)+h[2]*a)*b,vy=(g[1]*(1-a)+g[3]*a)*(1-b)+(h[1]*(1-a)+h[3]*a)*b;float l=fabsf(vx)+fabsf(vy);if(l<1.2f)continue;
  int n=min(15,3+(int)(l*.5f));int s0=0,s1=0,s2=0;float j=hs(x,y,3)-.5f;for(int i=0;i<n;i++){float t=(i+.5f+j*.8f)/n-.5f;int u=min(W-1,max(0,(int)(x+vx*t+.5f))),v=min(H-1,max(0,(int)(y+vy*t+.5f)));const u8*p=&O[((size_t)v*W+u)*3];s0+=p[0];s1+=p[1];s2+=p[2];}
  u8*p=I+((size_t)y*W+x)*3;p[0]=s0/n;p[1]=s1/n;p[2]=s2/n;}
}
