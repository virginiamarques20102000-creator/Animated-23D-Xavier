# Mapa de profundidade (Depth Anything V2 Small) para cada cena: ../cenas/<nome>_prof.png (branco = perto)
import sys, torch, numpy as np
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
proc = AutoImageProcessor.from_pretrained("/home/user/modelos/depth"); mod = AutoModelForDepthEstimation.from_pretrained("/home/user/modelos/depth")
for f in sys.argv[1:]:
    im = Image.open(f).convert("RGB")
    with torch.no_grad(): d = mod(**proc(images=im, return_tensors="pt")).predicted_depth[0].numpy()
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    Image.fromarray((d * 255).astype(np.uint8)).resize(im.size, Image.BICUBIC).save(f.replace(".png", "_prof.png")); print(f)
