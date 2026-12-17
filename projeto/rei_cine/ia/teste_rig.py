# Teste de ~11 s: cenários IA + personagens IA animados por código (esqueleto), com narração e trilha do rei60.
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camadas3d as C, boneco as B
W, H, FPS = C.W, C.H, 24
AQ = os.path.dirname(os.path.abspath(__file__)); CEN = os.path.join(AQ, "..", "cenas")
cen = lambda n: os.path.join(CEN, n)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQ, "..", "teste_rig_10s.mp4")
DUR = 11.3
AUDIO = os.path.join(AQ, "..", "..", "rei60", "som", "mix_norm.wav")
rng = np.random.default_rng(5)
ease = lambda u: u * u * (3 - 2 * u)
cl = lambda u: min(max(u, 0.0), 1.0)
lerp = lambda a, b, u: a + (b - a) * u
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VINH = (1 - 0.55 * np.clip((((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.6)) ** 2), 0, 1) ** 1.5)[..., None]


def tinge(cor, al, tom, k=0.18):
    """integra o boneco na luz da cena"""
    return cor * (1 - k) + cor * (np.array(tom, np.float32) / 255.0) * k * 1.6


def sombra(img, cx, cy, rx, ry, forca=0.45):
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), ry * 0.6 + 2)
    return img * (1 - forca * m[..., None])


def poeira_luz(img, t, n=60, seed=1, cor=(190, 225, 255), forca=0.5):
    r = np.random.default_rng(seed); x = r.uniform(0, W, n); y = r.uniform(0, H, n); rr = r.uniform(1.5, 4, n); f = r.uniform(0, 6, n)
    over = np.zeros_like(img)
    for xi, yi, ri, fi in zip((x + 14 * np.sin(t * 0.6 + f) + 8 * t) % W, (y - 12 * t) % H, rr, f):
        cv2.circle(over, (int(xi), int(yi)), int(ri), [c * (0.5 + 0.5 * np.sin(t * 2.5 + fi)) for c in cor], -1, cv2.LINE_AA)
    return img + cv2.GaussianBlur(over, (0, 0), 1.5) * forca


# ---------------- plano 1: porto (gaivotas + navio balançando) ----------------
porto = C.preparar(cen("s1b.png"), (0.45, 0.72))
gaiv = [(rng.uniform(100, 1000), rng.uniform(250, 800), rng.uniform(18, 38), rng.uniform(0, 6), rng.uniform(40, 90)) for _ in range(9)]


def gaivota(img, x, y, s, fase):
    a = np.sin(fase) * 0.8
    p = lambda dx, dy: (int(x + dx * s), int(y + dy * s))
    pts = np.array([p(-1.0, -0.35 - a * 0.6), p(-0.45, -0.05 - a * 0.25), p(0, 0.08), p(0.45, -0.05 - a * 0.25), p(1.0, -0.35 - a * 0.6)], np.int32)
    cv2.polylines(img, [pts], False, (32, 28, 30), max(2, int(s * 0.13)), cv2.LINE_AA)


def plano_porto(t, d):
    u = ease(cl(t / d))
    nav = B._rot(1.3 * np.sin(t * 1.7), 1, 1, (300, 1500)); nav[1, 2] += 6 * np.sin(t * 1.7 + 1)
    img = C.quadro(porto, lerp(1.06, 1.2, u), lerp(-20, 20, u), lerp(50, -30, u), extra={2: nav})
    for (x0, y0, s, f, v) in gaiv:
        gaivota(img, (x0 + v * t) % (W + 100) - 50, y0 + 15 * np.sin(t * 0.9 + f), s, t * 9 + f)
    return poeira_luz(img, t, 40, 2, (150, 210, 255), 0.4)


# ---------------- plano 2: rei andando pelo salão (ciclo de caminhada de frente) ----------------
salao = C.preparar(cen("bg_salao.png"), (0.55,), casco=False)
REI = B.montar(cen("p_rei_b.png"))
CORO = B.objeto(cen(os.environ.get("COROA", "p_coroa2.png")), np.linalg.norm(REI["K"][3] - REI["K"][4]) * 1.25)


