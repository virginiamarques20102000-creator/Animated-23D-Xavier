# Pequena biblioteca de SDF (campos de distância) -> malha por marching cubes, com cor por vértice.
# Formato de saída (.bin): uint32 nv, uint32 ni, float32 pos[nv*3], float32 nor[nv*3], uint32 idx[ni], uint8 cor[nv*4]
import numpy as np
from skimage.measure import marching_cubes

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def smax(a, b, k): return -smin(-a, -b, k)

def esfera(P, c, r): return np.linalg.norm(P - np.asarray(c, np.float32), axis=-1) - r

def elipsoide(P, c, r):
    r = np.asarray(r, np.float32); q = (P - np.asarray(c, np.float32))
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)

def segmento(P, a, b):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32); pa = P - a; ba = b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[..., None] * ba, axis=-1), h

def capsula(P, a, b, r1, r2=None):
    if r2 is None: r2 = r1
    d, h = segmento(P, a, b); return d - (r1 + (r2 - r1) * h)

def caixa_arred(P, c, b, r, rot=None):
    q = P - np.asarray(c, np.float32)
    if rot is not None: q = q @ np.asarray(rot, np.float32)
    q = np.abs(q) - (np.asarray(b, np.float32) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.max(q, axis=-1), 0) - r

def rotx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], np.float32)
def roty(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float32)
def rotz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float32)

# ruído 3D de valor (determinístico) para manchas e variação de cor
def _hash(i, j, k, sem):
    h = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (sem * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177; h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float32) / 0xFFFFFF

def ruido3(P, escala, sem=0):
    Q = P * escala; I = np.floor(Q).astype(np.int64); F = Q - I; U = F * F * (3 - 2 * F)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (U[:, 0] if dx else 1 - U[:, 0]) * (U[:, 1] if dy else 1 - U[:, 1]) * (U[:, 2] if dz else 1 - U[:, 2])
                out = out + w * _hash(I[:, 0] + dx, I[:, 1] + dy, I[:, 2] + dz, sem)
    return out

def fbm3(P, escala, oit=4, sem=0):
    s, a, tot = 0, 0.5, 0
    for o in range(oit): s = s + a * ruido3(P, escala * 2 ** o, sem + o); tot += a; a *= 0.5
    return s / tot

def malha(campo, lo, hi, voxel, cor_fn, saida, chunk=2_000_000):
    lo = np.asarray(lo, np.float32); hi = np.asarray(hi, np.float32)
    n = np.ceil((hi - lo) / voxel).astype(int) + 1
    xs = [lo[i] + np.arange(n[i], dtype=np.float32) * voxel for i in range(3)]
    G = np.stack(np.meshgrid(*xs, indexing="ij"), -1).reshape(-1, 3)
    vals = np.empty(len(G), np.float32)
    for a in range(0, len(G), chunk): vals[a:a + chunk] = campo(G[a:a + chunk])
    vol = vals.reshape(n)
    v, f, nrm, _ = marching_cubes(vol, 0.0, spacing=(voxel, voxel, voxel), gradient_direction="ascent")
    v = v.astype(np.float32) + lo; nrm = -nrm.astype(np.float32)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-8)
    f = f[:, ::-1].astype(np.uint32)  # sentido anti-horário visto de fora
    cor = np.clip(cor_fn(v, nrm), 0, 1); cor = (np.concatenate([cor, np.ones((len(v), 1), np.float32)], 1) * 255).astype(np.uint8)
    with open(saida, "wb") as fo:
        fo.write(np.array([len(v), f.size], np.uint32).tobytes()); fo.write(v.tobytes()); fo.write(nrm.tobytes()); fo.write(f.tobytes()); fo.write(cor.tobytes())
    print(saida, len(v), "vértices", len(f), "triângulos")
    return v, nrm, f

def srgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
