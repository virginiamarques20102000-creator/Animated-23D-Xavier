"""pinta.py — pele dos planetas, pintada por código (equiretangular 2048x1024)"""
import numpy as np,cv2,sys
H,W=1024,2048;v=(np.arange(H)+.5)/H*np.pi;u=np.arange(W)/W*2*np.pi;U,V=np.meshgrid(u,v);X,Y,Z=np.sin(V)*np.cos(U),np.cos(V),np.sin(V)*np.sin(U);F=np.float32
g=np.random.default_rng(4);P=g.permutation(4096)
def vn(x,y,z):
    i,j,k=np.floor(x).astype(int),np.floor(y).astype(int),np.floor(z).astype(int);a,b,c=x-i,y-j,z-k;s=lambda t:t*t*(3-2*t);a,b,c=s(a),s(b),s(c);h=lambda i,j,k:P[(P[(P[i%4096]+j)%4096]+k)%4096]/4095.
    return ((h(i,j,k)*(1-a)+h(i+1,j,k)*a)*(1-b)+(h(i,j+1,k)*(1-a)+h(i+1,j+1,k)*a)*b)*(1-c)+((h(i,j,k+1)*(1-a)+h(i+1,j,k+1)*a)*(1-b)+(h(i,j+1,k+1)*(1-a)+h(i+1,j+1,k+1)*a)*b)*c
def fb(f,o=5,sx=1.,sy=1.,d=0.):
    r=0;a=.5;t=0
    for i in range(o): r=r+a*vn(X*f*sx+d+50,Y*f*sy+d+70,Z*f*sx+d+90);t+=a;a*=.5;f*=2.03
    return r/t
def ramp(t,C):
    C=np.array(C,float);t=np.clip(t,0,1)*(len(C)-1);i=np.minimum(t.astype(int),len(C)-2);f=(t-i)[...,None];return C[i]*(1-f)+C[i+1]*f
def grava(n,I,alt): 
    cv2.imwrite(f'k90/t/{n}.jpg',np.clip(I[...,::-1]*255,0,255).astype(np.uint8),[1,95]);h=cv2.GaussianBlur(alt.astype(F),(0,0),1.5);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*90;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*90;q=1/np.sqrt(dx*dx+dy*dy+1);cv2.imwrite(f'k90/t/{n}_n.jpg',np.clip(np.stack([q,dy*q,-dx*q],-1)*127.5+127.5,0,255).astype(np.uint8),[1,95])
def faixas(f,seed,C,tur=.35,nb=7.):
    w=fb(3.,5,1.,2.,seed);w2=fb(9.,4,.7,2.5,seed+9);t=.5+.5*np.sin((Y+tur*(w-.5)*.45+.05*(w2-.5))*nb*np.pi);t=.72*t+.28*fb(5.,5,.35,7.,seed+3);return ramp(t,C),t,w2
I,t,w=faixas(3,1.,[(.48,.24,.13),(.74,.44,.25),(.93,.74,.52),(.97,.88,.72),(.83,.56,.34)],.42,6.)
m=np.exp(-(((U-4.4)/.34)**2+((V-1.95)/.15)**2)*1.3);a=np.arctan2(V-1.95,(U-4.4)*.5);sw=.5+.5*np.sin(np.hypot((U-4.4)/.34,(V-1.95)/.15)*9+a*2);I=I*(1-m[...,None])+m[...,None]*ramp(sw*.6+.2*w,[(.55,.14,.07),(.80,.30,.16),(.92,.55,.36)]);grava('jupiter',I*(.86+.28*w)[...,None],t*.3+w*.5)
I,t,w=faixas(3,7.,[(.72,.55,.32),(.88,.74,.50),(.96,.87,.66),(.90,.78,.55)],.16,8.);grava('saturno',I*(.9+.2*w)[...,None],t*.2+w*.4)
n=fb(3.,6,1,1,3.);c=fb(14.,5,1,1,8.);I=ramp(n*1.5-.25,[(.33,.10,.06),(.62,.20,.10),(.82,.36,.18),(.90,.54,.33)])*(.72+.56*c)[...,None];cap=np.clip((abs(Y)-.90+.10*(c-.5))*22,0,1)[...,None];I=I*(1-cap)+cap*F([.96,.95,.94])
def crat(n_,s,r0,r1):
    q=np.random.default_rng(s);h=np.zeros((H,W))
    for i in range(n_):
        d=q.normal(size=3);d/=np.linalg.norm(d);r=q.uniform(r0,r1);k=np.arccos(np.clip(X*d[0]+Y*d[1]+Z*d[2],-1,1))/r;h+=np.where(k<1.4,-np.exp(-(k*1.25)**4)*.8+.75*np.exp(-((k-1.02)/.16)**2),0)*min(1,r*9)
    return h
