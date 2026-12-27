# Um desses quadros não é um quadro (58 s, 1080x1920, 60 fps)

Vídeo "descubra" com gráfico de filme: a casa inteira é 3D com luz traçada por raio, e o Caio continua desenhado, iluminado pelas mesmas luzes.

| arquivo | o que faz |
|---|---|
| `casa3d.cpp` | motor em C++ com Embree: sombra suave, luz rebatida, reflexo no verniz e no vidro, janela com chuva, feixe de lua, pele, acúmulo no tempo contra serrilhado |
| `cena3d.py` | a casa (corredor, sala, quarto), materiais, vela, cortina, leitor de glTF |
| `ela.py` | a sexta "pessoa": busto esculpido deformado, pele pintada, cabelo em fios, dentes, mãos |
| `pinta.py` | papel de parede que descola, passadeira, retratos a óleo, marca de dedos |
| `filme.py` | planos, câmera, luz do Caio, lente e cor. `filme.py t` lista os tempos, `ver.sh cena:.5` mostra quadros, `render.sh` faz o que falta |
| `som.py` | trilha, chuva, trovão, passos, vozes (gerado por `faz_som.py` a partir do som do vídeo anterior) |
| `pega.py` | baixa modelos e texturas |

Compilar: `apt-get install libembree-dev` e `g++ -O3 -march=native -ffast-math -shared -fPIC -o casa3d.so casa3d.cpp -lembree4 -pthread`.

Créditos: modelos e texturas do Poly Haven (CC0); música de Kevin MacLeod (incompetech.com, CC BY 4.0): Ghost Processional, Ossuary 6 - Air, Echoes of Time, The Dread, The House of Leaves, Nightmare Machine, Anxiety; captura de movimento CMU.
