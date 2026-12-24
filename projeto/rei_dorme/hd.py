"""hd.py entradas... -> x_<nome>.png  (ampliador feito para desenho, 4x, depois reduzido para 2x)"""
import torch,sys,cv2,numpy as np,time,os
from torch import nn
from safetensors.torch import load_file
from huggingface_hub import hf_hub_download
torch.set_num_threads(int(os.environ.get('NT','4')))
class D(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__()
        for i in range(5): setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1))
    def forward(s,x):
        L=[x]
        for i in range(4): L.append(nn.functional.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(L,1)),.2))
        return s.conv5(torch.cat(L,1))*.2+x
class R(nn.Module):
    def __init__(s): super().__init__();s.rdb1,s.rdb2,s.rdb3=D(),D(),D()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s,b):
        super().__init__();c=lambda a,b_:nn.Conv2d(a,b_,3,1,1);s.conv_first=c(3,64);s.body=nn.Sequential(*[R() for _ in range(b)]);s.conv_body=c(64,64);s.conv_up1=c(64,64);s.conv_up2=c(64,64);s.conv_hr=c(64,64);s.conv_last=c(64,3)
    def forward(s,x):
        l=lambda y:nn.functional.leaky_relu(y,.2);u=lambda y:nn.functional.interpolate(y,scale_factor=2,mode='nearest');f=s.conv_first(x);f=f+s.conv_body(s.body(f));f=l(s.conv_up1(u(f)));f=l(s.conv_up2(u(f)));return s.conv_last(l(s.conv_hr(f)))
w=load_file(hf_hub_download('hlky/RealESRGAN_x4plus_anime_6B','diffusion_pytorch_model.safetensors',local_dir='lora/esr'))
n=Net(6);k0=list(w)[0]
try: n.load_state_dict(w)
except Exception as e: print(str(e)[:600],list(w)[:6]);sys.exit(1)
n.eval().to(torch.bfloat16).to(memory_format=torch.channels_last)
for f in sys.argv[1:]:
    o=os.path.join(os.path.dirname(f),'x_'+os.path.basename(f))
    if os.path.exists(o): continue
    t=time.time();a=cv2.imread(f);H,W=a.shape[:2];out=np.zeros((H*4,W*4,3),np.uint8);T,P=256,12
    with torch.inference_mode():
        for y in range(0,H,T):
            for x in range(0,W,T):
                y0,x0,y1,x1=max(0,y-P),max(0,x-P),min(H,y+T+P),min(W,x+T+P);i=torch.from_numpy(a[y0:y1,x0:x1,::-1].copy()).permute(2,0,1)[None].to(torch.bfloat16)/255;r=(n(i)[0].float().clamp(0,1)*255).round().byte().permute(1,2,0).numpy()[...,::-1];h,q=min(T,H-y),min(T,W-x);out[y*4:(y+h)*4,x*4:(x+q)*4]=r[(y-y0)*4:(y-y0+h)*4,(x-x0)*4:(x-x0+q)*4]
    cv2.imwrite(o,cv2.resize(out,(W*2,H*2),interpolation=cv2.INTER_AREA));print(f,round(time.time()-t,1),flush=True)
