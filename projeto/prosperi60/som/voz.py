# Narração com ElevenLabs (voz Brian, modelo v3, português), uma frase por arquivo.
import json, os, subprocess, urllib.request
VOZ, MOD = "nPczCjzI2devNBz1zQrb", "eleven_v3"
os.makedirs("frases", exist_ok=True)
linhas = [l.strip() for l in open("roteiro.txt", encoding="utf-8") if l.strip()]
for i, t in enumerate(linhas):
    mp3 = f"frases/{i:02d}.mp3"
    if os.path.exists(mp3): continue
    body = json.dumps({"text": t, "model_id": MOD, "language_code": "pt", "seed": 7}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOZ}?output_format=mp3_44100_128", data=body,
                                 headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    open(mp3, "wb").write(urllib.request.urlopen(req).read())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", "44100", "-ac", "1", f"frases/{i:02d}.wav"], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"frases/{i:02d}.wav"]))
    print(i, round(d, 2), t)
