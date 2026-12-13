"""Signs for desafio10 (Pillow)."""
import os
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "tex")
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
f = lambda s: ImageFont.truetype(FB, s)

def outlined(d, xy, txt, size, fill, stroke=(20, 20, 30), sw=None, anchor="mm"):
    d.text(xy, txt, font=f(size), fill=fill, anchor=anchor, stroke_width=sw or max(4, size // 12), stroke_fill=stroke)

def grad(w, h, c0, c1):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))
    return im

# main show sign
im = grad(2048, 768, (255, 60, 90), (150, 20, 200)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 2028, 748), 60, outline=(255, 215, 60), width=28)
outlined(d, (1024, 250), "QUEM FICA COM", 230, (255, 255, 255))
outlined(d, (1024, 540), "O MILHÃO?", 300, (255, 215, 60))
im.save(os.path.join(OUT, "dz_show.png"))

# challenge 1 sign
im = grad(2048, 768, (30, 140, 255), (20, 40, 160)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 2028, 748), 60, outline=(255, 255, 255), width=28)
outlined(d, (1024, 230), "DESAFIO 1", 260, (255, 215, 60))
outlined(d, (1024, 540), "O CÍRCULO", 220, (255, 255, 255))
im.save(os.path.join(OUT, "dz_d1.png"))

# 4 challenges board
im = grad(2048, 1024, (40, 30, 70), (15, 10, 30)); d = ImageDraw.Draw(im)
outlined(d, (1024, 200), "3 DESAFIOS", 230, (255, 255, 255))
cols = [(255, 70, 80), (255, 150, 30), (60, 140, 255)]
for i, c in enumerate(cols):
    x = 424 + i * 600
    d.rounded_rectangle((x - 200, 400, x + 200, 900), 50, fill=c, outline=(255, 255, 255), width=18)
    outlined(d, (x, 650), str(i + 1), 330, (255, 255, 255))
im.save(os.path.join(OUT, "dz_board4.png"))

# money bill face
im = Image.new("RGB", (256, 128), (60, 170, 90)); d = ImageDraw.Draw(im)
d.rectangle((6, 6, 249, 121), outline=(230, 255, 230), width=6)
d.ellipse((96, 32, 160, 96), fill=(40, 130, 70))
outlined(d, (128, 64), "R$", 40, (230, 255, 230), stroke=(30, 90, 50), sw=3)
im.save(os.path.join(OUT, "dz_bill.png"))
# mystery tarp
im = Image.new("RGB", (1024, 1024), (170, 20, 30)); d = ImageDraw.Draw(im)
for y in range(0, 1024, 64):
    d.line([(0, y), (1024, y + 20)], fill=(140, 12, 22), width=10)
outlined(d, (512, 470), "?", 760, (255, 215, 60))
im.save(os.path.join(OUT, "dz_tarp.png"))
print("ok")
