# Desenho de giz de cera do Pedro: um balão de ar quente levando o bezerro Bolota sobre a fazenda.
from PIL import Image, ImageDraw
import random, math, sys
random.seed(3)
W, H = 768, 1024
im = Image.new("RGB", (W, H), (250, 246, 236)); d = ImageDraw.Draw(im)
def crayon_line(pts, col, w=9, jit=3):
  for k in range(3):
    q = [(x + random.uniform(-jit, jit), y + random.uniform(-jit, jit)) for x, y in pts]
    d.line(q, fill=col, width=max(2, w - 2 * k), joint="curve")
def scribble_fill(poly_fn, box, col, step=7):
  x0, y0, x1, y1 = box
  for y in range(y0, y1, step):
    xs = [x for x in range(x0, x1, 3) if poly_fn(x, y)]
    if xs: crayon_line([(xs[0], y), (xs[-1], y + random.uniform(-4, 4))], col, 6, 2)
# céu e nuvens
for y in range(0, 420, 9): crayon_line([(10, y), (W - 10, y + random.uniform(-6, 6))], (150, 200, 240), 5, 3)
for cx, cy in [(150, 120), (600, 90), (560, 300)]:
  for k in range(5): d.ellipse([cx - 60 + k * 25, cy - 25 - (k % 2) * 15, cx + k * 25, cy + 25], fill=(255, 255, 255), outline=(120, 170, 220), width=3)
# sol
d.ellipse([40, 30, 150, 140], fill=(255, 210, 60)); 
for a in range(0, 360, 30): r = math.radians(a); crayon_line([(95 + 65 * math.cos(r), 85 + 65 * math.sin(r)), (95 + 95 * math.cos(r), 85 + 95 * math.sin(r))], (250, 170, 40), 7)
# morro verde
scribble_fill(lambda x, y: y > 760 - 90 * math.sin(x / W * math.pi) , (0, 600, W, H), (90, 180, 70))
# cerca
for x in range(30, W, 70): crayon_line([(x, 900), (x, 820)], (150, 90, 40), 8)
crayon_line([(20, 840), (W - 20, 845)], (150, 90, 40), 7); crayon_line([(20, 880), (W - 20, 878)], (150, 90, 40), 7)
# balão listrado
cx, cy, r = 400, 330, 175
for i in range(6):
  col = [(230, 60, 60), (255, 200, 40), (60, 130, 220), (230, 60, 60), (255, 200, 40), (60, 130, 220)][i]
  a0, a1 = -math.pi + i * math.pi / 6 - math.pi / 2 + math.pi / 2, 0
  scribble_fill(lambda x, y, i=i: (x - cx) ** 2 / r ** 2 + (y - cy) ** 2 / (r * 1.1) ** 2 < 1 and int((x - cx + r) / (2 * r / 6)) == i, (cx - r, cy - int(r * 1.1), cx + r, cy + int(r * 1.1)), col, 6)
d.ellipse([cx - r, cy - r * 1.1, cx + r, cy + r * 1.1], outline=(60, 40, 40), width=6)
# cordas e cesto
for dx in (-110, -40, 40, 110): crayon_line([(cx + dx, cy + 150), (cx + dx * 0.45, cy + 280)], (80, 60, 40), 4)
scribble_fill(lambda x, y: True, (cx - 70, cy + 280, cx + 70, cy + 360), (170, 110, 50), 6)
d.rectangle([cx - 70, cy + 280, cx + 70, cy + 360], outline=(90, 50, 20), width=5)
# bezerro Bolota no cesto: cabeça preta, topete azul, chupeta azul
d.ellipse([cx - 45, cy + 205, cx + 45, cy + 290], fill=(30, 30, 35))
for s in (-1, 1): d.ellipse([cx + s * 45 - 22, cy + 220, cx + s * 45 + 22, cy + 245], fill=(240, 160, 170), outline=(30, 30, 35), width=4)
for s in (-1, 1): d.ellipse([cx + s * 18 - 11, cy + 232, cx + s * 18 + 11, cy + 254], fill=(255, 255, 255)); d.ellipse([cx + s * 18 - 5, cy + 238, cx + s * 18 + 5, cy + 250], fill=(0, 0, 0))
crayon_line([(cx - 20, cy + 205), (cx, cy + 180), (cx + 15, cy + 205)], (40, 110, 230), 10)
d.ellipse([cx - 14, cy + 262, cx + 14, cy + 284], fill=(60, 140, 240), outline=(20, 60, 150), width=3)
# coração e passarinhos
for bx, by in [(640, 480), (690, 440)]: crayon_line([(bx - 20, by), (bx, by + 10), (bx + 20, by)], (40, 40, 40), 5)
im.save(sys.argv[1])
