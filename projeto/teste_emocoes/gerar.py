import json, urllib.request, sys
FALAS=[("1_pipa","EU QUERO A PIPA!!!","shouting"),("2_moleque","SAI DAÍ, MOLEQUE!!!","shouting"),
       ("3_escola","Eu tô indo pra escola, la la laaa...","singing"),("4_risada","Hahaha, olha a cara dele!","laughing")]
def req(url,body,headers):
    r=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json",**headers})
    return urllib.request.urlopen(r,timeout=120).read()
EL={"shouting":"[shouting]","singing":"[singing]","laughing":"[laughing]"}
FI={"shouting":"[shouting]","singing":"[singing]","laughing":"[laughing]"}
for nome,txt,emo in FALAS:
    if "eleven" in sys.argv:
        for vn,vid in [("charlie","IKne3meq5aSn9XLyUdCD"),("liam","TX3LPaxmHKxFdv7VOQHJ")]:
            try:
                open(f"eleven_{vn}_{nome}.mp3","wb").write(req("https://api.elevenlabs.io/v1/text-to-speech/"+vid+"?output_format=mp3_44100_128",
                    {"text":f"{EL[emo]} {txt}","model_id":"eleven_v3","language_code":"pt","voice_settings":{"stability":0.0,"similarity_boost":0.8}},{"xi-api-key":"x"})); print("ok eleven",vn,nome)
            except Exception as e: print("erro eleven",vn,nome,e, getattr(e,'read',lambda:b'')()[:200])
    if "fish" in sys.argv:
        for vn,vid in [("alexjovem","4b02d057165c4798b0ceba194b765e90"),("jovem15","c74381a8036d42ef99d61279c3bf220c")]:
            try:
                open(f"fish_{vn}_{nome}.mp3","wb").write(req("https://api.fish.audio/v1/tts",{"text":f"{FI[emo]} {txt}","reference_id":vid,"format":"mp3"},{"Authorization":"Bearer x","model":"s2.1-pro-free"})); print("ok fish",vn,nome)
            except Exception as e: print("erro fish",vn,nome,e, getattr(e,'read',lambda:b'')()[:200])
