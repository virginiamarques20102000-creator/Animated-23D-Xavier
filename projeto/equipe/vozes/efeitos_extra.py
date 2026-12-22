"""Efeitos de voz EXTRA do canal Ciência Emo (somam ao autotune WORLD + coral, que NÃO muda).

Entrada de todas as funções: numpy mono float (-1..1) a 44100 Hz. Saída: numpy mono float (pode mudar o tamanho).

Dependências (pip install pedalboard scipy):
  - pedalboard 0.9.x  (Spotify, https://github.com/spotify/pedalboard) — licença GPL-3.0.
    Por dentro usa JUCE (GPL-3) e Rubber Band Library (GPL-2+) no PitchShift / time_stretch.
  - pyworld (já instalado; https://github.com/JeremyCCHsu/Python-Wrapper-for-World-Vocoder, MIT;
    WORLD de M. Morise, BSD-3) — pitch/formante separados.
  - scipy (BSD-3) — filtros butterworth / resample.
  - numpy (BSD-3).
Os algoritmos clássicos (ring modulator "dalek", wow/flutter de fita, reflexões iniciais de sala)
são técnicas de DSP de domínio público, escritas aqui do zero.

Uso rápido:
    from efeitos_extra import EFEITOS, le, grava
    y = EFEITOS["megafone"](le("voz/n1.mp3")); grava(y, "saida.wav")
"""
import subprocess, tempfile, os, wave
import numpy as np
import pyworld as pw
from scipy import signal
import pedalboard as pb

SR = 44100


