# Tem alguma coisa comendo as estrelas (57 s, 1080x1920, 60 fps, em primeira pessoa)

Terror no espaço sideral, tudo visto pelos olhos do Caio dentro do capacete, com lembranças do quintal de infância.

| arquivo | o que faz |
|---|---|
| `espaco.cpp` | motor em C++ com Embree: planetas calculados por fórmula (Terra com nuvens e cidades, Marte, planeta de anéis, buraco sem estrelas), estrelas, rocha com lava, sombra suave e reflexo |
| `c3.py` | liga o motor ao Python: materiais, texturas, formas e cenários |
| `molda.py` | formas orgânicas por campo de distância: luvas, dedos, braços, botas, tubos |
| `seres3.py` | o demônio: cabeça, chifres, dentes, olhos e mão |
| `lugares.py` | nave, espaço longe, quintal e varal |
| `gente31.py` | personagens desenhados, com o Caio menino |
| `filme.py` | cenas, câmera, visor do capacete, lente e cor. `filme.py t` lista os tempos, `ver.sh cena:.5` mostra quadros, `render.sh` faz o que falta |
| `fala.py`, `pai.py` | narração e voz do pai (outra pessoa) |
| `som.py` | trilha, respiração, rádio, sustos (gerado por `faz_som.py` a partir do som do vídeo anterior) |
| `pega2.py` | baixa modelos e texturas |

Compilar: `apt-get install libembree-dev` e `g++ -O3 -march=native -ffast-math -shared -fPIC -o espaco.so espaco.cpp -lembree4 -pthread`.
As imagens da Terra (dia, noite, nuvens) vêm do pacote npm `three-globe` e ficam em `terra/`.

Créditos: imagens da Terra, NASA; modelos e texturas do Poly Haven (CC0); efeitos OpenGameArt (CC0); música de Kevin MacLeod (incompetech.com, CC BY 4.0).
