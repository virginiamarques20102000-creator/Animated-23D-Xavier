"""Teste do gancho: 'Em inglês, essa parte do corpo se chama... Anus. E em português... ÂNUUUS! (cantado)
É por ele que sai o assunto de hoje: o cocô.'  Quatro jeitos de cantar só a palavra ÂNUS:
  A  PSOLA (Praat): voz natural, sem autotune — a nota sobe e segura com vibrato, a vogal é esticada
  B  Fish Audio cantando direto (a própria IA canta)
  C  PSOLA + uma segunda voz suave por cima (terça) e eco — coral leve, ainda natural
  D  WORLD autotune + coral (o efeito que já usamos), só nessa palavra, para comparar
"""
import subprocess, wave, numpy as np, parselmouth
from parselmouth.praat import call
import sys; sys.path.insert(0, "../chiclete")
SR = 44100


def le(p):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", str(SR), "/tmp/_g.wav"], check=True)
    w = wave.open("/tmp/_g.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768


def apara(x, lim=0.02):
    e = np.abs(x) > lim; i = np.argmax(e); j = len(x) - np.argmax(e[::-1]); return x[max(0, i - 400):min(len(x), j + 2000)]


def reverb(x, seg=1.4, mix=0.2):
    r = np.random.default_rng(1); k = int(seg * SR); ir = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir[:300] = 0
    n = 1 << int(np.ceil(np.log2(len(x) + k))); w = np.fft.irfft(np.fft.rfft(np.r_[x, np.zeros(k)], n) * np.fft.rfft(ir, n), n)[:len(x) + k]
    w = w / (np.abs(w).max() + 1e-9) * np.abs(x).max(); return np.r_[x, np.zeros(k)] * (1 - mix) + w * mix


def psola_canta(x, nota=165.0, estica_a=1.8, estica_u=5.0, vib=0.45):
    s = parselmouth.Sound(x, SR)
    pit = s.to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=500)
    f = pit.selected_array["frequency"]; tt = pit.xs(); voz = np.where(f > 0)[0]
    t0, t1 = tt[voz[0]], tt[voz[-1]]; d = t1 - t0
    # 'Â' = primeiro terço da parte com voz, 'u' = último terço (antes do 's')
    a0, a1 = t0, t0 + d * 0.38; u0, u1 = t0 + d * 0.62, t1
    man = call(s, "To Manipulation", 0.01, 70, 500)
    dur = call("Create DurationTier", "d", 0, s.duration)
    for tm, k in [(a0 - 0.01, 1), (a0 + 0.02, estica_a), (a1 - 0.02, estica_a), (a1 + 0.01, 1), (u0 - 0.01, 1), (u0 + 0.02, estica_u), (u1 - 0.01, estica_u), (u1 + 0.02, 1)]:
        call(dur, "Add point", tm, k)
    call([man, dur], "Replace duration tier")
    # tom: entra uma quinta abaixo, sobe pra nota, segura; no 'u' vibrato crescendo e um final que sobe uma terça e volta
    pt = call("Create PitchTier", "p", 0, s.duration)
    st = lambda semi: nota * 2 ** (semi / 12)
    call(pt, "Add point", t0, st(-7)); call(pt, "Add point", t0 + 0.06, st(0)); call(pt, "Add point", a1, st(0))
    call(pt, "Add point", u0, st(0))
    n = 60
    for i in range(n + 1):
        tm = u0 + (u1 - u0) * i / n; prof = vib * min(1, i / (n * 0.4))
        sobe = 4 if 0.55 < i / n < 0.8 else 0
        call(pt, "Add point", tm, st(sobe + prof * np.sin(2 * np.pi * 5.6 * (tm - u0) * estica_u)))
    call(pt, "Add point", u1 + 0.02, st(0))
    call([man, pt], "Replace pitch tier")
    out = call(man, "Get resynthesis (overlap-add)")
    return out.values[0]


def shift_psola(y, semis):
    s = parselmouth.Sound(y, SR); man = call(s, "To Manipulation", 0.01, 70, 600)
    pt = call(man, "Extract pitch tier"); call(pt, "Multiply frequencies", 0, s.duration, 2 ** (semis / 12))
    call([man, pt], "Replace pitch tier"); return call(man, "Get resynthesis (overlap-add)").values[0]


def world_coral(x):
    import pyworld as pw
    from efeitos_canto import aplica_efeito
    f0, t = pw.harvest(x, SR, frame_period=5.0, f0_floor=70, f0_ceil=500); sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    voz = np.where(f0 > 0)[0]; v0, v1 = voz[0], voz[-1]; u0 = v0 + int((v1 - v0) * 0.62)
    m0, m1 = u0 + 2, v1 - 2
    idx = np.r_[np.arange(0, m0), np.linspace(m0, m1, 300).round().astype(int), np.arange(m1, len(f0))]
    nota = np.where(np.arange(len(idx)) < m0 + 150, 165.0, 165.0 * 2 ** (4 / 12)); nota[-40:] = 165.0
    f = np.where(f0[idx] > 0, nota, 0); forca = np.zeros(len(idx)); forca[m0:m0 + 300] = 1; f[m0:m0 + 300] = nota[m0:m0 + 300]
    return aplica_efeito("coral", f, np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap[idx]), forca, SR, 5.0)


def norm(y, pico=0.9): return y / (np.abs(y).max() + 1e-9) * pico


def tun(d=0.9):  # subida de prato antes da palavra cantada
    n = int(d * SR); r = np.random.default_rng(3).standard_normal(n); r = r - np.convolve(r, np.ones(8) / 8, "same")
    return r * np.linspace(0, 1, n) ** 3 * 0.12


def junta(cantado):
    g1, g2, g3, g5 = [apara(le(f"voz/{k}.mp3")) for k in ("g1", "g2", "g3", "g5")]
    sil = lambda s: np.zeros(int(s * SR))
    partes = [norm(g1, 0.8), sil(0.35), norm(g2, 0.85), sil(0.5), norm(g3, 0.8), sil(0.15)]
    pre = np.concatenate(partes); can = norm(cantado, 0.9)
    y = np.concatenate([pre, can, sil(0.25), norm(g5, 0.8), sil(0.5)])
    t = tun(); i = len(pre) - len(t); y[i:i + len(t)] += t
    return y


def grava(y, arq):
    y = norm(y, 0.89)
    with wave.open("/tmp/_o.wav", "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_o.wav", "-af", "loudnorm=I=-14:TP=-1", "-ar", "44100", "-b:a", "192k", arq], check=True)
    print(arq)


if __name__ == "__main__":
    g4 = apara(le("voz/g4.mp3"))
    A = psola_canta(g4)
    grava(junta(reverb(A, 1.2, 0.15)), "teste_A_natural.mp3")
    grava(junta(reverb(apara(le("voz/g4c.mp3")), 1.2, 0.12)), "teste_B_fish_cantando.mp3")
    C = A + 0.45 * np.r_[np.zeros(int(0.015 * SR)), shift_psola(A, 4)][:len(A)] + 0.3 * shift_psola(A, -12)[:len(A)]
    grava(junta(reverb(C, 1.6, 0.25)), "teste_C_natural_coral_leve.mp3")
    import os; os.chdir("../chiclete"); D = world_coral(g4); os.chdir("../coco")
    grava(junta(reverb(D, 1.4, 0.15)), "teste_D_autotune_coral.mp3")
