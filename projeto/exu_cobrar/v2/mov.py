"""mov.py — exporta as juntas 3D de cada captura (UAL 1 e 2, CC0) para mov.npz; daí em diante a animação não precisa de Blender"""
import sys;sys.path[:0]=['/home/user/Animated-23D-Xavier/projeto/pavio','/home/user/Animated-23D-Xavier/projeto/ceu']
from zumbi import *
r=Rig('x',lambda n:1.);carrega_ual2();J_=['hips','spine.001','spine.002','spine.003','neck','head']+[f'{b}.{l}' for l in 'LR' for b in('shoulder','upper_arm','forearm','hand','f_middle.01','thigh','shin','foot','toe')];out={}
for n,(k,T) in Rig.clips.items():
    A=[]
    for f in range(k+1):
        r.pose((n,min(f/k,.9999),1));C.view_layer.update();q=[]
        for b in J_: p=r.pb['DEF-'+b];q.append(np.array(p.head));q.append(np.array(p.tail))
        A.append(q)
    out[n]=np.array(A,np.float32)
np.savez('/tmp/claude-0/s/651813703852/scratchpad/p5/mov.npz',ossos=np.array(J_),**out);print(len(out),{n:len(a) for n,a in out.items()})
