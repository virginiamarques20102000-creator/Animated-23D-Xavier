# Pavio (curta dark de sobrevivência, 9:16, ~49 s)
Feito só por código: Blender (`pip install bpy numpy scipy`) + ffmpeg. Personagens e cenário originais.

1. `PAVIO_ANIM=AnimationLibrary_Godot_Standard.glb` (Universal Animation Library, Quaternius, CC0: opengameart.org/content/universal-animation-library)
2. `python voz.py` (falas, Fish Audio `s2.1-pro-free`) e `python som.py PASTA_VOZ PASTA_SFX som.wav`
3. `python cena.py quadros 540 5 0-1181` (dividir em faixas para rodar em paralelo; quadros prontos são pulados)
4. `montar.sh quadros som.wav pavio.mp4`

`base.py` materiais, escultura e esqueleto; `mundo.py` cenário; `gente.py` personagens; `cena.py` direção de cada corte (tempos em `CORTES`).
Alvo de cor, medido na referência: luminância mediana 0,123 e p90 0,256; preto azulado levantado.

## Trailer (terceira pessoa, ~40 s) — versão atual
`trailer.py` (cenas; quadros 0-978), `voz_trailer.py` + `som_trailer.py` (som) e `montar_trailer.py QUADROS som.wav saida.mp4 FONTE.ttf` (cor nostálgica, título, grão). As cenas de lembrança são renderizadas a 12 quadros por segundo e repetidas na montagem.
