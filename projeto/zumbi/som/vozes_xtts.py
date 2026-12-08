# Gera as falas com XTTS v2 (voz de estúdio "Damien Black"), uma por arquivo em som/xtts/NN.wav.
# uso: COQUI_TOS_AGREED=1 /tmp/xtts/bin/python som/vozes_xtts.py som/roteiro.json [indices]
import json, sys, os, torch
os.environ["COQUI_TOS_AGREED"] = "1"
from TTS.api import TTS
torch.manual_seed(int(os.environ.get("SEED", "1")))
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
falas = json.load(open(sys.argv[1])); os.makedirs("som/xtts", exist_ok=True)
so = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(falas))
for i in so:
    tts.tts_to_file(text=falas[i]["texto"], speaker="Damien Black", language="pt", file_path=f"som/xtts/{i:02d}.wav", temperature=0.85)
    print("ok", i, flush=True)