# ------------------------------------------------------------------ utilidades
def le(path, sr=SR):
    """lê qualquer áudio (ffmpeg) -> numpy mono float64 44100"""
    with tempfile.TemporaryDirectory() as d:
        t = os.path.join(d, "v.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(sr), t], check=True)
        w = wave.open(t)
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768


def grava(y, path, sr=SR, pico=0.89):
    """normaliza e grava wav 16 bit; se terminar em .mp3 converte com ffmpeg.
    [fiscal] pico=None grava SEM normalizar (mantém o volume igualado à voz original)."""
    y = np.asarray(y, np.float64)
    if pico is not None: y = y / (np.abs(y).max() + 1e-9) * pico
    y = np.clip(y, -1, 1)
    alvo = path if path.endswith(".wav") else path + ".tmp.wav"
    with wave.open(alvo, "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
        o.writeframes((y * 32767).astype(np.int16).tobytes())
    if alvo != path:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", alvo, "-b:a", "160k", path], check=True)
        os.remove(alvo)


def _pb(x, plugins):
    """roda uma corrente do pedalboard em numpy mono"""
    y = pb.Pedalboard(plugins)(np.asarray(x, np.float32)[None, :], SR)
    return y[0].astype(np.float64)


def _banda(x, lo, hi, ordem=4):
    sos = signal.butter(ordem, [lo, hi], "bandpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def _norm(y, ref):
    return y / (np.abs(y).max() + 1e-9) * (np.abs(ref).max() + 1e-9)


def _iguala_rms(y, ref):
    """[fiscal] iguala o volume médio (RMS) ao da voz original, sem passar do pico original.
    Usado no megafone, que saía ~7 dB mais alto que a voz normal (medido em LUFS)."""
    g = np.sqrt(np.mean(ref ** 2)) / (np.sqrt(np.mean(y ** 2)) + 1e-9)
    y = y * g
    pk = np.abs(y).max(); lim = np.abs(ref).max()
    return y if pk <= lim else y / pk * lim


def _cauda(x, seg):
    return np.concatenate([x, np.zeros(int(seg * SR))])


def _world(x, f0_k=1.0, formante_k=1.0, vel=1.0):
    """pitch (f0_k), formante (formante_k: >1 boca menor/fina, <1 boca maior/grossa) e velocidade
    independentes, via WORLD (pyworld, MIT / WORLD BSD-3)"""
    x = np.ascontiguousarray(x, np.float64)
    f0, t = pw.harvest(x, SR, frame_period=5.0)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    if formante_k != 1.0:
        n = sp.shape[1]; i = np.arange(n); src = np.clip(i / formante_k, 0, n - 1)
        sp = np.array([np.interp(src, i, r) for r in sp])
    if vel != 1.0:
        idx = np.clip(np.round(np.linspace(0, len(f0) - 1, int(len(f0) / vel))).astype(int), 0, len(f0) - 1)
        f0, sp, ap = f0[idx], sp[idx], ap[idx]
    return pw.synthesize(np.ascontiguousarray(f0 * f0_k), np.ascontiguousarray(sp), np.ascontiguousarray(ap), SR, 5.0)


# ------------------------------------------------------------------ EFEITOS
def telefone(x):
    """Ligação de celular ruim: banda 300–3400 Hz + codec GSM de verdade (o mesmo de celular 2G).
    Origem: pedalboard.GSMFullRateCompressor + filtros (Spotify pedalboard, GPL-3.0; libgsm, licença tipo ISC)."""
    y = _pb(_banda(x, 300, 3400, 6), [pb.GSMFullRateCompressor(), pb.Distortion(drive_db=6), pb.Gain(-3)])
    y = _banda(y, 300, 3400, 4)
    return _norm(y, x)


def megafone(x):
    """Megafone / alto-falante de corneta: faixa estreita 600–4000, distorção forte, pico nasal em 1,8 kHz,
    eco curto de rua. Origem: pedalboard (Distortion, PeakFilter, Delay, Reverb), GPL-3.0."""
    y = _banda(x, 600, 4000)
    y = _pb(y, [pb.PeakFilter(1800, gain_db=9, q=1.2), pb.Distortion(drive_db=24),
                pb.HighpassFilter(500), pb.LowpassFilter(4500),
                pb.Delay(delay_seconds=0.09, feedback=0.15, mix=0.18),
                pb.Reverb(room_size=0.35, wet_level=0.12, dry_level=0.9)])
    return _iguala_rms(y, x)   # [fiscal] antes: _norm (pico) -> ficava ~7 dB mais alto que a voz normal


def caverna(x):
    """Eco de caverna: ecos que voltam (0,28 s, realimentação alta) + reverb enorme e escuro.
    Origem: pedalboard (Delay, Reverb, LowpassFilter), GPL-3.0."""
    y = _pb(_cauda(x, 2.5), [pb.Delay(delay_seconds=0.28, feedback=0.45, mix=0.35),
                             pb.Reverb(room_size=0.95, damping=0.6, wet_level=0.45, dry_level=0.7, width=1.0),
                             pb.LowpassFilter(5000)])
    return _norm(y, x)


def banheiro(x):
    """Dentro do banheiro (azulejo): reflexões iniciais curtíssimas e brilhantes (sala pequena e dura)
    + reverb curto. Reflexões: técnica clássica de "image source" escrita do zero (domínio público);
    reverb: pedalboard.Reverb (GPL-3.0)."""
    ir = np.zeros(int(0.06 * SR)); ir[0] = 1.0
    for ms, g in [(3.1, .6), (5.3, .5), (7.9, .45), (11.2, .38), (13.7, .33), (17.4, .27), (23.0, .2), (31.5, .15)]:
        ir[int(ms / 1000 * SR)] += g * (-1) ** int(ms)
    y = signal.fftconvolve(_cauda(x, 0.7), ir)[:len(x) + int(0.7 * SR)]
    y = _pb(y, [pb.Reverb(room_size=0.25, damping=0.1, wet_level=0.35, dry_level=0.8, width=0.3),
                pb.PeakFilter(3500, gain_db=4, q=0.8)])
    return _norm(y, x)


def desenho(x):
    """Voz de desenho animado (personagem pequeno e rápido): nota +60%, boca menor (formante x1,22),
    10% mais rápida. Origem: pyworld (MIT) / WORLD (BSD-3)."""
    return _norm(_world(x, f0_k=1.6, formante_k=1.22, vel=1.1), x)


def bebe(x):
    """Voz de bebê: nota quase uma oitava acima, boca bem pequena, um tremidinho e devagar.
    Origem: pyworld (MIT) / WORLD (BSD-3) + vibrato por LFO."""
    xx = np.ascontiguousarray(x, np.float64)
    f0, t = pw.harvest(xx, SR, frame_period=5.0)
    sp = pw.cheaptrick(xx, f0, t, SR); ap = pw.d4c(xx, f0, t, SR)
    n = sp.shape[1]; i = np.arange(n); src = np.clip(i / 1.38, 0, n - 1)
    sp = np.array([np.interp(src, i, r) for r in sp])
    idx = np.clip(np.round(np.linspace(0, len(f0) - 1, int(len(f0) * 1.12))).astype(int), 0, len(f0) - 1)
    f0, sp, ap = f0[idx], sp[idx], ap[idx]
    vib = 1 + 0.035 * np.sin(2 * np.pi * 6.5 * np.arange(len(f0)) * 0.005)
    y = pw.synthesize(np.ascontiguousarray(f0 * 1.85 * vib), np.ascontiguousarray(sp), np.ascontiguousarray(ap), SR, 5.0)
    return _norm(y, x)


def trailer(x):
    """Voz grave de trailer de cinema ("NUM MUNDO... ONDE O XIXI..."): -5 semitons com timbre de peito
    (formante x0,85), compressão pesada, grave reforçado e salão enorme.
    Origem: pyworld (MIT) + pedalboard (Compressor, LowShelf, Reverb, Limiter), GPL-3.0."""
    y = _world(x, f0_k=2 ** (-5 / 12), formante_k=0.85, vel=0.92)
    y = _pb(_cauda(y, 2.0), [pb.LowShelfFilter(140, gain_db=7), pb.Compressor(threshold_db=-24, ratio=6, attack_ms=3, release_ms=120),
                             pb.Gain(8), pb.Reverb(room_size=0.9, damping=0.4, wet_level=0.25, dry_level=0.85),
                             pb.Limiter(threshold_db=-1)])
    return _norm(y, x)


def pitch_formante(x, semitons=4.0):
    """Muda o tom PRESERVANDO o timbre (não vira esquilo): Rubber Band com preserve_formants.
    Bom pra 'mesmo personagem, falando mais agudo de nervoso'. Origem: pedalboard.time_stretch
    (Rubber Band Library GPL-2+, via pedalboard GPL-3.0)."""
    y = pb.time_stretch(np.asarray(x, np.float32)[None, :], SR, stretch_factor=1.0,
                        pitch_shift_in_semitones=semitons, preserve_formants=True)[0]
    return _norm(y.astype(np.float64), x)


def harmonizer(x):
    """Harmonizador falado: a própria fala + terça maior (+4) e quinta (+7) por cima, abertas no tempo
    (cada cópia com atraso de 15–25 ms). Diferente do coral WORLD (que é cantado/afinado): serve em FALA.
    Origem: pedalboard.PitchShift (Rubber Band, GPL) + Delay, GPL-3.0."""
    a = _pb(x, [pb.PitchShift(4), pb.Delay(0.015, 0, 1.0)])
    b = _pb(x, [pb.PitchShift(7), pb.Delay(0.025, 0, 1.0)])
    c = _pb(x, [pb.PitchShift(-12), pb.Delay(0.010, 0, 1.0)])
    y = x + 0.55 * a[:len(x)] + 0.45 * b[:len(x)] + 0.3 * c[:len(x)]
    y = _pb(y, [pb.Reverb(room_size=0.5, wet_level=0.15, dry_level=0.9)])
    return _norm(y, x)


def chorus(x):
    """Chorus (voz "dobrada", sonhadora, combina com o dreamcore). Origem: pedalboard.Chorus, GPL-3.0."""
    return _norm(_pb(x, [pb.Chorus(rate_hz=0.8, depth=0.35, centre_delay_ms=9, feedback=0.1, mix=0.55)]), x)


def flanger(x):
    """Flanger (jato/tubo, "teletransporte", entrando no portal). Chorus com atraso curtinho e
    realimentação alta = flanger. Origem: pedalboard.Chorus, GPL-3.0."""
    return _norm(_pb(x, [pb.Chorus(rate_hz=0.35, depth=0.9, centre_delay_ms=1.5, feedback=0.7, mix=0.6)]), x)


def phaser(x):
    """Phaser (psicodélico/tontura, "efeito de alucinação"). Origem: pedalboard.Phaser, GPL-3.0."""
    return _norm(_pb(x, [pb.Phaser(rate_hz=0.6, depth=0.9, centre_frequency_hz=900, feedback=0.6, mix=0.7)]), x)


def vhs(x, seed=3):
    """Fita VHS / cassete velho: wow & flutter (velocidade da fita oscilando), agudos cortados,
    bitcrush leve, MP3 em bitrate baixo e chiado de fita. Nostalgia anos 90.
    Origem: wow/flutter escrito do zero (DSP clássico); pedalboard (Bitcrush, MP3Compressor), GPL-3.0."""
    n = len(x); t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    desvio = 0.0035 * np.sin(2 * np.pi * 0.7 * t) + 0.0012 * np.sin(2 * np.pi * 7.3 * t + 1)  # wow + flutter
    pos = np.clip(np.cumsum(1 + desvio), 0, n - 1)
    y = np.interp(pos, np.arange(n), x)
    y = _pb(y, [pb.LowpassFilter(6500), pb.HighpassFilter(90), pb.Bitcrush(bit_depth=10),
                pb.MP3Compressor(vbr_quality=8), pb.Distortion(drive_db=4)])[:n]
    chiado = signal.sosfilt(signal.butter(2, 3000, "highpass", fs=SR, output="sos"), r.standard_normal(n)) * 0.012
    return _norm(y + chiado * np.abs(x).max(), x)


def rodoviaria(x):
    """Anúncio de rodoviária / aeroporto: "plim-plom" de aviso (sintetizado), voz em alto-falante de teto
    (banda 400–5000) e salão de concreto enorme com eco atrasado.
    Origem: sino sintetizado do zero; pedalboard (Delay, Reverb), GPL-3.0."""
    def nota(f, d=0.9):
        tt = np.arange(int(d * SR)) / SR
        return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 4)
    plim = np.concatenate([nota(659.3)[:int(.45 * SR)], nota(523.3)]) * 0.5 * np.abs(x).max()
    v = _banda(x, 400, 5000)
    v = _pb(v, [pb.PeakFilter(2500, gain_db=5, q=1), pb.Distortion(drive_db=6)])
    y = np.concatenate([plim, np.zeros(int(0.15 * SR)), _norm(v, x)])
    y = _pb(_cauda(y, 2.5), [pb.Delay(delay_seconds=0.14, feedback=0.25, mix=0.2),
                             pb.Reverb(room_size=0.92, damping=0.3, wet_level=0.33, dry_level=0.75)])
    return _norm(y, x)


def alienigena(x):
    """Alienígena / robô antigo de série (ring modulator a 55 Hz + pouco do sinal original).
    Diferente do 'robo'/'vocoder' do WORLD: este é o clássico modulador em anel.
    Origem: ring modulation, técnica de domínio público escrita do zero; Chorus do pedalboard (GPL-3.0)."""
    t = np.arange(len(x)) / SR
    y = x * np.sin(2 * np.pi * 55 * t) * 0.8 + x * 0.2
    return _norm(_pb(y, [pb.Chorus(rate_hz=2, depth=0.2, mix=0.3)]), x)


def camera_lenta(x, fator=0.55):
    """Câmera lenta de filme (fita desacelerando: a voz fica grossa e arrastada, "nããããoooo").
    Começa normal e vai desacelerando. Origem: pedalboard.time_stretch com curva (Rubber Band, GPL)."""
    xx = np.asarray(x, np.float32)[None, :]
    curva = np.linspace(1.0, fator, xx.shape[1]).astype(np.float64)
    semis = 12 * np.log2(curva)
    y = pb.time_stretch(xx, SR, stretch_factor=curva, pitch_shift_in_semitones=semis, preserve_formants=False)[0]
    return _norm(y.astype(np.float64), x)


EFEITOS = {
    "telefone": telefone, "megafone": megafone, "caverna": caverna, "banheiro": banheiro,
    "desenho": desenho, "bebe": bebe, "trailer": trailer, "pitch_formante": pitch_formante,
    "harmonizer": harmonizer, "chorus": chorus, "flanger": flanger, "phaser": phaser,
    "vhs": vhs, "rodoviaria": rodoviaria, "alienigena": alienigena, "camera_lenta": camera_lenta,
}
