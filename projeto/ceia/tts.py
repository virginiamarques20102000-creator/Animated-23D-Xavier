# Falas do vídeo da ceia de Natal — Fish Audio (modelo grátis), SEM ElevenLabs.
import json, sys, urllib.request
VOZES = {"PT": "df1fa6d2ae194b3ebcbae60df48fde35", "EN": "ab0a257bb27f46a0aa3ed176d8fc0230", "KEVIN": "e17ceb745a0c463a953ad4cf37a3c9d4", "JURANDIR": "a8cfe82704d6429fb347c5cb3da63f65", "NEIDE": "74f28613269e48d19d001f0c39e901dc"}
so = sys.argv[1:]
for f in json.load(open("falas.json")):
    if so and f["id"] not in so: continue
    r = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps({"text": f["texto"], "reference_id": VOZES[f["voz"]], "format": "mp3"}).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer x", "model": "s2.1-pro-free"})
    open(f"voz/{f['id']}.mp3", "wb").write(urllib.request.urlopen(r).read()); print(f["id"], "ok")
