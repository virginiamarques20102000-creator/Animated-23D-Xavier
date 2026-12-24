# Padrão fixo de gráfico: o vídeo do Rei

Todo vídeo desta linha usa exatamente este gráfico (pedido do dono do canal em 24/12/2026). Ver `referencia.jpg`.

- **Traço:** nanquim feito à mão, contorno preto grosso e irregular, hachura fina, cor chapada com sombra dura.
- **Olhos:** íris colorida com raios e brilho branco (`olhos.py`).
- **Luz:** azul de um lado, quente (laranja/vermelho) do outro, pele acesa, contorno brilhando, raios diagonais, brasas e poeira (`filme.py`, função `luz`).
- **Medidas dos vídeos do Rei prontos:** brilho médio 97 a 106 (de 255), sombra 35 a 49, luz 166 a 171, saturação 92 a 109. Conferir antes de renderizar.
- **Câmera:** quase tudo em rosto, olho, mão; corpo inteiro só em cena curta.
- **Braços e mãos:** toda pose de braço (beber, implorar, dançar, segurar) é DESENHADA na pose. Nunca dobrar o braço de um desenho pronto. A malha só balança braço solto ao andar.
- **Receita do desenho:** SDXL-Lightning 8 passos, adaptadores `l 1.0, gn .45, tt .9`; prefixo "flat color ink cartoon, thin wobbly black outlines, fine hatching,"; final ", plain pale grey background". Cenário: `l 1.0, gn .35, tt 0`; prefixo "cinematic concept art, highly detailed digital painting with fine ink linework, dramatic volumetric light,"; final ", no people, empty".
