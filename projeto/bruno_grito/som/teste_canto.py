from canto import *
L = json.load(open(f"{AQUI}/falas.json"))
def build(tuned):
    T = 0.0; items = []; secs = []
    x, _ = trim(load(f"{AQUI}/falas/00_mae.mp3")); items.append((x, 0.6)); T = 0.6 + len(x) / SR
    secs.append((0.0, T + 0.2, 0.45))
    for i in (1, 2):
        x, _ = trim(load(f"{AQUI}/falas/{i:02d}_bruno.mp3"))
        start = np.ceil((T + 0.05) / BAR) * BAR - BEAT * 0.0
        beats = max(4, 2 * round(len(x) / SR / BEAT / 2))
        x = stretch(x, beats * BEAT / (len(x) / SR))
        if tuned: x = tune(x, KEY, 0.85)
        items.append((x, start)); secs.append((start - BAR, start + beats * BEAT + BEAT, 1.0)); T = start + len(x) / SR
    T += 1.5
    voz = np.zeros((2, ns(T + 2)))
    for x, at in items: place(voz, x / np.abs(x).max() * 0.8, at)
    mix = voz + band(T, secs)[:, :voz.shape[1]] * dbg(-13)
    mix *= dbg(-1.5) / np.abs(mix).max()
    return mix[:, :ns(T)]
import wave
for tag, tuned in (("A_sem_afinacao", False), ("B_afinado", True)):
    m = build(tuned)
    out = f"{AQUI}/../amostras_voz/teste_canto_{tag}.wav"
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m.T, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-b:a", "192k", out[:-4] + ".mp3"]); os.remove(out)
    print(tag, f"{m.shape[1]/SR:.1f}s")
