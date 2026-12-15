# Som do teste PS1 (11,4 s), todo feito por código: despertador do celular, ventilador, grilos, rua de
# madrugada, ônibus a diesel chegando, freio a ar, porta, passos e uma trilha melancólica de "jogo de PS1".
#   python3 som.py saida.wav
import sys, wave
import numpy as np

SR = 44100; DUR = 11.4; CORTE = 5.6
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N); Rr = np.zeros(N)

def env(a, b, ataque=0.01, solta=0.05):
    e = np.zeros(N); i0, i1 = int(a * SR), min(N, int(b * SR))
    if i1 <= i0: return e
    x = np.arange(i1 - i0) / SR; d = (i1 - i0) / SR
    e[i0:i1] = np.minimum(1, np.minimum(x / ataque, (d - x) / solta).clip(0))
    return e

def lp(x, fc):  # passa-baixa de 1 polo
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y

def lp_rapido(x, fc, n=2):
    a = np.exp(-2 * np.pi * fc / SR)
    from itertools import accumulate
    y = x
    for _ in range(n):
        # filtro IIR via lfilter manual com cumsum não existe; usa convolução exponencial truncada
        k = int(SR / fc * 4) + 1; h = (1 - a) * a ** np.arange(k)
        y = np.convolve(y, h)[:len(x)]
    return y

def add(sig, pan=0.0, ganho=1.0):
    global L, Rr
    L += sig * ganho * np.sqrt(0.5 * (1 - pan)); Rr += sig * ganho * np.sqrt(0.5 * (1 + pan))

quarto = env(0, CORTE, 0.01, 0.02); rua = env(CORTE, DUR, 0.01, 0.3)
ruido = rng.standard_normal(N)

# ---------- quarto ----------
# ventilador: ruído grave com batida das pás
vent = lp_rapido(ruido, 500) * (1 + 0.25 * np.sin(2 * np.pi * 25 / (2 * np.pi) * 3 * t))
add(vent * quarto, -0.3, 0.35)
# grilos lá fora
gr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 30 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > 0)
add(gr * quarto, 0.6, 0.02)
# despertador: bipes quadrados 4 por segundo até 2,6 s
bip = np.sign(np.sin(2 * np.pi * 1320 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 1980 * t)) * 0.3
porta_bip = ((np.floor(t * 4) % 2) == 1) & (t < 2.6) & (t > 0.05)
bip = lp_rapido(bip * porta_bip, 5000, 1)
add(bip, 0.2, 0.16)
# vibração do celular na madeira
vib = np.sin(2 * np.pi * 180 * t) * porta_bip * lp_rapido(ruido, 300, 1)
add(vib, 0.2, 0.5)
# toque na tela (2,6 s), coberta mexendo (3,3–4,4), rangido da cama
def burst(a, d, fc, g, pan=0):
    e = env(a, a + d, 0.005, d * 0.7); add(lp_rapido(rng.standard_normal(N), fc, 1) * e, pan, g)
burst(2.58, 0.04, 3000, 0.4, 0.2)
burst(3.3, 1.1, 1500, 0.25, 0)
burst(4.45, 0.7, 1200, 0.18, 0)
ran = np.sin(2 * np.pi * (220 + 40 * np.sin(2 * np.pi * 3 * t)) * t) * env(3.7, 4.2, 0.1, 0.2)
add(lp_rapido(ran * (1 + 0.5 * np.sign(np.sin(2 * np.pi * 37 * t))), 900, 1), 0, 0.06)
# suspiro cansado (ruído respirado)
s = env(4.7, 5.5, 0.15, 0.5) * lp_rapido(rng.standard_normal(N), 900, 2)
add(s, 0, 0.5)

