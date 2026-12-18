"""Falas da turma com vozes brasileiras de criança do Fish Audio (modelo gratuito).
Uso: python3 quintal_vozes_fish.py <roteiro.json> <pasta>. "todos" = as três vozes juntas."""
import json, sys, subprocess, os, time, urllib.request
import numpy as np
VOZ = {"pingo": "635ad7702b6e48b5aaa56e21d4c06cec", "zuzu": "4ee1548265c643ee83c786e851987597", "tata": "060032e437814fee8e3406297bd129dd", "boi": "dbe27976951f4853aed715daf4e413b3"}
SR = 48000
def tts(texto, voz, out):
    if os.path.exists(out) and os.path.getsize(out) > 2000: return
    body = json.dumps({"text": texto, "reference_id": VOZ[voz], "format": "mp3", "normalize": True}).encode()
    for k in range(6):
        try:
            req = urllib.request.Request("https://api.fish.audio/v1/tts", data=body, headers={"Content-Type": "application/json", "model": "s2.1-pro-free", "Authorization": "Bearer proxy-injected"})
            open(out, "wb").write(urllib.request.urlopen(req, timeout=120).read()); return
        except Exception as e:
            print("  tentando de novo:", e); time.sleep(5 + 5 * k)
    raise SystemExit("falhou: " + texto)
def load(p):
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-af", "silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(float) / 32768
    return a / (np.sqrt((a ** 2).mean()) + 1e-9) * 0.1  # mesmo volume para todos
def grande(a):  # voz do boi: um pouco mais grave e "maior" (formantes mais baixos)
    b = subprocess.check_output(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"asetrate={int(SR * 0.88)},aresample={SR},atempo={1 / 0.88:.4f}", "-f", "s16le", "-"], input=(np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    return np.frombuffer(b, np.int16).astype(float) / 32768
def save(p, a):
    a = np.clip(a, -1, 1); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", p], input=(a * 32767).astype(np.int16).tobytes(), check=True)
if __name__ == "__main__":
    R = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
    for i, l in enumerate(R["falas"]):
        if l["quem"] == "todos":
            parts = []
            for v in ["pingo", "zuzu", "tata"]: tts(l["texto"], v, f"{OUT}/{i:02d}_{v}.mp3"); parts.append(load(f"{OUT}/{i:02d}_{v}.mp3"))
            n = max(len(p) for p in parts) + 1500; a = np.zeros(n)
            for k, p in enumerate(parts): a[k * 500: k * 500 + len(p)] += p * 0.62
        else:
            tts(l["texto"], l["quem"], f"{OUT}/{i:02d}.mp3"); a = load(f"{OUT}/{i:02d}.mp3")
            if l["quem"] == "boi": a = grande(a)
        save(f"{OUT}/{i:02d}.wav", a); l["dur"] = round(len(a) / SR, 2); print(i, l["quem"], l["dur"], l["texto"], flush=True)
    json.dump(R, open(f"{OUT}/falas.json", "w"), ensure_ascii=False, indent=1)
