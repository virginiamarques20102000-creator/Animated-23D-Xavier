# Vozes do curta "O Robô do Ferro-Velho" (Edge TTS pt-BR). Uma fala por arquivo; depois monta voice.wav e lines.json.
import asyncio, json, subprocess, os, sys
import edge_tts
OUT = "out/robo/vo"; os.makedirs(OUT, exist_ok=True)
PROXY = os.environ.get("HTTPS_PROXY")
V = {  # voz, rate, pitch
  "N": ("pt-BR-AntonioNeural", "+8%", "+0Hz"),
  "T": ("pt-BR-ThalitaMultilingualNeural", "+6%", "+28Hz"),   # Theo, 10 anos
  "M": ("pt-BR-FranciscaNeural", "+4%", "+0Hz"),              # Lúcia, a mãe
  "R": ("pt-BR-AntonioNeural", "-4%", "-12Hz"),               # Faísca, o robô (efeito metálico depois)
}
# (quem, texto, pausa depois em s)
L = [
  ("N", "O Theo tinha dez anos quando achou um robô no ferro-velho.", 0.25),
  ("N", "Enferrujado, sem um braço, e com um olho piscando bem fraquinho.", 0.3),
  ("T", "Ei... você ainda tá vivo?", 0.3),
  ("N", "Ele levou o robô num carrinho de mão e escondeu na garagem.", 0.15),
  ("N", "Porque a mãe dele tinha uma regra: nada de trazer lixo pra casa.", 0.35),
  ("N", "Por três noites, o Theo trabalhou escondido. Parafuso, fio, pilha de controle remoto.", 0.3),
  ("T", "Vai... por favor, liga.", 0.4),
  ("N", "Na terceira noite, o olho acendeu.", 0.3),
  ("R", "Sistema reiniciado. Olá... Lúcia?", 0.3),
  ("T", "Lúcia? Esse é o nome da minha mãe!", 0.2),
  ("N", "E foi aí que a porta da garagem abriu.", 0.2),
  ("M", "Theo! O que é isso aqui?", 0.35),
  ("N", "Ela olhou pro robô. O robô olhou pra ela.", 0.3),
  ("R", "Lúcia. Você cresceu.", 0.45),
  ("M", "Faísca? Eu te construí quando tinha a sua idade.", 0.3),
  ("N", "Ela jogou ele fora no dia em que disseram que menina não levava jeito pra robótica.", 0.2),
  ("M", "E eu acreditei.", 0.4),
  ("N", "Naquela noite, a regra da casa mudou.", 0.25),
  ("M", "Pega a chave de fenda, filho. Vamos consertar o outro braço.", 1.2),
]
async def gen(i, who, txt):
  v, r, p = V[who]; mp3 = f"{OUT}/{i:02d}.mp3"
  c = edge_tts.Communicate(txt, v, rate=r, pitch=p, proxy=PROXY)
  await c.save(mp3)
  return mp3
async def main():
  return await asyncio.gather(*[gen(i, w, t) for i, (w, t, _) in enumerate(L)])
mp3s = asyncio.run(main())
lines, t = [], 0.6
parts = []
for i, ((who, txt, gap), mp3) in enumerate(zip(L, mp3s)):
  wav = f"{OUT}/{i:02d}.wav"
  # tira silêncio das pontas
  af = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse"
  if who == "R":  # robô: modulação em anel leve + eco metálico curto + passa-faixa
    af += ",asplit[a][b];[b]aeval='val(0)*sin(2*PI*55*t)':c=same[rm];[a][rm]amix=inputs=2:weights='0.75 0.5',aecho=0.8:0.6:14:0.35,highpass=f=180,lowpass=f=6500,volume=1.25"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-filter_complex", af, "-ar", "48000", "-ac", "1", wav]
  else:
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", af, "-ar", "48000", "-ac", "1", wav]
  subprocess.run(cmd, check=True)
  d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
  lines.append({"i": i, "who": who, "txt": txt, "t0": round(t, 3), "t1": round(t + d, 3)})
  parts.append((wav, t)); t += d + gap
total = t
json.dump({"total": round(total, 3), "lines": lines}, open("out/robo/lines.json", "w"), ensure_ascii=False, indent=1)
# monta voice.wav
inputs, flt = [], []
for k, (wav, st) in enumerate(parts):
  inputs += ["-i", wav]; ms = int(st * 1000); flt.append(f"[{k}]adelay={ms}|{ms}[d{k}]")
flt.append("".join(f"[d{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.3f}[o]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(flt), "-map", "[o]", "-ar", "48000", "-ac", "1", "out/robo/voice.wav"], check=True)
for l in lines: print(f"{l['t0']:6.2f}-{l['t1']:6.2f} {l['who']} {l['txt']}")
print("TOTAL", round(total, 2))
