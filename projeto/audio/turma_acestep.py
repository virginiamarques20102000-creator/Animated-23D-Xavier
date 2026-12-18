"""Música-tema original "A Turma do Bolota" (canto + banda) com o ACE-Step (código aberto, roda na CPU).
Uso: python turma_acestep.py <saida.wav> [semente] [passos]"""
import sys, torch
from acestep.pipeline_ace_step import ACEStepPipeline
OUT = sys.argv[1]; SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7; STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 27
torch.set_num_threads(4)
PROMPT = ("children's tv theme song, kids choir, cheerful child vocals, portuguese, upbeat, happy, bouncy, "
          "ukulele, glockenspiel, hand claps, brass, funky bass, drums, major key, 128 bpm")
LYRICS = """[intro]

[verse]
Lá no quintal da vó Tereza
o sol acorda com a gente
tem Pedro, Lulu e um bezerrinho
que chupa chupeta contente

[pre-chorus]
Bate palma, bate o pé
pula alto, um, dois, três!

[chorus]
É a turma do Bolota!
Mu, mu, mu, vem dançar!
Com balão, bolo e bexiga
todo dia é dia de brincar!

[verse]
Vovó faz bolo de fubá
Lulu dá pulo de canguru

[chorus]
É a turma do Bolota!
Mu, mu, mu, vem dançar!
Com balão, bolo e bexiga
todo dia é dia de brincar!

[outro]
Mu!
"""
p = ACEStepPipeline(dtype="float32", cpu_offload=False, overlapped_decode=False)
p(format="wav", audio_duration=60.0, prompt=PROMPT, lyrics=LYRICS, infer_step=STEPS, guidance_scale=15.0,
  scheduler_type="euler", cfg_type="apg", omega_scale=10.0, manual_seeds=[SEED], guidance_interval=0.5,
  guidance_interval_decay=0.0, min_guidance_scale=3.0, use_erg_tag=True, use_erg_lyric=True, use_erg_diffusion=True,
  oss_steps=None, guidance_scale_text=0.0, guidance_scale_lyric=0.0, save_path=OUT)
print("ok", OUT)