def pose_anda(ph, k=1.0):
    s = np.sin(ph); c = np.cos(ph)
    return {"coxa_e": (2 * s * k, 1, 1 - 0.08 * max(0, s) * k), "canela_e": (-3 * max(0, s) * k, 1, 1 - 0.03 * max(0, s) * k),
            "coxa_d": (2 * s * k, 1, 1 - 0.08 * max(0, -s) * k), "canela_d": (3 * max(0, -s) * k, 1, 1 - 0.03 * max(0, -s) * k),
            "braco_e": (-7 * s * k, 1, 1 - 0.04 * abs(s) * k), "ante_e": (-6 * k - 6 * max(0, -s) * k, 1, 1),
            "braco_d": (-7 * s * k, 1, 1 - 0.04 * abs(s) * k), "ante_d": (6 * k + 6 * max(0, s) * k, 1, 1),
            "tronco": (1.4 * s * k, 1, 1), "cabeca": (-1.6 * s * k + 1.0 * np.sin(ph * 0.5), 1, 1)}


def coroa_na_cabeca(cor, al, T, R, M_extra=None, inclina=0.0):
    tp = B.topo_cabeca(R); c, a = CORO if M_extra is None else M_extra
    ch, cw = a.shape
    L = np.float32([[1, 0, tp[0] - cw / 2], [0, 1, tp[1] - ch * 0.78], [0, 0, 1]])
    return B.colar(cor, al, (c, a), T["cabeca"] @ L)


def plano_salao(t, d):
    u = ease(cl(t / d))
    z = lerp(1.0, 1.08, u)
    img = C.quadro(salao, z, 0, 0, piv=(0.5, 0.55))
    pr = cl(t / d)  # avanço pelo tapete
    alt = lerp(760, 1180, pr); pe = lerp(1300, 1800, pr)
    ph = t * 2 * np.pi / 1.05
    bob = -abs(np.cos(ph)) * 0.012 * alt
    M0 = C.cam_M(z, 0, 0, 1.0, (0.5, 0.55)) @ B.tela(REI, 545, pe + bob, alt)
    img = sombra(img, *(C.cam_M(z, 0, 0, 1.0, (0.5, 0.55)) @ np.array([545, pe, 1]))[:2], alt * 0.2, alt * 0.035)
    cor, al, T = B.desenhar(REI, pose_anda(ph), M0, W, H, capa=10, t=t, devolver_T=True)
    cor, al = coroa_na_cabeca(cor, al, T, REI)
    cor = tinge(cor, al, (120, 170, 230))
    img = cor + img * (1 - al[..., None])
    # raios de sol pela janela + poeira
    return poeira_luz(img, t, 70, 3, (170, 215, 255), 0.55)


# ---------------- plano 3: close (pisca, ergue o queixo, respira, vela) ----------------
CL_PL, CL = B.retrato(cen("s3f.png"))


def plano_close(t, d):
    u = ease(cl(t / d))
    z = lerp(1.04, 1.13, u); ox = lerp(20, -20, u)
    img = C.quadro([CL_PL[0], (CL_PL[0][0], np.zeros((H, W), np.float32))], z, ox, 0, piv=(0.5, 0.35))
    pisc = max(0.0, 1 - abs(t - 0.75) / 0.09)
    pose = {"tronco": (0, 1, 1 + 0.006 * np.sin(t * 2 * np.pi / 3.0)),
            "cabeca": (lerp(2.0, -2.5, ease(cl((t - 0.2) / 1.2))), 1, 1)}
    M0 = C.cam_M(z, ox, 0, 1.0, (0.5, 0.35))
    cor, al = B.desenhar(CL, pose, M0, W, H, ordem=["tronco", "cabeca"], t=t, piscar=pisc)
    img = cor + img * (1 - al[..., None])
    k = 1 + 0.045 * np.sin(t * 13) * np.sin(t * 7.3 + 1) + 0.02 * np.sin(t * 23)
    return poeira_luz(img * k, t, 40, 4, (60, 150, 255), 0.9)


# ---------------- plano 4: coroação (bispo baixa a coroa na cabeça do menino) ----------------
sala = C.preparar(cen("bg_sala.png"), (0.6,))
MEN = B.montar(cen(os.environ.get("MENINO", "p_menino_b.png")), sentado=True)
BIS = B.montar(cen("p_bispo_b.png"))
CORO_M = B.objeto(cen(os.environ.get("COROA", "p_coroa2.png")), np.linalg.norm(MEN["K"][3] - MEN["K"][4]) * 1.15)


