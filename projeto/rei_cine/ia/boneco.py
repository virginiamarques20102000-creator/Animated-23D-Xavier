# Boneco por código a partir de um personagem desenhado pela IA (fundo liso):
# 1) recorta do fundo  2) acha as articulações (ViTPose)  3) corta em peças (cabeça, tronco, braço, antebraço, coxa, canela)
# 4) anima cada peça girando/escalando em torno da sua junta, em hierarquia (tronco > cabeça/braços/pernas).
# Peças rígidas: o rosto nunca deforma. Piscar e capa balançando também são feitos por código.
import numpy as np, cv2, json, os

# COCO: 0 nariz 1/2 olhos 3/4 orelhas 5/6 ombros 7/8 cotovelos 9/10 punhos 11/12 quadris 13/14 joelhos 15/16 tornozelos
_pose = None


def articulacoes(rgb, caixa):
    global _pose
    import torch
    from transformers import AutoProcessor, VitPoseForPoseEstimation
    if _pose is None:
        _pose = (AutoProcessor.from_pretrained("/home/user/modelos/vitpose"),
                 VitPoseForPoseEstimation.from_pretrained("/home/user/modelos/vitpose"))
    proc, mod = _pose
    from PIL import Image
    ent = proc(Image.fromarray(rgb), boxes=[[caixa]], return_tensors="pt")
    with torch.no_grad(): out = mod(**ent)
    r = proc.post_process_pose_estimation(out, boxes=[[caixa]])[0][0]
    return r["keypoints"].numpy(), r["scores"].numpy()


