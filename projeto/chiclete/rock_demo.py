"""Teste do efeito ROCK: a parte cantada com voz de roqueiro + guitarra distorcida (power chords) + bateria de rock,
e gritos de "Yeaaah!" (Fish Audio) por cima. Gera efeitos_canto/rock_*.mp3
  python3 rock_demo.py
"""
import json, subprocess, numpy as np
from voz_efeitos import le, cantado, grava, lp, hp, reverb, SR

rng = np.random.default_rng(11)
BPM = 132; B = 60 / BPM


def env(n, a, r): x = np.arange(n) / SR; return np.clip(x / a, 0, 1) * np.exp(-x / r)


def guitarra(raiz, d, mudo=False):
    """power chord (raiz + quinta + oitava) em dente de serra, passado por amplificador distorcido e caixa de som"""
    n = int(d * SR); tt = np.arange(n) / SR; y = np.zeros(n)
    for k, mult in enumerate([1, 1.4983, 2]):
        for det in (0.997, 1.003):
            ph = 2 * np.pi * raiz * mult * det * tt + rng.random() * 6
            y += ((ph / (2 * np.pi)) % 1 * 2 - 1) * (1 if k < 2 else 0.6)
    y *= env(n, 0.003, 0.09 if mudo else 1.6)
    y = np.tanh(hp(y, 90) * 9)                         # amp no talo
    y = lp(lp(y, 4200), 6000) + 0.3 * lp(y, 900)        # caixa 4x12
    return y * 0.3


def kick(): n = int(0.3 * SR); f = np.geomspace(130, 45, n); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.1)
def caixa(): n = int(0.3 * SR); return hp(lp(rng.standard_normal(n), 7000), 1000) * env(n, 0.001, 0.08) * 0.7 + np.sin(2 * np.pi * 190 * np.arange(n) / SR) * env(n, 0.001, 0.05) * 0.5
def prato(d=1.6): n = int(d * SR); return hp(rng.standard_normal(n), 5000) * env(n, 0.002, 0.5) * 0.35
def chimbal(): n = int(0.06 * SR); return hp(rng.standard_normal(n), 8000) * env(n, 0.001, 0.02) * 0.3


def poe(y, x, t, g=1.0):
    i = int(t * SR); m = min(len(x), len(y) - i)
    if m > 0: y[i:i + m] += x[:m] * g


def base(dur, intro):
    """intro de guitarra (riff), depois palhetada abafada em colcheias seguindo C - A - F - G, bateria, final com acorde tocando"""
    n = int((dur + intro + 2.5) * SR); g = np.zeros(n); d = np.zeros(n)
    C, A, F, G = 65.41, 55.0, 87.31, 98.0
    # riff da intro
    t = 0.0
    for nota, l in [(C, .5), (C, .5), (G * 0.75, .5), (A * 1.0, .5), (C, .5), (98.0 * 0.5 * 1.0, .5), (C, 1.0)]:
        poe(g, guitarra(nota, l * B * 1.1, mudo=l < 1), t, 0.9); t += l * B
    poe(d, prato(), intro - 0.02)
    k = 0; t = intro
    while t < intro + dur:
        nota = [C, A, F, G][(k // 8) % 4]
        poe(g, guitarra(nota, B * 0.55, mudo=True), t, 0.8 if k % 2 else 1.0)
        c = k % 4
        if c in (0, 2): poe(d, kick(), t)
        if c == 2 and k % 8 == 6: poe(d, kick(), t + B / 2, 0.7)
        if k % 2 == 0: poe(d, chimbal(), t, 0.7)
        if k % 4 == 2: poe(d, caixa(), t, 0.9)
        k += 1; t += B / 2
    # final: acorde aberto tocando + prato + "nhééé" de microfonia
    poe(g, guitarra(C, 2.4), t, 1.1); poe(d, prato(2.0), t); poe(d, kick(), t)
    n2 = int(1.6 * SR); fb = np.sin(2 * np.pi * 1046 * np.arange(n2) / SR * (1 + 0.003 * np.sin(np.arange(n2) / SR * 30))) * np.linspace(0, 0.12, n2)
    poe(g, np.tanh(fb * 3) * 0.3, t + 0.6)
    return g * 0.55 + d * 0.8, t


def faz(nome, linhas, yeahs, arq):
    partes = []
    for fid in linhas:
        x = le(f"voz/{fid}.mp3"); al = json.load(open(f"voz/{fid}.json"))
        v = cantado(x, fid, al, nome); partes += [v, np.zeros(int(0.5 * SR))]
    voz = np.concatenate(partes); voz = hp(voz, 120); voz = voz / np.abs(voz).max()
    intro = 4 * B
    banda, tfim = base(len(voz) / SR, intro)
    vz = np.zeros(len(banda)); poe(vz, voz, intro, 1.0)
    e = np.sqrt(np.convolve(vz ** 2, np.ones(2205) / 2205, "same")); duck = 1 - 0.45 * np.clip(e / 0.08, 0, 1)
    mix = banda * np.convolve(duck, np.ones(2205) / 2205, "same") * 0.75 + vz * 1.15
    ys = [le(f"voz/{y}.mp3") for y in yeahs]
    for j, (y, quando) in enumerate(zip(ys, [0.25, tfim + 0.15])):
        y = np.tanh(hp(y, 200) / (np.abs(y).max() + 1e-9) * 2.5); y = reverb(y, 1.2, 0.3)
        poe(mix, y, quando, 0.55)
    grava(mix, "/tmp/_rock.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_rock.wav", "-af", "loudnorm=I=-14:TP=-1", "-ar", "44100", "-b:a", "192k", arq], check=True)
    print(arq, round(len(mix) / SR, 1))


if __name__ == "__main__":
    faz("rock", ["f3"], ["yeah1", "yeah2"], "efeitos_canto/rock_1_roqueiro.mp3")
    faz("rock_grito", ["f3"], ["yeah1", "yeah2"], "efeitos_canto/rock_2_grito.mp3")
    faz("rock80", ["f3"], ["yeah1", "yeah2"], "efeitos_canto/rock_3_anos80.mp3")
    faz("rock", ["f3", "f7", "f9"], ["yeah1", "yeah2"], "efeitos_canto/rock_4_tres_partes.mp3")
