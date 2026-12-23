"""Acúmulo entre quadros (como o TAA dos jogos), ampliação para 1080p e quadros intermediários por fluxo óptico."""
import cv2, numpy as np
def fluxo(a, b, rapido=False):
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setUseSpatialPropagation(True); g = lambda x: cv2.cvtColor(cv2.convertScaleAbs(x), cv2.COLOR_BGR2GRAY); return d.calc(g(a), g(b), None)
def malha(h, w): return np.stack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)), 2)
def leva(img, fl): h, w = fl.shape[:2]; m = malha(h, w) + fl; return cv2.remap(img, m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def taa(ant, cur, prox):
    """Média dos vizinhos alinhados, só onde eles concordam com o quadro atual."""
    c = cur.astype(np.float32); base = cv2.GaussianBlur(c, (0, 0), 1.2); soma = c.copy(); peso = np.ones(c.shape[:2], np.float32)
    lo = cv2.erode(cur, np.ones((3, 3), np.uint8)).astype(np.float32) - 7; hi = cv2.dilate(cur, np.ones((3, 3), np.uint8)).astype(np.float32) + 7
    for v in (ant, prox):
        if v is None: continue
        w = leva(v.astype(np.float32), fluxo(cur, v)); d = np.abs(cv2.GaussianBlur(w, (0, 0), 1.2) - base).max(2); k = np.exp(-(d / 9) ** 2); soma += np.clip(w, lo, hi) * k[..., None]; peso += k
    return np.clip(soma / peso[..., None], 0, 255)
def amplia(a, W=1080, H=1920):
    b = cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LANCZOS4); y = b @ np.array([.114, .587, .299], np.float32); f1 = y - cv2.GaussianBlur(y, (0, 0), 1.0); f2 = y - cv2.GaussianBlur(y, (0, 0), 2.4); return np.clip(b + (np.clip(f1 * .9, -14, 14) + np.clip(f2 * .35, -10, 10))[..., None], 0, 255)
