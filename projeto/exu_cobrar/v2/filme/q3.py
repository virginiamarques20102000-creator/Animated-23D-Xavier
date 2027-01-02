import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/p6')
from quadro import *
t=1.7
if sys.argv[1]=='rico':
    r=carrega('rico_1',[(10,10),(750,10),(20,600),(750,500)],11);b=avanca(arte(B_+'/p3/a/x_mansao_1.png'),.12,vp=(.5,.5),fundo=(.2,.2,.3),zoom=1.12,foco=3.);b=raio(b,t,(140,200,255),.45,(.1,-.1),1.2)
    o=cola(b,*r,W*.50,H*.60,.80,.015,.5,.5,quente=(W*0,H*.25,1000,(110,185,255),.34),rim=((130,210,255),.8,(-24,-14)),frio=(.74,.70,.74));o=halo(o,W*0,H*.12,520,.35,(110,190,255));o=poeira(o,t,(150,210,255),.8,70)
else:
    e=carrega('corpo_e1',[(10,10),(750,10),(20,900),(750,900),(20,1330),(750,1330),(382,1090)],14);yy=np.mgrid[0:e[1].shape[0],0:e[1].shape[1]];red=(e[0][...,2]>1.7*e[0][...,1])&(yy[0]>2480);hsv=red.astype(np.float32);e=(e[0],e[1]*(1-cv2.GaussianBlur(hsv,(0,0),2)))
    b=avanca(arte(B_+'/p3/a/x_cruz_2.png'),.10,vp=(.5,.52),fundo=(.16,.20,.05),desl=(0,-10),zoom=1.04);b=raio(b,t,(110,120,255),.6);b=nevoa(b,t,(120,90,70),.55,.45,.85)
    m=np.exp(-(((GX-W*.52)/230)**2+((GY-H*.735)/26)**2))[...,None];b=b*(1-.7*m)
    o=cola(b,*e,W*.51,H*.735,.44,0,.45,.955,quente=(W*.5,H*1.02,900,(70,140,255),.55),rim=((80,100,255),1.,(-9,-8)),frio=(.60,.50,.50));o=nevoa(o,t+3,(110,80,75),.55,.66,1.0)
    o=halo(o,W*.09,H*.80,300,.35);o=halo(o,W*.68,H*.86,300,.35);o=poeira(o,t,(120,170,255),.7,60)
o=final(brilho(o,.40,165),7,1.15,1.10);cv2.imwrite(f'{B_}/p6/q_{sys.argv[1]}.png',np.clip(o,0,255).astype(np.uint8))
