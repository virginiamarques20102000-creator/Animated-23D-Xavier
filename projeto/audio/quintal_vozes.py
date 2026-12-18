"""Falas da turma (Edge TTS, vozes brasileiras). Uso: python3 quintal_vozes.py <roteiro.json> <pasta>"""
import json, sys, subprocess, os, asyncio
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
VOZ = {"pingo": ("pt-BR-ThalitaMultilingualNeural", "+6%", "+22Hz"), "zuzu": ("pt-BR-FranciscaNeural", "+8%", "+60Hz"),
       "tata": ("pt-BR-AntonioNeural", "+2%", "+28Hz"), "todos": ("pt-BR-FranciscaNeural", "+8%", "+45Hz")}
for i, l in enumerate(R["falas"]):
    v, rate, pitch = VOZ[l["quem"]]; mp3 = f"{OUT}/{i:02d}.mp3"
    if not os.path.exists(mp3):
        subprocess.run(["edge-tts", "--proxy", os.environ.get("HTTPS_PROXY", ""), "--voice", v, f"--rate={rate}", f"--pitch={pitch}", "--text", l["texto"], "--write-media", mp3], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", "48000", "-ac", "1", f"{OUT}/{i:02d}.wav"], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{OUT}/{i:02d}.wav"]))
    l["dur"] = round(d, 2); print(i, l["quem"], d, l["texto"])
json.dump(R, open(f"{OUT}/falas.json", "w"), ensure_ascii=False, indent=1)
