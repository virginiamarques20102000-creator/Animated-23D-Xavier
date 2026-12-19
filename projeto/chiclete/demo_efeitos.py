# Amostras: a mesma frase cantada ("Vai ficar grudado na barriga por sete aaanos!") com cada efeito.
import json, subprocess
from voz_efeitos import le, cantado, grava
x = le("voz/f3.mp3"); al = json.load(open("voz/f3.json"))
import sys
NOMES = ["robo", "vibrato", "esquilo", "monstro", "coral", "sirene", "bebado", "iodelei", "vocoder"]
SO = sys.argv[1:]
for i, n in enumerate(NOMES, 1):
    if SO and n not in SO: continue
    grava(cantado(x, "f3", al, n), f"/tmp/_d{i}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"/tmp/_d{i}.wav", "-af", "loudnorm=I=-14:TP=-1", "-ar", "44100", "-b:a", "192k", f"efeitos_canto/{i}_{n}.mp3"], check=True)
    print(n)
