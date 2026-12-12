# Converte clipes de captura de movimento (CMU Mocap, esqueleto em GLB do dataset codepawl/cmu-mocap-glb)
# em trilhas compactas para os bonecos: a 30 q/s, no referencial do boneco (olhando +z, esquerda = +x):
#   p   = pelve (x, y, z)   q_q = quadril (quatérnio)   q_t = tórax   q_c = cabeça (delta do repouso)
#   bE/bD = direção do braço (ombro->cotovelo), aE/aD = antebraço, cE/cD = coxa, kE/kD = canela
# uso: python3 gerar/mocap.py <clipe.glb> <nome> [ini_s] [fim_s]
import json, struct, sys, numpy as np
from scipy.spatial.transform import Rotation as R, Slerp

def carrega(arq):
    f = open(arq, "rb").read(); L = struct.unpack("<I", f[12:16])[0]; J = json.loads(f[20:20 + L])
    o = 20 + L; Lb = struct.unpack("<I", f[o:o + 4])[0]; B = f[o + 8:o + 8 + Lb]
    def acc(i):
        a = J["accessors"][i]; bv = J["bufferViews"][a["bufferView"]]; n = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        x = np.frombuffer(B, np.float32, a["count"] * n, bv.get("byteOffset", 0) + a.get("byteOffset", 0)); return x.reshape(a["count"], n) if n > 1 else x
    return J, acc

def main(arq, nome, ini=0.0, fim=None):
    J, acc = carrega(arq); nos = J["nodes"]; idx = {n["name"]: i for i, n in enumerate(nos)}
    pai = {}; [pai.__setitem__(c, i) for i, n in enumerate(nos) for c in n.get("children", [])]
    T0 = np.array([n.get("translation", [0, 0, 0]) for n in nos], float); Q0 = np.array([n.get("rotation", [0, 0, 0, 1]) for n in nos], float)
    an = J["animations"][0]; trilhas = {}
    for ch in an["channels"]:
        s = an["samplers"][ch["sampler"]]; trilhas[(ch["target"]["node"], ch["target"]["path"])] = (acc(s["input"]), acc(s["output"]))
    dur = max(v[0][-1] for v in trilhas.values()); fim = min(fim or dur, dur)
    ts = np.arange(ini, fim, 1 / 30)
    def amostra(no, path, t):
        if (no, path) not in trilhas: return (T0 if path == "translation" else Q0)[no]
        tin, out = trilhas[(no, path)]; t = np.clip(t, tin[0], tin[-1])
        if path == "translation": return np.array([np.interp(t, tin, out[:, k]) for k in range(3)])
        i = np.searchsorted(tin, t) - 1; i = np.clip(i, 0, len(tin) - 2); u = (t - tin[i]) / max(1e-9, tin[i + 1] - tin[i])
        return Slerp([0, 1], R.from_quat([out[i], out[i + 1]]))(u).as_quat()
    ordem = []; vis = set()
    def visita(i):
        ordem.append(i); [visita(c) for c in nos[i].get("children", [])]
    visita(idx["root"])
    def fk(t, repouso=False):
        Pw = {}; Rw = {}
        for i in ordem:
            q = Q0[i] if repouso else amostra(i, "rotation", t); tr = T0[i] if (repouso or i != idx["root"]) else amostra(i, "translation", t)
            r = R.from_quat(q)
            if i in pai: Rw[i] = Rw[pai[i]] * r; Pw[i] = Pw[pai[i]] + Rw[pai[i]].apply(tr)
            else: Rw[i] = r; Pw[i] = np.array(tr, float)
        return Pw, Rw
    P_rep, R_rep = fk(0, True)
    g = lambda P, n: P[idx[n]]
    def quadro_base(P):   # x = esquerda do sujeito, y = cima (coluna), z = frente
        x = g(P, "lfemur") - g(P, "rfemur"); y = g(P, "lowerback") - g(P, "root") + np.array([0, 0.05, 0]); x /= np.linalg.norm(x)
        y -= x * (y @ x); y /= np.linalg.norm(y); z = np.cross(x, y); return np.stack([x, y, z], 1)
    def quadro_torax(P):
        x = g(P, "lhumerus") - g(P, "rhumerus"); y = g(P, "lowerneck") - g(P, "lowerback"); x /= np.linalg.norm(x)
        y -= x * (y @ x); y /= np.linalg.norm(y); z = np.cross(x, y); return np.stack([x, y, z], 1)
    P0, _ = fk(ts[0]); M0 = quadro_base(P0); f0 = M0[:, 2].copy(); f0[1] = 0; f0 /= np.linalg.norm(f0)
    yaw0 = np.arctan2(f0[0], f0[2]); Rz = R.from_euler("y", -yaw0); org = g(P0, "root").copy(); org[1] = 0
    Rh_rep = R_rep[idx["head"]]; _, Rw0 = fk(ts[0]); y_rep = g(P_rep, "root")[1]
    Q = lambda r: [round(float(v), 4) for v in r.as_quat()]
    Vn = lambda v: [round(float(c), 4) for c in (v / max(1e-9, np.linalg.norm(v)))]
    out = {k: [] for k in ["p", "q_q", "q_t", "q_c", "bE", "bD", "aE", "aD", "cE", "cD", "kE", "kD"]}
    for t in ts:
        P, Rw = fk(t); Pl = {k: Rz.apply(v - org) for k, v in P.items()}
        out["p"].append([round(float(c), 4) for c in Pl[idx["root"]]] )
        out["q_q"].append(Q(R.from_matrix(quadro_base(Pl)))); out["q_t"].append(Q(R.from_matrix(quadro_torax(Pl))))
        out["q_c"].append(Q(Rz * Rw[idx["head"]] * Rh_rep.inv()))
        for lado, s in (("E", "l"), ("D", "r")):
            out["b" + lado].append(Vn(g(Pl, s + "radius") - g(Pl, s + "humerus"))); out["a" + lado].append(Vn(g(Pl, s + "wrist") - g(Pl, s + "radius")))
            out["c" + lado].append(Vn(g(Pl, s + "tibia") - g(Pl, s + "femur"))); out["k" + lado].append(Vn(g(Pl, s + "foot") - g(Pl, s + "tibia")))
    out["y_rep"] = round(float(y_rep), 4); out["fps"] = 30; out["dur"] = round(float(ts[-1] - ts[0]), 3); out["fonte"] = arq.split("/")[-1]
    json.dump(out, open(f"cena/assets/mocap/{nome}.json", "w"), separators=(",", ":"))
    print(nome, len(ts), "quadros", "%.1fs" % out["dur"], "pelve y rep %.2f" % y_rep, "frente rep", np.round(quadro_base(P_rep)[:, 2], 2))

if __name__ == "__main__":
    a = sys.argv; main(a[1], a[2], float(a[3]) if len(a) > 3 else 0.0, float(a[4]) if len(a) > 4 else None)
