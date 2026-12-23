"""montar.py QUADROS SAIDA a b — faixa [a,b) de quadros de 24/s vira vídeo 1080x1920 a 120/s (4 intermediários por par, sem misturar cortes)."""
import sys, os, subprocess, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fluido import *; from acabamento import acaba
cv2.setNumThreads(1)
CORTES = [0, 120, 245, 344, 447, 500, 570, 634, 701, 800, 938]; TOT = 938
d, sai, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
def le(q): return cv2.imread(f"{d}/{q:05d}.png")
def cena(q): return max(i for i, c in enumerate(CORTES[:-1]) if c <= q)
_c = {}
def limpo(q):
    if q not in _c: k = cena(q); v = lambda j: le(j) if 0 <= j < TOT and cena(j) == k else None; _c[q] = taa(le(q), *(v(q + j) for j in (-1, 1, -2, 2))).astype(np.uint8); [_c.pop(j) for j in list(_c) if j < q - 1]
    return _c[q]
def meio(A, B, fab, fba, s):
    """Quadro no instante s entre A e B: leva os dois lados até lá e escolhe o que é consistente."""
    # fluxo no instante s aproximado pelos dois sentidos
    f0 = -(1 - s) * s * fab + s * s * fba; f1 = (1 - s) ** 2 * fab - s * (1 - s) * fba
    a_ = leva(A, f0); b_ = leva(B, f1)
    dif = np.abs(a_ - b_).max(2); dif = cv2.GaussianBlur(dif, (0, 0), 2); k = np.clip((dif - 18) / 40, 0, 1); w = s * (1 - k) + (1.0 if s > .5 else 0.0) * k; w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.5)[..., None]; return a_ * (1 - w) + b_ * w
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "120", "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-threads", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", sai], stdin=subprocess.PIPE)
for q in range(a, b):
    A = limpo(q); ult = q + 1 >= TOT or cena(q + 1) != cena(q)
    if not ult: B = limpo(q + 1); fab, fba = fluxo(A, B), fluxo(B, A); Af, Bf = A.astype(np.float32), B.astype(np.float32)
    elif q > 0: ZA = limpo(q - 1) if q - 1 >= a else taa(le(q - 1), le(q)).astype(np.uint8); fz = fluxo(A, ZA)   # último do plano: continua o movimento
    for k in range(5):
        s = k / 5
        if k == 0: m = A
        elif not ult: m = meio(Af, Bf, fab, fba, s)
        else: m = leva(A.astype(np.float32), fz * s)
        p.stdin.write(acaba(amplia(m).astype(np.uint8), q * 5 + k).tobytes())
p.stdin.close(); p.wait(); print("ok", a, b)
