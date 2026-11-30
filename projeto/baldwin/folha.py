# folha de contato: fundo + frente de cada placa, com o número
import sys, os
from PIL import Image, ImageDraw
ids = [int(x) for x in sys.argv[2].split(",")]; out = sys.argv[1]; W, H = 480, 270; cols = 4
rows = (len(ids) + cols - 1) // cols; sheet = Image.new("RGB", (W * cols, H * rows), "black"); d = ImageDraw.Draw(sheet)
for k, i in enumerate(ids):
    n = f"cena/placas/{i:03d}"
    if not os.path.exists(n + "_b.jpg"): continue
    b = Image.open(n + "_b.jpg").convert("RGBA"); f = Image.open(n + "_f.png").convert("RGBA"); b.alpha_composite(f)
    w, h = b.size; cw, ch = int(w / 1.3), int(h / 1.3); b = b.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2)).resize((W, H))
    sheet.paste(b.convert("RGB"), ((k % cols) * W, (k // cols) * H)); d.text(((k % cols) * W + 8, (k // cols) * H + 6), str(i), fill="yellow")
sheet.save(out, quality=85)
