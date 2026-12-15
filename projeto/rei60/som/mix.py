# Trilha épica e efeitos feitos por código + narração do ElevenLabs (Dom Sebastião, ~73 s)
import json, numpy as np, wave, subprocess
SR = 44100; DUR = json.load(open("tempos.json"))["dur"]; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(5)
def env(a, b, fa=0.3, fb=0.3): return np.clip((t - a) / fa, 0, 1) * np.clip((b - t) / fb, 0, 1)
def filtro(x, lo=None, hi=None, ordem=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(f)
    if hi: g *= 1 / (1 + (f / hi) ** ordem)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1)) ** ordem)
    return np.fft.irfft(X * g, len(x))
def por(dest, s0, y, amp=1.0):
    s = int(s0 * SR)
    if s < 0: y = y[-s:]; s = 0
    e = min(N, s + len(y))
    if e > s: dest[s:e] += y[:e - s] * amp
def nota(n): return 440 * 2 ** ((n - 69) / 12)
mus = np.zeros(N); perc = np.zeros(N); fx = np.zeros(N)

# ---------- cordas e coral (acordes) ----------
def serra(f, vib=0.0):
    fase = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.2 * t))) / SR
    return 2 * ((fase / (2 * np.pi)) % 1) - 1
def acorde(a, b, notas, amp=0.04, hi=1400, coro=False, fa=0.6, fb=0.6):
    s, e = int(max(0, a - fa) * SR), int(min(DUR, b + fb) * SR); L = e - s; tt = np.arange(L) / SR
    x = np.zeros(L)
    for k, n in enumerate(notas):
        f = nota(n)
        for d in (-0.003, 0.0, 0.004):
            fase = 2 * np.pi * f * (1 + d) * tt + 0.004 * np.sin(2 * np.pi * 5 * tt + k) * f
            x += 2 * ((fase / (2 * np.pi)) % 1) - 1
    if coro:  # formantes de "ah"
        x = filtro(x, 500, 900, 2) * 2.2 + filtro(x, 1000, 1300, 2) * 1.2
    else:
        x = filtro(x, 60, hi)
    w = np.clip((tt) / fa, 0, 1) * np.clip((L / SR - tt) / fb, 0, 1)
    mus[s:e] += x * w * amp
# notas MIDI: D2=38 F2=41 G2=43 A2=45 Bb2=46 C3=48 D3=50 ...
Dm, Bb, F, C, Gm, A, Dsus = [38, 50, 53, 57, 62], [34, 46, 50, 53, 58], [41, 48, 53, 57, 60], [36, 48, 52, 55, 60], [43, 50, 55, 58, 62], [45, 49, 52, 57, 64], [38, 50, 55, 57, 62]
# abertura
acorde(0.0, 4.7, [38, 50, 57], 0.035, 900, fa=2.0); acorde(1.5, 8.9, [62, 65, 69], 0.02, coro=True, fa=2.0)
acorde(4.7, 8.9, Dm, 0.04, 1200)
# infância e glória
for (a, b, ch) in [(8.9, 10.6, Dm), (10.6, 12.4, Bb), (12.4, 14.0, F), (14.0, 15.85, C)]: acorde(a, b, ch, 0.04, 1500, fa=0.4, fb=0.4)
acorde(14.6, 15.9, [72, 76, 79], 0.03, coro=True, fa=0.4)
# marcha (conselhos, exército, mar)
for (a, b, ch) in [(15.85, 17.9, Dm), (17.9, 20.2, Gm), (20.2, 21.8, Bb), (21.8, 23.4, A)]: acorde(a, b, ch, 0.045, 1600, fa=0.2, fb=0.3)
acorde(17.9, 23.4, [62, 65, 69], 0.022, coro=True, fa=0.5)
# tensão no deserto
acorde(23.4, 30.4, [38, 45, 50], 0.04, 700, fa=0.8); acorde(26.8, 30.4, [74, 75], 0.012, 3000, fa=2.0)
# batalha
for (a, b, ch) in [(30.4, 32.6, Dm), (32.6, 34.2, Bb), (34.2, 35.7, A)]: acorde(a, b, ch, 0.05, 2000, fa=0.1, fb=0.2)
acorde(30.4, 35.7, [62, 65, 69, 74], 0.03, coro=True, fa=0.2)
# ruína e a frase do rei
for (a, b, ch) in [(35.7, 37.6, Dm), (37.6, 39.5, Bb), (39.5, 42.0, Gm)]: acorde(a, b, ch, 0.04, 1100, fa=0.5)
acorde(42.0, 47.0, [38, 50], 0.04, 700, fa=0.5); acorde(43.3, 47.0, [69, 74, 77], 0.022, coro=True, fa=1.2)
# a cavalgada final
for (a, b, ch) in [(47.0, 48.3, Dm), (48.3, 49.5, Bb), (49.5, 50.3, A)]: acorde(a, b, ch, 0.05, 2000, fa=0.2, fb=0.1)
acorde(47.0, 50.3, [62, 65, 69, 74], 0.035, coro=True, fa=0.5, fb=0.1)
acorde(50.2, 51.9, [38, 45, 50, 57, 62], 0.06, 1800, fa=0.01, fb=1.5)
# elegia
for (a, b, ch) in [(52.6, 56.6, [38, 50, 57, 62]), (56.6, 60.3, [34, 46, 53, 58]), (60.3, 64.2, [43, 50, 55, 58])]: acorde(a, b, ch, 0.035, 900, fa=1.2, fb=1.0)
# a lenda (névoa)
acorde(64.2, DUR, Dsus, 0.03, 1000, fa=1.5, fb=2.0); acorde(65.5, DUR, [69, 74, 76], 0.024, coro=True, fa=2.5, fb=2.0)
acorde(69.8, DUR, [74, 78, 81], 0.02, coro=True, fa=0.3, fb=2.0)

