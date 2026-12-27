# limpa a carta, aumenta 4x->2x/4x e recorta mascara
import cv2,numpy as np,torch,torch.nn as nn,time,onnxruntime as ort
torch.set_num_threads(4)
class Net(nn.Module):
    def __init__(s):
        super().__init__();b=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
        for _ in range(32): b+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
        b.append(nn.Conv2d(64,48,3,1,1));s.body=nn.ModuleList(b);s.u=nn.PixelShuffle(4)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.u(o)+nn.functional.interpolate(x,scale_factor=4,mode='nearest')
net=Net().eval();k=torch.load('sr/realesr-general-x4v3.pth',map_location='cpu',weights_only=True);net.load_state_dict(k.get('params',k));net.to(memory_format=torch.channels_last)
def sr(im):
    x=torch.from_numpy(im[...,::-1].copy()).permute(2,0,1)[None].float().to(memory_format=torch.channels_last)/255
    with torch.inference_mode(),torch.autocast('cpu',torch.bfloat16): y=net(x)
    return (y[0].float().clamp(0,1).permute(1,2,0).numpy()[...,::-1]*255+.5).astype(np.uint8)
if __name__=='__main__':
    A=cv2.imread('a.png');H=cv2.imread('h0.png')
    m=np.zeros(A.shape[:2],np.uint8);cv2.fillPoly(m,[np.array([(214,1174),(560,1146),(735,1132),(728,1212),(688,1258),(634,1286),(630,1344),(204,1344)])],255)
    c=cv2.GaussianBlur(cv2.morphologyEx(A,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8)),(0,0),9);w=cv2.GaussianBlur(m,(0,0),5)[...,None]/255.
    A=(A*(1-w)+c*w).astype(np.uint8);cv2.imwrite('a1.png',A)
    s=ort.InferenceSession('seg/onnx/model.onnx',providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
    for q,I in(('a',A),('h',H)):
        t=time.time();S=sr(I);cv2.imwrite(f'c/{q}4.png' if q=='h' else 'c/a2.png',S if q=='h' else cv2.resize(S,(1536,2688),interpolation=cv2.INTER_AREA));print('sr',time.time()-t,flush=True)
        x=(cv2.resize(I,(1024,1024))[...,::-1]/255.-[.485,.456,.406])/[.229,.224,.225];o=s.run(None,{n:x.transpose(2,0,1)[None].astype(np.float32)})[-1][0,0];o=1/(1+np.exp(-o)) if o.min()<-.1 else o
        cv2.imwrite(f'c/{q}m.png',(cv2.resize(o,(768,1344))*255).astype(np.uint8));print(q,time.time()-t,flush=True)
