# Estudo do vídeo de referência (low poly "ciência arrombada")

Vídeo: 84 s, 576×1024, 30 fps, 9:16. Foi estudado quadro a quadro (1 foto por segundo em folhas e
trechos a 5 fotos por segundo para ver o movimento) e o áudio foi medido.

## Ritmo e montagem
- 50 cortes em 80 s: **um plano a cada 1,5 s em média** (mínimo 0,3 s, máximo ~8 s).
- Mistura de planos:
  - **aberto** do cenário, com o personagem pequeno;
  - **médio** do personagem do peito para cima;
  - **close/macro** de objeto: copo, garrafa, dedo na tela, textura de tecido;
  - **"dentro do corpo"**: o mundo vira blocos gigantes com carinhas.
- Transição típica: a câmera mergulha num objeto ou num buraco, ou corta seco para um close.
- Câmera quase sempre **avançando devagar** (dolly-in) ou subindo/girando um pouco. Quase nunca fica parada.

## Personagens (o "formato")
- **Corpo de jogo de PS1/PS2**: tronco em prisma (caixa com quinas chanfradas) e camiseta com textura de dobras e manchas.
- **Braços e pernas** em prismas de 4 a 6 lados, com textura de pele lisa (sombreado pintado nas laterais).
- **Mão** com dedos separados em blocos.
- **Cabeça**: bloco levemente arredondado com um **rosto realista** (tipo foto) colado na frente.
  - A textura é pequena e pixelada, e as laterais ficam esticadas, como nos jogos antigos.
  - O cabelo é uma "tampa" em bloco por cima.
- **Expressões**: o rosto não se deforma. Troca-se a textura (boca aberta, olhos arregalados).
- **Mascote**: personagem de caixa de papelão com carinha desenhada e cérebro aparecendo, em pose de susto.
- **Animação**: travada, "de jogo". Poucos movimentos por plano (levantar o braço, girar a garrafa), a cabeça balança um pouco e o resto do corpo fica quase parado.

## Luz e cor
- **Luz quente e forte**: sol entrando pela janela ou luminária pendente cônica, com sombras suaves.
- **Bloom** (brilho estourando nas partes claras: janela, luminária, objetos brancos).
- **Aberração cromática**: bordas com franja vermelha e azul, mais forte nos cantos.
- **Nitidez exagerada**, com halo de "upscale", e cores saturadas e quentes.
- Cenas "dentro do corpo" com cores puras (verde-limão, rosa, azul) e texturas pixeladas grandes.
- Cenários com textura pixelada:
  - madeira da mesa e piso de lajota;
  - azulejo verde e branco;
  - armários creme, micro-ondas, plantas.

## Interface na tela
- **HUD de jogo**: coração pixelado e barra de vida verde em blocos, que perde blocos quando algo ruim acontece.
- **Legenda**: azul em degradê, **itálico e negrito**, com contorno branco grosso e brilho azul. Fica no terço de baixo e mostra poucas palavras por vez.

## Áudio
- Narração e música de fundo lo-fi.
- Ritmo medido no áudio: em torno de 72 batidas por minuto (contando em meio tempo).

## Como isso foi aplicado no projeto
- `src/boneco.js`:
  - cabeça em bloco arredondado com rosto pintado em textura 128×160 (sombreado tipo foto, olheiras, bigode, barba por fazer);
  - texturas trocáveis por expressão: olhos `aberto/meio/fechado/arregalado` e boca `fechada/aberta/grito`;
  - corpo em prismas e mão com dedos.
- `src/pos.js`: bloom, aberração cromática, nitidez com halo, saturação, calor e vinheta.
- `src/hud.js`: coração, barra de energia em blocos e legenda azul com contorno.
- `musica.py`: trilha original no clima "Flawed Mangoes":
  - acordes com sétima e nona;
  - sintetizador desafinado pela "fita";
  - arpejo de piano elétrico com eco;
  - bateria abafada de 12 bits com swing;
  - baixo com "pumping";
  - chiado.
