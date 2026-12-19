import json, os, sys, time
from tts import tts
VOZ={"K":"IKne3meq5aSn9XLyUdCD","M":"cgSgspJ2msm6clMCkdW9"}
so=sys.argv[1:]
for k,q,t in json.load(open("letra.json")):
    out=f"voz/{k}.mp3"
    if so and k not in so: continue
    if os.path.exists(out) and not so: continue
    for tent in range(3):
        try: tts(VOZ[q],t,out,0.5); print("ok",k); break
        except Exception as e: print("erro",k,e); time.sleep(4)
