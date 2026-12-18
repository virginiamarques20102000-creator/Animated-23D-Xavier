# Vozes de "O Balão do Bolota" (Edge TTS pt-BR). Uma fala por arquivo; monta voice.wav e lines.json.
import asyncio, json, subprocess, os
import edge_tts
OUT = "out/bolota/vo"; os.makedirs(OUT, exist_ok=True)
PROXY = os.environ.get("HTTPS_PROXY")
V = {"N": ("pt-BR-AntonioNeural", "+4%", "+0Hz"),            # narrador
     "P": ("pt-BR-ThalitaMultilingualNeural", "+8%", "+30Hz"),  # Pedro, 6 anos
     "L": ("pt-BR-FranciscaNeural", "+6%", "+55Hz"),           # Lulu, 4 anos
     "V": ("pt-BR-FranciscaNeural", "-10%", "-18Hz")}          # vó Tereza
L = [
 ("N", "Na fazenda da vó Tereza, o café da manhã tinha panqueca, morango... e um bezerrinho espiando pela janela: o Bolota.", 0.35),
 ("P", "Lulu, olha! Eu vou fazer um balão pro Bolota ver as nuvens de pertinho!", 0.3),
 ("L", "Mas bezerro voa?", 0.35),
 ("N", "O Bolota arregalou os olhos... e quase deixou cair a chupeta.", 0.4),
 ("N", "No quintal, os dois pegaram um cesto de roupa e encheram bexiga, bexiga, bexiga...", 0.25),
 ("P", "Segura firme, Bolota!", 0.3),
 ("N", "O cesto balançou... e subiu um palminho do chão!", 0.3),
 ("N", "Até que...", 1.6),
 ("N", "O cesto desceu devagarinho, e o Bolota ficou tristinho.", 0.35),
 ("V", "Venham comigo, meus amores.", 0.45),
 ("N", "No fim da tarde, a vó levou todo mundo pro alto do morro.", 0.3),
 ("N", "As nuvens cor-de-rosa estavam tão pertinho, que o Bolota tentou lamber uma.", 0.4),
 ("V", "Pra chegar pertinho do céu, às vezes é só subir o morro com quem a gente ama.", 0.45),
 ("L", "Amanhã a gente faz um foguete!", 1.4),
]
async def gen(i, w, t):
  v, r, p = V[w]; mp3 = f"{OUT}/{i:02d}.mp3"; await edge_tts.Communicate(t, v, rate=r, pitch=p, proxy=PROXY).save(mp3); return mp3
async def main(): return await asyncio.gather(*[gen(i, w, t) for i, (w, t, _) in enumerate(L)])
mp3s = asyncio.run(main())
lines, t, parts = [], 0.5, []
af = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse"
for i, ((w, txt, gap), mp3) in enumerate(zip(L, mp3s)):
  wav = f"{OUT}/{i:02d}.wav"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", af, "-ar", "48000", "-ac", "1", wav], check=True)
  d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
  lines.append({"i": i, "who": w, "txt": txt, "t0": round(t, 3), "t1": round(t + d, 3)}); parts.append((wav, t)); t += d + gap
json.dump({"total": round(t, 3), "lines": lines}, open("out/bolota/lines.json", "w"), ensure_ascii=False, indent=1)
ins, fl = [], []
for k, (wav, st) in enumerate(parts): ins += ["-i", wav]; ms = int(st * 1000); fl.append(f"[{k}]adelay={ms}|{ms}[d{k}]")
fl.append("".join(f"[d{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{t:.3f}[o]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-ar", "48000", "-ac", "1", "out/bolota/voice.wav"], check=True)
for l in lines: print(f"{l['t0']:6.2f}-{l['t1']:6.2f} {l['who']} {l['txt']}")
print("TOTAL", round(t, 2))
