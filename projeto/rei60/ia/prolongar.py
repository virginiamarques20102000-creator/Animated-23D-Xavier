# Prolonga para baixo as camadas de personagem que encostam na borda de baixo,
# espelhando a faixa final; assim o tronco não some quando a câmera sobe ou balança.
import glob, sys
from PIL import Image, ImageOps
EXTRA, FAIXA = 260, 90
for f in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else "cena/ia/c*_*.png")):
    im = Image.open(f).convert("RGBA"); w, h = im.size
    if h != 1920: continue
    a = im.getchannel("A"); fundo = sum(1 for x in range(0, w, 4) if a.getpixel((x, h - 1)) > 128) * 4
    if fundo < 300: continue
    faixa = im.crop((0, h - FAIXA, w, h)); inv = ImageOps.flip(faixa)
    out = Image.new("RGBA", (w, h + EXTRA)); out.paste(im, (0, 0))
    y, k = h, 0
    while y < h + EXTRA:
        out.paste(inv if k % 2 == 0 else faixa, (0, y)); y += FAIXA; k += 1
    out.save(f); print(f, fundo)