# ---------- melodia solo (flauta/cello) ----------
def solo(t0, n, dur, amp=0.05, tipo="flauta"):
    L = int(dur * SR); tt = np.arange(L) / SR; f = nota(n) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt) * np.clip(tt / 0.3, 0, 1))
    fase = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(fase) + 0.3 * np.sin(2 * fase) + (0.15 * np.sin(3 * fase) if tipo == "flauta" else 0.5 * np.sin(3 * fase) + 0.3 * np.sin(4 * fase))
    if tipo == "flauta": y += filtro(rng.standard_normal(L), 1500, 4000) * 0.04
    w = np.clip(tt / 0.12, 0, 1) * np.clip((dur - tt) / 0.25, 0, 1)
    por(mus, t0, y * w, amp)
mel = [(52.8, 74, 1.2), (54.0, 72, 0.6), (54.6, 70, 0.6), (55.2, 69, 1.4), (56.8, 70, 1.0), (57.8, 69, 0.6), (58.4, 67, 0.6), (59.0, 65, 1.3),
       (60.5, 67, 1.0), (61.5, 69, 0.6), (62.1, 70, 0.8), (62.9, 69, 1.4)]
for a, n, d in mel: solo(a, n, d + 0.1, 0.045)
for a, n, d in [(42.2, 50, 1.6), (43.8, 53, 1.2), (45.0, 52, 1.0), (46.0, 50, 1.2)]: solo(a, n, d, 0.05, "cello")

# ---------- harpa (Karplus-Strong) ----------
def corda(t0, f, dur=1.6, amp=0.14):
    L = int(dur * SR); P = int(SR / f); buf = rng.uniform(-1, 1, P); y = np.zeros(L)
    for i in range(L): y[i] = buf[i % P]; buf[i % P] = 0.5 * (buf[i % P] + buf[(i + 1) % P]) * 0.997
    por(mus, t0, y, amp)
arp = [62, 69, 74, 76, 81, 76, 74, 69]
for i, k in enumerate(np.arange(64.4, 72.5, 0.36)): corda(k, nota(arp[i % len(arp)]), 1.4, 0.09)
for i, k in enumerate(np.arange(9.0, 14.4, 0.45)): corda(k, nota([62, 65, 69, 74, 69, 65][i % 6]), 1.2, 0.07)

# ---------- sinos ----------
def sino(t0, f, amp=0.25, dur=5.0):
    L = int(dur * SR); tt = np.arange(L) / SR; y = np.zeros(L)
    for r_, a_, d_ in [(0.5, 0.6, 2.5), (1, 1, 1.6), (1.19, 0.5, 1.2), (1.5, 0.4, 1.0), (2.0, 0.35, 0.8), (2.74, 0.25, 0.5), (3.76, 0.15, 0.3)]:
        y += a_ * np.sin(2 * np.pi * f * r_ * tt) * np.exp(-tt / d_)
    por(mus, t0, y * np.clip(tt / 0.003, 0, 1), amp)
for k in [0.6, 2.4, 4.2]: sino(k, 196, 0.16)
sino(69.8, 293.7, 0.12, 4.0)

# ---------- percussão ----------
def tambor(t0, f0=55, dec=0.35, amp=0.6, ruido=0.3):
    L = int(1.2 * SR); tt = np.arange(L) / SR
    y = np.sin(2 * np.pi * f0 * tt * (1 + 0.8 * np.exp(-tt * 18))) * np.exp(-tt / dec) + filtro(rng.standard_normal(L), None, 800) * np.exp(-tt / 0.06) * ruido
    por(perc, t0, y, amp)
