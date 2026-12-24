"""fila.py — lê p5/fila.json [[nome,estilo,prompt,semente,larg,alt]...] e vai desenhando; relê a cada imagem; PARA encerra"""
import sys,os,json;os.chdir('/tmp/claude-0/s/651813703852/scratchpad/ia');sys.path.insert(0,'.')
from gera import *
p=pipe();t=time.time();print('pipe',flush=True)
E=dict(cen=("cinematic concept art, highly detailed digital painting with fine ink linework, dramatic volumetric light, ",", no people, empty",[1.,.35,0.]),des=("flat color ink cartoon, thin wobbly black outlines, simple flat colors, ",", plain pale grey background",[1.,.4,1.]))
with torch.inference_mode():
    while 1:
        J=[j for j in json.load(open('../p5/fila.json')) if not os.path.exists(f'../p5/a/{j[0]}.png')]
        if not J:
            if os.path.exists('../p5/PARA'): break
            time.sleep(3);continue
        n,e,P,s,w,h=J[0];a,b,g=E[e];p.set_adapters(['l','gn','tt'],g);p(a+P+b,width=w,height=h,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(s)).images[0].save(f'../p5/a/{n}.png');print(n,round(time.time()-t),flush=True)
