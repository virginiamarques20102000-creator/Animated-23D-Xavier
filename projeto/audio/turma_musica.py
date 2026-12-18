"""Gera a música-tema original "A Turma do Bolota" (canto + banda) pelo ElevenLabs Music."""
import json, requests, os, sys
S = lambda name, ms, lines, st: {"section_name": name, "positive_local_styles": st, "negative_local_styles": [], "duration_ms": ms, "lines": lines}
plan = {
 "positive_global_styles": ["upbeat children's TV theme song", "Brazilian Portuguese lyrics", "cheerful kids choir and bright child vocals",
                            "bouncy bass, hand claps, ukulele, glockenspiel, brass stabs, funky drums", "128 bpm", "major key", "joyful, playful"],
 "negative_global_styles": ["sad", "dark", "heavy distortion", "autotune", "English lyrics", "slow"],
 "sections": [
  S("Intro", 5000, [], ["claps and brass fanfare", "kids shouting hey"]),
  S("Verso 1", 13000, ["Lá no quintal da vó Tereza", "o sol acorda com a gente", "tem Pedro, Lulu e um bezerrinho", "que chupa chupeta contente"], ["kids singing, bouncy"]),
  S("Pré-refrão", 7000, ["Bate palma, bate o pé", "pula alto, um, dois, três!"], ["build up, claps"]),
  S("Refrão", 14000, ["É a turma do Bolota!", "Mu-mu-mu, vem dançar!", "Com balão, bolo e bexiga", "todo dia é dia de brincar!"], ["big kids choir chorus", "full band"]),
  S("Verso 2", 9000, ["Vovó faz bolo de fubá", "Lulu dá pulo de canguru"], ["lighter, ukulele and glockenspiel"]),
  S("Refrão final", 12000, ["É a turma do Bolota!", "Mu-mu-mu, vem dançar!", "todo dia é dia de brincar!"], ["big kids choir chorus", "full band, key change up"]),
  S("Final", 3000, ["Mu!"], ["brass hit ending, kids cheering"]),
 ]}
r = requests.post("https://api.elevenlabs.io/v1/music", params={"output_format": "mp3_44100_192"},
                  headers={"xi-api-key": "x", "Content-Type": "application/json"},
                  json={"composition_plan": plan, "model_id": "music_v1"}, timeout=600)
print(r.status_code, r.headers.get("content-type"))
if r.status_code != 200: print(r.text[:2000]); sys.exit(1)
out = sys.argv[1] if len(sys.argv) > 1 else "out/musica/tema.mp3"
open(out, "wb").write(r.content); json.dump(plan, open(out + ".json", "w"), ensure_ascii=False, indent=1); print("ok", out)
