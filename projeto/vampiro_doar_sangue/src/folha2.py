"""folha2.py PASSO T0 T1 : carrega uma vez, divide em 4 e monta a folha k100/q.jpg"""
import sys,os;A=sys.argv[1:];sys.argv=['x'];os.environ.setdefault('RW','432');sys.path.insert(0,'k100');exec(open('k100/filme.py').read().split("if __name__=='__main__':")[0])
import traceback
TS=np.arange(float(A[1]),float(A[2]),float(A[0]));cv2.setNumThreads(1);gc.freeze();P=[]
for j in range(4):
    q=os.fork()
    if q==0:
        for i in range(j,len(TS),4):
            try: I=quadro(float(TS[i]),i,zera=True);I=quadro(float(TS[i]),i+1)
            except Exception: print(round(TS[i],2),traceback.format_exc()[-420:],flush=True);I=np.zeros((1920,1080,3),np.uint8)
            I=cv2.resize(I,(int(os.environ.get("LG","234")),int(os.environ.get("LG","234"))*16//9),interpolation=cv2.INTER_AREA);cv2.putText(I,f'{TS[i]:.1f}',(4,20),0,.6,(0,255,255),2);cv2.imwrite('k100/x/'+os.environ.get('FX','a')+f'{i:03d}.png',I)
        os._exit(0)
    P.append(q)
for q in P: os.waitpid(q,0)
f=[cv2.imread('k100/x/'+os.environ.get('FX','a')+f'{i:03d}.png') for i in range(len(TS))];n=int(os.environ.get("NC","11"))
while len(f)%n: f.append(np.zeros_like(f[0]))
cv2.imwrite('k100/q.jpg',np.vstack([np.hstack(f[i:i+n]) for i in range(0,len(f),n)]))
