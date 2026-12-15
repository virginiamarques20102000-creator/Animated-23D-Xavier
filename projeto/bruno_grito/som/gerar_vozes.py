import json, base64, os, sys, urllib.request
V={"bruno":("TX3LPaxmHKxFdv7VOQHJ",0.0),"mae":("EXAVITQu4vr4xnSDxMaL",0.5),"vo":("pqHfZKP75CvOlQylNhV4",0.5),"cida":("FGY2WhTYpPnrIDTdsKH5",0.5)}
L=json.load(open('falas.json')); only=set(map(int,sys.argv[1:])) if len(sys.argv)>1 else None
for i,(w,t) in enumerate(L):
    if w=='bode': continue
    out=f'falas/{i:02d}_{w}'
    if only is None and os.path.exists(out+'.mp3'): continue
    if only is not None and i not in only: continue
    vid,stab=V[w]
    body=json.dumps({"text":t,"model_id":"eleven_v3","language_code":"pt","voice_settings":{"stability":stab}}).encode()
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128",data=body,headers={"xi-api-key":"x","Content-Type":"application/json"})
    d=json.load(urllib.request.urlopen(r))
    open(out+'.mp3','wb').write(base64.b64decode(d['audio_base64']))
    json.dump(d.get('normalized_alignment') or d['alignment'],open(out+'.json','w'),ensure_ascii=False)
    print(i,w,'ok',flush=True)
