"""Gera música cantada com o ACE-Step (código aberto, CPU).
Uso: python acestep_gen.py <saida.wav> <estilo.txt> <letra.txt> <segundos> [semente] [passos]"""
import sys, torch, torchaudio, soundfile
def _save(path, wav, sample_rate, **kw):  # salva com soundfile (o torchaudio novo exige torchcodec)
    soundfile.write(str(path), wav.detach().float().cpu().numpy().T, sample_rate)
torchaudio.save = _save
from acestep.pipeline_ace_step import ACEStepPipeline
out, st, ly, dur = sys.argv[1], open(sys.argv[2]).read().strip(), open(sys.argv[3]).read(), float(sys.argv[4])
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 7; steps = int(sys.argv[6]) if len(sys.argv) > 6 else 27
torch.set_num_threads(4)
import os
p = ACEStepPipeline(dtype=os.environ.get("ACE_DTYPE", "bfloat16"), cpu_offload=True, overlapped_decode=True)
p(format="wav", audio_duration=dur, prompt=st, lyrics=ly, infer_step=steps, guidance_scale=15.0, scheduler_type="euler",
  cfg_type="apg", omega_scale=10.0, manual_seeds=[seed], guidance_interval=0.5, guidance_interval_decay=0.0, min_guidance_scale=3.0,
  use_erg_tag=True, use_erg_lyric=True, use_erg_diffusion=True, oss_steps=None, guidance_scale_text=0.0, guidance_scale_lyric=0.0, save_path=out)
print("ok", out)
