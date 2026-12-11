# Gera as falas com vozes brasileiras nativas, uma por personagem:
#   EU = Edge pt-BR-AntonioNeural, CIDA = Edge pt-BR-FranciscaNeural (mais grave, de senhora), VENDEDOR = Piper pt_BR cadu.
# saída: som/free/NN.wav (48 kHz). uso: python3 som/vozes_free.py som/roteiro.json [indices]
import json, sys, os, re, subprocess
falas = json.load(open(sys.argv[1])); os.makedirs("som/free", exist_ok=True)
so = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(falas))
PX = os.environ.get("HTTPS_PROXY", "")
def limpa(s):
    s = re.sub(r"\[[^\]]*\]\s*", "", s).replace("Ray-Ban", "Rei-Ban").replace("C de", "Cê de").replace("C DE", "cê de")
    if s.upper() == s or sum(c.isupper() for c in s) > len(s) * 0.4:   # caixa alta -> frase normal (a TTS soletra siglas)
        s = re.sub(r"(^|[.!?]\s+)(\w)", lambda m: m.group(1) + m.group(2).upper(), s.lower())
        s = s.replace("cida", "Cida").replace("poseidon", "Poseidon").replace("cristo", "Cristo")
    return s
for i in so:
    f = falas[i]; txt = limpa(f["texto"]); grito = "screaming" in f["texto"] or "shouting" in f["texto"] or "panicked" in f["texto"]
    mp3, wav = f"som/free/{i:02d}.mp3", f"som/free/{i:02d}.wav"
    if f["quem"] == "VENDEDOR":
        subprocess.run(["piper", "-m", "/tmp/piper/pt_BR-cadu-medium.onnx", "--length_scale", "0.82", "-f", "/tmp/_p.wav"], input=txt.encode(), check=True, capture_output=True)
        src = "/tmp/_p.wav"
    else:
        if f["quem"] == "EU": v = "pt-BR-AntonioNeural"; r, p = ("+16%", "+16Hz") if grito else ("+6%", "+4Hz")
        else: v, r, p = "pt-BR-FranciscaNeural", "+8%", "-10Hz"
        subprocess.run(["edge-tts", "--proxy", PX, "-v", v, f"--rate={r}", f"--pitch={p}", "--text", txt, "--write-media", mp3], check=True, capture_output=True)
        src = mp3
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "48000", "-ac", "1", wav], check=True)
    print("ok", i, f["quem"], txt, flush=True)