def caixa(t0, amp=0.2):
    L = int(0.25 * SR); tt = np.arange(L) / SR
    por(perc, t0, (filtro(rng.standard_normal(L), 1200, 8000) * np.exp(-tt / 0.07) + 0.5 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt / 0.05)), amp)
def rufo(a, b, amp=0.08, crescer=True):
    for k in np.arange(a, b, 0.055): caixa(k, amp * (0.4 + 0.6 * ((k - a) / (b - a) if crescer else 1)))
def prato(t0, amp=0.15, dur=2.5):
    L = int(dur * SR); tt = np.arange(L) / SR; por(perc, t0, filtro(rng.standard_normal(L), 4000, 14000) * np.exp(-tt / (dur / 3)), amp)
def prato_sobe(a, b, amp=0.12):
    s, e = int(a * SR), int(b * SR); u = np.linspace(0, 1, e - s); perc[s:e] += filtro(rng.standard_normal(e - s), 4000, 14000) * u ** 3 * amp
# impactos
for k, a in [(4.7, 0.9), (15.85, 0.7), (30.4, 1.0), (35.7, 0.8), (50.2, 1.1)]: tambor(k, 40, 1.2, a, 0.6)
prato_sobe(13.6, 14.8, 0.12); prato(14.8, 0.18, 3.0); tambor(14.8, 45, 1.0, 0.8)
# marcha 15.85–23.4
p = 60 / 92
for k in np.arange(15.85, 23.3, p):
    tambor(k, 58, 0.3, 0.45); caixa(k + p / 2, 0.12); caixa(k + p * 0.75, 0.07)
rufo(22.4, 23.4, 0.09)
# tensão crescente 23.4–30.4 (batidas cada vez mais rápidas)
k = 23.6
while k < 30.3:
    u = (k - 23.4) / 7; tambor(k, 50, 0.4, 0.3 + 0.4 * u, 0.2); k += 1.1 - 0.8 * u
rufo(29.0, 30.4, 0.12); prato_sobe(28.8, 30.4, 0.15)
# batalha 30.4–35.7
p = 60 / 140
for i, k in enumerate(np.arange(30.4, 35.6, p / 2)):
    tambor(k, 62 if i % 4 else 48, 0.22, 0.42 if i % 2 == 0 else 0.25);
    if i % 4 == 2: caixa(k, 0.15)
prato(30.4, 0.2, 3.0); prato(32.6, 0.18, 2.5); prato(34.2, 0.15, 2)
# cavalgada 47–50.2 (ritmo de galope, crescendo)
for i, k in enumerate(np.arange(47.0, 50.15, 0.36)):
    u = (k - 47) / 3.2; tambor(k, 60, 0.2, 0.25 + 0.35 * u); tambor(k + 0.09, 66, 0.15, 0.18 + 0.25 * u); tambor(k + 0.18, 54, 0.25, 0.3 + 0.4 * u)
rufo(49.2, 50.2, 0.14); prato_sobe(48.6, 50.2, 0.2); prato(50.2, 0.25, 4.0)
# coração lento na frase do rei
for k in np.arange(42.2, 46.9, 1.05): tambor(k, 45, 0.25, 0.35, 0.0); tambor(k + 0.25, 42, 0.2, 0.22, 0.0)
# metais (stabs) em momentos-chave
def metal(t0, notas, dur=0.9, amp=0.05):
    L = int(dur * SR); tt = np.arange(L) / SR; y = np.zeros(L)
    for n in notas:
        f = nota(n); fase = 2 * np.pi * f * tt; y += 2 * ((fase / (2 * np.pi)) % 1) - 1
    y = filtro(y, 100, 2200) * np.clip(tt / 0.04, 0, 1) * np.exp(-tt / (dur * 0.6))
    por(mus, t0, y, amp)
for k, ns in [(4.7, [50, 57, 62]), (14.8, [48, 55, 60, 64]), (19.3, [55, 58, 62]), (30.4, [50, 57, 62]), (31.45, [50, 57, 62]), (32.6, [46, 53, 58]), (34.2, [45, 52, 57, 61]), (50.2, [50, 57, 62, 65])]: metal(k, ns, 1.2, 0.05)

# ---------- efeitos ----------
def ruido(a, b, lo, hi, amp, forma=None):
    s, e = int(a * SR), int(min(b, DUR) * SR); n = filtro(rng.standard_normal(e - s), lo, hi)
    u = np.linspace(0, 1, e - s); w = np.sin(np.pi * u) ** 2 if forma is None else forma(u)
    fx[s:e] += n * w * amp
