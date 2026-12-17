# Monta o vídeo: cada plano = cena IA em camadas rígidas (câmera 3D sem derreter) + efeitos (poeira na luz,
# brasas, tremor de vela, grão, vinheta) + transição, com a trilha/narração do rei60.
# Uso: python3 montar.py <plano.json> <saida.mp4> [inicio_audio] [dur]
import sys, json, subprocess, numpy as np, cv2, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camadas3d as C
W, H, FPS = C.W, C.H, 24
AQ = os.path.dirname(os.path.abspath(__file__)); CEN = os.path.join(AQ, "..", "cenas")
plano = json.load(open(sys.argv[1])); OUT = sys.argv[2]
A0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
DUR = float(sys.argv[4]) if len(sys.argv) > 4 else plano[-1]["fim"]
AUDIO = os.path.join(AQ, "..", "..", "rei60", "som", "mix_norm.wav")
rng = np.random.default_rng(3)
lerp = lambda a, b, u: a + (b - a) * u
ease = lambda u: u * u * (3 - 2 * u)

# partículas fixas por plano (poeira/brasas)
def particulas(n, tipo):
    return dict(x=rng.uniform(0, W, n), y=rng.uniform(0, H, n), r=rng.uniform(1.5, 4.5, n),
                vx=rng.uniform(-12, 12, n), vy=(rng.uniform(-90, -30, n) if tipo == "brasa" else rng.uniform(-10, 10, n)),
                fase=rng.uniform(0, 6.28, n), tipo=tipo)

def desenha_part(img, P, t, forca=1.0):
    over = np.zeros_like(img)
    x = (P["x"] + P["vx"] * t + 20 * np.sin(t * 0.7 + P["fase"])) % W
    y = (P["y"] + P["vy"] * t) % H
    cor = (60, 150, 255) if P["tipo"] == "brasa" else (190, 225, 255)
    for xi, yi, ri, fi in zip(x, y, P["r"], P["fase"]):
        b = 0.5 + 0.5 * np.sin(t * 3 + fi)
        cv2.circle(over, (int(xi), int(yi)), int(ri), [c * b for c in cor], -1, cv2.LINE_AA)
    over = cv2.GaussianBlur(over, (0, 0), 1.6)
    return img + over * forca

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VINH = (1 - 0.55 * np.clip((((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.6)) ** 2), 0, 1) ** 1.5)[..., None]

def raios(img, t, cx, ang, forca):
    """feixes de luz suaves (sol pela janela) que pulsam devagar"""
    d = (XX - cx) * np.cos(ang) + YY * np.sin(ang)
    f = (0.5 + 0.5 * np.sin(d / 55 + t * 0.4)) * (0.5 + 0.5 * np.sin(d / 23 - t * 0.25))
    m = np.clip(1 - YY / H, 0, 1)
    return img + (f * m * forca)[..., None] * np.array([120, 200, 255], np.float32)

def render_plano(p, t_loc, dur, cache):
    u = ease(min(max(t_loc / dur, 0), 1))
    cam = p["cam"]
    z = lerp(cam["z"][0], cam["z"][1], u); ox = lerp(cam.get("x", [0, 0])[0], cam.get("x", [0, 0])[1], u)
    oy = lerp(cam.get("y", [0, 0])[0], cam.get("y", [0, 0])[1], u)
    resp = p.get("respira", 0) * np.sin(t_loc * 2 * np.pi / 3.2)
    img = C.quadro(cache["planos"], z, ox, oy, respira=resp, piv=tuple(p.get("piv", (0.5, 0.6))))
    fx = p.get("fx", [])
    if "raios" in fx: img = raios(img, t_loc, p.get("raio_x", W * 0.8), p.get("raio_ang", 0.35), 0.10)
    if "vela" in fx:  # luz de vela tremendo
        k = 1 + 0.045 * np.sin(t_loc * 13) * np.sin(t_loc * 7.3 + 1) + 0.02 * np.sin(t_loc * 23)
        img = img * k
    if "poeira" in fx: img = desenha_part(img, cache["poeira"], t_loc, 0.55)
    if "brasa" in fx: img = desenha_part(img, cache["brasa"], t_loc, 1.0)
    return img

caches = {}
for p in plano:
    caches[p["nome"]] = dict(planos=C.preparar(os.path.join(CEN, p["img"]), tuple(p.get("cortes", [0.45, 0.72])), p.get("casco", False)),
                             poeira=particulas(70, "poeira"), brasa=particulas(45, "brasa"))
    print("preparado", p["nome"], flush=True)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-ss", str(A0), "-t", str(DUR), "-i", AUDIO,
                       "-af", f"afade=t=out:st={DUR - 0.8}:d=0.8", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
XF = 0.35
for i in range(int(DUR * FPS)):
    t = i / FPS
    img = None
    for j, p in enumerate(plano):
        ini, fim = p["ini"], p["fim"]
        if t < ini - 1e-6 or t >= fim + XF: continue
        dur = fim - ini + XF
        fr = render_plano(p, t - ini, dur, caches[p["nome"]])
        if img is None: img = fr
        else:
            a = min(max((t - ini) / XF, 0), 1)  # dissolve do plano anterior para este
            img = img * (1 - a) + fr * a
    # grade de cor quente/contraste, vinheta, grão
    img = np.clip((img - 128) * 1.06 + 128, 0, 255) * VINH
    img += rng.normal(0, 5, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    # entrada e saída em preto
    a = min(t / 0.6, 1, (DUR - t) / 0.7)
    img *= max(a, 0)
    ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    if i % 48 == 0: print(f"{t:.1f}s", flush=True)
ff.stdin.close(); ff.wait(); print("ok", OUT)
