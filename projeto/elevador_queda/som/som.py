# Som do "Elevador caindo — POV": música de elevador, motor, tranco, rangidos, queda livre, freio de segurança
# (guincho e faíscas), campainha de alarme, ventilação, porta forçada e saguão; trilha cômica e as vozes.
# Saída: som/mix_bruto.wav (48 kHz, estéreo). Uso: python3 som/som.py
exec(open("som/_helpers.py").read())
T1, TQ, TF, TP = 7.45, 30.3, 33.75, 56.6
def soma(*xs):
    n = max(len(x) for x in xs); y = np.zeros(n)
    for x in xs: y[:len(x)] += x
    return y
MOVE = curva([(0, 0), (1.5, 0), (1.9, 1), (T1, 1), (T1 + 0.01, 0.4), (TQ, 0.4), (TF, 0.4), (TF + 0.01, 0), (DUR, 0)])
LIVRE = sm(TQ, TQ + 0.6, t) * (1 - sm(TF - 0.02, TF + 0.02, t))
SAGUAO = sm(TP, TP + 0.9, t)

# ======================= AMBIENTE =======================
# motor de tração e zumbido da cabine
mot = np.sin(2 * np.pi * 98 * t + 0.3 * np.sin(2 * np.pi * 0.7 * t)) * 0.5 + np.sin(2 * np.pi * 196 * t) * 0.25 + ruidoN(60, 240) * 0.5
amb += np.stack([mot, mot], 1) * (MOVE * db(-30))[:, None]
# vento no poço (sobe muito na queda livre)
vent = ruidoN(300, 2400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.37 * t))
vent *= 0.08 * MOVE + 1.0 * LIVRE * sm(TQ, TF, t) + 0.1 * LIVRE
amb += np.stack([vent, np.roll(vent, 600)], 1) * db(-20)
# chacoalhar de metal (cabine tremendo)
chac = ruidoN(900, 5000) * np.abs(np.sin(2 * np.pi * 13 * t + 3 * np.sin(2 * np.pi * 2.1 * t))) ** 4
chac *= curva([(0, 0), (T1, 0), (T1 + 0.05, 1.0), (10, 0.5), (14, 0.15), (TQ - 0.2, 0.15), (TQ, 0.9), (TF, 1.2), (TF + 0.05, 0), (DUR, 0)])
amb += np.stack([chac, np.roll(chac, 300)], 1) * db(-26)
# luz fluorescente: zumbido de 120 Hz, estalando quando pisca
luz = (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.2 * np.sin(2 * np.pi * 360 * t)) * 0.2
pisca = (np.floor(t * 31) % 3 == 0).astype(float) * (((t > T1) & (t < 8.9)) | ((t > 29.9) & (t < TF + 0.6)))
luz = luz * (1 - pisca) * (t < TF + 0.6) + filt(rng.standard_normal(N), "highpass", 3000) * 0.5 * np.abs(np.diff(pisca, prepend=0))
amb += np.stack([luz, luz], 1) * db(-36)
# ventilação depois que para (o ar não acaba!) e silêncio de prédio
ven = ruidoN(120, 700) * 0.7 + np.sin(2 * np.pi * 57 * t) * 0.15
amb += np.stack([ven, np.roll(ven, 250)], 1) * (sm(TF + 0.5, TF + 2.5, t) * (1 - 0.6 * SAGUAO) * db(-33))[:, None]
# rangidos de cabo e guia entre os trancos
for tm in [9.3, 11.1, 12.6, 15.0, 17.9, 19.6, 22.4, 24.8, 26.9, 28.6, 29.6, 36.9, 41.0, 46.2, 52.0]:
    put(amb, tm, rangido(rng.uniform(0.3, 0.7), rng.uniform(180, 420)), db(-27 + rng.uniform(-3, 2)), rng.uniform(-0.6, 0.6))