um = lambda u: np.clip(u * 8, 0, 1) * np.clip((1 - u) * 8, 0, 1)
# vento, mar, gaivotas
ruido(0, 8.9, 100, 700, 0.05, um); ruido(20.2, 23.4, 80, 900, 0.18, lambda u: (0.6 + 0.4 * np.sin(u * 14)) * um(u))
ruido(60.3, DUR, 80, 900, 0.12, lambda u: (0.6 + 0.4 * np.sin(u * 30)) * um(u)); ruido(64.2, DUR, 200, 1200, 0.06, um)
for k in [1.2, 3.1]:
    L = int(0.35 * SR); tt = np.arange(L) / SR; por(fx, k, np.sin(2 * np.pi * np.cumsum(1800 - 900 * tt / 0.35) / SR) * np.hanning(L), 0.02)
# multidão de soldados / aplauso no exército
ruido(17.9, 20.4, 300, 2500, 0.08)
# deserto: vento quente
ruido(23.4, 30.4, 150, 1500, 0.07, um)
# canhões
for k in [30.75, 31.45, 31.9, 32.3]:
    L = int(2.5 * SR); tt = np.arange(L) / SR
    y = filtro(rng.standard_normal(L), None, 300) * np.exp(-tt / 0.5) * 3 + filtro(rng.standard_normal(L), 800, 6000) * np.exp(-tt / 0.04) + np.sin(2 * np.pi * 38 * tt) * np.exp(-tt / 0.4)
    por(fx, k, y, 0.4)
# cavalaria: galope e rugido da batalha
for k in np.arange(32.6, 35.7, 0.12): L = int(0.07 * SR); por(fx, k + rng.random() * 0.04, filtro(rng.standard_normal(L), 80, 600) * np.exp(-np.arange(L) / (SR * 0.02)), 0.5)
ruido(32.4, 39.5, 200, 2200, 0.16, lambda u: np.clip(u * 6, 0, 1) * np.clip((1 - u) * 3, 0, 1))
def espada(t0, amp=0.08):
    L = int(0.7 * SR); tt = np.arange(L) / SR; y = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, d in [(2300, 0.25), (3700, 0.18), (5200, 0.12), (6900, 0.08)])
    por(fx, t0, y + filtro(rng.standard_normal(L), 3000, 9000) * np.exp(-tt / 0.01) * 2, amp)
for k in [33.1, 33.5, 34.0, 34.3, 34.9, 35.2, 36.3, 37.4]: espada(k, 0.05)
# fogo crepitando
for k in np.arange(35.7, 52.2, 0.04):
    if rng.random() < 0.45: L = int(0.012 * SR); por(fx, k, filtro(rng.standard_normal(L), 2000, None) * np.hanning(L), 0.18 * rng.random())
ruido(35.7, 52.2, 60, 400, 0.12, um)
# cavalo do rei indo embora (galope que se afasta)
for k in np.arange(47.0, 50.2, 0.36):
    for d in (0, 0.09, 0.18): L = int(0.08 * SR); por(fx, k + d, filtro(rng.standard_normal(L), 80, 700) * np.exp(-np.arange(L) / (SR * 0.025)), 0.5 * (1 - (k - 47) / 4))
# chuva/garoa
ruido(60.3, 64.6, 2000, 9000, 0.05, um)
# grave longo na "desaparição"
L = int(2.0 * SR); tt = np.arange(L) / SR; por(fx, 50.2, np.sin(2 * np.pi * 32 * tt) * np.exp(-tt / 0.8), 0.5)

# ---------- reverb (convolução com cauda de ruído) ----------
def reverb(x, seg=2.4, mixa=0.3):
    L = int(seg * SR); ir = rng.standard_normal(L) * np.exp(-np.arange(L) / (SR * seg / 6)); ir = filtro(ir, 200, 5000); ir /= np.sqrt(np.sum(ir ** 2))
    n = len(x) + L; X = np.fft.rfft(x, n); R = np.fft.rfft(ir, n); w = np.fft.irfft(X * R, n)[:len(x)]
    return x * (1 - mixa) + w * mixa
mus = reverb(mus, 2.8, 0.35); perc = reverb(perc, 1.8, 0.25); fx = reverb(fx, 1.2, 0.15)

voz = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "voz.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).astype(float)
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
voz = reverb(voz, 0.9, 0.08)
ve = np.convolve(np.abs(voz), np.ones(2205) / 2205, "same"); duck = 1 - 0.5 * np.clip(ve / 0.05, 0, 1); duck = np.convolve(duck, np.ones(6615) / 6615, "same")
def norm(x): return x / (np.sqrt(np.mean(x ** 2)) + 1e-9)
mix = voz * 1.0 + (norm(mus) * 0.055 + norm(perc) * 0.05) * duck + norm(fx) * 0.035 * (0.5 + 0.5 * duck)
mix *= np.clip((DUR - t) / 1.2, 0, 1)
mix /= np.max(np.abs(mix)) * 1.12
w = wave.open("mix.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "mix.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "44100", "mix_norm.wav"], check=True)
print("ok", DUR)
