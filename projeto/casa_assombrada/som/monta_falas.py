# Monta som/falas/NN.wav (48 kHz) a partir da ElevenLabs v3: corta silêncio das pontas,
# encurta pausas internas (>120 ms vira ~90 ms) para a fala sair corrida, e grava som/falas.json.
import json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
R = json.load(open("som/roteiro.json"))
FONTE = {}  # todas as vozes do ElevenLabs (som/eleven)
out = []
for i, f in enumerate(R):
    x, sr = sf.read(f"{FONTE.get(i,'som/eleven')}/{i:02d}.wav")
    if x.ndim > 1: x = x.mean(1)
    x = resample_poly(x, 48000, sr); sr = 48000
    h = int(sr * 0.01); e = np.array([np.sqrt(np.mean(x[k:k+h]**2)) for k in range(0, len(x) - h, h)])
    ok = e > max(e.max() * 0.03, 1e-4)
    idx = np.where(ok)[0]; a, b = idx[0], idx[-1] + 1
    sussurro = 'whisper' in f['texto']
    seg, k = [], a; keep_gap = 70 if sussurro else 18  # sussurro: pausas lentas (até 0,7 s)
    while k < b:
        if ok[k]: seg.append(x[k*h:(k+1)*h]); k += 1; continue
        j = k
        while j < b and not ok[j]: j += 1
        g = j - k
        if g > keep_gap:  # pausa longa: mantém só as bordas
            seg.append(x[k*h:(k+keep_gap//2)*h]); seg.append(x[(j-keep_gap//2)*h:j*h])
        else: seg.append(x[k*h:j*h])
        k = j
    y = np.concatenate([x[max(0,a*h-h*3):a*h]] + seg + [x[b*h:b*h+h*8]])
    n = int(sr*0.015); y[:n] *= np.linspace(0,1,n); y[-n*4:] *= np.linspace(1,0,n*4)
    y = y / np.abs(y).max() * 0.89
    sf.write(f"som/falas/{i:02d}.wav", y.astype(np.float32), sr)
    out.append({"ini": f["ini"], "quem": f["quem"], "texto": f["texto"], "dur": round(len(y)/sr, 2)})
for a, b in zip(out, out[1:]):
    print(f'{a["ini"]:5} +{a["dur"]:.2f} -> {a["ini"]+a["dur"]:.2f}  (próx {b["ini"]})', a["texto"])
print(out[-1])
json.dump(out, open("som/falas.json", "w"), ensure_ascii=False, indent=1)
