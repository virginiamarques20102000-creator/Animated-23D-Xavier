"""acabamento.py ENTRADA SAIDA — brilho das luzes, cor viva, nitidez, vinheta e grão leve."""
import sys, cv2, numpy as np
def acaba(a, sem=0, graos=.009):
    a = a.astype(np.float32) / 255; H, W = a.shape[:2]; k = W / 1080; l = a ** 2.2
    br = np.clip(l - .55, 0, None) * 1.6; b = sum(cv2.GaussianBlur(br, (0, 0), s * k) * w for s, w in ((6, .40), (22, .34), (70, .30))); l = l + b
    a = np.clip(l / (1 + np.clip(l - .8, 0, None) * .5), 0, 1) ** (1 / 2.2)
    a = a + (a - cv2.GaussianBlur(a, (0, 0), 1.3 * k)) * .45
    y = a @ np.array([.114, .587, .299], np.float32); s = a.max(2) - a.min(2); a = y[..., None] + (a - y[..., None]) * (1 + .26 * (1 - s))[..., None]
    a = np.clip(a, 0, 1); a = a + .10 * (a * a * (3 - 2 * a) - a)
    yy, xx = np.mgrid[0:H, 0:W]; d = ((xx / W - .5) ** 2 * 1.1 + (yy / H - .5) ** 2) ** .5; a *= (1 - .30 * np.clip(d - .32, 0, 1) ** 1.3 * 2)[..., None]
    a += np.random.default_rng(sem).normal(0, graos, (H, W, 1)); return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__": cv2.imwrite(sys.argv[2], acaba(cv2.imread(sys.argv[1])))
