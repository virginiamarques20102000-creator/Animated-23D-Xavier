import sys,os;os.chdir('/tmp/claude-0/s/651813703852/scratchpad/ia');sys.path.insert(0,'.')
from gera import *
p=pipe();p.set_adapters(['l','gn','tt'],[1.,.35,.0]);S="cinematic concept art, highly detailed digital painting with fine ink linework, dramatic volumetric light, ";N=", feudal japan, no people, empty"
A=dict(quarto=S+"king's ancient bedroom interior, huge wooden bed with red blankets, walls breaking apart into glowing embers and floating ash, moonlight beams, dark teal and orange"+N,
vila=S+"aerial view over a feudal japanese village at night, thatched and tiled roofs, warm lanterns, half of the houses dissolving into glowing ash, giant full moon, mist"+N,
salao=S+"vast empty throne hall of a palace, tall red wooden columns, reflective dark floor, dust in cold moonlight beams from the left"+N,
rua=S+"street of an old japanese village at night, wooden houses on both sides dissolving into grey ash and embers, ash covered ground, fog, cold blue night"+N,
corredor=S+"long palace corridor in one point perspective, wooden floor, red columns, collapsing, burning embers, orange glow at the far end"+N,
ponte=S+"long red wooden arched bridge over a bottomless misty abyss at night, side view, planks breaking and falling, embers, huge clouds, teal sky"+N,
vazio=S+"empty dark void with floating ash and embers, soft teal mist, last fragments of a wooden bridge floating in the air, faint golden light"+N,
lua=S+"giant cracked full moon breaking apart into pieces in a dark cloudy night sky, glowing cracks, dramatic clouds"+N)
t=time.time()
with torch.inference_mode():
    for s in(1,2):
        for n,P in A.items():
            q=f'../p2/a/{n}_{s}.png'
            if not os.path.exists(q): p(P,width=768,height=1344,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(31*s+len(n))).images[0].save(q);print(n,s,round(time.time()-t),flush=True)
