# Mão direita realista (SDF) em várias poses. Unidades: metros.
# Eixos locais: punho na origem, dedos para -z, dorso para +y, polegar para -x (mão direita, palma para baixo).
import numpy as np, sys
from sdf import *

CM = 0.01
# dedos: base (x, z), comprimentos das 3 falanges, raio na base, abertura (graus)
DEDOS = {
    "indicador": ((-2.75, -9.3), (4.6, 2.6, 2.1), 0.95, -5),
    "medio":     ((-0.9, -9.8), (5.0, 3.0, 2.3), 0.98, -1),
    "anelar":    ((0.95, -9.5), (4.6, 2.8, 2.2), 0.92, 3),
    "minimo":    ((2.65, -8.6), (3.7, 2.1, 1.9), 0.82, 8),
}
POSES = {  # flexão MCP, PIP, DIP por dedo (graus) + polegar (abertura, flexão1, flexão2)
    "aberta":  dict(f=[(12, 18, 8), (14, 20, 10), (16, 24, 12), (18, 26, 14)], pol=(38, 10, 12)),
    "punho":   dict(f=[(88, 100, 62), (90, 102, 62), (90, 102, 60), (88, 98, 58)], pol=(10, 40, 45)),
    "caneca":  dict(f=[(48, 62, 34), (52, 66, 36), (56, 70, 38), (60, 72, 40)], pol=(30, 18, 30)),
    "celular": dict(f=[(30, 82, 44), (32, 84, 44), (34, 86, 46), (36, 88, 46)], pol=(52, 6, 8)),
    "reza":    dict(f=[(4, 6, 2), (4, 6, 2), (5, 7, 3), (6, 8, 4)], pol=(26, 4, 6)),
}

def dedo_pontos(base, comp, flex, abre):
    p = np.array([base[0], 0.15, base[1]], np.float32) * CM; ang = 0; pts = [p.copy()]
    ay = np.radians(abre)
    for L, a in zip(comp, flex):
        ang += np.radians(a)
        d = np.array([np.sin(ay) * np.cos(ang), -np.sin(ang), -np.cos(ay) * np.cos(ang)], np.float32)
        p = p + d * L * CM; pts.append(p.copy())
    return pts

def polegar_pontos(abre, f1, f2):
    base = np.array([-2.3, -0.7, -1.8], np.float32) * CM
    a = np.radians(abre)
    d0 = np.array([-np.sin(a) * 0.8 - 0.25, -0.35, -np.cos(a)], np.float32); d0 /= np.linalg.norm(d0)
    pts = [base]; p = base; d = d0
    for L, fl in zip((4.4, 3.1, 2.6), (0, f1, f2)):
        # flexiona em direção à palma (+x e -y)
        k = np.radians(fl); d = d * np.cos(k) + np.array([0.55, -0.8, 0.2], np.float32) * np.sin(k); d /= np.linalg.norm(d)
        p = p + d * L * CM; pts.append(p.copy())
    return pts

def campo_mao(pose):
    pz = POSES[pose]; fing = [dedo_pontos(b, c, fl, ab) for (b, c, r, ab), fl in zip(DEDOS.values(), pz["f"])]
    th = polegar_pontos(*pz["pol"]); radios = [v[2] for v in DEDOS.values()]
    def f(P):
        d = caixa_arred(P, np.array([-0.1, 0.1, -5.0]) * CM, np.array([4.0, 1.15, 4.7]) * CM, 1.0 * CM)
        d = smin(d, elipsoide(P, np.array([-2.3, -0.6, -3.2]) * CM, np.array([1.9, 1.3, 2.8]) * CM), 1.0 * CM)  # tenar
        d = smin(d, elipsoide(P, np.array([2.6, -0.4, -4.5]) * CM, np.array([1.4, 1.1, 3.6]) * CM), 0.8 * CM)   # hipotenar
        # punho e antebraço (achatado)
        q = P.copy(); q[:, 0] *= 0.8; q[:, 1] *= 1.18
        d = smin(d, capsula(q, np.array([0, 0, -1.0]) * CM, np.array([0, 0, 16]) * CM, 2.6 * CM, 3.3 * CM), 1.6 * CM)
        for pts, r in zip(fing, radios):
            rr = [r, r * 0.88, r * 0.8, r * 0.72]
            for i in range(3):
                d = smin(d, capsula(P, pts[i], pts[i + 1], rr[i] * CM, rr[i + 1] * CM), 0.35 * CM)
            d = smin(d, esfera(P, pts[0] + np.array([0, 0.55, 0.2], np.float32) * CM, r * 0.78 * CM), 0.5 * CM)  # nó do dedo
        rt = [1.25, 1.1, 0.98, 0.85]
        for i in range(3): d = smin(d, capsula(P, th[i], th[i + 1], rt[i] * CM, rt[i + 1] * CM), 0.6 * CM)
        return d
    return f, fing, th

PELE = srgb("#c08a6c"); PALMA = srgb("#d49f86"); VERM = srgb("#c47462"); UNHA = srgb("#e8c0b0")
def cor_mao(fing, th):
    def f(v, n):
        c = np.tile(PELE, (len(v), 1))
        c = c * (1 - 0.35 * np.clip(-n[:, 1:2], 0, 1)) + PALMA * 0.35 * np.clip(-n[:, 1:2], 0, 1)  # palma mais clara
        mot = fbm3(v, 90, 3, 5)[:, None]; c = c * (0.93 + 0.12 * mot)
        for pts in fing + [th]:
            a, b = pts[-2], pts[-1]; dd, h = segmento(v, a, b)
            seg = (b - a) / np.linalg.norm(b - a)
            # unha: no dorso da falange distal, perto da ponta
            dors = np.cross(seg, np.array([1, 0, 0], np.float32)); dors = -dors if dors[1] < 0 else dors
            un = (h > 0.4) * np.clip((n @ dors - 0.45) * 3, 0, 1) * (dd < 0.012)
            c = c * (1 - un[:, None]) + UNHA * un[:, None]
            ponta = np.clip(1 - np.linalg.norm(v - b, axis=1) / 0.016, 0, 1)[:, None]
            c = c * (1 - 0.3 * ponta) + VERM * 0.3 * ponta
            nod = np.clip(1 - np.linalg.norm(v - pts[1], axis=1) / 0.012, 0, 1)[:, None] * 0.35  # juntas avermelhadas
            c = c * (1 - nod) + VERM * nod
        return c
    return f

if __name__ == "__main__":
    for pose in (sys.argv[1:] or POSES):
        f, fing, th = campo_mao(pose)
        malha(f, np.array([-7.5, -10, -22]) * CM, np.array([7, 6, 17]) * CM, 0.0016, cor_mao(fing, th), f"../cena/assets/malhas/mao_{pose}.bin")
