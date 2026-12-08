# Voz única (POV) com o Chatterbox Multilingual (MIT), em português, timbre a partir de som/ref_voz.wav.
# Rodar com o python do venv: /tmp/cbx/bin/python som/vozes_cbx.py som/roteiro.json
import json, sys, os, subprocess, torch, torchaudio as ta
import perth
if perth.PerthImplicitWatermarker is None: perth.PerthImplicitWatermarker = perth.DummyWatermarker
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.manual_seed(int(os.environ.get("SEED", "3")))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
falas = json.load(open(sys.argv[1])); os.makedirs("som/cbx", exist_ok=True)
so = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(falas))
for i in so:
    f = falas[i]
    w = m.generate(f["texto"], language_id="pt", audio_prompt_path="som/ref_voz.wav", exaggeration=0.65, cfg_weight=0.45, temperature=0.8)
    ta.save(f"som/cbx/{i:02d}.wav", w, m.sr); print(i, f["texto"], round(w.shape[-1] / m.sr, 2), flush=True)