def recortar(bgr, dif=5):
    """máscara do personagem: inunda o fundo a partir das bordas (passo a passo entre vizinhos, para no contorno)"""
    h, w = bgr.shape[:2]
    suave = cv2.bilateralFilter(bgr, 7, 30, 7)
    mk = np.zeros((h + 2, w + 2), np.uint8)
    seeds = [(x, 0) for x in range(0, w, 16)] + [(x, h - 1) for x in range(0, w, 16)] + \
            [(0, y) for y in range(0, h, 16)] + [(w - 1, y) for y in range(0, h, 16)]
    for sx, sy in seeds:
        if mk[sy + 1, sx + 1]: continue
        if suave[sy, sx].astype(int).sum() < 200: continue  # semente escura = é personagem tocando a borda
        cv2.floodFill(suave, mk, (sx, sy), 0, (dif,) * 3, (dif,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    m = (mk[1:-1, 1:-1] == 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, cc, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1: m = (cc == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    fundo = np.median(cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[mk[1:-1, 1:-1] > 0].reshape(-1, 3).astype(np.float32), 0)
    inv = (1 - m).astype(np.uint8); n, cc, st, _ = cv2.connectedComponentsWithStats(inv)
    ids = set(np.unique(np.concatenate([cc[0], cc[-1], cc[:, 0], cc[:, -1]])))
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    for i in range(1, n):
        if i in ids: continue
        sel = cc == i
        hs = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[sel]
        if st[i, cv2.CC_STAT_AREA] > 300 and (np.linalg.norm(lab[sel].mean(0) - fundo) < 22 or
                                              (hs[:, 1].mean() < 40 and hs[:, 2].mean() > 150)): continue  # buraco de fundo
        m[sel] = 1
    # região clara colada ao fundo cercada pelo contorno: inunda também a partir de dentro dos buracos grandes
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.7)
    return m.astype(bool), a


def dist_seg(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab + 1e-6), 0, 1)
    return np.linalg.norm(P - (a + t[..., None] * ab), axis=-1)


# peça: (nome, junta-pai(pivô), ponta, pai, peso da distância)
def montar(img_path, cache=None, sentado=False):
    cache = cache or img_path.replace(".png", "_rig.npz")
    bgr = cv2.imread(img_path); h, w = bgr.shape[:2]
    mf = img_path.replace(".png", "_mask.png")
    if os.path.exists(mf):
        m = cv2.imread(mf, 0) > 127; alfa = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.7)
    else:
        m, alfa = recortar(bgr)
    ys, xs = np.nonzero(m); caixa = [float(xs.min()), float(ys.min()), float(xs.max() - xs.min()), float(ys.max() - ys.min())]
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(img_path):
        k = np.load(cache)["k"]
    else:
        k, s = articulacoes(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), caixa); np.savez(cache, k=k, s=s)
    K = {i: k[i].astype(np.float32) for i in range(17)}
    # sombra no chão (cinza claro abaixo dos tornozelos) não é personagem
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV); yc = int(max(K[15][1], K[16][1]) + 0.08 * np.linalg.norm(K[5] - K[6]))
    if yc < h and not sentado:
        z = np.zeros_like(m); z[yc:] = True
        som = z & (hsv[..., 1] < 45) & (hsv[..., 2] > 100)
        m = m & ~som; m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)
        # claro e sem cor encostado no lado de fora (vão entre as pernas) = fundo
        cand = (m & (hsv[..., 1] < 40) & (hsv[..., 2] > 150)).astype(np.uint8)
        n_, cc_, st_, _ = cv2.connectedComponentsWithStats(cand)
        fora = cv2.dilate((~m).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        for i in range(1, n_):
            sel = cc_ == i
            if st_[i, cv2.CC_STAT_AREA] > 200 and (sel & fora).sum() > 0.15 * np.sqrt(st_[i, cv2.CC_STAT_AREA]) * 4: m = m & ~sel
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)
        alfa = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.7)
    ombro = (K[5] + K[6]) / 2; quadril = (K[11] + K[12]) / 2
    pesc = ombro + (K[0] - ombro) * 0.35
    topo = K[0] + (K[0] - pesc) * 2.2
    ossos = {
        "tronco": (quadril, pesc, None, 0.55),
        "cabeca": (pesc, topo, "tronco", 0.75),
        "braco_e": (K[5], K[7], "tronco", 1.0), "ante_e": (K[7], K[9] + (K[9] - K[7]) * 0.35, "braco_e", 1.0),
        "braco_d": (K[6], K[8], "tronco", 1.0), "ante_d": (K[8], K[10] + (K[10] - K[8]) * 0.35, "braco_d", 1.0),
        "coxa_e": (K[11], K[13], "tronco", 1.0), "canela_e": (K[13], K[15] + (K[15] - K[13]) * 0.3, "coxa_e", 1.0),
        "coxa_d": (K[12], K[14], "tronco", 1.0), "canela_d": (K[14], K[16] + (K[16] - K[14]) * 0.3, "coxa_d", 1.0),
    }
    if sentado:  # sentado: pernas ficam no tronco
        for n in ["coxa_e", "canela_e", "coxa_d", "canela_d"]: ossos.pop(n)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); P = np.stack([xx, yy], -1)
    nomes = list(ossos); D = np.stack([dist_seg(P, ossos[n][0], ossos[n][1]) * ossos[n][3] for n in nomes])
    larg = np.linalg.norm(K[5] - K[6])  # largura dos ombros = escala do corpo
    esp = {"braco": 0.20, "ante": 0.19, "coxa": 0.24, "canela": 0.20}
    for i, n in enumerate(nomes):
        if n in ("tronco", "cabeca"): continue
        D[i][D[i] > esp[n.split("_")[0]] * larg] = 1e9  # fora da espessura do membro: não é dele
    dono = np.argmin(D, 0)
    pecas = {}
    for i, n in enumerate(nomes):
        piv = ossos[n][0]
        mm = (dono == i) & m
        if ossos[n][2]:  # sobra um disco na junta para não abrir buraco ao girar
            r = max(8, 0.45 * np.linalg.norm(ossos[n][1] - ossos[n][0]) * 0.35)
            disco = ((xx - piv[0]) ** 2 + (yy - piv[1]) ** 2) < r * r
            mm = mm | (disco & m & (D[nomes.index(ossos[n][2])] < D[i] * 1.6))
        mm = cv2.dilate(mm.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & m  # sobreposição cobre emendas
        pecas[n] = dict(piv=piv, pai=ossos[n][2], mm=mm)
    # cor de cada peça: onde um filho cobria o pai, o pai recebe preenchimento (aparece só quando o filho se move)
    from camadas3d import preencher
    filhos = {}
    for n, p in pecas.items():
        if p["pai"] and ORDEM.index(n) > ORDEM.index(p["pai"]): filhos.setdefault(p["pai"], []).append(n)
    base = bgr.astype(np.float32)
    for n, p in pecas.items():
        cob = np.zeros_like(m)
        for f in filhos.get(n, []): cob |= pecas[f]["mm"]
        cob &= m & ~cv2.erode(p["mm"].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) if False else cob & m
        if cob.any() and not n.startswith("coxa"):
            buraco = cv2.erode(cob.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
            fora = ~m
            p["cor"] = preencher(base, buraco | fora) if buraco.any() else base
            p["mm"] = p["mm"] | cob
        else:
            p["cor"] = base
        p["a"] = alfa * cv2.GaussianBlur(p["mm"].astype(np.float32), (0, 0), 0.6)
    return dict(bgr=bgr.astype(np.float32), pecas=pecas, K=K, w=w, h=h, quadril=quadril, pesc=pesc, caixa=caixa,
                pele=None)


ORDEM = ["coxa_e", "canela_e", "coxa_d", "canela_d", "tronco", "cabeca", "braco_e", "ante_e", "braco_d", "ante_d"]


def _rot(ang, sx=1.0, sy=1.0, piv=(0, 0)):
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    A = np.array([[c * sx, -s * sy], [s * sx, c * sy]], np.float32)
    t = np.array(piv, np.float32) - A @ np.array(piv, np.float32)
    return np.vstack([np.hstack([A, t[:, None]]), [0, 0, 1]]).astype(np.float32)


def desenhar(R, pose, M0, W, H, ordem=None, capa=0.0, t=0.0, piscar=0.0, devolver_T=False):
    """pose: {peça: (ang, sx, sy)}; M0: 3x3 do boneco para a tela. Devolve (cor premult, alfa) na tela."""
    glob = {}
    def T(n):
        if n in glob: return glob[n]
        p = R["pecas"][n]; ang, sx, sy = pose.get(n, (0, 1, 1))
        L = _rot(ang, sx, sy, p["piv"])
        G = (T(p["pai"]) if p["pai"] else M0) @ L
        glob[n] = G; return G
    cor = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    bgr = R["bgr"]
    if piscar > 0: bgr = _piscar(R, piscar)
    for n in R["pecas"]: T(n)
    for n in (ordem or ORDEM):
        if n not in R["pecas"]: continue
        p = R["pecas"][n]; G = T(n)[:2]
        src, a = (bgr if piscar > 0 and n == "cabeca" else p["cor"]), p["a"]
        if n == "tronco" and capa:  # capa/barra da roupa balança abaixo do quadril
            src, a = _balanca(R, bgr, a, capa, t)
        c = cv2.warpAffine(src * a[..., None], G, (W, H), flags=cv2.INTER_LINEAR)
        aa = cv2.warpAffine(a, G, (W, H), flags=cv2.INTER_LINEAR)
        cor = c + cor * (1 - aa[..., None]); al = aa + al * (1 - aa)
    return (cor, al, glob) if devolver_T else (cor, al)


def _balanca(R, bgr, a, amp, t):
    h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    y0 = R["quadril"][1]; k = np.clip((yy - y0) / (h - y0), 0, 1) ** 1.6
    dx = amp * k * np.sin(t * 2.4 + yy / 90.0)
    mx, my = xx - dx, yy
    return cv2.remap(bgr, mx, my, cv2.INTER_LINEAR), cv2.remap(a, mx, my, cv2.INTER_LINEAR)


def _piscar(R, f):
    """fecha as pálpebras: pinta pele por cima dos olhos (f=0 aberto, 1 fechado)"""
    img = R["bgr"].copy(); K = R["K"]
    de = np.linalg.norm(K[1] - K[2]); rx = de * 0.30; ry = de * 0.20
    for i in (1, 2):
        x, y = K[i]
        pele = np.median(R["bgr"][int(y - ry * 2.6):int(y - ry * 1.6), int(x - rx * 0.5):int(x + rx * 0.5)].reshape(-1, 3), 0)
        hh = ry * f
        cv2.ellipse(img, (int(x), int(y - ry + hh / 2)), (int(rx), max(1, int(hh / 2 + ry * 0.15 * f))), 0, 0, 360, pele.tolist(), -1, cv2.LINE_AA)
        if f > 0.6:
            cv2.ellipse(img, (int(x), int(y + ry * 0.2)), (int(rx), int(ry * 0.35)), 0, 10, 170, (25, 20, 20), max(2, int(de * 0.025)), cv2.LINE_AA)
    return img


def tela(R, cx, base_y, altura):
    """matriz que põe o boneco com os pés (base da caixa) em (cx, base_y) com a altura dada em px"""
    x, y, w, h = R["caixa"]; s = altura / h
    return np.array([[s, 0, cx - s * (x + w / 2)], [0, s, base_y - s * (y + h)], [0, 0, 1]], np.float32)


def retrato(img_path, corte=0.5):
    """Close: cena inteira (com cenário). O primeiro plano (pela profundidade) vira tronco + cabeça rígidos.
    Devolve (planos_do_fundo, R) — o fundo é um plano só, já preenchido atrás do personagem."""
    import camadas3d as C
    pl = C.preparar(img_path, (corte,), casco=True)
    fundo, (cor, a) = pl[0], pl[1]
    bgr = cor.astype(np.uint8); m = a > 0.5
    ys, xs = np.nonzero(m); caixa = [float(xs.min()), float(ys.min()), float(xs.max() - xs.min()), float(ys.max() - ys.min())]
    k, _ = articulacoes(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), caixa)
    K = {i: k[i].astype(np.float32) for i in range(17)}
    ombro = (K[5] + K[6]) / 2
    pesc = ombro + (K[0] - ombro) * 0.45
    hh, ww = m.shape; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    # linha do pescoço levemente curva; cabeça = acima dela e dentro de uma elipse em volta do rosto
    de = np.linalg.norm(K[3] - K[4]) if np.linalg.norm(K[3] - K[4]) > 10 else np.linalg.norm(K[1] - K[2]) * 2.6
    elip = ((xx - K[0][0]) / (de * 0.95)) ** 2 + ((yy - (K[0][1] - de * 0.25)) / (de * 1.25)) ** 2 < 1
    cab = m & (yy < pesc[1]) & elip
    cab = cv2.morphologyEx(cab.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)).astype(bool)
    cab_d = cv2.dilate(cab.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & m
    from camadas3d import preencher
    corf = cor.astype(np.float32)
    tron_cor = preencher(corf, cv2.erode(cab.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool))
    pecas = {"tronco": dict(piv=(ombro + pesc) / 2, pai=None, cor=tron_cor, a=a.copy()),
             "cabeca": dict(piv=pesc, pai="tronco", cor=corf, a=a * cv2.GaussianBlur(cab_d.astype(np.float32), (0, 0), 1.2))}
    R = dict(bgr=corf, pecas=pecas, K=K, w=ww, h=hh, quadril=np.array([0, hh * 2], np.float32), pesc=pesc, caixa=caixa)
    return [fundo, pl[1]], R


def objeto(img_path, largura_px):
    """recorta um objeto (coroa) do fundo liso; devolve (cor, alfa) já na largura pedida"""
    bgr = cv2.imread(img_path); m, a = recortar(bgr)
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    c = bgr[y0:y1, x0:x1].astype(np.float32); a = a[y0:y1, x0:x1]
    s = largura_px / c.shape[1]
    return cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)


def colar(cor, al, obj, M):
    """desenha objeto (cor, alfa) com matriz 3x3 M por cima de (cor, al) premultiplicado"""
    H, W = al.shape; c, a = obj
    cc = cv2.warpAffine(c * a[..., None], M[:2], (W, H), flags=cv2.INTER_LINEAR)
    aa = cv2.warpAffine(a, M[:2], (W, H), flags=cv2.INTER_LINEAR)
    return cc + cor * (1 - aa[..., None]), aa + al * (1 - aa)


def topo_cabeca(R):
    """ponto do alto da cabeça (no espaço da imagem do boneco)"""
    a = R["pecas"]["cabeca"]["a"] > 0.5; ys, xs = np.nonzero(a)
    y0 = ys.min(); sel = ys < y0 + 12
    return np.array([xs[sel].mean(), y0], np.float32)
