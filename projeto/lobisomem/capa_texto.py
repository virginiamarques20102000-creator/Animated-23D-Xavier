# texto da thumbnail: python3 capa_texto.py entrada.jpg saida.jpg [lado]
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ent, sai = sys.argv[1], sys.argv[2]; lado = sys.argv[3] if len(sys.argv) > 3 else "esq"
im = Image.open(ent).convert("RGBA"); W, H = im.size
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def bloco(txt, fonte, tam, cor, contorno=14, cond=0.86, grad=None):
    f = ImageFont.truetype(fonte, tam); x0, y0, x1, y1 = f.getbbox(txt, stroke_width=contorno)
    w, h = x1 - x0 + 40, y1 - y0 + 40; a = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(a)
    d.text((20 - x0, 20 - y0), txt, font=f, fill=(0, 0, 0, 255), stroke_width=contorno, stroke_fill=(10, 4, 2, 255))
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((20 - x0, 20 - y0), txt, font=f, fill=255)
    if grad:
        g = Image.new("RGBA", (w, h)); gd = ImageDraw.Draw(g)
        for y in range(h):
            t = y / h; c = [int(grad[0][k] + (grad[1][k] - grad[0][k]) * t) for k in range(3)]; gd.line([(0, y), (w, y)], fill=tuple(c) + (255,))
        a.paste(g, (0, 0), m)
    else: a.paste(Image.new("RGBA", (w, h), cor), (0, 0), m)
    return a.resize((int(w * cond), h), Image.LANCZOS)
def poe(b, x, y, brilho=None):
    global im
    sh = Image.new("RGBA", im.size); sh.paste((0, 0, 0, 200), (x + 14, y + 18), b.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(18)); im = Image.alpha_composite(im, sh)
    if brilho:
        gl = Image.new("RGBA", im.size); gl.paste(brilho, (x, y), b.split()[3]); gl = gl.filter(ImageFilter.GaussianBlur(40)); im = Image.alpha_composite(im, gl)
    im.alpha_composite(b, (x, y))
from PIL import ImageEnhance
im = ImageEnhance.Contrast(im.convert("RGB")).enhance(1.12).convert("RGBA")
vg = Image.new("L", im.size, 0); ImageDraw.Draw(vg).ellipse((-W * 0.25, -H * 0.3, W * 1.25, H * 1.3), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(160))
azul = Image.new("RGBA", im.size, (30, 50, 110, 255)); im = Image.blend(im, Image.composite(im, azul, Image.new("L", im.size, 150)), 0.35)
lua = Image.new("RGBA", im.size); ImageDraw.Draw(lua).ellipse((W * 0.62, H * 0.08, W * 0.62 + H * 0.2, H * 0.28), fill=(246, 240, 214, 255)); lg = lua.filter(ImageFilter.GaussianBlur(60)); im = Image.alpha_composite(im, lg); im = Image.alpha_composite(im, lua)
dark = Image.new("RGBA", im.size, (40, 0, 0, 255)); im = Image.composite(im, dark, vg)
a = bloco("BURNED", F, 250, None, 18, 0.88, grad=((255, 90, 50), (190, 20, 20)))
c = bloco("AS A WOLF", F, 230, None, 18, 0.88, grad=((255, 255, 255), (214, 220, 228)))
d = bloco("GERMANY, 1589", FS, 96, None, 10, 0.95, grad=((255, 236, 170), (232, 160, 40)))
X = int(W * 0.14)
poe(a, X, 70, (255, 60, 20, 180)); poe(c, X + 10, 70 + a.height - 40, (255, 220, 180, 120)); poe(d, X + (max(a.width, c.width) - d.width) // 2, 70 + a.height + c.height - 60, (255, 150, 40, 140))
im.convert("RGB").save(sai, quality=93)
im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(sai.replace(".jpg", "_1280.jpg"), quality=92)
