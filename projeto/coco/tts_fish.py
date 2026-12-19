# Falas do teste do gancho (Fish Audio, modelo grátis): narrador PT, palavra em inglês, e a palavra a cantar
import json, sys, urllib.request
PT = "df1fa6d2ae194b3ebcbae60df48fde35"   # narrador genérico PT
EN = "ab0a257bb27f46a0aa3ed176d8fc0230"   # narrador genérico EN, voz grave
FALAS = [("g1", PT, "Em inglês, essa parte do corpo se chama..."),
         ("g2", EN, "Anus."),
         ("g3", PT, "E em português..."),
         ("g4", PT, "Ânus!"),
         ("g4c", PT, "[cantando, voz de ópera] Âââânuuuuuuus!"),
         ("g5", PT, "É por ele que sai o assunto de hoje: o cocô.")]
so = sys.argv[1:]
for fid, voz, txt in FALAS:
    if so and fid not in so: continue
    r = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps({"text": txt, "reference_id": voz, "format": "mp3"}).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer x", "model": "s2.1-pro-free"})
    open(f"voz/{fid}.mp3", "wb").write(urllib.request.urlopen(r).read()); print(fid, "ok")
