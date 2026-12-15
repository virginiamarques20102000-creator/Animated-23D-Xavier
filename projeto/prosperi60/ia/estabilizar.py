# Usa o mesmo rosto (do quadro 0) em todos os quadros da corrida, seguindo o balanço do corpo.
import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFilter
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","cena","ia")
def bob(k): f=(k/12)*math.pi*2*1.5; return -abs(math.cos(f))*40*1.12
ref=Image.open(f"{D}/m2_0.png").convert("RGBA"); b0=bob(0)
cx,cy,rx,ry=540,600,225,310
for k in range(1,24):
    p=f"{D}/m2_{k}.png"; im=Image.open(p).convert("RGBA"); dy=int(round(bob(k)-b0))
    sh=Image.new("RGBA",ref.size,(0,0,0,0)); sh.paste(ref,(0,dy))
    m=Image.new("L",ref.size,0); ImageDraw.Draw(m).ellipse((cx-rx,cy-ry+dy-40,cx+rx,cy+ry*0.95+dy),fill=255); m=m.filter(ImageFilter.GaussianBlur(14))
    # só onde o quadro atual também tem personagem
    m=Image.fromarray((np.array(m).astype(float)*(np.array(im)[:,:,3]>0)).astype(np.uint8))
    im.paste(sh,(0,0),m); im.save(p)
print("ok")
