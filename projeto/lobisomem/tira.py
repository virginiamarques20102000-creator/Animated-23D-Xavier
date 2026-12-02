# junta as fotos de uma pasta em uma folha (ordem do nome; t12.34 -> por tempo)
import sys, glob, re
from PIL import Image
d = sys.argv[1]; cols = int(sys.argv[2]) if len(sys.argv) > 2 else 4; W = 480; H = 270
fs = [f for f in glob.glob(d + "/*.jpg") if "folha" not in f]; fs.sort(key=lambda f: float(re.sub(r"[^0-9.]", "", f.split("/")[-1][:-4]) or 0))
rows = (len(fs) + cols - 1) // cols; im = Image.new("RGB", (W * cols, H * rows))
for i, f in enumerate(fs): im.paste(Image.open(f).resize((W, H)), ((i % cols) * W, (i // cols) * H))
im.save(d + "/folha.jpg", quality=82); print(len(fs))
