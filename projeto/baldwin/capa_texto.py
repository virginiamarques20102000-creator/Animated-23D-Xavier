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
a = bloco("THE LEPER KING", FS, 118, None, 10, 0.92, grad=((255, 236, 170), (232, 160, 40)))
b = bloco("375", F, 520, None, 22, 0.9, grad=((255, 255, 255), (214, 220, 228)))
c = bloco("vs 26,000", F, 230, None, 16, 0.86, grad=((255, 90, 50), (190, 20, 20)))
X = 120 if lado == "esq" else W - 120 - max(a.width, b.width, c.width)
poe(a, X + 8, 110, (255, 150, 40, 160)); poe(b, X, 230, (255, 220, 180, 120)); poe(c, X + 6, 230 + b.height - 30, (255, 60, 20, 180))
im.convert("RGB").save(sai, quality=93)
im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(sai.replace(".jpg", "_1280.jpg"), quality=92)
