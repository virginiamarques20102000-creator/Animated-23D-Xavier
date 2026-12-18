"""Analisa a música da amostra: andamento, batida, energia da voz (para a boca) e quando o canto começa.
Uso: python3 estrela_dados.py <musica.wav> <dados.json> [dur]"""
import sys, json, subprocess, numpy as np
src, out = sys.argv[1], sys.argv[2]
def pcm(filt=None):
    cmd = ["ffmpeg", "-v", "error", "-i", src] + (["-af", filt] if filt else []) + ["-f", "s16le", "-ac", "1", "-ar", "22050", "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.int16).astype(float) / 32768
SR = 22050; H = SR // 100
a = pcm(); dur = float(sys.argv[3]) if len(sys.argv) > 3 else len(a) / SR
# fluxo espectral → envelope de ataques
n = len(a) // H - 4; win = np.hanning(1024); prev = None; flux = np.zeros(n)
for i in range(n):
    seg = a[i * H:i * H + 1024]
    if len(seg) < 1024: break
    S = np.abs(np.fft.rfft(seg * win)); flux[i] = np.maximum(0, S - prev).sum() if prev is not None else 0; prev = S
flux -= np.convolve(flux, np.ones(30) / 30, "same"); flux = np.maximum(flux, 0)
best = (0, 120)
for bpm in np.arange(80, 160, 0.5):
    lag = 6000 / bpm; i0 = int(lag); fr = lag - i0
    c = np.dot(flux[:-i0 - 1], (1 - fr) * flux[i0:-1] + fr * flux[i0 + 1:])
    if bpm < 100 or bpm > 140: c *= 0.9
    if c > best[0]: best = (c, bpm)
bpm = best[1]; per = 6000 / bpm
ph = max(range(int(per)), key=lambda p: sum(flux[int(p + k * per)] for k in range(int((n - p) / per))))
beat0 = ph / 100.0
# energia da voz: faixa de canto, menos o "chão" da banda
v = pcm("highpass=f=300,lowpass=f=3400"); nv = len(v) // 220
e = np.sqrt((v[: nv * 220].reshape(nv, 220) ** 2).mean(1))
e = e - np.convolve(e, np.ones(150) / 150, "same") * 0.6; e = np.clip(e / np.percentile(e, 93), 0, 1)
sm_ = np.convolve(e, np.ones(40) / 40, "same")
vs = next((i / 100 for i in range(150, len(sm_)) if sm_[i] > 0.38 and sm_[i:i + 40].mean() > 0.35), 3.5)
loud = np.sqrt((a[: (len(a) // SR) * SR].reshape(-1, SR) ** 2).mean(1))
ch = vs + (dur - vs) * 0.42
json.dump({"dur": dur, "bpm": float(bpm), "beat0": beat0, "voxStart": vs, "chorus": ch, "vox": [round(float(x), 3) for x in e]}, open(out, "w"))
print(f"bpm {bpm} beat0 {beat0:.2f} canto em {vs:.2f}s refrão ~{ch:.2f}s dur {dur:.1f} volume/s {np.round(loud, 2).tolist()}")