# saguão: sala aberta, rua lá fora, conversa distante
sag = ruidoN(200, 3000) * 0.5 + ruidoN(80, 400) * 0.4
mur = ruidoN(300, 2400) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.7 * t + 2 * np.sin(2 * np.pi * 0.8 * t))))
amb += np.stack([sag + 0.6 * mur, np.roll(sag + 0.6 * mur, 3000)], 1) * (SAGUAO * db(-30))[:, None]
for tm in [58.4, 60.2, 63.1]: put(amb, tm, chiado(0.6, 600, 3000) * env(0.6, 0.2, 0.3), db(-40), rng.uniform(-0.8, 0.8))   # buzina/carro passando longe

# ======================= EFEITOS =======================
def metal(f0=420, d=1.2, dec=3.0):   # pancada de metal com parciais inarmônicas
    tq = tt_(d); x = sum(np.sin(2 * np.pi * f0 * r * tq + r) * g for r, g in ((1, 1), (2.76, 0.6), (5.4, 0.4), (8.9, 0.25))); return x * np.exp(-tq * dec) * np.minimum(1, tq / 0.002)
def guincho(d=2.4, f0=2600, f1=900):  # metal raspando no trilho
    tq = tt_(d); f = np.geomspace(f0, f1, len(tq)) * (1 + 0.04 * np.sin(2 * np.pi * 37 * tq)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.51) / SR)
    return (x * 0.6 + filt(rng.standard_normal(len(tq)), "bandpass", [1500, 7000]) * 0.8) * np.minimum(1, tq / 0.03) * np.minimum(1, (d - tq) / 0.4)
def ding(m=88, d=1.4): tq = tt_(d); f = nota(m); return (np.sin(2 * np.pi * f * tq) + 0.3 * np.sin(2 * np.pi * f * 2.01 * tq)) * np.exp(-tq * 3)
def sino_alarme(d):   # campainha elétrica (martelinho batendo a ~22 Hz)
    tq = tt_(d); x = metal(1250, d, 1.0)[:len(tq)]; tq = tq[:len(x)]; x = x * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 22 * tq))); return x * np.minimum(1, (d - tq) / 0.05)
def porta(d=0.9): x = chiado(d, 150, 1800) * env(d, 0.08, 0.2); tq = tt_(d); return soma(x, 0.3 * np.sin(2 * np.pi * 70 * tq) * env(d, 0.08, 0.2))
def respira(d, f=2.2):   # respiração pesada (puxa e solta)
    tq = tt_(d); return filt(rng.standard_normal(len(tq)), "bandpass", [400, 2600]) * np.abs(np.sin(np.pi * f * tq)) ** 2
# começo: "plim" do andar e porta fechando
put(sfx, 0.15, ding(88), db(-20)); put(sfx, 0.35, ding(84), db(-22)); put(sfx, 0.4, porta(1.0), db(-22), -0.1); put(sfx, 1.4, baque(90, 0.4, 0.3), db(-20)); put(sfx, 1.6, baque(55, 0.5, 0.2), db(-22))
# primeiro tranco
put(sfx, T1, soma(metal(330, 2.0, 2.2), baque(45, 0.9, 0.9) * 1.5), db(-8), 0.1); put(sfx, T1 + 0.05, guincho(0.6, 1900, 1200), db(-18), -0.2)
for k in range(6): put(sfx, T1 + 0.12 + k * 0.16 + rng.uniform(0, 0.05), metal(rng.uniform(600, 1400), 0.3, 12), db(-24), rng.uniform(-0.7, 0.7))
# maromba pulando (aterrissa quando sin(9t) volta a zero descendo)
for k in range(30):
    tm = (np.pi + 2 * np.pi * k) / 9
    if 20.75 < tm < 23.2: put(sfx, tm, baque(70, 0.35, 0.6), db(-14), -0.25); put(sfx, tm, metal(900, 0.25, 14), db(-26), -0.2)
