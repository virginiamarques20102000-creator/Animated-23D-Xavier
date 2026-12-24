import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/p6')
from quadro import *
t=1.3;ex=carrega('exu_1',[(10,10),(750,10),(20,600),(750,600)],14)
c=arte(B_+'/p3/a/x_cruz_2.png');b=avanca(c,.18,vp=(.5,.45),fundo=(.16,.20,.05),desl=(-60,140),zoom=1.35,foco=3.);b=raio(b,t,(110,120,255),.55);b=nevoa(b,t,(90,60,110),.55,.35,1.05)
o=cola(b,*ex,W*.52,H*.47,.98,.02,.5,.42)
o=halo(o,W*.02,H*1.0,620,.5);o=nevoa(o,t+4,(70,60,140),.35,.72,1.1);o=poeira(o,t,(120,170,255),.7,60);o=final(brilho(o,.40,165),7,1.15,1.10);cv2.imwrite(B_+'/p6/q_exu.png',np.clip(o,0,255).astype(np.uint8))
