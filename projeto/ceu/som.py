"""som.py SAIDA.wav — trilha por código + efeitos CC0 (OpenGameArt) + narração, com a música abaixando na fala."""
import os, sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; D = 40.4; N = int(SR * D); O = os.environ["OUT0"]; G = os.environ.get("OGA", O + "/oga"); rng = np.random.default_rng(5); t = np.arange(N) / SR
def le(p, a=None, b=None, vel=1.0):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
    if a is not None: x = x[int(a * SR):int(b * SR)]
    if vel != 1: x = np.interp(np.arange(0, len(x) - 1, vel), np.arange(len(x)), x)
    k = min(len(x) // 4, int(.02 * SR)); x = x.copy(); x[:k // 6 + 1] *= np.linspace(0, 1, k // 6 + 1); x[-k:] *= np.linspace(1, 0, k); return x / (np.abs(x).max() + 1e-9)
def f(x, tipo, c, o=2): return sosfilt(butter(o, c, tipo, fs=SR, output="sos"), x)
def ruido(n): return rng.normal(0, 1, n)
M = np.zeros((N, 2)); E = np.zeros((N, 2)); Vz = np.zeros((N, 2)); REV = np.zeros((N, 2))
def poe(B, x, em, g=1.0, pan=0.0, rev=0.0):
    i = int(em * SR); n = min(len(x), N - i)
    if n <= 0 or i < 0: return
    a = (pan + 1) * np.pi / 4; y = np.stack([x[:n] * np.cos(a), x[:n] * np.sin(a)], 1) * g * 1.2; B[i:i + n] += y
    if rev: REV[i:i + n] += y * rev
def env(*p): return np.interp(t, [q[0] for q in p], [q[1] for q in p])
def nota(fq, d, at=.8, so=1.2, serras=5):
    m = int(d * SR); q = np.arange(m) / SR; x = sum(np.sin(2 * np.pi * fq * h * (1 + .0025 * (k - serras // 2)) * q + k * 1.7) / h for k in range(serras) for h in (1, 2, 3)); e = np.minimum(1, q / at) * np.minimum(1, (d - q) / so); return x * e / serras
# --- ambiente: vento + céu bonito e errado
v = f(ruido(N), "bandpass", [180, 900]); M += (v * (.5 + .5 * np.sin(t * .55) * np.sin(t * .23 + 1)) * .020)[:, None] * [1, .8]
A = 440 * 2 ** ((np.array([-31, -19, -12, -9, -4, -2, 3, 7, 10])) / 12)   # ré menor
for k, (a, b, no) in enumerate(((0, 6.5, (0, 1, 3)), (5, 11.5, (0, 2, 4)), (10, 16, (0, 1, 3, 5)), (14.3, 21.5, (0, 1)), (20.8, 27.5, (0, 1, 2)), (26.4, 33.8, (0, 1, 2)), (33.3, 40, (0, 3)))):
    for i in no: poe(M, f(nota(A[i], b - a), "lowpass", 900 if k < 3 else 520), a, .055 / (1 + .5 * (i > 2)), (i % 3 - 1) * .5, .3)
def sino(fq, d=2.6): q = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * fq * q) + .35 * np.sin(2 * np.pi * fq * 2.76 * q) * np.exp(-q * 5) + .15 * np.sin(2 * np.pi * fq * 5.4 * q) * np.exp(-q * 9)) * np.exp(-q * 1.7)
for em, n in ((.15, 3), (1.45, 7), (2.75, 6), (4.05, 5), (5.35, 3), (6.65, 8), (7.95, 7), (9.25, 5), (10.6, 6), (12.0, 3), (13.4, 4), (33.9, 7), (35.5, 6), (36.9, 5)): poe(M, sino(A[n] * 2), em, .050, .5 * (-1) ** n, .9)
# --- tensão: pulso grave que acelera, depois tambores
def tum(fq=52, d=.55): q = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (fq * q + 38 * (1 - np.exp(-q * 26)) / 26)) * np.exp(-q * 7)
x = 14.6; p = .95
while x < 20.6: poe(M, tum(46, .5), x, .30); poe(M, tum(42, .4), x + .2, .17); x += p; p *= .93
b = 60 / 138; x = 20.85; i = 0
while x < 33.2:
    g = .34 if x < 26.4 else .46
    if i % 4 in (0, 3) or x > 26.4: poe(M, tum(50 if i % 4 else 44), x, g * (1 if i % 4 == 0 else .6), 0, .12)
    if x > 26.4: q = f(ruido(int(.09 * SR)), "highpass", 3000) * np.exp(-np.arange(int(.09 * SR)) / SR * 45); poe(M, q, x + b / 2, .035, .3)
    x += b; i += 1
y = f(sum(np.sign(np.sin(2 * np.pi * A[0] * m * t)) / m for m in (1, 2, 3)), "lowpass", 260); pu = (.5 + .5 * np.cos(2 * np.pi * (t - 20.85) / b)) ** 2; M += (y * pu * env((0, 0), (20.6, 0), (21, .10), (26.4, .12), (33.1, .17), (33.35, 0), (D, 0)))[:, None]
def sobe(d): m = int(d * SR); q = np.linspace(0, 1, m); return f(ruido(m), "bandpass", [700, 5000]) * q ** 3
poe(M, sobe(1.6), 17.05, .10); poe(M, sobe(1.2), 25.2, .08)
def batida(): q = np.arange(int(1.8 * SR)) / SR; return np.sin(2 * np.pi * (34 * q + 1.6 * (1 - np.exp(-q * 14)))) * np.exp(-q * 2.6) + .25 * f(ruido(len(q)), "lowpass", 500) * np.exp(-q * 6)
for em, g in ((0, .40), (18.6, .55), (26.4, .55), (33.3, .35), (38.62, .8)): poe(M, batida(), em, g, 0, .3)
# --- passos na rua molhada
C_ = f"{G}/40-cc0-water-splash-slime-sfx/z/"; sp = [f(le(C_ + f"splash_{k}.ogg"), "lowpass", 5200) for k in ("02", "03", "08", "12", "14")]
def passo(k, forte=1.0): q = np.arange(int(.16 * SR)) / SR; z = f(ruido(len(q)), "lowpass", 420) * np.exp(-q * 38) * .5 + np.sin(2 * np.pi * 72 * q) * np.exp(-q * 34) * .45 + f(ruido(len(q)), "bandpass", [1200, 4200]) * np.exp(-q * 60) * .10; return z * forte
def passos(a, b, per, g, agua, pan=0):
    x = a; k = 0
    while x < b: poe(E, passo(k), x + rng.uniform(-.01, .01), g * rng.uniform(.8, 1.1), pan + .12 * (-1) ** k, .10); poe(E, sp[k % 5], x, agua * rng.uniform(.6, 1.1), pan + .15 * (-1) ** k, .12); x += per; k += 1
passos(.25, 5.0, .667, .20, .045); passos(5.15, 10.2, .667, .26, .05); passos(10.4, 14.3, .667, .18, .03); passos(14.4, 15.9, .667, .32, .30); passos(16.6, 20.7, .82, .12, .10, -.4); passos(29.2, 33.3, .333 / 1.0, .32, .13)
# --- zumbis
Z = f"{G}/80-cc0-creature-sfx/z/"; gh = lambda a, b, v=1.0: le(f"{G}/hungry-ghoul/hungry-ghoul_0.ogg", a, b, v)
for em, a, d, v_, g, pa in ((16.1, 0.2, 2.6, .8, .10, -.6), (17.3, 11.4, 2.3, .75, .13, .5), (18.62, 11.9, 2.3, .82, .46, 0), (19.6, 20, 2, .7, .20, .5), (21.6, 24, 2.4, .72, .12, .7), (24.0, 5, 2.2, .8, .20, .3), (26.4, 11.5, 3, .7, .34, -.4), (26.7, 17, 3, .85, .28, .5), (27.6, 28, 3, .62, .26, 0), (29.2, 8, 4, .9, .20, -.5), (29.9, 22, 4, .75, .22, .5), (31.4, 13, 3, .8, .18, 0), (36.9, 30, 2.6, .6, .16, .35)): poe(E, gh(a, a + d, v_), em, g, pa, .30)
for em, n, v_, g, pa in ((19.95, "roar_02", .8, .30, 0), (24.62, "hurt_05", .7, .30, .1), (25.42, "hurt_03", .65, .30, -.2), (27.2, "monster_06", .8, .22, .6), (28.3, "troll_02", .75, .22, -.6), (30.3, "monster_03", .8, .18, .3), (32.0, "roar_02", .9, .22, -.3), (28.9, "scream_02", .7, .16, .2)): poe(E, le(Z + n + ".ogg", 0, 9, v_), em, g, pa, .30)
# --- tiros
P1 = le(f"{G}/gunshots/Black_20Powder.wav", .13, 2.6); P2 = le(f"{G}/gunshots/22_20Magnum.wav", .90, 1.7)
for k, q in enumerate((2.0, 2.75, 3.75, 4.55)):
    em = 20.8 + q; poe(E, P1, em, .62, .05, .35); poe(E, P2, em, .40, -.05, .2); poe(E, tum(60, .35), em, .50); s_ = np.arange(int(.35 * SR)) / SR; poe(E, np.sin(2 * np.pi * (4200 - 300 * k) * s_) * np.exp(-s_ * 22) * np.sin(s_ * 60) ** 2, em + .42, .05, .5, .3)
for em in (25.15, 25.95): poe(E, passo(0, 1.4), em, .5, 0, .2); poe(E, sp[1], em, .22, 0, .2)
# --- fim: respiração na máscara, coração, pingo, susto
def sopro(d, a, b): m = int(d * SR); q = np.linspace(0, 1, m); return f(ruido(m), "bandpass", [a, b]) * np.sin(np.pi * q) ** 1.5
x = 33.5; k = 0
while x < 38.4: poe(E, sopro(.52, 500, 1700), x, .080 * (.93 ** k)); poe(E, sopro(.62, 260, 1000), x + .58, .11 * (.93 ** k)); x += 1.28; k += 1
for a_, b_, per, g in ((10.4, 14.2, 2.7, .035), (14.4, 18.4, 1.7, .05)):
    x = a_
    while x < b_: poe(E, sopro(.7, 500, 1600), x, g); poe(E, sopro(.8, 260, 950), x + .85, g * 1.2); x += per
for x in np.arange(34, 38.6, .72): poe(M, tum(44, .3), x, .22); poe(M, tum(40, .3), x + .17, .13)
poe(E, le(C_ + "splash_11.ogg"), 36.62, .24, .35, .5); poe(E, le(C_ + "splash_04.ogg"), 38.5, .30, .2, .3)
gr = le(f"{G}/horror-scream1/scream_horror1_0.mp3", 3.0, 4.2, 1.15); poe(E, gr, 38.62, .50, .1, .3); poe(E, le(Z + "roar_02.ogg", 0, 2, .8), 38.6, .42, 0, .3)
# --- narração
FA = ((0, .45), (1, 5.25), (2, 10.45), (3, 14.35), (4, 21.0), (5, 26.65), (6, 30.7), (7, 34.25), (8, 36.95)); at = np.zeros(N); VOZ = os.environ.get("VOZ", "terror"); fim = {}
for i, em in FA:
    x = le(f"{O}/voz3/{VOZ}_{i}.mp3"); on = np.where(np.abs(x) > .02)[0]; x = x[max(0, on[0] - 900):on[-1] + 4000]; x = f(x, "highpass", 75); r = np.sqrt(np.mean(x[np.abs(x) > .03] ** 2)); x = x * (.17 / r); x = np.tanh(x * 1.5) / 1.5; x += .12 * f(x, "highpass", 3500); g = 1.32 if i in (3, 5, 6) else 1.12
    poe(Vz, x, em, g / 1.2 * 1.35, 0, .035); a = int(em * SR); at[a:a + len(x)] = 1; fim[i] = (em, round(em + len(x) / SR, 2))
k = int(.18 * SR); at = np.convolve(at, np.ones(k) / k, "same"); at = np.clip(at * 1.2, 0, 1)
ir = ruido(int(1.9 * SR)) * np.exp(-np.arange(int(1.9 * SR)) / SR * 3.4); ir = f(f(ir, "lowpass", 4200), "highpass", 160); ir /= np.sqrt((ir ** 2).sum()); R = np.stack([fftconvolve(REV[:, c], np.roll(ir, c * 311))[:N] for c in (0, 1)], 1)
tiro = env((0, 1), (22.79, 1), (22.8, .45), (23.3, .8), (23.55, .45), (24.2, .85), (24.55, .45), (25.0, .8), (25.35, .45), (26, 1), (D, 1))
fundo = M * 1.0 * tiro[:, None] * (1 - .50 * at)[:, None] + E * (1 - .48 * at)[:, None] + R * .55 * (1 - .4 * at)[:, None]
corta = env((0, 0), (.02, 1), (39.05, 1), (39.10, .0), (D, 0)); mix = (fundo + Vz) * corta[:, None]
mix[int(39.10 * SR):] += (np.sin(2 * np.pi * 6100 * t[int(39.10 * SR):]) * .006 * np.exp(-(t[int(39.10 * SR):] - 39.10) * 3))[:, None]
mix *= 10 ** (-1.0 / 20) * .98 / max(1, np.percentile(np.abs(mix), 99.97)); mix = np.tanh(mix * 1.05) / 1.05 * .93
if __name__ == "__main__":
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", sys.argv[1]], input=mix.astype(np.float32).tobytes(), check=True); print("falas", fim)
    for i, (a, b) in fim.items(): s = slice(int(a * SR), int(b * SR)); print(i, "voz-fundo dB", round(20 * np.log10(np.sqrt((Vz[s] ** 2).mean()) / np.sqrt((fundo[s] ** 2).mean())), 1))
