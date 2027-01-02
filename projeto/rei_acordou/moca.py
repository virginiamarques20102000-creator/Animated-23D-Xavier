import sys,os;os.chdir('/tmp/claude-0/s/651813703852/scratchpad/ia');sys.path.insert(0,'.')
from gera import *
p=pipe();S="flat color ink cartoon, thin wobbly black outlines, simple flat colors, ";t=time.time()
with torch.inference_mode():
    for s,gn,tt in((61,.4,1.),(62,.4,1.),(63,.3,1.1),(64,.5,.8)):
        p.set_adapters(['l','gn','tt'],[1.,gn,tt]);p(S+"front view waist up of slender mysterious young adult japanese woman, both eyes closed, calm face, long narrow face, long thin nose, long straight black hair, salmon pink skin, plain white kimono with dark red collar, wide dark red sash, plain pale grey background",width=768,height=1344,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(s)).images[0].save(f'../p2/a/moca_{s}.png');print('moca',s,round(time.time()-t),flush=True)
