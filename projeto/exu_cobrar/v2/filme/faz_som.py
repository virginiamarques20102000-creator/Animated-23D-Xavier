"""junta os instrumentos do vídeo anterior com a partitura nova -> p6/som.py"""
import re
B='/tmp/claude-0/s/651813703852/scratchpad/';s=open(B+'p3/som3.py').read()
topo=s[:s.index("# 1. o quarto")]
topo=topo.replace("D=63.0","D=118.2")
i=topo.index("VOZ=[");j=topo.index("\n",i);topo=topo[:i]+"import sys;sys.path.insert(0,'"+B+"p6');from roteiro import VOZ"+topo[j:]
i=topo.index("for L,af,g_,rv in");j=topo.index("k=int(.18*SR)",i)
topo=topo[:i]+"""TIPO=dict(N=(None,1.,.05),E=('rubberband=pitch=0.90',1.08,.22),H=(None,1.,.20),R=(None,1.,.14),C=(None,.95,.10))
for n,w,a in VOZ:
    af,g_,rv=TIPO[w];x=vz(f'p6/v/{n}.mp3',af)
    if w=='E': x=x+.30*f(x,[60,170])*1.6
    poe(V,x,a,g_,0,rv);i=int(a*SR);fala[i:i+len(x)]=1;S_.append((n,a,len(x)))
"""+topo[j:]
open(B+'p6/som.py','w').write(topo+open(B+'p6/partitura.py').read())
