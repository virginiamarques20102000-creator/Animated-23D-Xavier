import json, sys, urllib.request, os
VOZ = sys.argv[1]; so = sys.argv[2:]  # ids opcionais
for k, t in json.load(open("letra.json")):
    if so and k not in so: continue
    out = f"voz/{k}.mp3"
    if os.path.exists(out) and not so: continue
    body = {"text": "[rapping, energetic, rhythmic] " + t, "model_id": "eleven_v3", "language_code": "pt",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOZ}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "xi-api-key": "x"})
    try:
        open(out, "wb").write(urllib.request.urlopen(req, timeout=120).read()); print("ok", k)
    except urllib.error.HTTPError as e: print("ERRO", k, e.code, e.read()[:300]); break