h=crat(46,2,.04,.17);grava('marte',I*(1+.22*h)[...,None],h*.9+c*.7)
w=fb(2.6,6,1,1.6,11.);w=fb(3.,6,1,1,11.) *.4+.6*(.5+.5*np.sin((Y*2.2+w*2.6+.4*np.sin(U*2+Y*3))*4.2));c=fb(12,4,1,1,2.);grava('venus',ramp(w,[(.70,.42,.12),(.93,.68,.28),(.99,.86,.52),(.96,.74,.38)])*(.88+.24*c)[...,None],w*.5+c*.4)
I,t,w=faixas(3,15.,[(.05,.18,.60),(.09,.32,.82),(.20,.50,.95),(.10,.36,.86)],.30,4.);l=np.clip((fb(7.,5,.5,5.,21.)-.62)*7,0,1)[...,None];grava('netuno',I*(.85+.3*w)[...,None]*(1-.6*l)+.6*l*F([.92,.96,1.]),t*.2+w*.5)
n=fb(2.4,6,1,1,23.);c=fb(16,5,1,1,31.);h=crat(30,5,.05,.20);co=np.clip(1-np.hypot((U-4.3)/.75,(V-1.75)/.42),0,1)**.5;co=np.clip(co*2.2+(n-.5)*.8,0,1)[...,None];I=ramp(n*1.4-.2,[(.36,.23,.17),(.60,.44,.34),(.78,.66,.54)]);grava('plutao',(I*(1-co)+co*F([.96,.90,.80]))*(.8+.4*c+.15*h)[...,None],h*.7+c*.5)
# sol: granulado quente
n=fb(7.,6,1,1,41.);c=fb(22.,4,1,1,47.);grava('sol',ramp(.55*n+.6*c-.1,[(.95,.28,.02),(1.,.55,.06),(1.,.80,.22),(1.,.96,.62)]),n)
# nota de dinheiro de mentira: verde-azulada, arabescos e um morcego no oval
I=np.full((512,1120,3),(200,222,190),np.uint8)
for k in range(60):
    x=np.arange(0,1120);y=256+215*np.sin(x/1120*np.pi*2*(1+k%5)+k*.33)*np.cos(k*.21);cv2.polylines(I,[np.int32(np.stack([x,y],1))],False,(150,188,120) if k%2 else (168,172,140),2,cv2.LINE_AA)
cv2.rectangle(I,(14,14),(1106,498),(70,112,48),14);cv2.rectangle(I,(36,36),(1084,476),(96,140,70),4);cv2.ellipse(I,(560,256),(190,200),0,0,360,(214,232,206),-1);cv2.ellipse(I,(560,256),(190,200),0,0,360,(64,104,44),9)
b=np.array([(0,-60),(18,-84),(26,-52),(70,-96),(150,-60),(120,-10),(84,-22),(60,34),(28,20),(0,90)],float);b=np.concatenate([b,(b*[-1,1])[::-1]]);cv2.fillPoly(I,[np.int32(b*1.05+[560,262])],(44,80,34),cv2.LINE_AA)
for x in(150,970): cv2.circle(I,(x,256),84,(70,112,48),10,cv2.LINE_AA);cv2.circle(I,(x,256),56,(110,160,84),-1,cv2.LINE_AA)
cv2.imwrite('k90/t/nota.jpg',I,[1,95])
# listra de cadeira de praia e fita de chegada
I=np.zeros((256,512,3),np.uint8);C=[(40,40,225),(245,245,245),(30,170,250),(245,245,245)]
for i in range(8): I[:,i*64:(i+1)*64]=C[i%4]
cv2.imwrite('k90/t/listra.jpg',I);I=np.full((256,1024,3),245,np.uint8)
for i in range(16):
    for j in range(4):
        if (i+j)%2: I[j*64:(j+1)*64,i*64:(i+1)*64]=12
cv2.imwrite('k90/t/chegada.jpg',I)
