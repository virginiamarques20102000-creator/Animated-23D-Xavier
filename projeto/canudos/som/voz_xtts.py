"""Gera a narração com XTTS-v2 (voz clonada do usuário, ajuste aprovado na prévia v2).
uso: voz_xtts.py ref.wav som/partes.json saida_dir N_tomadas   (retoma: pula tomadas que já existem)"""
import sys, os, json, torch, numpy as np, soundfile as sf
from TTS.api import TTS
ref, partes, out, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
os.makedirs(out, exist_ok=True)
P = json.load(open(partes, encoding="utf-8"))
api = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cpu")
m = api.synthesizer.tts_model
lat, emb = m.get_conditioning_latents(audio_path=[ref], gpt_cond_len=30, gpt_cond_chunk_len=6, max_ref_length=60)
for p in P:
    for k in range(n):
        f = f"{out}/p{p['id']:03d}_t{k}.wav"
        if os.path.exists(f): continue
        torch.manual_seed(1000 * p["id"] + k)
        o = m.inference(p["falado"], "pt", lat, emb, temperature=0.78, top_p=0.88, top_k=60,
                        repetition_penalty=6.0, length_penalty=1.0, speed=0.97, enable_text_splitting=False)
        sf.write(f + ".tmp.wav", np.asarray(o["wav"], dtype=np.float32), 24000); os.replace(f + ".tmp.wav", f)
        print(f, flush=True)
print("FIM", flush=True)
