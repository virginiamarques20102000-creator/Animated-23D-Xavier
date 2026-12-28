# Crush Imortal (short 1, ~53 s, 9:16, 60 qps)
Novelinha de escola de vampiros em 2D vetorial com câmera em perspectiva. Node + `@napi-rs/canvas` (`npm i @napi-rs/canvas`).
1. Vozes em `v/` (com tempos das palavras em `w.json`/`w2.json`); 2. `node filme.js seq && python env.py && node filme.js t` (linha do tempo a partir das falas);
3. `node filme.js v a1:.5 c2:.8` (prévia em `z.jpg`); 4. `node filme.js r 0 4` … `r 3 4` (4 processos); 5. `python som.py`; 6. `./final.sh saida.mp4`.
`som.py` reaproveita as ferramentas de `../sangue_ancestral/som.py`.
