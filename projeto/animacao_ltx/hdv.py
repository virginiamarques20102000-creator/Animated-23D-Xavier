"""hdv.py entrada.npy saida.mp4 — amplia para 1080x1920 com rede feita para desenho animado"""
import torch,sys,cv2,numpy as np,subprocess,time
from torch import nn
from torch.nn import functional as F
class S(nn.Module):
    def __init__(s,n=64,c=16,u=4):
        super().__init__();s.u=u;b=[nn.Conv2d(3,n,3,1,1),nn.PReLU(n)]
        for _ in range(c): b+=[nn.Conv2d(n,n,3,1,1),nn.PReLU(n)]
        s.body=nn.ModuleList(b+[nn.Conv2d(n,3*u*u,3,1,1)])
    def forward(s,x):
        y=x
        for m in s.body: y=m(y)
        return F.pixel_shuffle(y,s.u)+F.interpolate(x,scale_factor=s.u,mode='nearest')
B='/tmp/claude-0/s/651813703852/scratchpad/ltx/';w=torch.load(B+'esr/rav3.pth',weights_only=True,map_location='cpu');w=w.get('params_ema',w.get('params',w));m=S();m.load_state_dict(w);m=m.eval().to(torch.bfloat16).to(memory_format=torch.channels_last)
def amplia(v):
    with torch.inference_mode(): r=m(torch.from_numpy(v[...,::-1].copy()).permute(2,0,1)[None].to(torch.bfloat16)/255).float()[0].permute(1,2,0).clamp(0,1).numpy()
    return cv2.resize((r[...,::-1]*255).astype(np.uint8),(1080,1920),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    V=np.load(sys.argv[1]);t=time.time();p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
    for f in V: p.stdin.write(amplia(f).tobytes())
    p.stdin.close();p.wait();print(len(V),round(time.time()-t,1))
