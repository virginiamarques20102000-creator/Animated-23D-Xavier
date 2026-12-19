# Falas curtas de meme (Fish Audio, modelo grátis s2.1-pro-free): "É o quê?!" e o pedestre "Eita, que fedô!"
import json, urllib.request
FALAS = [("m1", "4b02d057165c4798b0ceba194b765e90", "[surpreso, gritando] É o quê?!"),
         ("m2", "c74381a8036d42ef99d61279c3bf220c", "[enojado, gritando] Eita, que fedô!")]
for fid, voz, txt in FALAS:
    r = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps({"text": txt, "reference_id": voz, "format": "mp3"}).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer x", "model": "s2.1-pro-free"})
    open(f"voz/{fid}.mp3", "wb").write(urllib.request.urlopen(r).read()); print(fid, "ok")
