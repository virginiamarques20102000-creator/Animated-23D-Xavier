"""acabamento.py ENTRADA SAIDA — brilho das luzes, cor viva, nitidez, vinheta e grão leve."""
import sys, cv2, numpy as np
_v = {}; _g = []
def _bl(x, s):
    """Desfoque largo em escala menor: mesmo resultado, muito mais rápido."""
    e = max(1, int(s // 4)); H, W = x.shape[:2]
    if e == 1: return cv2.GaussianBlur(x, (0, 0), s)
    return cv2.resize(cv2.GaussianBlur(cv2.resize(x, (W // e, H // e), interpolation=cv2.INTER_AREA), (0, 0), s / e), (W, H), interpolation=cv2.INTER_LINEAR)
def _vinheta(H, W):
    if (H, W) not in _v: yy, xx = np.mgrid[0:H, 0:W]; d = ((xx / W - .5) ** 2 * 1.1 + (yy / H - .5) ** 2) ** .5; _v[H, W] = (1 - .30 * np.clip(d - .32, 0, 1) ** 1.3 * 2).astype(np.float32)[..., None]
    return _v[H, W]
def _grao(sem, H, W):
    if not _g: _g.append(np.random.default_rng(1).normal(0, 1, (H + 512, W + 512)).astype(np.float32))
    y, x = np.random.default_rng(sem).integers(0, 512, 2); return _g[0][y:y + H, x:x + W, None]
def acaba(a, sem=0, graos=.009):
    a = a.astype(np.float32) / 255; H, W = a.shape[:2]; k = W / 1080; l = cv2.pow(a, 2.2)
    br = np.clip(l - .55, 0, None) * 1.6; b = sum(_bl(br, s * k) * w for s, w in ((6, .40), (22, .34), (70, .30))); l = l + b
    a = cv2.pow(np.clip(l / (1 + np.clip(l - .8, 0, None) * .5), 0, 1), 1 / 2.2)
    a = a + (a - cv2.GaussianBlur(a, (0, 0), 1.3 * k)) * .45
    y = a @ np.array([.114, .587, .299], np.float32); s = a.max(2) - a.min(2); a = y[..., None] + (a - y[..., None]) * (1 + .26 * (1 - s))[..., None]
    a = np.clip(a, 0, 1); a = a + .10 * (a * a * (3 - 2 * a) - a)
    a *= _vinheta(H, W); a += graos * _grao(sem, H, W); return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__": cv2.imwrite(sys.argv[2], acaba(cv2.imread(sys.argv[1])))
