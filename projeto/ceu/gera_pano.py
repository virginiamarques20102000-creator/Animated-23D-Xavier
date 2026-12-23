"""gera_pano.py NOME — simula jaqueta e calça para uma atuação e guarda os quadros."""
import sys, time; from pessoa import *; import atuacao
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
n = sys.argv[1]; f, q, ciclo = atuacao.SIM[n]; t = time.time(); s = Sobrevivente(atua=f, nq=q); D = {}
for k, L in s.quadros.items():
    A = np.array(L).reshape(len(L), -1, 3)
    if ciclo:  # fecha o ciclo: mistura o fim com a volta anterior
        a, b = A[-1 - ciclo:-1], A[-1 - 2 * ciclo:-1 - ciclo]; w = np.clip((np.arange(ciclo) - ciclo * .6) / (ciclo * .4), 0, 1)[:, None, None]; A = a * (1 - w) + b * w
    D[k] = A.astype(np.float32)
np.savez(os.environ["OUT0"] + f"/pano_{n}.npz", **D); print("T", n, time.time() - t, {k: v.shape for k, v in D.items()}, "max", [float(np.abs(v).max()) for v in D.values()])
