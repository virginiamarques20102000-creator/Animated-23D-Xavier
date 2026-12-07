# Estudo 5: shorts de diálogo em POV (3 vídeos de referência, 9:16)

Três vídeos que o usuário mandou em 2026-12-07, estudados quadro a quadro: 1 quadro/s no vídeo inteiro e 10 quadros/s
nos trechos de ação (mão estendida, chicote de câmera, subida na escada, debaixo d'água, porta, celular no chão).
Daqui saem só técnicas. Não copie histórias, personagens, nomes, cenários nem frases.

- **A** — "prova no apagão" (sala de aula escura, 2D desenhado em lente olho de peixe). 116,6 s, dos quais 108 s são conteúdo.
- **B** — "a onda, parte do tronco" (cidade alagada, 3D toon). 114,8 s, dos quais 111 s são conteúdo.
- **C** — "a onda, parte do bueiro" (mesma série de B). 98,3 s, dos quais 94 s são conteúdo.

Os três são 576x1024 a 30 fps (recompressão do TikTok). Os últimos 4 a 5 s são a vinheta do app: descartar.

## 1. Números medidos

| | A (apagão) | B (tronco) | C (bueiro) |
|---|---|---|---|
| Volume integrado | −14,0 LUFS | −12,9 LUFS | −13,8 LUFS |
| Palavras faladas | 187 | 163 | 116 |
| Velocidade da fala (só trechos falados) | 2,5 palavras/s | 2,2 palavras/s | 2,2 palavras/s |
| Pausa média entre falas | 0,98 s | 1,10 s | 0,97 s |
| Primeira fala | 1,2 s | 0,0 s | 0,0 s |
| Quadros parados (dif. < 1) | **64 %** | 9 % | 4 % |
| Quadros com movimento forte (dif. > 6) | 14 % | **69 %** | **73 %** |
| Golpes fortes de câmera ou cortes | 36 (1 a cada 3 s) | 101 (1 a cada 1,1 s) | 89 (1 a cada 1,05 s) |
| Cortes secos (detector de cena) | ~9 | 8 | 10 |
| Luminância média (0–255) | 59 (noite) | 145 (dia) | 145 (dia) |
| Saturação média | 0,30 | 0,46 | 0,45 |
| Vinheta (cantos vs. centro) | **−33 %** | −6 % | −4 % |
| Voz × fundo (música + efeitos) | voz −16,7 dB, fundo −19,6 dB | −15,9 / −17,8 dB | −16,8 / −19,5 dB |

Conclusões:
- **Quase não existe corte seco.** A troca de plano é um **chicote de câmera** (whip pan) de 3 a 6 quadros com borrão de
  movimento forte. Em B e C, mais de 2/3 dos quadros têm a câmera se mexendo forte.
- **O diálogo é o roteiro.** Não há narrador. São falas curtas (média de 3 a 5 palavras), quase todas gritadas, com
  ~1 s de ar entre elas, e o fundo fica só 2 a 3 dB abaixo da voz (som "cheio" o tempo todo).
- **Em 1 minuto cabem ~17 a 20 falas** (~120 palavras). Esse é o tamanho do roteiro do nosso short de 60 s.

## 2. Câmera

### Regra comum aos três: o espectador é um personagem (POV)
- A câmera é **os olhos de um personagem que também fala** (a legenda dele sai em branco, sem nome).
- A **mão/antebraço do POV entra no quadro** para dar escala e agir: estende a mão para puxar o amigo, segura o
  volante e a escada, aponta, empurra a tampa. Em A é só uma manga verde segurando a caneta, no canto de baixo.
- O resto do elenco olha **para a lente** quando fala com o POV (olhar direto = conversa com o espectador).

### Estilo A (suspense, câmera quase parada)
- Lente **olho de peixe** (~150°), paredes e porta curvas. Câmera na altura dos olhos de quem está sentado.
- Planos longos de 3 a 10 s, **parados** ou com deriva lentíssima. A troca é um giro rápido de cabeça (6–14 quadros,
  com borrão) entre poucas posições fixas: olhar para frente (nuca do colega + fiscal no fundo), virar para o lado
  (o amigo do lado fala), olhar para a porta, olhar para o chão.
- Close de inserto quando um objeto conta a história: o celular no saco lacrado acendendo no chão (2,5 s parado,
  a mensagem aparece na tela do celular em 1 quadro).
- O susto é um **corte seco para a porta** + uma luz de lanterna passando pela porta.

### Estilo B/C (ação, câmera na mão frenética)
- POV com **tremida de mão constante** (2–6 px por quadro) + **chicote a cada ~1 s**: a câmera gira 60–180° em 3–5
  quadros, com borrão de movimento quase total no meio, e para com uma freada curta (*ease-out* de 2–3 quadros).
- Cada fala ganha um enquadramento: quem fala aparece em plano médio/close; quando o POV fala, a câmera olha para o
  perigo (a onda, o ônibus, o tubarão).
- Ângulos extremos: de baixo para cima na escada (o amigo subindo por cima, vista entre as pernas), de cima para baixo
  no bueiro, rente à água, câmera mergulhando (a lente atravessa a superfície = troca de cor em 1 quadro).
- Plano aberto de "drone" só como respiro (1–2 s): o helicóptero entre os prédios, o barco longe.
- Zoom de impacto: o rosto dá um "pulo" para a lente (20–30 % em 4 quadros) nos gritos.

## 3. Bonecos

### A — 2D desenhado
- Corpo e cabeça chapados com **contorno preto fino**, sombra de célula leve. Cabeça oval grande (~1/4 da altura),
  **olhos brancos enormes e redondos** com pupila pequena, boca pequena; o medo é mostrado pelo tamanho da pupila e pela
  boca em "o".
- Vários colegas de costas com o **mesmo boneco base** e só a cor da roupa trocada (amarelo, vermelho, verde, azul,
  roxo). Isso enche a sala barato.
- Animação mínima: piscar, boca abrindo e fechando no ritmo da fala, cabeça virando. Corpo quase parado.

### B/C — boneco de madeira 3D com rosto 2D
- Corpo de **manequim articulado de madeira** (juntas esféricas nos ombros, cotovelos e punhos, mãos de luva simples),
  pele marrom com sombreamento 3D suave e **contorno preto** (toon).
- **Rosto desenhado** por cima da cabeça 3D: olhos brancos grandes; nos gritos vira um rosto de desenho clássico
  (olhos esbugalhados, boca gigante com língua) por 0,5–1,5 s e depois volta ao normal. Lágrima azul quando chora.
- Cabelo em cachos/blocos, roupa em cores primárias (camiseta laranja, bermuda azul). O velho: chapéu de palha e
  barba branca.
- O POV tem **braço de madeira cor de pele** com punho de manga.

## 4. Motor gráfico e iluminação

### A — noite, apagão
- Mundo pintado à mão (texturas de giz/papel nas paredes, rachaduras desenhadas), passado por lente olho de peixe.
- Graduação azul-acinzentada: sombras RGB ~(35,38,45), meios ~(82,84,92). Só 2 % do quadro é luz forte.
- **Vinheta pesadíssima (−33 %)** e o teto quase preto; a única luz é fria, da janela (chuva) e das telas de celular.
- No 1º segundo a sala está clara e quente e, em 12 quadros, **apaga**: tudo cai para azul-escuro (a luminância vai de
  105 para 40). É o gancho visual.
- Picos de luz contam a história: a tela do celular (luminância 151–164, quadro mais claro do vídeo) e a lanterna
  passando pela porta.

### B/C — dia, cidade alagada
- 3D toon: céu azul saturado, nuvens brancas, prédios simples com janelas em grade, água **ciano chapada** com
  espuma branca em manchas de desenho e contorno preto nos objetos.
- Luz de sol forte e alta, sombras suaves, quase sem vinheta. Luzes ~(194,210,212), meios ciano ~(77,138,156).
- **Bloom** forte no sol e nos reflexos da água; profundidade de campo nos closes (fundo desfocado).
- Debaixo d'água: tudo verde-azulado, raios de luz (*god rays*) e cáusticas no fundo de areia, bolhas.
- Borrão de movimento por quadro em todo chicote (é o que vende a "câmera na mão").

## 5. Legendas e tela
- **A:** uma frase por vez, pequena, a 65 % da altura; **uma cor por personagem** (azul-claro para o amigo, amarelo
  para a fiscal, rosa para a voz do corredor). Selo "PARTE 1" vermelho no topo. Final: cartão "O QUE VOCÊ FARIA?"
  com 2 botões (vermelho = escolha arriscada, azul = escolha segura) e "Comenta aqui 👇" por 10 s.
- **B/C:** legenda **palavra por palavra acumulando** (1 a 3 palavras), fonte bold arredondada com contorno escuro, no
  centro (~58 % da altura); **nome do personagem pequeno, num selo acima da palavra** ("BRUNO", "SEU TONHO", "RÁDIO •
  BRUNO"); cor por personagem (branco = POV, verde = o velho, amarelo = o amigo, azul = o resgate).

## 6. Som e voz
- Sem narrador: o elenco fala tudo. Vozes de criança/adolescente gritando (tom alto, 300–420 Hz em B/C).
- Uma voz "filtrada" (rádio, interfone, alto-falante da escola) para o personagem que não está na cena.
- Fundo constante: música de tensão + ambiente (chuva, água, vento) + efeito em cada golpe de câmera (whoosh). O fundo
  fica só 2–3 dB abaixo da voz.

## 7. Estrutura de 1 minuto (adaptada para os nossos shorts de 60 s, 9:16)
| Tempo | O que acontece |
|---|---|
| 0–2 s | Gancho: a primeira fala começa no quadro 0 e a imagem muda de estado (a luz apaga, o tranco). |
| 2–15 s | Situação em 4–5 falas curtas: onde estamos, quem está com o POV, qual é a regra/perigo. |
| 15–40 s | Três sustos crescentes, cada um com um efeito de câmera e um som próprio. |
| 40–52 s | Virada: uma informação que não faz sentido ("então quem é que tá aí fora?"). |
| 52–60 s | Cartão "O QUE VOCÊ FARIA?" com 2 opções + selo "PARTE 1". |

## 8. Vozes Kokoro (grátis, Apache 2.0) para o diálogo
O Kokoro tem 3 vozes em português do Brasil: `pm_alex`, `pm_santa` e `pf_dora` (`lang="pt-br"`). Para ter mais
personagens, mudamos velocidade e tom (ffmpeg `asetrate`):
- menino/POV: `pm_alex`, velocidade 1,12, +3 semitons;
- menina: `pf_dora`, velocidade 1,08, +1 semitom;
- adulto/velho no rádio: `pm_santa`, velocidade 0,92, −1 semitom + filtro de interfone (passa-faixa 350–3200 Hz).

Teste feito: `projeto/elevador/` (roteiro original "o elevador no apagão", 17 falas, 49,7 s de voz, gerado por
`gera.py`; a transcrição automática de volta reconheceu todas as falas).
