"""Som do TRAILER. uso: python som.py PASTA_VOZ PASTA_SFX saida.wav"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; FIM = 40.75; N = int(FIM * SR); rg = np.random.default_rng(5); L = np.zeros((N, 2))
voz, sfx, saida = sys.argv[1:4]; voz2 = voz + "2"
def le(p, tira=False):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)
    if tira:
        k = np.nonzero(np.abs(a) > .015)[0]; a = a[max(0, k[0] - 400):k[-1] + 3000]
    return a
def fil(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "hp", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(o, hi, "lp", fs=SR, output="sos"), x)
    return x
def T(d): return np.arange(int(d * SR)) / SR
def poe(x, t, g=1.0, pan=0.0, alvo=None):
    alvo = L if alvo is None else alvo; i = int(t * SR); x = x[:max(0, N - i)]
    alvo[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.41; alvo[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.41
def env(d, a, r): t = T(d); return np.minimum(1, t / a) * np.minimum(1, (d - t) / r)
def rui(d): return rg.standard_normal(int(d * SR))
ir = np.stack([fil(rui(2.6) * np.exp(-T(2.6) * 2.4), 150, 3200) for _ in "LR"], 1); ir /= np.sqrt((ir ** 2).sum(0)); molh = np.zeros((N, 2))
def range_(t0, d, f0, g, pan):  # madeira rangendo
    x = T(d); ph = np.cumsum(f0 * (1 + .5 * np.sin(np.pi * x / d)) * (1 + .06 * rg.standard_normal(1)[0])) / SR; p = (np.diff(np.floor(ph), prepend=0) > 0) * rg.uniform(.5, 1, len(x)); y = fftconvolve(p, np.exp(-T(.02) * 300) * (np.sin(2 * np.pi * 620 * T(.02)) + .6 * np.sin(2 * np.pi * 1130 * T(.02))))[:len(x)] * env(d, .05, .2); poe(y, t0, g, pan); poe(y, t0, g * .8, pan, molh)
def boom(t0, g, f=52, pan=0, seco=.5):
    x = T(.9); y = np.sin(2 * np.pi * (f * x + 22 * (1 - np.exp(-x * 22)) / 22 * 2)) * np.exp(-x * 6.5) + seco * fil(rui(.9), 120, 1400) * np.exp(-x * 26); poe(y, t0, g, pan); poe(y, t0, g * .35, pan, molh)
def ar(t0, d, g, pan, fora=False, asp=.5):
    x = T(d); n = rui(d); e = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 1.3; y = fil(n, 380, 1500) + .8 * fil(n, 1900, 3300) * (0 if fora else 1); r = 1 + asp * np.sign(np.sin(2 * np.pi * np.cumsum(27 + 9 * np.sin(5 * x)) / SR)); y = y * e * r; poe(y, t0, g, pan); poe(y, t0, g * .5, pan, molh)
def grito(t0, d, g):
    x = T(d); f = 330 + 420 * np.minimum(1, x / .25) - 260 * (x / d) ** 2 + 26 * np.sin(2 * np.pi * 31 * x) + 40 * np.cumsum(rg.standard_normal(len(x))) / np.sqrt(len(x)); p = 2 * np.pi * np.cumsum(f) / SR; y = np.tanh(2.2 * (np.sin(p) + .6 * np.sin(1.503 * p) + .5 * np.sin(2.01 * p) + .5 * fil(rui(d), 900, 5000))) * env(d, .03, .5); y = fil(y, 260, 4600); poe(y, t0, g, -.2); poe(y, t0, g * .7, -.2, molh)
def cor_(t0, g):
    for o, a in ((0, 1), (.2, .7)): x = T(.3); poe(np.sin(2 * np.pi * (46 * x + .6 * (1 - np.exp(-x * 40)))) * np.exp(-x * 15), t0 + o, g * a)
# --- fundo e música nostálgica: caixinha de música desafinada + piano velho
t = T(FIM); dr = sum(np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * m * t)) * a for f, m, a in ((36.7, .07, 1), (38.9, .05, .6), (55, .09, .5), (73.4, .03, .25)))
vol = np.interp(t, [0, .1, 1.3, 1.4, 1.7, 9, 12.2, 12.4, 12.7, 20, 27, 27.2, 33.0, 33.05, 36, 38, 40.1, 40.3], [0, .08, .10, .0, .01, .015, .11, .0, .05, .06, .10, .06, .08, 0, .01, .05, .08, 0]); poe(dr * vol, 0)
for pn in (-.4, .4): poe(fil(rui(FIM), 90, 420) * vol * .8, 0, pan=pn)
def nota(t0, f, g, d=2.2, pan=0, velho=0):
    x = T(d); vib = 1 + velho * .004 * np.sin(2 * np.pi * 1.3 * (x + t0)) + velho * .002 * np.sin(2 * np.pi * 7 * (x + t0)); p = 2 * np.pi * np.cumsum(f * vib) / SR; y = (np.sin(p) + .35 * np.sin(2.76 * p) * np.exp(-x * 6) + .18 * np.sin(5.4 * p) * np.exp(-x * 14)) * np.exp(-x * 2.2) * np.minimum(1, x / .002); poe(y, t0, g, pan); poe(y, t0, g * .8, pan, molh)
D = {n: 440 * 2 ** ((m - 69) / 12) for n, m in dict(D4=62, F4=65, A4=69, Bb4=70, C5=72, D5=74, E5=76, F5=77, G5=79, A5=81, Cs5=73, Bb3=58, G4=67).items()}
MEL = ["A5", "F5", "D5", "E5", "F5", "D5", "A4", None, "Bb4", "D5", "G5", "F5", "E5", "Cs5", "A4", None]  # valsa em ré menor, original
passo = .46
for i in range(16):
    n = MEL[i % 16]; tt = 1.75 + i * passo
    if n: nota(tt, D[n], .055, pan=.15, velho=1)
    if i % 4 == 0: nota(tt, D[["D4", "D4", "G4", "A4"][i // 4]] / 2, .06, 3, -.2, 1)
for i, n in enumerate(["A5", "F5", "D5", "E5", "Cs5"]): nota(9.1 + i * (.55 + .10 * i), D[n] * (1 - .012 * i), .075 - .008 * i, pan=.15, velho=2 + i)  # vai quebrando
for i, n in enumerate(["A5", "F5", "D5", "A4"]): nota(12.9 + i * .95, D[n], .035, 2.6, -.3, 2)
for i, n in enumerate(["A5", "F5", "D5", "E5", "F5"]): nota(33.95 + i * .46, D[n], .075, 2.6, 0, 2)
chi = fil(rui(FIM), 1200, 6000) * .004; est = np.zeros(N); idx = rg.integers(0, N - 200, 330); est[idx] = rg.uniform(-.22, .22, 330); est = fil(est, 700, 7000)  # chiado de disco velho
gm = np.interp(t, [1.5, 1.7, 9.5, 12.3, 12.4, 33.7, 33.9, 36, 36.2], [0, 1, 1, .6, 0, 0, .8, .8, 0]); poe((chi + est) * gm, 0, .38)
# --- casa e criatura
for a in ((.05, .9, 34, .16, 0), (12.9, .8, 42, .10, .6), (17.6, .9, 36, .11, -.6), (20.6, 1.0, 30, .14, .4), (24.0, .8, 40, .12, -.3), (37.6, 1.1, 30, .08, .5)): range_(*a)
boom(.02, .8, 46, 0, .4); ar(.15, 1.1, .16, 0); boom(1.32, .7, 40, 0, .2)
for i, tt in enumerate((9.9, 10.75, 11.6)): boom(tt, .35 + .08 * i, 42)
# cada irmão se apagando: sopro curto, de longe para perto
for i, xx in enumerate((26.6, 26.3, 25.6, 24.9, 24.6, 24.4, 24.0, 23.6, 23.5, 23.0, 22.7, 22.6, 22.5, 21.7, 21.5, 20.9)):
    q = 9.0 + .4 + (26.8 - xx) * .43; x = T(.22); poe(fil(rui(.22), 500, 5000) * np.exp(-((x - .04) / .035) ** 2), q, .09 + .012 * i, (-1) ** i * .4)
boom(12.33, .6, 40, 0, .2)
boom(20.25 + .5, .85, 46, .4, 1); boom(20.25 + 2.45, .9, 46, -.4, 1); ar(20.9, 1.2, .06, .1); ar(22.5, 1.1, .07, 0, True)
ar(24.0, .45, .07, 0); ar(24.6, .45, .07, 0); ar(25.4, 1.0, .07, 0, True)
for tt in (24.3, 24.75, 25.2, 25.7, 26.1):
    for q in range(4): x = T(.05); poe(np.sin(2 * np.pi * (300 + 40 * q) * x) * np.exp(-x * 120) + .4 * fil(rui(.05), 900) * np.exp(-x * 200), tt + q * .055, .15, -.3)
grito(26.5, .8, .12); boom(27.03, 1.0, 50, -.2, 1)
# --- perseguição: tambores e cordas subindo
for i in range(14):
    tt = 27.25 + .42 * i
    if tt < 32.6: boom(tt, .55 if i % 2 == 0 else .42, 48, (-1) ** i * .3, .7)
d = 5.4; b = T(d); cor = sum(np.sign(np.sin(2 * np.pi * np.cumsum(f * 2 ** (b / d * .42)) / SR)) for f in (73.4, 77.8, 110, 146.8)); cor = fil(cor, 60, 1300) * (.4 + .6 * b / d) * (.65 + .35 * np.sin(2 * np.pi * 9.5 * b)) * env(d, .1, .02); poe(cor, 27.25, .040); poe(cor, 27.25, .03, 0, molh)
y = sum(np.sin(2 * np.pi * np.cumsum(f * 2 ** (b / d)) / SR) for f in (293.7, 311, 440, 466)) * (b / d) ** 1.6 * env(d, .01, .01); poe(y, 27.25, .05); poe(y, 27.25, .04, 0, molh)
for tt in (31.0, 31.25, 31.625, 32.0): boom(tt, .75, 60, 0, 1.3)
ar(32.0, .62, .13, 0, True, .2); x = T(.6); poe(fil(rui(.6), 300, 5200) * np.exp(-((x - .2) / .11) ** 2), 32.62, .55); x = T(2.0); poe(fil(rui(2.0), 3500) * np.exp(-x * 2.2), 32.98, .03)
# --- título e cena final
boom(33.8, .95, 36, 0, .15); x = T(2.6); poe(sum(np.sin(2 * np.pi * f * x) for f in (73.4, 110, 146.8, 174.6)) * np.exp(-x * 1.3) * np.minimum(1, x / .01), 33.8, .06, 0, molh)
a = 36.3
while a < 40.0: cor_(a, .45); a += .85
for i in range(18): f = [523, 587, 622, 784, 830, 932][i % 6] * (1 + .004 * (i % 3)); nota(36.25 + 1.78 + i * .095, f, .028, 1.2, (-1) ** i * .6)
boom(40.17, 1.0, 38, 0, .4)
# --- efeitos prontos (ElevenLabs): chama, passos, corrida
ch = np.tile(le(sfx + "/chama.mp3"), 5); e1 = np.interp(T(33.0), [0, 1.3, 1.4, 1.6, 1.7, 12.2, 12.35, 12.6, 12.7, 32.9, 33], [1, 1, 0, 0, .8, .7, 0, 0, 1, 1, 0]); poe(ch[:len(e1)] * e1[:len(ch)], 0, .20)
ps = np.tile(le(sfx + "/passos.mp3"), 3); poe(ps[:int(7.6 * SR)] * env(7.6, .1, .2), 12.65, .28); poe(ps[:int(.9 * SR)] * env(.9, .05, .2), 20.25, .28)
co = np.tile(le(sfx + "/corrida.mp3"), 2); poe(co[:int(3.75 * SR)] * env(3.75, .03, .05), 27.25, .45)
# --- voz
FALAS = [(voz2, 0, 1.75), (voz2, 1, 6.1), (voz2, 2, 9.25), (voz2, 3, 12.8), (voz2, 4, 15.2), (voz, 3, 17.0), (voz, 5, 20.4), (voz, 6, 23.95), (voz, 7, 27.45), (voz, 9, 36.45)]; V = np.zeros((N, 2))
for pa, i, a in FALAS:
    v = fil(le(f"{pa}/{i:02d}.mp3", True), 70); v *= .115 / np.sqrt(np.mean(v[np.abs(v) > .01] ** 2)); poe(v, a, 1, 0, V); poe(v, a, .07, 0, molh); print(i, a, "->", round(a + len(v) / SR, 2))
e = np.convolve(np.abs(V[:, 0]), np.ones(9600) / 9600, "same"); L *= (1 - .6 * np.clip(e / .03, 0, 1))[:, None]
w = np.stack([fftconvolve(molh[:, c], ir[:, c])[:N] for c in (0, 1)], 1); w *= (1 - .6 * np.clip(e / .03, 0, 1))[:, None]; m = L + V + w * .55; m = np.tanh(m * 1.25) / 1.25; m[-9600:] *= np.linspace(1, 0, 9600)[:, None]
bb = lambda s: fil(s[:, 0], 300, 4000)
vb, fb = bb(V), bb(L + w * .55)
for _, i, a in FALAS: s = slice(int(a * SR), int((a + 1.1) * SR)); print("fala", i, "voz-fundo dB", round(20 * np.log10(vb[s].std() / fb[s].std()), 1))
g = 10 ** (-17.5 / 20) / m[:int(27 * SR)].std(); m = np.tanh(m * g * .9) / .9 * .92  # ganho fixo: preserva o silêncio depois que a chama apaga
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "alimiter=limit=0.84:level=false", saida], input=m.astype(np.float32).tobytes())