# segunda queda: estalo, queda livre
put(sfx, TQ, soma(metal(260, 2.5, 1.6), baque(40, 1.0, 1.0)), db(-9), -0.1); put(sfx, TQ + 0.05, whoosh(TF - TQ, 250, 3000, 0.6), db(-14))
# freio de segurança: guincho, faíscas, pancada, todo mundo no chão
put(sfx, TF - 0.05, guincho(2.4), db(-12), 0.0)
put(sfx, TF, soma(baque(38, 1.4, 1.2) * 2, metal(180, 2.5, 1.5)), db(-5))
for k in range(24): put(sfx, TF + rng.uniform(0, 1.3), filt(rng.standard_normal(int(0.03 * SR)), "highpass", 2500) * np.exp(-np.arange(int(0.03 * SR)) / SR * 120), db(-22), rng.uniform(-0.6, 0.6))   # faíscas
for k, tm in enumerate([TF + 0.12, TF + 0.2, TF + 0.27, TF + 0.35]): put(sfx, tm, baque(80 + 20 * k, 0.4, 0.8), db(-14), [-0.4, 0.3, -0.2, 0.5][k])   # bundas no chão
put(sfx, TF + 0.3, soma(metal(700, 0.6, 6), metal(1100, 0.5, 8)), db(-20), 0.4)   # caixa de ferramentas
# protagonista tentando abrir a porta na unha
for tm in [39.9, 40.4, 40.9, 41.4]: put(sfx, tm, soma(chiado(0.25, 300, 2500) * env(0.25, 0.02, 0.1), metal(500, 0.2, 18) * 0.5), db(-20), -0.05)
# campainha de alarme
put(sfx, 44.45, sino_alarme(2.0), db(-17), 0.35)
# maromba ofegando
put(sfx, 47.7, respira(3.4, 1.6), db(-26), -0.25)
# bombeiro: pé de cabra, porta abrindo, plim
put(sfx, 55.9, metal(380, 0.4, 9), db(-17)); put(sfx, 56.25, soma(metal(420, 0.4, 9), rangido(0.4, 260)), db(-16)); put(sfx, TP, porta(0.95), db(-16)); put(sfx, TP + 0.95, ding(88, 1.6), db(-20))

