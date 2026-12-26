"""texturas novas, desenhadas: azulejo de banheiro, piso xadrez, porta de ferro pintada, reboco"""
import cv2,numpy as np;R=np.random.default_rng(4);P='k29/t/';N=1024
def ru(k,s=0):
    x=np.zeros((N,N),np.float32)
    for a,b in((k,1.),(k*2,.5),(k*4,.3)): n=R.random((a,a)).astype(np.float32);n=np.pad(n,((0,1),(0,1)),'wrap');x+=b*cv2.resize(n,(N+N//a,N+N//a),interpolation=cv2.INTER_CUBIC)[:N,:N]
    return (x-x.min())/(x.max()-x.min())
def lad(nome,n,cores,rej,mancha,forca):
    q=N//n;I=np.zeros((N,N,3),np.float32);I[:]=rej
    for i in range(n):
        for j in range(n):
            c=np.array(cores[(i+j)%len(cores)],np.float32)*R.uniform(.88,1.08);y,x=i*q,j*q;g=5
            I[y+g:y+q-g,x+g:x+q-g]=c;I[y+g:y+g+6,x+g:x+q-g]=np.minimum(255,c*1.28+14);I[y+g:y+q-g,x+g:x+g+6]=np.minimum(255,c*1.16+8);I[y+q-g-7:y+q-g,x+g:x+q-g]=c*.70;I[y+g:y+q-g,x+q-g-6:x+q-g]=c*.78
            p=np.array([[x+g+14,y+q*.62],[x+q*.62,y+g+14],[x+q*.78,y+g+14],[x+g+14,y+q*.78]],np.int32);J=I.copy();cv2.fillPoly(J,[p],(np.minimum(255,c*1.18+10)).tolist(),cv2.LINE_AA);I=J
            if R.random()<.14:
                k=[(x+R.integers(10,q-10),y+8)]
                for _ in range(4): k.append((k[-1][0]+R.integers(-22,22),k[-1][1]+q//5))
                cv2.polylines(I,[np.array(k,np.int32)],False,(c*.3).tolist(),3,cv2.LINE_AA)
    m=ru(4);a=np.clip((m-.60)*22,0,1)[...,None]*forca;b=np.clip((m-.72)*22,0,1)[...,None]*forca;I=I*(1-a*.55)+np.array(mancha,np.float32)*a*.55;I=I*(1-b*.6)+np.array(mancha,np.float32)*.5*b*.6;cv2.imwrite(P+nome+'.png',I.clip(0,255).astype(np.uint8))
lad('lparede',6,[(150,168,118),(156,176,126),(142,160,112)],(48,56,36),(40,70,72),.75)
lad('lpiso',4,[(196,206,200),(46,44,40)],(30,34,30),(48,66,70),.6)
m=ru(5);I=np.zeros((N,N,3),np.float32);I[:]=(132,146,122);I[m>.55]=(116,130,108);I[m>.70]=(84,96,84);I[m<.22]=(148,162,138);d=ru(8);I[(d>.78)]=(70,84,96);cv2.imwrite(P+'reboco.png',I.astype(np.uint8))
def porta(nome,c,fer):
    I=np.zeros((N,N,3),np.float32);I[:]=c;g=cv2.resize(ru(6),(N,N*3))[:N];I*=(1-.16*(g>.55))[...,None];m=ru(9);f=(m>.70);I[f]=fer;I[(m>.665)&~f]=np.array(c)*.45
    for _ in range(46): x,y=R.integers(0,N,2);l=R.integers(60,240);cv2.line(I,(int(x),int(y)),(int(x+R.integers(-30,30)),int(y+l)),(np.array(c)*(1.5 if R.random()<.5 else .42)).clip(0,255).tolist(),int(R.integers(2,6)),cv2.LINE_AA)
    cv2.imwrite(P+nome+'.png',I.clip(0,255).astype(np.uint8))
porta('pfim',(44,36,168),(26,40,70));porta('pbox',(120,132,58),(40,62,84))
cv2.imwrite('k29/x.jpg',np.hstack([cv2.resize(cv2.imread(P+n+'.png'),(420,420)) for n in('lparede','lpiso','reboco','pfim','pbox')]))
