# Gera as falas com ElevenLabs v3 (uma voz por personagem, sem repetir) em som/eleven/NN.mp3 e .wav (48 kHz).
# uso: python3 som/vozes_eleven.py som/roteiro.json [indices]   (a chave é injetada pelo proxy do ambiente)
import json, sys, os, subprocess, urllib.request
VOZ = {"EU": "cjVigY5qzO86Huf0OWal",        # Eric
       "CHEFE": "pFZP5JQG7iQjIQuC4Bku",     # Lily
       "COLEGA": "IKne3meq5aSn9XLyUdCD",    # Charlie
       "CRIANCA": "cgSgspJ2msm6clMCkdW9",   # Jessica (com tom mais agudo na mixagem)
       "COLONIA1": "TX3LPaxmHKxFdv7VOQHJ",  # Liam
       "COLONIA2": "bIHbv24MWmeRgasZH58o",  # Will
       "COLONIA3": "SOYHLrjzK2X1ezoPC6cr"}  # Harry
falas = json.load(open(sys.argv[1])); os.makedirs("som/eleven", exist_ok=True)
so = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(falas))
for i in so:
    f = falas[i]
    corpo = json.dumps({"text": f["texto"], "model_id": "eleven_v3", "language_code": "pt", "voice_settings": {"stability": 0.0}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOZ[f['quem']]}?output_format=mp3_44100_128", corpo, {"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    open(f"som/eleven/{i:02d}.mp3", "wb").write(urllib.request.urlopen(req, timeout=180).read())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"som/eleven/{i:02d}.mp3", "-ar", "48000", "-ac", "1", f"som/eleven/{i:02d}.wav"], check=True)
    print("ok", i, f["quem"], flush=True)