# ======================= TRILHA =======================
# a) música de elevador (bossa de sala de espera) que trava no tranco
B = 60 / 112; prog = [[50, 57, 60, 64, 69], [55, 59, 62, 65, 69], [48, 55, 59, 64, 67], [52, 56, 59, 62, 66]]
def bossa(t0, t1, g=-22):
    k = 0; tm = t0
    while tm < t1:
        ac = prog[(k // 4) % 4]
        if k % 4 in (0, 2): tp(tm, acorde(ac[1:], 1.0), g, -0.2)
        if k % 4 in (1, 3): tp(tm + B * 0.5, acorde(ac[1:], 0.6), g - 3, -0.2)
        if k % 2 == 0: tp(tm, baixo(ac[0] - 12 if ac[0] > 48 else ac[0], 0.5), g + 1)
        for j in range(2): tp(tm + j * B / 2, shaker(0.05), g - 10, 0.3)
        if k % 8 == 0: tp(tm, xilo(nota(ac[-1] + 12), 0.5), g - 4, 0.25)
        tm += B; k += 1
bossa(0.0, T1 - 0.05)
tq = tt_(0.6); tp(T1, np.sin(2 * np.pi * np.cumsum(np.geomspace(nota(76), nota(40), len(tq))) / SR) * np.exp(-tq * 4) * 0.6, -16)   # disco parando
# b) suspense (cordas tremendo) depois do tranco
tp(7.8, cordas([38, 45, 50], 5.8, 9), -18); tp(10.4, cordas([62, 63], 3.0, 14), -24)
# c) explicação do Seu Juvenal: pizzicato irônico calmo
k = 0; tm = 13.5
for m in [62, 66, 69, 66, 64, 67, 71, 67, 62, 66, 69, 74, 72, 69, 66, 62, 64, 67, 71, 67, 62, 66, 69, 66]:
    tp(tm, pizz(nota(m), 0.25), -22, 0.2 * (-1) ** k); tm += 0.29; k += 1
# d) "é só pular!": boing + metais bobos; "mané": trombone
tq = tt_(0.5); tp(20.6, np.sin(2 * np.pi * np.cumsum(nota(45) * (1 + 0.5 * np.exp(-tq * 6) * np.sin(2 * np.pi * 9 * tq))) / SR) * np.exp(-tq * 3), -18)
tp(23.3, metais([46, 53], 0.5, 3), -19)
# e) vendedor: steel drum animado
for i, m in enumerate([74, 76, 79, 81, 79, 76, 74]): tp(28.0 + i * 0.2, steel(nota(m), 0.5), -22, -0.3)
# f) queda livre: cluster subindo até o freio
tp(TQ + 0.1, cordas([50, 51, 56, 57], TF - TQ - 0.05, 18), -14); tp(TQ + 1.0, coro([62, 63, 68], TF - TQ - 0.9), -20)
tp(TF, metais([38, 45, 50, 57], 1.4, 2), -11); tp(TF, bumbo(), -8)
# g) "Tá vendo? Freio de segurança": fanfarrinha orgulhosa
for i, ms in enumerate([[62, 66, 69], [64, 67, 71], [66, 69, 74]]): tp(35.0 + i * 0.22, metais(ms, 0.3 if i < 2 else 1.0, 6 if i < 2 else 2), -20)
# h) protagonista arrombando: pizz nervoso; alarme; tensão baixa até o bombeiro
for i in range(10): tp(39.5 + i * 0.2, pizz(nota(57 + (i % 2) * 3), 0.15), -21, 0.3)
tp(47.6, cordas([38, 45], 8.5, 0), -26); tp(52.6, cordas([40, 47], 4.0, 6), -26)
# i) térreo: a música de elevador volta, alegrinha, e o trombone triste no "me caguei no térreo"
bossa(57.4, 62.6, -25)
for k, m in enumerate([58, 57, 56, 55]):
    d = 0.28 if k < 3 else 0.95; tq = tt_(d); f = nota(m) * (1 + (0.03 * np.sin(2 * np.pi * 5 * tq) if k == 3 else 0))
    tp(63.35 + k * 0.28, 0.5 * filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 900) * np.minimum(1, tq / 0.03) * np.exp(-tq * 1.4), -15)
mus = tr * db(-11)

# ======================= VOZES (cabine pequena: um pouquinho de sala) =======================
ir = rng.standard_normal(int(0.22 * SR)) * np.exp(-np.arange(int(0.22 * SR)) / SR * 22); ir = filt(ir, "lowpass", 5000); ir /= np.abs(ir).sum() ** 0.5 * 4
PAN = {"EU": 0.0, "CIDA": -0.35, "VENDEDOR": -0.5, "JUVENAL": 0.3, "MAROMBA": -0.25, "BOMBEIRO": 0.05}
GAN = {"EU": 1.0, "CIDA": 0.9, "VENDEDOR": 0.85, "JUVENAL": 0.9, "MAROMBA": 0.9, "BOMBEIRO": 0.88}
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    q = f["quem"]; sala = np.convolve(x, ir)[:len(x) + len(ir) - 1]
    y = np.concatenate([x, np.zeros(len(ir) - 1)]) + sala * (0.25 if q != "BOMBEIRO" else 0.12)
    put(voz, f["ini"], y, GAN[q], PAN[q])

# ======================= MIXAGEM =======================
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = voz + (amb + mus) * (1 - 0.45 * fala)[:, None] + sfx * (1 - 0.2 * fala)[:, None]
mix[int((DUR - 0.45) * SR):] *= np.linspace(1, 0, N - int((DUR - 0.45) * SR))[:, None]
mix /= np.abs(mix).max() / 0.89
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