def plano_coroa(t, d):
    u = ease(cl(t / d))
    z = lerp(1.1, 1.0, u); oy = lerp(-15, 10, u)
    img = C.quadro(sala, z, 0, oy, piv=(0.5, 0.5))
    Mc = C.cam_M(z, 0, oy, 0.9, (0.5, 0.5))
    desce = ease(cl((t - 0.2) / 1.5))
    # bispo atrás, à direita: abençoa com a mão e acena com a cabeça
    pb = {"braco_d": (lerp(0, 22, ease(cl((t - 1.2) / 0.6))), 1, 1), "ante_d": (lerp(0, 18, ease(cl((t - 1.2) / 0.6))), 1, 1),
          "cabeca": (3 * np.sin(t * 1.3) + 5 * ease(cl((t - 1.5) / 0.5)), 1, 1), "tronco": (0, 1, 1 + 0.004 * np.sin(t * 3))}
    MB = Mc @ B.tela(BIS, 850, 1750, 1250)
    cb, ab = B.desenhar(BIS, pb, MB, W, H, piscar=max(0.0, 1 - abs(t - 0.9) / 0.08))
    # menino sentado, olha para cima seguindo a coroa
    ol = ease(cl((t - 0.3) / 0.7)) * (1 - 0.8 * ease(cl((t - 1.75) / 0.5)))
    pm = {"cabeca": (-5 * ol, 1, 1), "tronco": (0, 1, 1 + 0.005 * np.sin(t * 4)),
          "braco_e": (-3 * np.sin(t * 1.5), 1, 1), "braco_d": (3 * np.sin(t * 1.5 + 1), 1, 1)}
    MM = Mc @ B.tela(MEN, 470, 1850, 1180)
    cm, am, TM = B.desenhar(MEN, pm, MM, W, H, devolver_T=True, piscar=max(0.0, 1 - abs(t - 2.1) / 0.08))
    img = sombra(img, *(Mc @ np.array([470, 1850, 1]))[:2], 330, 45, 0.4)
    img = tinge(cb, ab, (90, 160, 240)) + img * (1 - ab[..., None])
    img = tinge(cm, am, (90, 160, 240)) + img * (1 - am[..., None])
    # coroa desce do alto, balançando, e assenta na cabeça
    c, a = CORO_M; ch, cw = a.shape
    tp = B.topo_cabeca(MEN)
    G = TM["cabeca"] @ np.float32([[1, 0, tp[0] - cw / 2], [0, 1, tp[1] - ch * 0.5], [0, 0, 1]])
    G = np.float32([[1, 0, 0], [0, 1, lerp(-900, 0, desce)], [0, 0, 1]]) @ G
    piv = G @ np.array([cw / 2, ch / 2, 1.0])
    G = B._rot(4 * np.sin(t * 3) * (1 - desce), 1, 1, piv[:2]) @ G
    if desce < 1:  # sombra da coroa na cabeça
        pass
    cc, aa = B.colar(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), (c, a), G)
    img = cc + img * (1 - aa[..., None])
    if desce > 0.98:  # brilho quando assenta
        g = max(0, 1 - (t - 1.7) / 0.7); ctr = G @ np.array([cw / 2, ch / 2, 1.0])
        img = img + g * 80 * np.exp(-(((XX - ctr[0]) ** 2 + (YY - ctr[1]) ** 2) / (2 * 170 ** 2)))[..., None] * np.array([0.6, 0.9, 1.0], np.float32)
    k = 1 + 0.035 * np.sin(t * 11) * np.sin(t * 6.1 + 1)
    return poeira_luz(img * k, t, 50, 5, (140, 205, 255), 0.5)


PLANOS = [(0.0, 4.3, plano_porto), (4.3, 7.2, plano_salao), (7.2, 8.9, plano_close), (8.9, 11.3, plano_coroa)]
XF = 0.3
so = os.environ.get("QUADROS")
if so:  # pré-visualização de quadros soltos
    ims = []
    for tt in map(float, so.split(",")):
        for a0, a1, f in PLANOS:
            if a0 <= tt < a1: ims.append(cv2.resize(np.clip(f(tt - a0, a1 - a0 + XF), 0, 255).astype(np.uint8), (360, 640)))
    cv2.imwrite(OUT, np.hstack(ims)); sys.exit()
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-t", str(DUR), "-i", AUDIO, "-af", f"afade=t=out:st={DUR - 0.8}:d=0.8", "-c:v", "libx264", "-crf", "18",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    t = i / FPS; img = None
    for a0, a1, f in PLANOS:
        if t < a0 or t >= a1 + XF: continue
        fr = f(t - a0, a1 - a0 + XF)
        img = fr if img is None else img * (1 - cl((t - a0) / XF)) + fr * cl((t - a0) / XF)
    img = np.clip((img - 128) * 1.06 + 128, 0, 255) * VINH
    img += rng.normal(0, 5, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    img *= max(min(t / 0.6, 1, (DUR - t) / 0.7), 0)
    ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    if i % 48 == 0: print(f"{t:.1f}s", flush=True)
ff.stdin.close(); ff.wait(); print("ok", OUT)
