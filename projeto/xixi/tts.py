# Falas do vídeo do XIXI — Fish Audio (modelo grátis), SEM ElevenLabs.
import json, sys, urllib.request
VOZES = {"PT": "df1fa6d2ae194b3ebcbae60df48fde35", "VALDO": "a8cfe82704d6429fb347c5cb3da63f65", "CRIA": "c74381a8036d42ef99d61279c3bf220c"}
so = sys.argv[1:]
for f in json.load(open("falas.json")):
    if so and f["id"] not in so: continue
    r = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps({"text": f["texto"], "reference_id": VOZES[f["voz"]], "format": "mp3"}).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer x", "model": "s2.1-pro-free"})
    open(f"voz/{f['id']}.mp3", "wb").write(urllib.request.urlopen(r, timeout=120).read()); print(f["id"], "ok")
