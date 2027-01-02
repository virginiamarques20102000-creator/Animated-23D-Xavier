"""bvh.py — lê captura de movimento (CMU) e devolve posição 3D das juntas; saída npz por arquivo"""
import sys,numpy as np
def le(p):
    L=open(p).read().split('\n');nm=[];par=[];off=[];ch=[];pil=[];i=0
    while not L[i].startswith('MOTION'):
        s=L[i].split()
        if s and s[0] in('ROOT','JOINT','End'): nm.append(s[1] if s[0]!='End' else nm[-1]+'_fim');par.append(pil[-1] if pil else -1);off.append(None);ch.append([]);pil.append(len(nm)-1)
        elif s and s[0]=='OFFSET': off[pil[-1]]=[float(x) for x in s[1:4]]
        elif s and s[0]=='CHANNELS': ch[pil[-1]]=s[2:]
        elif s and s[0]=='}': pil.pop()
        i+=1
    D=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()])[1:];n=len(D);P=np.zeros((n,len(nm),3));R=np.zeros((n,len(nm),3,3));k=0
    def rot(e,a):
        a=np.radians(a);c,s=np.cos(a),np.sin(a);M=np.zeros((n,3,3));j,l={'X':(1,2),'Y':(2,0),'Z':(0,1)}[e];m={'X':0,'Y':1,'Z':2}[e];M[:,m,m]=1;M[:,j,j]=c;M[:,l,l]=c;M[:,j,l]=-s;M[:,l,j]=s;return M
    for j in range(len(nm)):
        r=np.tile(np.eye(3),(n,1,1));t=np.tile(np.array(off[j]),(n,1))
        for c in ch[j]:
            if 'pos' in c: t[:,'XYZ'.index(c[0])]=t[:,'XYZ'.index(c[0])]+D[:,k]
            else: r=r@rot(c[0],D[:,k])
            k+=1
        if par[j]<0: P[:,j]=t;R[:,j]=r
        else: P[:,j]=P[:,par[j]]+np.einsum('nij,nj->ni',R[:,par[j]],t);R[:,j]=R[:,par[j]]@r
    return nm,P[::2]   # 60 fps
if __name__=='__main__':
    for p in sys.argv[1:]:
        nm,P=le(p);np.savez(p[:-4]+'.npz',nm=np.array(nm),P=P.astype(np.float32));h=P[:,0,[0,2]];n=len(h);v=np.gradient(h,axis=0)*60;s=np.hypot(*v.T);w=200;B=[]
        for a in range(0,n-w,20):
            d=h[a+w]-h[a];l=np.linalg.norm(d);u=d/(l+1e-6);x=(h[a:a+w]-h[a])@np.array([-u[1],u[0]]);B.append((round(float(abs(x).max()),1),round(float(l),1),a))
        B=[b for b in B if b[1]>25];print(p.split('/')[-1],n,'veloc',round(float(np.median(s)),1),'perna',round(float(np.linalg.norm(P[0,nm.index('LeftUpLeg')]-P[0,nm.index('LeftFoot')])),1),sorted(B)[:3])
