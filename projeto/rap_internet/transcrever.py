import json,subprocess,sys
letra=dict(json.load(open("letra.json")))
for k in (sys.argv[1:] or letra):
    r=subprocess.run(["curl","-s","https://api.elevenlabs.io/v1/speech-to-text","-H","xi-api-key: x","--form-string","model_id=scribe_v1","--form-string","language_code=pt","-F",f"file=@voz/{k}.mp3"],capture_output=True,text=True).stdout
    try: print(k,"|",json.loads(r)["text"],"|| esperado:",letra[k])
    except Exception: print(k,"ERRO",r[:200])
