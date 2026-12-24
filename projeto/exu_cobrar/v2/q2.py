import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/p6')
from quadro import *
t=2.1;ho=carrega('h7b',[(10,10),(750,10),(10,500),(755,60)],24)
c=arte(B_+'/p3/a/x_cruz_2.png');b=avanca(c,.30,vp=(.5,.45),fundo=(.16,.20,.05),desl=(120,60),zoom=1.30,foco=3.2);b=raio(b,t,(110,120,255),.45);b=nevoa(b,t,(110,80,60),.5,.35,1.05)
o=cola(b,*ho,W*.47,H*.55,.72,-.02,.5,.5,quente=(W*1.0,H*1.0,1200,(60,140,255),.80),rim=((80,100,255),.9,(26,-16)),frio=(.70,.56,.54))
o=halo(o,W*1.0,H*1.0,560,.45);o=nevoa(o,t+4,(90,60,110),.30,.75,1.1);o=chuva(o,t,.25) if 0 else o;o=poeira(o,t,(120,170,255),.6,50);o=final(brilho(o,.40,165),7,1.15,1.10);cv2.imwrite(B_+'/p6/q_homem.png',np.clip(o,0,255).astype(np.uint8))
