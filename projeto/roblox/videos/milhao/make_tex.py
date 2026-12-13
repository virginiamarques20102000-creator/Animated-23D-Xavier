"""Extra signs for milhao (Pillow); the desafio10 signs are reused."""
import os
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "tex")
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
f = lambda s: ImageFont.truetype(FB, s)

def outlined(d, xy, txt, size, fill, stroke=(20, 20, 30), sw=None):
    d.text(xy, txt, font=f(size), fill=fill, anchor="mm", stroke_width=sw or max(4, size // 12), stroke_fill=stroke)

def grad(w, h, c0, c1):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))
    return im

im = grad(2048, 768, (60, 230, 90), (10, 150, 200)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 2028, 748), 60, outline=(255, 240, 60), width=28)
outlined(d, (1024, 230), "DESAFIO 2", 260, (255, 240, 60))
outlined(d, (1024, 540), "O CHÃO É SLIME", 200, (255, 255, 255))
im.save(os.path.join(OUT, "mm_d2.png"))

im = grad(2048, 768, (70, 70, 78), (25, 25, 30)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 2028, 748), 60, outline=(230, 190, 60), width=28)
outlined(d, (1024, 230), "DESAFIO FINAL", 230, (240, 200, 70))
outlined(d, (1024, 540), "A MALA NAS NUVENS", 170, (235, 235, 235))
im.save(os.path.join(OUT, "mm_d3.png"))

im = Image.new("RGB", (1024, 1024), (20, 20, 28)); d = ImageDraw.Draw(im)
d.ellipse((40, 40, 984, 984), fill=(250, 250, 245), outline=(255, 70, 80), width=50)
for k in range(12):
    import math
    a = k / 12 * math.tau
    d.line([(512 + math.sin(a) * 380, 512 - math.cos(a) * 380), (512 + math.sin(a) * 430, 512 - math.cos(a) * 430)], fill=(30, 30, 40), width=26)
outlined(d, (512, 470), "6", 420, (255, 70, 80))
outlined(d, (512, 760), "HORAS", 150, (30, 30, 40), stroke=(250, 250, 245), sw=2)
im.save(os.path.join(OUT, "mm_6h.png"))

im = grad(2048, 512, (255, 70, 150), (255, 150, 40)); d = ImageDraw.Draw(im)
d.rounded_rectangle((16, 16, 2032, 496), 50, outline=(255, 255, 255), width=24)
outlined(d, (1024, 256), "CHEGADA", 300, (255, 255, 255))
im.save(os.path.join(OUT, "mm_finish.png"))

im = Image.new("RGB", (1024, 512), (255, 215, 60)); d = ImageDraw.Draw(im)
d.rounded_rectangle((12, 12, 1012, 500), 50, outline=(30, 30, 40), width=20)
outlined(d, (512, 256), "R$ 10 MIL", 210, (40, 160, 70), stroke=(255, 255, 255), sw=12)
im.save(os.path.join(OUT, "mm_10mil.png"))
print("ok")
