"""Signs for tres (Pillow)."""
import os
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "tex")
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
f = lambda s: ImageFont.truetype(FB, s)
def ol(d, xy, txt, size, fill, stroke=(20, 20, 30), sw=None):
    d.text(xy, txt, font=f(size), fill=fill, anchor="mm", stroke_width=sw or max(4, size // 12), stroke_fill=stroke)
im = Image.new("RGB", (2048, 1024), (30, 140, 90)); d = ImageDraw.Draw(im)
d.rounded_rectangle((24, 24, 2024, 1000), 70, outline=(255, 255, 255), width=30)
ol(d, (1024, 300), "BEM-VINDO A", 170, (255, 255, 255))
ol(d, (1024, 590), "TIC-TAC", 330, (255, 220, 60))
ol(d, (1024, 850), "a cidade que não para", 120, (255, 255, 255))
im.save(os.path.join(OUT, "tr_sign.png"))
for n in ("00", "03", "06", "10"):
    im = Image.new("RGB", (1024, 512), (14, 14, 20)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 1014, 502), 40, outline=(255, 70, 60), width=18)
    d.text((512, 262), f"00:{n}", font=f(300), fill=(255, 60, 50), anchor="mm")
    im.save(os.path.join(OUT, f"tr_t{n}.png"))
im = Image.new("RGB", (512, 512), (30, 90, 200)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 502, 502), 50, outline=(255, 255, 255), width=20)
ol(d, (256, 200), "PONTO", 110, (255, 255, 255)); ol(d, (256, 340), "3 seg", 100, (255, 220, 60))
im.save(os.path.join(OUT, "tr_bus.png"))
im = Image.new("RGB", (1024, 384), (240, 60, 70)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 1014, 374), 40, outline=(255, 255, 255), width=16)
ol(d, (512, 192), "BARBEIRO 3s", 150, (255, 255, 255))
im.save(os.path.join(OUT, "tr_barber.png"))
print("ok")
