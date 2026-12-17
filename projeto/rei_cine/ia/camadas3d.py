# Câmera 3D SEM deformar: a cena é cortada em 3 planos rígidos pela profundidade
# (fundo, meio, frente). Cada plano anda e cresce inteiro, como recortes de papel em profundidade,
# então rosto e corpo nunca derretem. O buraco atrás de cada plano é preenchido (push-pull).
import numpy as np, cv2

W, H = 1080, 1920


def preencher(img, buraco):
    """Preenche pixels de 'buraco' com a média borrada dos vizinhos (pirâmide push-pull)."""
    img = img.astype(np.float32); m = (~buraco).astype(np.float32)
    niveis = []
    a, w = img * m[..., None], m.copy()
    while min(a.shape[:2]) > 8:
        niveis.append((a, w))
        a = cv2.pyrDown(a); w = cv2.pyrDown(w)
    cor = a / np.maximum(w, 1e-4)[..., None]
    for a, w in reversed(niveis):
        cor = cv2.resize(cor, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
        ww = np.clip(w * 4, 0, 1)[..., None]
        cor = a / np.maximum(w, 1e-4)[..., None] * ww + cor * (1 - ww)
    out = img.copy(); out[buraco] = cor[buraco]
    return out


def preparar(img_path, cortes=(0.45, 0.72), casco=False, H_=H, W_=W):
    im = cv2.imread(img_path); d = cv2.imread(img_path.replace(".png", "_prof.png"), 0).astype(np.float32) / 255
    # cobre o quadro 1080x1920 (crop central)
    s = max(W_ / im.shape[1], H_ / im.shape[0])
    im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); d = cv2.resize(d, (im.shape[1], im.shape[0]))
    y0 = (im.shape[0] - H_) // 2; x0 = (im.shape[1] - W_) // 2
    im = im[y0:y0 + H_, x0:x0 + W_]; d = d[y0:y0 + H_, x0:x0 + W_]
    d = cv2.medianBlur((d * 255).astype(np.uint8), 15).astype(np.float32) / 255
    camadas = []
    for k, c in enumerate(cortes):
        m = (d > c).astype(np.uint8)
        # fecha buracos e tira ilhas pequenas: o personagem vira uma peça só
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < 4000: m[lab == i] = 0
        if casco:  # cada coluna vira cheia entre o 1º e o último pixel: pescoço/cintura não se soltam
            tem = m.any(0); top = m.argmax(0); bot = H_ - 1 - m[::-1].argmax(0)
            r = np.arange(H_)[:, None]
            m = (tem[None] & (r >= top[None]) & (r <= bot[None])).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
        camadas.append(m.astype(bool))
    # plano k = pixels com profundidade >= corte k; o que fica atrás do plano seguinte é preenchido
    planos = []
    base = preencher(im, cv2.dilate(camadas[0].astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool))
    planos.append((base, np.ones((H_, W_), np.float32)))
    for k, m in enumerate(camadas):
        cor = im.astype(np.float32)
        if k + 1 < len(camadas):
            cor = preencher(im, cv2.dilate(camadas[k + 1].astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool))
        a = cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5) / 255
        planos.append((cor, a))
    return planos


def cam_M(z, ox, oy, f, piv=(0.5, 0.6)):
    """matriz 3x3 da câmera para um objeto na profundidade f (0 fundo, 1 frente)"""
    zz = 1 + (z - 1) * (0.35 + 0.9 * f); px, py = W * piv[0], H * piv[1]
    return np.float32([[zz, 0, px - zz * px + ox * (0.25 + 0.75 * f)], [0, zz, py - zz * py + oy * (0.25 + 0.75 * f)], [0, 0, 1]])


def quadro(planos, z, ox, oy, respira=0.0, piv=(0.5, 0.6), extra=None):
    """z: zoom da câmera; ox, oy: deslocamento (px no plano da frente). Planos perto andam/crescem mais."""
    n = len(planos); out = None
    for k, (cor, a) in enumerate(planos):
        f = k / (n - 1)                     # 0 = fundo, 1 = frente
        zz = 1 + (z - 1) * (0.35 + 0.9 * f)
        sy = 1 + respira * f if k == n - 1 else 1
        px, py = W * piv[0], H * piv[1]
        M = np.float32([[zz, 0, px - zz * px + ox * (0.25 + 0.75 * f)],
                        [0, zz * sy, py - zz * sy * py + oy * (0.25 + 0.75 * f)]])
        if extra and k in extra: M = (np.vstack([M, [0, 0, 1]]) @ extra[k])[:2].astype(np.float32)
        c = cv2.warpAffine(cor, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if out is None: out = c; continue
        aa = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)[..., None]
        out = c * aa + out * (1 - aa)
    return out
