import json, sys, urllib.request
def tts(voz, texto, out, estab=0.5):
    body={"text":texto,"model_id":"eleven_v3","language_code":"pt","voice_settings":{"stability":estab,"similarity_boost":0.8}}
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","xi-api-key":"x"})
    open(out,"wb").write(urllib.request.urlopen(req,timeout=120).read())
if __name__=="__main__": tts(sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]) if len(sys.argv)>4 else 0.5)
