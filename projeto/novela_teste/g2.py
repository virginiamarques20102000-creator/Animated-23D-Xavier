src=open('g.py').read().split("S='3d")[0];exec(src)
S='3d animated movie still, stylized cartoon character, expressive face, big eyes, detailed fabric, soft shadows, shallow depth of field, '
for n,sd in(('h0',11),('h1',23)):
    im=p(S+'portrait of one man alone, 45 years old, brazilian, short dark hair, trimmed beard, navy blue suit, white shirt, worried guilty face, dark hallway of a mansion at night, warm light from the side, front view, head and shoulders',negative_prompt='two people, crowd, photo, hands, text, watermark, ugly, smile',width=768,height=1344,num_inference_steps=5,guidance_scale=2.,generator=torch.Generator().manual_seed(sd)).images[0]
    im.save(n+'.png');print(n,round(time.time()-t),flush=True)
