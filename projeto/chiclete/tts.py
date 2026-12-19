# Gera cada fala (ElevenLabs v3, voz Charlie) com o tempo de cada letra (endpoint with-timestamps).
import json, base64, urllib.request, sys
FALAS = json.load(open("falas.json"))
so = sys.argv[1:]
for f in FALAS:
    if so and f["id"] not in so: continue
    b = {"text": f["texto"], "model_id": "eleven_v3", "language_code": "pt",
         "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}
    r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/IKne3meq5aSn9XLyUdCD/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(b).encode(), headers={"Content-Type": "application/json", "xi-api-key": "x"})
    d = json.load(urllib.request.urlopen(r))
    open(f"voz/{f['id']}.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
    json.dump(d["alignment"], open(f"voz/{f['id']}.json", "w"), ensure_ascii=False)
    print(f["id"], "ok")
