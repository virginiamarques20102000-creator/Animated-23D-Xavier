import random
"""Signs for vidro (Pillow)."""
import os, math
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

im = grad(2048, 768, (40, 200, 255), (120, 60, 255)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 2028, 748), 60, outline=(255, 240, 60), width=28)
outlined(d, (1024, 250), "A CASA DE VIDRO", 230, (255, 255, 255))
outlined(d, (1024, 550), "R$ 500 MIL", 240, (255, 230, 60))
im.save(os.path.join(OUT, "vd_show.png"))

im = grad(2048, 768, (60, 230, 90), (10, 150, 200)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 2028, 748), 60, outline=(255, 240, 60), width=28)
outlined(d, (1024, 230), "DESAFIO 2", 260, (255, 240, 60))
outlined(d, (1024, 540), "CHUVA DE SLIME", 200, (255, 255, 255))
im.save(os.path.join(OUT, "vd_d2.png"))

im = grad(2048, 768, (70, 70, 78), (25, 25, 30)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 2028, 748), 60, outline=(230, 190, 60), width=28)
outlined(d, (1024, 230), "DESAFIO FINAL", 230, (240, 200, 70))
outlined(d, (1024, 540), "A CASA NAS NUVENS", 170, (235, 235, 235))
im.save(os.path.join(OUT, "vd_d3.png"))

im = Image.new("RGB", (1024, 512), (255, 215, 60)); d = ImageDraw.Draw(im)
d.rounded_rectangle((12, 12, 1012, 500), 50, outline=(30, 30, 40), width=20)
outlined(d, (512, 256), "R$ 5 MIL", 230, (40, 160, 70), stroke=(255, 255, 255), sw=12)
im.save(os.path.join(OUT, "vd_5mil.png"))

im = Image.new("RGB", (1024, 512), (255, 60, 70)); d = ImageDraw.Draw(im)
d.rounded_rectangle((12, 12, 1012, 500), 50, outline=(255, 255, 255), width=20)
outlined(d, (512, 256), "SAÍDA", 260, (255, 255, 255))
im.save(os.path.join(OUT, "vd_exit.png"))

im = Image.new("RGB", (1024, 1024), (20, 20, 28)); d = ImageDraw.Draw(im)
d.ellipse((40, 40, 984, 984), fill=(250, 250, 245), outline=(40, 200, 255), width=50)
for k in range(12):
    a = k / 12 * math.tau
    d.line([(512 + math.sin(a) * 380, 512 - math.cos(a) * 380), (512 + math.sin(a) * 430, 512 - math.cos(a) * 430)], fill=(30, 30, 40), width=26)
outlined(d, (512, 470), "+1", 400, (40, 160, 255))
outlined(d, (512, 760), "HORA", 150, (30, 30, 40), stroke=(250, 250, 245), sw=2)
im.save(os.path.join(OUT, "vd_hour.png"))
print("ok")

# crowd silhouettes with phone lights (for the hall tiers)
rnd = random.Random(3)
im = Image.new("RGB", (2048, 512), (14, 10, 30)); d = ImageDraw.Draw(im)
for row in range(4):
    y = 140 + row * 110
    for i in range(36):
        x = i * 58 + (row % 2) * 29 + rnd.randint(-8, 8)
        c = (24 + row * 6, 18 + row * 4, 50 + row * 8)
        d.rounded_rectangle((x - 22, y, x + 22, y + 120), 10, fill=c)
        d.rounded_rectangle((x - 17, y - 40, x + 17, y - 4), 8, fill=c)
        if rnd.random() < 0.35:
            col = rnd.choice([(255, 255, 255), (120, 230, 255), (255, 120, 220), (255, 230, 120)])
            d.rectangle((x + 10, y - 50, x + 22, y - 30), fill=col)
im.save(os.path.join(OUT, "vd_crowd.png"))
print("crowd ok")
