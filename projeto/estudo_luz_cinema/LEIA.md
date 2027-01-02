# Estudo de gráfico: "1 minute in the life of a squirrel"

720x1280, 30 fps, 61,5 s, 1.845 quadros medidos um por um (`mede.py`); tabela por segundo em `medidas_por_segundo.txt`.
"Nosso" = Um desses quadros. Medianas; luz de 0 a 1.

| medida | referência | nosso | meta |
|---|---|---|---|
| luz média | 0,45 | 0,21 | 0,40 a 0,45 |
| sombra (p5) | 0,12 | 0,06 | 0,10 a 0,15, nunca preto |
| claro (p95) | 0,78 | 0,49 | 0,75 a 0,80 |
| faixa p95-p5 | 0,58 | 0,43 | 0,55 ou mais |
| saturação | 0,55 | 0,79 | 0,55 a 0,65 |
| movimento (px por quadro a 30 fps, largura 1080) | 12,9 | 4,7 | 10 a 15, com pausas de 3 |

## O que produz o visual
1. Sol forte e quente de frente ou de lado para a câmera; luz atravessa folha, pelo e poeira.
2. Névoa por distância: longe azul-cinza (perto de 142,150,144), junto do sol creme (219,200,166). Perto, cor cheia.
3. Preto levantado e marrom; o branco para em 0,85 a 0,93.
4. Foco raso e lente aberta a poucos centímetros do chão; o que está colado na lente borra.
5. Borrão de movimento forte por objeto, por volta de meio quadro. Só o ponto de fuga fica nítido.
6. Mãos do personagem sempre em cena (primeira pessoa).
7. Folhas caindo em quase todo plano aberto: sempre algo se move.
8. Corte em forma de piscada de olho, 5 a 6 quadros, cerca de 20 vezes no minuto.
9. Ritmo: correria (20 a 40 px) alternada com calma (3 a 6 px). Começo e fim na mesma toca (loop).

## Código
`cinema.py`: `nevoa`, `raios`, `foco`, `borrao`, `halo`, `tom`, `piscada`. `teste_sol.py` aplica na casa do vídeo anterior.
Resultado do teste (p5/p50/p95): corredor 0,16/0,36/0,78; Caio andando 0,18/0,38/0,77. Referência: 0,12/0,46/0,78.
Só o acabamento, sem trocar a luz da cena, lava a cor: a luz do sol tem de existir na cena. Névoa em cômodo pequeno: força até 0,42.