# ---------- rua ----------
u = t - CORTE
vento = lp_rapido(ruido, 250) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t))
add(vento * rua, 0, 0.6)
# zumbido da lâmpada de sódio
add(np.sin(2 * np.pi * 120 * t) * rua * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t)), 0.3, 0.012)
# passarinhos do amanhecer
for a in [6.1, 6.35, 7.9, 8.1, 9.7]:
    e = env(a, a + 0.12, 0.005, 0.08)
    f = 3200 + 900 * np.sin(2 * np.pi * 14 * (t - a))
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * e, -0.5, 0.05)
# cachorro latindo longe
for a in [7.2, 7.55]:
    e = env(a, a + 0.18, 0.01, 0.12)
    add(lp_rapido(np.sign(np.sin(2 * np.pi * 330 * t)) * e + rng.standard_normal(N) * e * 0.3, 1200, 1), 0.7, 0.05)
# ônibus: motor diesel chegando (fica mais alto e mais grave), para em u = 4,3
parar = 4.3
k = np.clip(u / parar, 0, 1)
dist = np.where(u < parar, (1 - (1 - (1 - k) ** 1)) * 120 + 4, 4)
dist = np.where(u < parar, 130 * (1 - (1 - (1 - k)) ** 1) * (1 - k) ** 1.4 + 4, 4)
vol = np.clip(6 / dist, 0, 1) * rua
rpm = np.where(u < parar, 38 - 10 * k, 22)
fase = np.cumsum(rpm) / SR
motor = np.sign(np.sin(2 * np.pi * fase)) * 0.6 + np.sin(2 * np.pi * 2 * fase) * 0.4 + 0.5 * lp_rapido(ruido, 200, 1)
motor = lp_rapido(motor * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * fase * 0.5))), 700, 2)
add(motor * vol, 0.4, 0.4)
# freio a ar e porta abrindo
e = env(CORTE + parar - 0.1, CORTE + parar + 0.9, 0.02, 0.6)
add((rng.standard_normal(N) - lp_rapido(rng.standard_normal(N), 2500, 1)) * e, 0.3, 0.18)
e = env(CORTE + 4.9, CORTE + 5.5, 0.01, 0.4)
add((rng.standard_normal(N) - lp_rapido(rng.standard_normal(N), 2000, 1)) * e, 0.25, 0.14)
e = env(CORTE + 5.45, CORTE + 5.52, 0.002, 0.05)
add(lp_rapido(rng.standard_normal(N), 600, 1) * e, 0.25, 1.2)
# passos (andar: 1,6 ciclos/s = 3,2 passos/s, de u = 3,6 a 5,4)
for a in np.arange(3.62, 5.4, 1 / 3.2):
    e = env(CORTE + a, CORTE + a + 0.06, 0.002, 0.05)
    add(lp_rapido(rng.standard_normal(N), 800, 1) * e, -0.1, 0.9)

# ---------- trilha: pad melancólico + arpejo de piano elétrico (FM simples) ----------
def nota(m): return 440 * 2 ** ((m - 69) / 12)
acordes = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
musica = np.zeros(N); dur_ac = 2.85
for i in range(4):
    a = i * dur_ac; e = env(a, a + dur_ac + 0.4, 0.6, 0.8)
    for m in acordes[i]:
        f = nota(m)
        musica += (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 1.003 * t + 1)) * e * 0.12
    for j, m in enumerate(acordes[i] + [acordes[i][1] + 12]):
        b = a + j * dur_ac / 4; f = nota(m + 12)
        ee = env(b, b + 0.9, 0.005, 0.85) ** 2
        mod = 1.5 * ee * np.sin(2 * np.pi * f * 2 * t)
        musica += np.sin(2 * np.pi * f * t + mod) * ee * 0.09
musica = lp_rapido(musica, 2400, 1)
# eco simples
eco = np.zeros(N); d = int(0.33 * SR); eco[d:] = musica[:-d] * 0.35
add(musica + eco, 0, 0.55)

# ---------- master: um pouco de "lo-fi" (12 bits) e normaliza ----------
st = np.stack([L, Rr], 1)
st = st / (np.abs(st).max() + 1e-9) * 0.85
st = np.round(st * 2048) / 2048
fade = np.ones(N); fade[-int(0.3 * SR):] = np.linspace(1, 0, int(0.3 * SR)); st *= fade[:, None]
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok", sys.argv[1])
