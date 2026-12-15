import json, sys, parselmouth, numpy as np, subprocess
def score(path, word):
    al=json.load(open(path+".json")); txt="".join(al["characters"]); k=txt.rfind("]")+1
    while txt[k]==" ": k+=1
    t0=al["character_start_times_seconds"][k]; t1=al["character_end_times_seconds"][-1]
    subprocess.run(["ffmpeg","-v","error","-y","-i",path+".mp3","-ac","1","/tmp/claude-0/s/298211597201/scratchpad/x.wav"])
    s=parselmouth.Sound("/tmp/claude-0/s/298211597201/scratchpad/x.wav").extract_part(t0,t1)
    f=s.to_pitch(time_step=0.01,pitch_floor=80,pitch_ceiling=900).selected_array['frequency']
    st=np.where(f>0,12*np.log2(np.maximum(f,1)/200),np.nan)
    # janelas de 0,25 s com altura estável (<0,6 semitom): nota sustentada
    win=[st[j:j+25] for j in range(0,len(st)-25,5)]
    stab=np.mean([np.all(~np.isnan(w)) and np.nanstd(w)<0.6 for w in win]) if win else 0
    return t1-t0, stab
for p in sys.argv[1:]: d,s=score(p,""); print(f"{p}: trecho {d:.2f}s, nota sustentada {s*100:.0f}%")
