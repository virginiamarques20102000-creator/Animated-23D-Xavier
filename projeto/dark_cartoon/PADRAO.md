# Estilo dark cartoon (padrão dos vídeos desde 25/12/2026)
- Tudo desenhado e animado por código (skia-python; no Linux precisa de `libegl1 libgl1 libgles2`).
- `tinta.py` formas, sombra em camadas e contorno de luar | `gente.py` Exu e Tião | `fundo.py` encruzilhada | `palco.py` câmera, luz, fogo, fumaça, interiores, mãos, Tião rico e figurantes | `filme.py` cenas e cortes | `somfilme.py` trilha.
- Luz: mapa multiplicado (`lumi`), fachos (`feixe`, `raios`), luz pintada no corpo (`luzp`), bloom e contraste em `pos`.
- Câmera: `Cam` chega rápido, freia e segue deslizando; corte seco nos olhos com `olhosT` e `olhosE`.
- Conferir: `bash folha.sh m1 t1 t2 ...`. Render: `filme.py k 4 0 2836` com k de 0 a 3 em paralelo.
