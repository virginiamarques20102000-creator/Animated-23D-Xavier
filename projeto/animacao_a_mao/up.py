import sys,cv2;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/ltx')
from hdv import *
for n in sys.argv[1:]:
    v=cv2.imread(f'p6/a/{n}.png')
    with torch.inference_mode(): r=m(torch.from_numpy(v[...,::-1].copy()).permute(2,0,1)[None].to(torch.bfloat16)/255).float()[0].permute(1,2,0).clamp(0,1).numpy()
    k=4 if n.startswith('c_') else 2
    r=(r[...,::-1]*255).astype(np.uint8);cv2.imwrite(f'p6/a/x_{n}.png',r if k==4 else cv2.resize(r,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));print(n)
