"""Trilha e efeitos por código + voz + 4 efeitos prontos. uso: python som.py PASTA_VOZ PASTA_SFX saida.wav"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; FIM = 49.2; N = int(FIM * SR); rg = np.random.default_rng(5); L = np.zeros((N, 2))
voz, sfx, saida = sys.argv[1:4]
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
# --- fundo: casarão respirando
t = T(FIM); dr = sum(np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * m * t)) * a for f, m, a in ((41.2, .07, 1), (43.6, .05, .7), (61.7, .09, .4), (82.4, .03, .18)))
vol = np.interp(t, [0, 1.5, 14, 19, 23.8, 24, 33.2, 33.35, 36, 44, 46, 48.4, 49.2], [0, .055, .06, .09, .10, .06, .08, .010, .02, .035, .07, .05, 0]); poe(dr * vol, 0)
poe(fil(rui(FIM), 90, 420) * vol * .8 * (1 + .5 * np.sin(2 * np.pi * .11 * t)), 0, pan=-.4); poe(fil(rui(FIM), 90, 380) * vol * .8, 0, pan=.4)
def range_(t0, d, f0, g, pan):  # madeira rangendo
    x = T(d); ph = np.cumsum(f0 * (1 + .5 * np.sin(np.pi * x / d)) * (1 + .06 * rg.standard_normal(1)[0])) / SR; p = (np.diff(np.floor(ph), prepend=0) > 0) * rg.uniform(.5, 1, len(x)); y = fftconvolve(p, np.exp(-T(.02) * 300) * (np.sin(2 * np.pi * 620 * T(.02)) + .6 * np.sin(2 * np.pi * 1130 * T(.02))))[:len(x)] * env(d, .05, .2); poe(y, t0, g, pan); poe(y, t0, g * .8, pan, molh)
for a in ((.9, .9, 38, .10, -.7), (2.6, .7, 50, .08, .6), (7.4, .6, 45, .06, .7), (14.6, 1.1, 30, .13, -.6), (16.3, .9, 36, .12, -.4), (19.7, .8, 42, .11, -.3), (30.4, 1.2, 28, .13, -.6), (37.2, 1.3, 30, .10, -.8), (38.4, 1.0, 26, .05, -.9)): range_(*a)
# --- monstro: passos, respiração, fungada, batidas
def boom(t0, g, f=52, pan=0, seco=.5):
    x = T(.9); y = np.sin(2 * np.pi * (f * x + 22 * (1 - np.exp(-x * 22)) / 22 * 2)) * np.exp(-x * 6.5) + seco * fil(rui(.9), 120, 1400) * np.exp(-x * 26); poe(y, t0, g, pan); poe(y, t0, g * .35, pan, molh)
def ar(t0, d, g, pan, fora=False, asp=.5):
    x = T(d); n = rui(d); e = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 1.3; y = fil(n, 380, 1500) + .8 * fil(n, 1900, 3300) * (0 if fora else 1); r = 1 + asp * np.sign(np.sin(2 * np.pi * np.cumsum(27 + 9 * np.sin(5 * x)) / SR)); y = y * e * r; poe(y, t0, g, pan); poe(y, t0, g * .5, pan, molh)
for k, tt in enumerate((.4, 1.5, 2.6, 3.7)): boom(tt, .30, 44, -.6 + .4 * k)
for tt in (14.7, 15.9, 17.1): boom(tt, .30, 42, -.5)
for tt, d, f in ((15.0, 1.0, 0), (17.4, 1.3, 1), (19.4, .5, 0), (20.0, .5, 0), (21.0, 1.4, 1), (22.6, .35, 0), (22.95, .35, 0), (31.3, 1.0, 0), (32.4, .8, 1), (34.1, .45, 0), (34.65, .45, 0), (35.2, .9, 0), (36.4, 1.3, 1)): ar(tt, d, .07 if tt > 19 else .045, -.35, f)
for tt in (20.3, 20.75, 21.2, 21.9, 22.3):  # dedos tateando
    for j in range(4): x = T(.05); poe(np.sin(2 * np.pi * (300 + 40 * j) * x) * np.exp(-x * 120) + .4 * fil(rui(.05), 900) * np.exp(-x * 200), tt + j * .055, .16, .3)
def grito(t0, d, g):
    x = T(d); f = 330 + 420 * np.minimum(1, x / .25) - 260 * (x / d) ** 2 + 26 * np.sin(2 * np.pi * 31 * x) + 40 * np.cumsum(rg.standard_normal(len(x))) / np.sqrt(len(x)); p = 2 * np.pi * np.cumsum(f) / SR; y = np.tanh(2.2 * (np.sin(p) + .6 * np.sin(1.503 * p) + .5 * np.sin(2.01 * p) + .5 * fil(rui(d), 900, 5000))) * env(d, .03, .5); y = fil(y, 260, 4600); poe(y, t0, g, -.2); poe(y, t0, g * .7, -.2, molh)
grito(22.93, 1.15, .13); boom(23.42, .85, 48, .3, .9); grito(26.6, 1.3, .09)
# --- perseguição
for i in range(8): boom(24.0 + .533 * i, .55 if i % 2 == 0 else .42, 46, -.3 + .5 * (i % 2), .7)
b = T(4.6); cor = sum(np.sign(np.sin(2 * np.pi * f * (1 + .012 * b) * b)) for f in (73.4, 77.8, 110, 116.5)); cor = fil(cor, 60, 900) * env(4.6, .6, .5) * (.7 + .3 * np.sin(2 * np.pi * 7.5 * b)); poe(cor, 23.9, .032); poe(cor, 23.9, .025, 0, molh)
for i in range(34): x = T(.07); poe(np.sin(2 * np.pi * 95 * x) * np.exp(-x * 60) + .15 * fil(rui(.07), 500) * np.exp(-x * 90), 24 + i * .1333, .15 * (1.5 if i % 4 == 0 else 1))
# tensão subindo até apagar
d = 4.0; x = T(d); y = sum(np.sin(2 * np.pi * np.cumsum(f * 2 ** (x / d * .9)) / SR) for f in (196, 207.6, 293.7, 311)) * (x / d) ** 2 * env(d, .01, .01); poe(y, 29.25, .05); poe(y, 29.25, .05, 0, molh)
for tt in (28.2 + 1.5, 28.2 + 1.75): boom(tt, .22, 90, .3, 1.2)  # ele empurra a porta
x = T(.5); poe(fil(rui(.5), 300, 5200) * np.exp(-((x - .1) / .07) ** 2), 33.10, .5, .2); x = T(1.6); poe(fil(rui(1.6), 3500) * np.exp(-x * 2.6), 33.32, .035, .2)  # sopro e chiado do pavio
# --- coração no escuro
def cor_(t0, g):
    for o, a in ((0, 1), (.2, .7)): x = T(.3); poe(np.sin(2 * np.pi * (46 * x + .6 * (1 - np.exp(-x * 40)))) * np.exp(-x * 15), t0 + o, g * a)
for a, b_, p, g in ((19.6, 22.8, .72, .34), (33.7, 39, .82, .50), (39, 44, 1.15, .24)):
    while a < b_: cor_(a, g); a += p
# --- olhos abrindo: notinha para cada par; acorde final
for i in range(14): x = T(1.4); f = [523, 587, 622, 784, 830, 932][i % 6] * (1 + .004 * (i % 3)); y = (np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * 5); poe(y, 44.3 + 1 + i * .13 + .05, .035, (-1) ** i * .6); poe(y, 44.3 + 1 + i * .13 + .05, .06, (-1) ** i * .6, molh)
boom(47.3, .8, 40, 0, .3); x = T(1.9); poe(sum(np.sin(2 * np.pi * f * x) for f in (73.4, 87.3, 110, 146.8)) * np.exp(-x * 1.6), 47.3, .07)
# --- efeitos prontos (ElevenLabs)
cx = fil(le(sfx + "/caixinha.mp3"), 250); poe(cx[:int(14 * SR)] * env(min(14, len(cx) / SR), .5, 3)[:len(cx[:int(14 * SR)])], .2, .16, .2)
fi = cx[:int(9 * SR)]; poe(fi * env(len(fi) / SR, 2, 2), 39.6, .16, -.1); poe(fi * env(len(fi) / SR, 2, 2), 39.6, .12, -.1, molh)
ch = le(sfx + "/chama.mp3"); ch = np.tile(ch, 5)[:int(33.2 * SR)]; ch[-600:] *= np.linspace(1, 0, 600); poe(ch, 0, .22)
ps = le(sfx + "/passos.mp3"); ps = np.tile(ps, 3); poe(ps[:int(8.9 * SR)] * env(8.9, .1, .3), 4.7, .30); poe(ps[:int(1.2 * SR)] * env(1.2, .05, .2), 14.4, .25)
co = np.tile(le(sfx + "/corrida.mp3"), 2); poe(co[:int(5.2 * SR)] * env(5.2, .05, .2), 24.0, .40, .2)
# --- voz
FALAS = [.35, 2.95, 4.95, 8.45, 11.35, 15.15, 19.75, 24.45, 28.95, 36.55, 39.25, 41.75]; V = np.zeros((N, 2))
for i, a in enumerate(FALAS):
    v = fil(le(f"{voz}/{i:02d}.mp3", True), 70); v *= .115 / np.sqrt(np.mean(v[np.abs(v) > .01] ** 2)); poe(v, a, 1, 0, V); poe(v, a, .07, 0, molh); print(i, a, "->", round(a + len(v) / SR, 2))
e = np.convolve(np.abs(V[:, 0]), np.ones(9600) / 9600, "same"); L *= (1 - .45 * np.clip(e / .03, 0, 1))[:, None]
w = np.stack([fftconvolve(molh[:, c], ir[:, c])[:N] for c in (0, 1)], 1); m = L + V + w * .55; m = np.tanh(m * 1.25) / 1.25; m[-9600:] *= np.linspace(1, 0, 9600)[:, None]
bb = lambda s: fil(s[:, 0], 300, 4000)
vb, fb = bb(V), bb(L + w * .55)
for i, a in enumerate(FALAS): s = slice(int(a * SR), int((a + 1.4) * SR)); print("fala", i, "voz-fundo dB", round(20 * np.log10(vb[s].std() / fb[s].std()), 1))
g = 10 ** (-17.5 / 20) / m[:int(24 * SR)].std(); m = np.tanh(m * g * .9) / .9 * .92  # ganho fixo: preserva o silêncio depois que a chama apaga
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "alimiter=limit=0.84:level=false", saida], input=m.astype(np.float32).tobytes())
