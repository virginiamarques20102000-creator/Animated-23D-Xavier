# Falas do vídeo "E se o Kevin vomitasse no Atlântico?" — "HOMEM 40 ANOS - carioca" no Fish Audio (modelo grátis s2.1-pro-free), SEM ElevenLabs.
# Uso: python3 tts.py s1 n1 ...   (gera só as falas pedidas; cada fala UMA vez — não regerar à toa)
import json, sys, urllib.request, os
VOZES = {"PT": "df1fa6d2ae194b3ebcbae60df48fde35", "VALDO": "a8cfe82704d6429fb347c5cb3da63f65", "CARIOCA": "155de2c2647a4558aae38687cd3f8cfa", "CLIENTE": "ca0326921a254a7295650b2cf85fe098", "NEIDE": "74f28613269e48d19d001f0c39e901dc", "KEVIN": "e17ceb745a0c463a953ad4cf37a3c9d4"}
so = [a for a in sys.argv[1:] if not a.startswith("--")]
for f in json.load(open("falas.json")):
    if so and f["id"] not in so: continue
    if os.path.exists(f"voz/{f['id']}.mp3") and "--forca" not in sys.argv: print(f["id"], "já existe"); continue
    r = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps({"text": f["texto"], "reference_id": VOZES[f["voz"]], "format": "mp3", **({"prosody": {"speed": 0.85}} if f["tipo"] == "cantado" else {})}).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer x", "model": "s2.1-pro-free"})
    open(f"voz/{f['id']}.mp3", "wb").write(urllib.request.urlopen(r, timeout=180).read()); print(f["id"], "ok", flush=True)
