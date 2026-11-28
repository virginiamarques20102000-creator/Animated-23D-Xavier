---
name: desenho-animado
description: Faz um short vertical de ~15-70 s contando uma história no estilo "bonecos 2D num mundo 3D colorido" (bonecos chapados de cabeça de feijão com contorno, cidade/mundo 3D pintado com contorno preto, céu saturado, fundo desfocado, câmera deslizando, narração, sons e música feitos por código), renderizado com three.js dentro do Remotion. Exemplos prontos: a Torre de Pisa (templates/pisa) e a ponte (templates/bridge). Use quando pedirem "faz um desenho animado contando a história de…", "um short animado nesse estilo", "igual ao da Torre de Pisa", uma história de história/ciência com bonecos em 3D, ou "usa a skill de desenho animado", ou no "estilo palito" (personagem plano num mundo 3D, câmera sempre andando, legenda de uma palavra) a partir de um short de referência: "faz igual a esse short", "o próximo da série" (HyperFrames + Three.js, `templates/palito/`).
---

# Desenho animado 2D/3D (three.js + Remotion)

Exemplos prontos:
- **O inferno das trincheiras** (`projeto/src/videos/trincheiras/`, composição `TrincheirasFilm`, 16:9, 10 min): documentário longo feito do áudio + roteiro do usuário, sincronizado palavra a palavra.
- **A Torre de Pisa** (`templates/pisa/`, composição `PisaShort`, 1080x1920, 30 fps): 12,6 s na voz do narrador, 6 cenas.
- **A ponte** (`templates/bridge/`, composição `BridgeShort`): 67 s, o primeiro exemplo do estilo.
- **Lula em 27 s, estilo palito** (`projeto/palito-lula/`, HyperFrames + Three.js puro, 1080x1920, 30 fps): o teste do modo palito (seção "Modo estilo palito").
- Estudo do estilo: `references/` (STYLE_BIBLE.md, reports/*.md, frames/, sheets/).

As referências são material de estudo.
- Nunca publique nem envie os vídeos de referência.
- Nunca copie roteiro, bonecos ou cenas deles. História, bonecos e voz são sempre do usuário.
- Nunca diga o nome do canal de referência na narração ou na descrição.

Regras padrão (o usuário pode mudar):
- Sem legenda nem etiqueta dentro do desenho.
- Português do Brasil.
- Voz num tom só, firme e rápida.
- Piadas são fatos reais pesquisados.
- Mixagem: música +3 dB, efeitos -6 dB, voz intocada.
- Final vertical 2K: 1440x2560 (`--scale 1.3333`).
- Salvar depois de cada etapa.

## Instalação (primeira vez)
1. Copie esta pasta para `~/.claude/skills/desenho-animado/`.
2. Crie o projeto: copie `templates/projeto/` para uma pasta nova, depois `templates/pisa/` e `templates/bridge/` para
   `src/videos/pisa/` e `src/videos/bridge/` dela, e rode `npm install`.
3. Confira que o Node, o ffmpeg e o Google Chrome estão instalados.

## Passo a passo
1. **Tema e fatos.** Uma história verdadeira e surpreendente, com causa e efeito físicos (precisa ser visual), e uma
   comparação do dia a dia que explique.
   - Escreva os fatos com a fonte no topo de `SCRIPT.md`. Confira cada data e número antes de escrever.
2. **Roteiro** (~3,7 palavras/s). Fórmula das batidas:
   - **Gancho:** o fato absurdo numa frase ("A torre mais famosa da Itália só tá de pé porque uma guerra parou a obra.").
   - **Cenário:** ano, lugar, orgulho.
   - **Ação:** a coisa vai subindo em três ou quatro batidas, cada uma um pouco maior.
   - **O estalo:** o momento em que dá errado.
   - **Linha dupla seca:** "Por sorte… / Por azar…".
   - **Explicação:** uma ideia física através de uma comparação do dia a dia, começando com "Sabe por quê?".
   - **Consequência** e **virada final**.
   - Nunca descreva o que a pessoa já está vendo.
   - Curto também funciona: a Torre de Pisa tem 5 frases e 12,6 s.
3. **Voz.** Grave ou gere `voice.wav` e tire o tempo de cada palavra (`words.json`, qualquer transcrição com tempo por
   palavra). Corrija os tempos à mão. Tudo é sincronizado no words.json.
4. **Plano das cenas** em `story.ts`: copie `templates/pisa/` (ou `templates/bridge/`) para `src/videos/<nome>/`,
   registre a composição nova em `src/Root.tsx` e renomeie.
   - `TOTAL`: duração em quadros. Os tempos das palavras (`T_SINK`, `T_WAR`… na Pisa) ficam no topo.
   - `SHOTS`: id, quadros a/b, luz day/golden, modo da multidão.
   - `XFADE`: fusões nas trocas de lugar/tempo. `FLASH_AT`: um flash branco depois do gancho.
   - `CAMS`: chaves por cena `{f, dur?, cut?, s: f => {pos, look, fov, roll}}`.
   - `KICKS`: tremidas de impacto. `DOF`/`dofAt`: desfoque por batida. `FOREGROUND`: objetos em primeiro plano.
   - Toda reação visual cai 0-3 quadros antes da palavra dela.
5. **Mundo.**
   - `lights.ts`: luzes e paleta do céu/rio/nuvens por luz.
   - `shade.ts`: sombreado em dois tons e `untone()`.
   - `build.ts`: cidade, casas e objetos (kit Kenney CC0 opcional, recolorido), tirando tudo que bloqueia uma câmera.
   - `paint.ts`: texturas pintadas em Canvas2D, com as emendas pintadas como tons escuros.
   - `world.ts`: céu em shader, névoa = cor do horizonte, rio, pose por quadro, sol fixo por cena e relativo à câmera.
     Na Pisa, a torre é feita andar por andar (`FLOOR_H`, `poseTower`): ela afunda, inclina e fica curva (`CURVE`).
6. **Bonecos.**
   - `toon.ts`: a API de desenho `Pen` em Canvas2D, tela 600x1000, sola em y = 975, cabeça de feijão, braços de palito,
     contorno ameixa de espessura variável, biblioteca de rostos.
   - `cast.ts`: cartões virados pra câmera, multidões, cartões de efeito, piscadas, caminhada. Todos na camada `NOINK`.
     Na Pisa: turistas, pedreiros com martelo (assustam na palavra "afundar") e soldados marchando.
   - `cardshade.ts`: os cartões recebem a luz da cena, sem emissão.
7. **Acabamento** (`Pisa.tsx`/`Bridge.tsx` + `ink.ts` + `lensblur.ts` + `grade.ts`).
   - Ordem: contorno → lente pré → lente principal → bloom → tone map NEUTRAL → cor (MSAA 4).
   - Todo parâmetro em pixel escala com a altura de saída / 1920.
   - Use o `EffectComposer` do próprio `postprocessing` montado à mão (veja "Consertos"), nunca o `<EffectComposer>` do
     `@react-three/postprocessing`.
8. **Som** (`templates/audio/`: timeline.py, sfx_gen.py, sfx.py, music.py, instruments.py, dsp.py, mix.py).
   - Tabela de eventos → efeitos sintetizados + trilha original abaixando sob a voz.
   - Saída: mix.wav (48 kHz, duração exata), stems e cues.md.
   - Trave os tempos da imagem antes de fazer o som. Mudou o tempo depois, refaça o som.
9. **Conferência do visual.** `node scripts/bridge-stills.mjs out/<nome>/x_ 100,400 0.5` (use `COMP=<Composição>`).
   - Compare lado a lado com os quadros de referência: `python scripts/sbs_sheet.py out.jpg --ours ... --ref ...`.
   - Confira foto por foto: câmera dentro de parede, boneco cortado na borda, boneco sumido, cor errada.
10. **Render final.**
    - `npx remotion render src/index.ts <Comp> out/<nome>/video.mp4 --codec h264 --crf 16 --scale 1.3333 --gl=angle`
    - Junte o som com `-map 0:v:0 -map 1:a:0` (o Remotion grava uma faixa de áudio muda).
    - QA: `python scripts/short_qa.py final.mp4 out/<nome>/qa shots.json` procura quadro preto, branco, congelado e pulo,
      além do volume e das folhas.
11. **Entrega.** Mande o mp4 final e anote o que foi feito.

## Regras aprendidas com o usuário (vídeo de Lampião) — seguir sempre
- Corte cada cena ~2 frames antes do início da frase (detecte as pausas com `ffmpeg silencedetect`), e mostre na tela exatamente o que a frase diz (fala do rio → mostrar o rio com os personagens).
- Ações pontuais (tiro, queda, explosão) caem na palavra exata: meça as micro-pausas (`silencedetect d=0.06`) e ponha o evento no início da palavra, nunca depois. O som do efeito vai no mesmo instante.
- "Centralizar" = ninguém fora de cena e a câmera não corta ninguém; NÃO é aproximar. Enquadre o grupo inteiro (todos os personagens da cena), com o principal no meio. Em 9:16 a largura é estreita: afaste a câmera ou alinhe o grupo em profundidade.
- Personagens não somem e reaparecem: se o bando está no lugar, ele aparece também na tomada aérea/geral.
- Câmera sempre em movimento (orbita, acompanha quem anda, aproxima devagar); nunca cena parada, nunca cortar para a mesma cena.
- Quando a narração diz uma ação (ex.: "cercaram"), mostre a ação de fato (policiais vindo de todos os lados e fechando o círculo).
- Usuário usa só celular e pede economia: poucas prévias (folha de quadros soltos), um render final em blocos retomáveis (`projeto/scripts/render_chunks.sh` + `finalize.sh`), reaproveitar blocos que não mudaram, mensagens curtas.

## Câmera dinâmica — PADRÃO em todo vídeo de história (aprovada pelo usuário)
Pedido do usuário: "pega só o dinamismo e a movimentação de câmera do estilo palito" — os bonecos (toon.ts), os cenários
(paint.ts/places.ts), a luz e o acabamento continuam os da skill. Código: `projeto/src/videos/dinamica.ts` (não depende
de nenhum motor). Demonstração aprovada: `projeto/src/videos/ww2/demo_dinamica.ts` (os 13,5 s iniciais da WW2, antes x depois).

**A ideia:** a câmera não desliza num ritmo só do começo ao fim do plano (`mv` com smoothstep). Ela dá um **golpe na
palavra-chave**: sai rápido, faz ~88 % do caminho em ~0,55 s (14–16 quadros, curva expo out) e desliza devagar o resto
até a próxima palavra. Cada palavra que importa ganha um golpe; entre eles a câmera nunca para (o `drawShot` do story.ts
ainda soma a deriva orgânica e o push-in de 5 %).

**Como escrever um plano (2.5D: trincheiras, ww2, hitler):**
```ts
import { din, dinT, soco } from "../dinamica";
// tempos absolutos das palavras (tempos_palavras.txt); destino = [x, y, z, fov, shift] como no mv
cam: soco(dinT(7.1, [-9, 1.4, -9, 46], [
  [7.20, (lt) => [-9 + lt * 3.0, 1.2, -5.5, 42]],   // "soldados": entra e corre junto (alvo função do tempo do plano)
  [8.25, (lt) => [-8 + lt * 3.2, 1.1, -4.3, 38]],   // "batalhas": golpe baixo e fechado
  [9.10, [3, 2.6, -10, 46, -25]],                  // "gigantescas": abre e revela
]), [[1.15, 0.1]]),                                // soco de lente 10 % no impacto (segundo dentro do plano)
```
- `din(inicio, chaves)` com segundos DENTRO do plano; `dinT(t0, inicio, chaves)` com os tempos do filme (já tira 0,05 s:
  o golpe começa um pouco antes da palavra). `hand(...)` e `kicks` continuam valendo por cima.
- three.js (Pisa, ww2/three): `din3(inicio, chaves)(t)` devolve `{pos, look, fov, roll}` para vetores `[px,py,pz, lx,ly,lz, fov, roll]`.
- `tremida(lt, [[t, px]])`: a tremida do palito (troca de lado a cada quadro, some em 7 quadros), alternativa aos `kicks`.

**O vocabulário de golpes (escolher pelo que a frase diz):**
- **abertura de drone:** 1º plano começa alto e longe (`y` 5–7, `z` −15, `shift` −100) e desce no 1º substantivo;
- **aproximação no assunto:** `z` +3 a +4 m e `fov` −4 a −6 na palavra que nomeia a pessoa/objeto;
- **travelling de lado:** destino função do tempo (`x0 + lt × velocidade de quem anda`), a câmera corre junto;
- **revelar:** na palavra de escala ("gigantescas", "milhões", "inteiros") recua 4–6 m, sobe, `shift` negativo;
- **golpe baixo:** `y` ~1,1 e `fov` 38 na ação ("batalhas", "atacou") + `soco` de 8–15 % + `kicks`;
- **respiro:** a última palavra da frase volta um pouco (`z` −1, `fov` +3) antes do corte.

**Ritmo (régua medida):** um golpe a cada ~0,8–1,5 s (3–4 por plano de 3–4 s); corte no começo da frase − 0,07 s;
câmera nunca parada mais de 0,5 s; um flash branco curto (0,25 s) só nos impactos grandes.
**Conferir:** fotos no meio de cada golpe (nada de câmera dentro de parede/boneco, ninguém cortado na borda), e
`python3 templates/palito/ferramentas/camera.py video.mp4` para medir movimentos rápidos/min e % parado.
**Render da demo sem Remotion:** `npx esbuild projeto/src/videos/ww2/demo_entry.ts --bundle --format=esm --outfile=<pasta>/demo.js`,
um `index.html` com `<div id="raiz">` e o script, e `node templates/palito/ferramentas/render_playwright.mjs <pasta> saida.mp4
--largura 1920 --altura 1080 --pagina "index.html#depois"` (`#antes` = câmera original). ~0,43 s/quadro com o desfoque de movimento.

## Física dos objetos — PADRÃO junto com a câmera dinâmica (aprendida no vídeo do Lula, aprovada pelo usuário)
Pedido do usuário: "pega só a movimentação de câmera dinâmica e a física dos objetos e põe na skill dos vídeos de 10 min
sobre as guerras" — bonecos, cenários e acabamento continuam os da skill. Matemática: `projeto/src/videos/fisica.ts`
(sem motor); desenhos 2.5D: `projeto/src/videos/ww2/fx_palito.ts`. Demo aprovada (7 s): `projeto/src/videos/ww2/demo_fisica.ts`.
Continuam valendo os do `ww2/fx.ts`: `bounce`, `spring`, `sparks` (solda contínua), `flutter`, `flag`, `fall`, `blast`.

| Função | O que faz | Onde usar nos filmes de guerra |
|---|---|---|
| `pancada(T, tHit, {queda, amp, volta})` | cai ACELERANDO (u², chega exatamente em tHit), vibra amortecido (sin·exp), recolhe devagar | prensa de munição, martelo, porta de aço/escotilha, culatra do canhão, comporta, carimbo pesado |
| `amassa(T, tHit, fica)` | o que foi prensado achata em 3 quadros com um quique | cartucho, lata, capacete sob a esteira, carro amassado |
| `pop(T, t0, d)` | 0 → 1,12 → 1 em 0,3 s | data/legenda, carimbo, X vermelho, alfinete no mapa, medalha, ícone |
| `sobe(T, t0, d)` | sai rápido e freia (ease out) | bandeira no mastro (+ mola pequena no topo), placa erguida, cortina, holofote ligando |
| `faiscasImpacto(g, c, idade, x, y, z)` | estouro único: riscos alinhados à velocidade, gravidade real, clarão de 4 quadros | bala no metal, prensa, baioneta, estilhaço no tanque, ferradura |
| `confeteEstouro(g, c, idade, x, y, z)` | lançado para cima, abre com arrasto, na velocidade terminal cai balançando e girando | Dia da Vitória, desfile, libertação de cidade, volta dos pracinhas (papel picado) |
| `lancado(i, idade)` | a trajetória de cada pedaço (para outras partículas lançadas) | panfletos jogados de avião, cartas, chapéus jogados para o alto |
| `flash(T, [hits])` + `flashTela` | branco 0,2–0,25 s, alfa 0,45–0,7 | só nos impactos grandes (não em todo tiro) |
| `giroRoda(dist, raio)` / `suspensao(T, vel)` | roda pela distância (nunca pelo tempo), quique e balanço do veículo | caminhões, jipes, carroças, motos (os tanques já fazem isso) |
| `tremida(lt, [[t, px]])` | troca de lado a cada quadro, some em 7 quadros | alternativa aos `kicks` nos impactos secos |

**Receita de um impacto (tudo no MESMO quadro da palavra):** `pancada`/`amassa` no objeto + `faiscasImpacto` + `kicks: [[tHit, 10–14]]`
+ `soco(cam, [[tHit, 0.12–0.15]])` + `flash` 0,7 + reação do boneco 0–3 quadros depois (`shock` → `relief_open`, `crouch`
que volta em exp) + som no mesmo instante (pancada grave + clangor metálico + chiado das faíscas).
**Receita de comemoração:** `sobe` da bandeira (1,1 s) com mola pequena no topo, data com `pop`, multidão com `laugh`/`grin`,
pulinhos (`y` = |sen|·0,18) e braço erguido (`armB` 1,6 ± 0,5), 1–2 `confeteEstouro` de lados diferentes com 0,7 s entre eles.
**Cuidados vistos na demo:** `city(..., banner: true)` desenha faixas vermelhas com emblema — nunca em cena de vitória/libertação;
a peça que bate precisa ENCOSTAR no que é prensado (curso calculado até o topo do objeto amassado); bandeira subindo não
pode sair do quadro (curso ≤ altura visível, câmera com `shift` positivo para olhar para cima).
**Render rápido de uma demo/trecho sem Remotion:** `npx esbuild projeto/src/videos/ww2/demo_fisica_entry.ts --bundle --format=esm
--outfile=<pasta>/demo.js` + `index.html` com `<div id="raiz">` + `render_playwright.mjs <pasta> saida.mp4 --largura 1920 --altura 1080`
(~0,55 s/quadro). Para economizar: fotos soltas (`--fotos`) antes, vídeo de 5–8 s, um render só.

## Animação dos personagens (estudo de referência — detalhes em references/estudo_animacao_shorts.md)
- A imagem muda a cada 0,5–2 s. Cada palavra-chave tem uma imagem própria: plano geral → médio → close de reação, e insertos de objetos.
- Corpo vivo o tempo todo: respiração, piscar a cada 2–4 s e cabeça mudando de ângulo. Poses assimétricas, com o peso numa perna.
- Toda ação tem antecipação (3–4 quadros), ação (1–2 quadros, o corpo todo dobra), impacto (faíscas, tremor de 3–6 quadros) e acompanhamento (6–10 quadros).
- O rosto muda a cada 0,5–1,5 s:
  - olhos em ponto, meia-lua, círculo de choque ou "><";
  - sobrancelhas fazem metade da emoção;
  - a boca alterna 3 formas a cada 2–3 quadros enquanto o personagem fala;
  - extras de emoção: gota de suor, veia e linhas de susto.
- Todos olham para quem fala ou para o objeto da ação. Os personagens se deslocam pelo cenário.
- Luz: sempre uma fonte visível (fogueira, tocha, lua ou janela). À noite, céu frio com chão quente. Fundo desfocado, bonecos nítidos.
- **Física (detalhes na seção 7 de references/estudo_animacao_shorts.md):**
  - golpe: antecipação de 8–10 quadros, tensão de 3–6, golpe de 2, impacto (flash, tremor, câmera aproximando), segurar 6–12 com mola amortecida e recuperação de 10–12;
  - faíscas e corpos arremessados seguem trajetória balística com gravidade de 9,8 m/s², quique pequeno e poeira;
  - ao correr, o tronco inclina para frente; ao andar, o corpo sobe e desce;
  - exemplo pronto em src/videos/samurai (função `samurai` em cast.ts).
- **Câmera e transições (seção 8 do estudo):**
  - a câmera alterna repouso (push-in de 2–4%/s) e rajadas de 0,5–1 s (crash-zoom de ×1,3–2,7, afastar e revelar subindo, arco em volta do assunto);
  - poucas transições com corte seco: corte no movimento com o objeto como ponte, chicote (whip), zoom através, dissolve curto girando, limpeza por objeto em primeiro plano e flash ou explosão;
  - câmera baixa na ação e câmera lenta de 40% por 0,5 s no impacto.
- **Corpo (seção 9 do estudo):**
  - a ordem é quadril → peito → braço → arma;
  - na antecipação o quadril vai para trás e o peso fica na perna de trás;
  - no golpe o quadril avança, o corpo desce na perna da frente e o braço livre vai para trás;
  - depois, cada parte se acomoda em mola com tempo próprio;
  - a ginga brasileira usa quadril, peito em contra-giro e braço oposto;
  - parâmetros `hip`, `crouch`, `stance`, `armB` no toon.ts, com exemplo em src/videos/lutador.
- **Veículos, batidas e armas (seção 10 do estudo):**
  - a câmera voa entre enquadramentos em 10–15 quadros em vez de cortar, e acompanha o veículo de lado;
  - na batida, o carro para em ~0,1 s, o capô amassa, a traseira levanta sobre o eixo da frente e cai com quiques; o pneu voa e rola, sai fumaça do capô, a árvore treme e caem folhas;
  - o motorista vai para frente por inércia e volta como mola, sai pulando e aterrissa agachado;
  - a pistola saca em 8 quadros; no tiro, coice de 2 quadros, clarão de 3, cápsula, lascas e um furo que fica;
  - exemplo pronto em src/videos/batida.
- **Gráfico realista (seção 11 do estudo):**
  - chão nunca liso: grama instanciada, asfalto e cascalho com textura;
  - árvore com tronco de casca, galhos curvos e copa de milhares de folhas recortadas;
  - carro com cantos arredondados, rodas com calota e faróis brilhando;
  - fumaça e poeira densas e iluminadas, sombras de tudo, bloom;
  - nada de objetos quadrados.
- **Estudo 3: duelo, bala, queda, cor (seções 12 do estudo):**
  - batida joga o personagem para fora pela inércia: ele voa girando em volta do próprio centro, cai, desliza e fica tonto; nunca pula para fora;
  - andar de lado com um pé sempre no chão e o passo igual à distância, sem pular;
  - tiro importante tem a câmera seguindo a bala: dissolve de 4 quadros, trecho rápido, câmera lenta e corte no alvo;
  - toda ação termina em reação contínua (susto, cai sentado, se arrasta olhando);
  - fumaça de batida quase preta, densa e opaca;
  - no fim de todo vídeo, igualar cor e brilho à referência com `scripts/color_match.py`: pretos levantados, sombras violeta e luzes quentes.
  - munição, metal e armas em close usam material PBR metálico com reflexo de ambiente, sem contorno, e não o visual de desenho (ver "Projétil realista" no estudo).

## Modo 2.5D em canvas (vídeos longos e 16:9 — "Quem foi Hitler?", 5 min 27 s)
- Quando o vídeo passa de ~1 min ou é 16:9 (YouTube), NÃO use o mundo three.js (4,5 s/quadro em swangle = 12 h). Use o motor canvas 2D
  de `projeto/src/videos/hitler/` (engine.ts + paint.ts + story.ts): ~0,13 s/quadro, 9 800 quadros em ~25 min com `CHUNK=600 CONC=4`.
- Mundo = planos verticais pintados em metros (y para cima) a uma profundidade z, chão projetado em faixas, câmera olhando +z:
  paralaxe real ao andar/aproximar (`mv([x,y,z,fov,shift],[...])`). `shift` negativo = olhar para baixo (multidão, mesa).
- Personagens = os mesmos bonecos do toon.ts (bodyFront/bodySide) desenhados num cache por pose; `dark` faz silhueta contra luz.
- Novos figurinos/chapéus no toon.ts do projeto: stahlhelm, m1 (rede), pilotka (estrela vermelha), fedora, homburg, sidepart (franja),
  bigode "brush", barba, gravata, medalhas, estrela amarela; props suitcase/portfolio/torch/flag/brush/book/paper/baby/ballot/fist.
- Cenários prontos em paint.ts: austria, vienna, trench, berlin (day/grey/night/dusk, banners, posters), hall, rally, cell, office,
  reichstag (fire/ruin), factory (inside), field (border/grey/dusk), camp (dawn), snow, beach, ruins, bunker, memorial, library, home, map.
- Fluxo: alinhar frases (silencedetect + sílabas, conferir taxa 4,3–7,2 síl/s e corrigir à mão), um plano por frase (frases longas
  em 2–3 planos nas pausas internas), legenda de data no canto (`caption`), carimbos (`stamp`), títulos (`bigText`).
- Conferir TODOS os planos em folhas de contato (bridge-stills 0.4 + ffmpeg tile 4x4) antes do render; erros típicos: personagem
  sentado escondido atrás da mesa (subir a câmera com shift negativo ou erguer com `y`), close perto demais (d < 3 m), púlpito alto.
- Temas sensíveis: sem símbolos de ódio (bandeiras vermelhas com águia abstrata, sem suástica), Holocausto e morte sem violência
  gráfica (velas, arame farpado, cadeira vazia, luz que se apaga).
- Áudio: `audio/hitler_mix.py` (efeitos nos tempos exatos dos planos: passos no ritmo da marcha, tiros, explosões, carimbos, trem,
  ondas, multidão, sino; trilha em ré menor com piano, cordas, tímpano; final em ré maior).

## Vídeo longo a partir de áudio + roteiro ("O inferno das trincheiras", 10 min, aprovado pelo usuário)
Código: `projeto/src/videos/trincheiras/` (composição `TrincheirasFilm`, 1920x1080). Som: `projeto/audio/trincheiras_mix.py`.
Use este vídeo como modelo para qualquer documentário longo (história, guerras, biografias).
- **Câmera e física:** em todo filme longo, usar a "Câmera dinâmica" (golpes nas palavras) e a "Física dos objetos" (seções acima).
- **Pedido padrão do usuário:** "bem sincronizado" (se fala "assinando", mostra assinando; se fala "assassinado", mostra o
  atentado sem sangue) e "mais brilhoso, mais bonito". Ele manda o áudio primeiro e o roteiro depois; esperar os dois.
- **Alinhamento sem transcrição (a rede bloqueia modelos de ASR/TTS):**
  1. `ffmpeg silencedetect=n=-32dB:d=0.13` → pausas.
  2. Roteiro em frases, números por extenso ("mil novecentos e quatorze"), contar sílabas.
  3. Programação dinâmica: cada fim de frase cai numa pausa, custo = desvio da taxa de sílabas (≈6 síl/s) + penalidade por
     engolir pausa longa. Depois listar frases com taxa < 4,3 ou > 7,6 síl/s e corrigir à mão (erro típico: fronteira
     numa vírgula, desloca uma frase inteira).
  4. Tempo de cada palavra = proporção de sílabas dentro dos trechos com voz (energia > −36 dB em janelas de 50 ms).
     Salvar como `tempos_palavras.txt` ao lado do código. Corte do plano = início da frase − 0,07 s.
  5. Nos planos, use tempo absoluto `T` (4º argumento de `act`) e `T - palavra` como idade do evento.
- **Estrutura de arquivos para ~150 planos:** `kit.ts` (elenco, `Sc`, câmera `mv/path`, efeitos), `shots_a/b/c.ts`
  (planos por capítulo), `story.ts` (junta, tremidas `KICKS`, fusões, acabamento), `types.ts`.
- **Kit novo (toon.ts/paint.ts/engine.ts desta pasta):**
  - capacetes `brodie` (britânico/EUA), `adrian` (francês), `pickel` (alemão 1914), `kepi`, `peaked` (oficiais, imperadores), `fez`;
    `gasmask: true` no Outfit; props `pen` (escrevendo), `letter`, `bread`, `rifleUp`, `shovel`;
  - cenários `nomans` (terra de ninguém), `trenchIn` (dentro da trincheira), `sarajevo`, `ocean` (+ `waves()`), `sky` (aviões),
    `desert`, `russia`, `forest` (Compiègne), `mirrors` (Versalhes), `hospital`, `poppies` (papoulas + cruzes), `station`, `world` (mapa-múndi);
  - mapa da Europa de 1914 com fronteiras da época (`C14`), `hl()` destaca país, `arrow()`, `frontLine()` (frente ocidental), `pin()`;
  - sprites: carro 1914, encouraçado, transatlântico, submarino, biplanos, tanque Mark I, canhão, metralhadora, sacos de areia,
    rato, telegrama, tratados, cruz, cova com capacete, coroa, retrato, dinheiro, maca, escada;
  - overlays: `chapter()` (cartão de capítulo, título se ajusta à largura), `calendar()`, `counter()` (número subindo),
    `clockFace()`, `scales()` (balança), carimbos; efeitos `flare`, `tracers`, `spurts`, `mgFire`, `gas`, `mudFront` (lama até o joelho).
- **"Mais brilhoso":** `post()` em engine.ts faz grade (saturação 1,2, contraste 1,07), bloom em ¼ da resolução
  (contraste 2,6 → blur 9 px → screen 0,5), vinheta 0,42, sem granulação; `sun()` + `rays()` nos planos de pôr do sol;
  sobrescrever por plano com `bloom`/`sat`.
- **Erros que apareceram na folha de contato e o conserto:**
  - tanque/carro/metralhadora gigantes: escala real cabe mal no quadro → `sc` 0,5–0,85 e câmera a 10+ m;
  - gás amarelo cobrindo a tela: nuvem atrás dos bonecos (z ≥ 2,6), alfa ≤ 0,4, cor apagada;
  - documento (tratado/telegrama) tampando quem assina: `sc` 0,4–0,45;
  - pessoa sentada no carro: `mode: "sit"`, `y` 0,42, z um pouco à frente do carro;
  - título de capítulo cortado: tamanho = 1560 / (letras × 0,74);
  - meia-elipse com `ell(…, 0, Math.PI)` = cúpula (capacete); `Math.PI..2π` vira tigela.
- **Render:** 18 098 quadros em ~45 min (`CHUNK=600 CONC=4`, ~1,5 min por bloco). Os blocos sobrevivem a reinício do contêiner:
  rodar o mesmo comando de novo retoma. Juntar: concat → mix → `loudnorm=I=-14`; mandar ao usuário a versão `crf 24`
  (~195 MB) e guardar a de `crf 16`. `.mp4` fica fora do git (limite de 100 MB do GitHub).
- **Som:** mesmo método do Hitler, mas `pad()` calcula só o trecho (não o vídeo inteiro), senão 10 min fica lento; trilha em
  ré menor que vira ré maior quando a guerra acaba; efeitos nos tempos absolutos das palavras.
- **Entrega:** junto do vídeo, oferecer título, descrição e capa do YouTube (ver abaixo). Mandar ao usuário também a
  versão de qualidade máxima se ele pedir, antes de a sessão acabar (o contêiner é apagado).

## Modo "ultra-realista" (pedido do usuário — "A Segunda Guerra Mundial", 9 min 40 s, 16:9)
Código: `projeto/src/videos/ww2/` (composição `Ww2Film`). Som: `projeto/audio/ww2_mix.py`. Alinhamento: `projeto/audio/ww2_align.py`.
Use este vídeo como modelo sempre que o usuário pedir "ultra realista", "com física", "brilho", "sombra", "nada repetido".
- **Regras do usuário (seguir sempre):**
  - nada repetido: cada plano tem lugar, paleta, luz e figurantes próprios (place builders com chave própria por plano;
    `sol(o, n)`/`civ(i, paleta)` variam uniformes e roupas; mapas com estilo próprio cada um em `ST`);
  - ação dita = ação mostrada: "assinar" → close da caneta escrevendo a assinatura traço a traço (`signing()` em kit.ts:
    mesa vista de cima, papel com sombra, tinta molhada, mão + caneta seguindo a ponta, brilho do metal);
  - andar é andar (pé de apoio plantado, `walkS`/`walkF`), nunca pulando; correr inclina o tronco (`runS`);
  - física em tudo que cai: `bounce()` (gravidade 9,81 + restituição), `spring()` (mola amortecida), destroços balísticos.
- **Motor (engine.ts + fx.ts):**
  - personagens com **sombra projetada** do sol (silhueta borrada cisalhada no chão), **luz de contorno** (rim) e cor da
    luz principal, por plano via `lite` (presets em `looks.ts`: DAY, GOLD, BACK, GREY, NIGHTFIRE, MOON, LAMP, COLD, RED, NOON);
  - `blast()`: clarão, bola de fogo que esfria (branco→laranja→fumaça), anel de choque no chão, destroços que quicam,
    faíscas balísticas, coluna de fumaça; `scorch()` marca o chão;
  - `mushroom()` (cogumelo atômico com anel de condensação e clarão branco), `flak()`, `searchlight()`, `splash()` (coluna d'água),
    `sea()` (cristas + brilho do sol), `wake()`, `trail()` (avião atingido), `sparks()` (solda), `embers()`, `shards()` (vidro com
    brilho), `coins()`, `flutter()` (papel/confete/pétalas com balanço e giro), `rubble()`, `birds()`, `breath()` (frio), `dust()`,
    `lightning()`, `exhaust()`, `lensFlare()` e `glint()` (brilho de luneta, binóculo, metal);
  - veículos animados (vehicles.ts + kit.ts): `tank()` com rodas girando, esteira correndo, recuo do tiro com mola, poeira e
    sombra; `plane()` com hélice girando e inclinação pelo ângulo de voo; `planeTop()` vistos de baixo (formações); `ship()`
    balançando com esteira e salvas de canhão; `para()` paraquedista pendular; `flag()` bandeira de pano ondulando com sombreado;
  - pós: contraste 1,13, bloom 0,35, vinheta; `grade` soft-light por plano; `kicks` por plano para tremidas.
- **Erros vistos nas folhas de contato e conserto:** bloom alto lava a imagem (manter ≤ 0,5 × 0,7); sombras GOLD longas
  demais viram riscos (sx ≤ 1,1); `source-atop` direto no canvas principal pinta a tela inteira (só usar em cache);
  bandeiras: `new WP(cg, 400)` senão a espessura do traço cobre tudo; câmera em cena com prédio/mesa grande: subir `y`
  e usar `shift` negativo; aviões no céu: `y ≈ 0,2 × z` e `shift` positivo para olhar para cima.
- **Segunda rodada (crítica do usuário: "parece desenho, estático, ninguém morre, explosão amarela, sol no chão, mapa cortado"):**
  - explosão = fumaça PRETA densa (44 nuvens, iluminadas por baixo pelo fogo no início), jatos de terra, bola de fogo turbulenta
    de células pequenas (não uma bola amarela), destroços com rastro de fumaça, fogo residual na base;
  - menos "desenho": contorno do mundo/veículos fino e translúcido (`INKK.k = 0.42`), textura de desgaste/sujeira e luz de cima
    em todo sprite (`grime` no cache), pano e pele com sombreado e grão nos bonecos, grade de cinema (laranja em cima, azul-petróleo embaixo);
  - nada parado: câmera viva em todo plano (deriva orgânica + push-in de 5 %), bonecos parados respiram, balançam, viram a cabeça,
    mudam o peso e mexem o braço automaticamente (em `Sc.a`, quantizado para o cache);
  - quando a narração fala de morte/batalha, mostrar soldados atingidos: `fall()` (desaba com gravidade ou é arremessado pela explosão,
    gira, quica e fica no chão; poeira; sem sangue) + baque no som;
  - sol/raios/flare nunca abaixo do horizonte (`skyY()` usa o horizonte real `HZ.y` do plano);
  - mapas de invasão mostram a Europa inteira (câmera z ≈ −40 a −46, x perto de 0, rótulos ×1,5) — senão Noruega/URSS somem e aparece borda preta;
  - carros, caminhões, ônibus e canhões sempre com rodas (pneu, aro, cubo, brilho); caneta grande e visível na mão de quem assina.
- **Terceira rodada ("animação fluida e verdadeira, nada travado"):** poses contínuas (sem degraus de 1/24 na fase da caminhada;
  cache com `q` de 1/120), bonecos parados respiram (crouch), gesticulam com antecipação → subida rápida → segura → acomodação em
  mola (talkers e 1/3 da multidão), cabeça e quadril em tempos diferentes; desfoque de movimento de cinema (média de 2 subquadros
  dentro do obturador de 180°, `renderFrame` em story.ts). Custo ~0,37 s/quadro (9 min 40 s ≈ 1,8 h com CONC=4).
- **Blender (bpy 5.3 via `pip install bpy`, Cycles CPU ~28 s/quadro a 720p):** teste em `projeto/blender/hitler_walk_shoot.py`
  (corpo por skin modifier + armature com pesos automáticos, ciclo de caminhada, mira, recuo, clarão, cápsulas balísticas).
  Bom para cenas curtas; o vídeo inteiro no Blender sem GPU levaria ~100 h.
- **Temas sensíveis:** sem suástica (águia abstrata), morte de Hitler só com sala vazia e luz apagando, bomba atômica de
  longe e ruínas (sem vítimas), Holocausto com trilhos/portão, sapatos vazios, velas e estelas.

## Título e descrição para YouTube (o usuário pede ao fim)
- Título ≤ 70 caracteres, gancho emocional + tema claro, sem caixa alta inteira nem promessa falsa.
- Descrição: 2 primeiras linhas = gancho (aparecem na busca), resumo, capítulos com minutagem real dos cartões de capítulo
  (o primeiro em 00:00), chamada para inscrição/comentário, 3–5 hashtags.

## Capa do YouTube (aprovada no vídeo das trincheiras)
Código: `projeto/src/videos/trincheiras/Capa.tsx` (composição `TrincheirasCapa`, 1 quadro). Resultado: `projeto/Trincheiras_capa.jpg`.
- Formato vencedor: **metade/metade, antes x depois, o MESMO personagem** nos dois lados.
  - esquerda: passado alegre (sol + raios, confete, sorriso "laugh", cores quentes);
  - direita: presente terrível (noite, chuva, explosão laranja atrás, rosto "shock" sujo de lama);
  - corte em zigue-zague com borda branca brilhante (`TEAR`), cada metade desenhada num buffer e recortada (`clip`).
- Texto: anos nos cantos de cima (branco x vermelho), frase de 3 palavras em amarelo #ffe14a com contorno escuro grosso
  embaixo, combinando com o título (ex.: "ANTES DO NATAL?" + título "Eles Achavam Que Voltariam Antes do Natal…").
- Enquadramento: cada personagem no centro da sua metade → câmera deslocada ~0,6 m para o lado, a ~3,4 m dele, `y` 1,3, `shift` 60.
- A explosão precisa ficar à frente da parede do cenário (z menor que o da parede) e na altura da cabeça, senão some.
- Render: `COMP=TrincheirasCapa node scripts/bridge-stills.mjs out/x_ 0 0.6667` → reduzir para 1280x720.
- Sempre oferecer uma 2ª capa para o teste A/B de miniaturas do YouTube.

## Consertos (o que deu errado no vídeo da Torre de Pisa e como resolver)
- **Vídeo todo em branco, só o céu.** Com React 19 + @react-three/fiber 9, o `<EffectComposer>` do
  `@react-three/postprocessing` 3.x não desenha nada. Diagnóstico: um cubo vermelho sem efeitos aparece, e a cidade
  aparece com `--props='{"nopost":true}'`. Conserto (já em `templates/pisa/Pisa.tsx` e `templates/bridge/Bridge.tsx`):
  montar o composer à mão com `new EffectComposer(gl, { multisampling: 4, frameBufferType: HalfFloatType })`,
  `RenderPass` + passes de contorno/lente/bloom/cor, e renderizar em `useFrame(..., 1)`. Também `alpha: false` no `gl`
  do ThreeCanvas.
- **Os bonecos sumiram.** Andar com a câmera em direção a um ponto distante faz ela passar dos bonecos da frente. Nas
  esperas, use zoom de lente (mexer no fov) em vez de andar com a câmera (`dolly()` em story.ts da Pisa) e deixe a câmera
  e a multidão mais para trás.
- **A torre não parecia torta.** A inclinação real (~4°) some no vídeo. Exagere de propósito, como desenho animado faz
  (4,8° no toco, 7° pronta).
- **Pé cortado embaixo.** Abaixe o ponto que a câmera olha (`look` y) até os pés entrarem no quadro.
- **Downloads bloqueados do kit Kenney.** O carregamento é opcional: sem ele, faça árvores simples em código.
- **Mac:** renderize com `TMPDIR=<pasta com espaço>`, o Chrome do sistema (`--browser-executable`) e `--gl=angle`.

## Valores do visual (todos em `templates/`)
Comece todo desenho novo de `templates/pisa/` ou `templates/bridge/`: o visual mora nestes valores e a história mora em
story.ts, no layout do build.ts/world.ts e nos papéis do cast.ts.
- **Luzes** (`lights.ts`, sol relativo à câmera e fixo por cena):
  - dia: az 75 / el 48, luz [1.58,1.5,1.33], sombra [.30,.29,.36], lift [.05,.06,.11] (tom frio SÓ na sombra), céu
    #3e7fd2 no alto → #b8d0ec no horizonte, névoa = horizonte, 25→300 m, uSat 1.08, ~15 % de névoa azul depois de 60 m.
  - golden: az 6 / el 7 (sol baixo de contraluz), luz pra #FFB36B ×1.5, sombra azul-violeta (fachada ≈ #444380), céu
    #ffc47c → #8a6f8a, névoa pêssego só depois de 50 m, disco do sol #ffcf9e + bloom.
- **Cores dos materiais** (`paint.ts`/`build.ts`): casas tijolo/creme/ocre/terracota apagados com rodapé, cornija,
  peitoris, chaminé; alturas 7 / 8,4 / 9,8 m; pedra cinza/bege quente (saturação −35 %); madeira ocre com emendas quase
  pretas; ferro escuro e dessaturado. Nunca amarelo-limão, nunca rosto lilás.
- **Contorno** (`ink.ts`): #030303, 5,1 px perto (6 m) → 3,3 px longe (90 m) em 1080x1920, dobras ×0,8 a partir de 35°,
  saltos de profundidade a partir de 1 %; os bonecos ficam na camada `NOINK` (têm o próprio contorno ameixa).
- **Lente** (`lensblur.ts` + `dofAt`): cInf em px a 1080: closes 12-16, planos médios 10-12, parque 7, golden 5,
  abertos/aéreos 0. Foco nos olhos da fileira da frente.
- **Acabamento:** bloom (thr 1.0, int .5, 6 níveis, raio .6) → tone map NEUTRAL → cor; MSAA 4. Granulação desligada.
- **Bonecos:** cabeça h/w .94, contorno ameixa #241726, olhos .26 W de distância, sem blush, 14 expressões; adultos com
  3,5 cabeças de altura; balanço da caminhada 5 %, inclinação 1-7°, passo de 0,8 m; piscadas a cada 0,5-2,3 s; sombra de
  contato ~.5 sob os pés.
- **Câmera:** golpes nas palavras com `din`/`dinT`/`din3` (ver "Câmera dinâmica"; substitui o deslize de 18-40 quadros em
  smootherstep), toda espera avança devagar (nenhuma parada ≥ 4 quadros), tremida que troca de lado a cada quadro e some em
  7 quadros nos impactos, rolagens de 4-4,6°.

## Metas medidas na referência (detalhes em references/reports/)
- **Contorno:** ~3 px a 1080 de largura, quase preto #0b0a0c, quase constante com a distância. Só silhuetas, saltos de
  profundidade e dobras. Bonecos nunca recebem o contorno do mundo; o deles é ameixa #201628-#2f1d28.
- **Cor:** luminância mediana de dia ~.57, sem pretos esmagados (p5 ~.23), croma C* p90 ~55, céu #5e93d9.
  Golden: horizonte pêssego #ffd08a, sombras azul-violeta (nunca marrom), sol de contraluz.
- **Profundidade:** desfoque em ~1/3 do tempo (closes e planos médios), névoa = cor do horizonte, bloom só em emissivos.
- **Câmera:** cortes secos só nos saltos grandes; toda espera avança 0,15-0,35 %/quadro; sem câmera na mão.
- **Bonecos:** ~3,5 cabeças de altura, pernas 1,4 cabeça, braços finos, cabeça de feijão, rostos com brilho ~.93.

## Igualar o visual a uma referência (como chegar no "parece igual")
1. **Meça a referência primeiro.** Um relatório por tema (movimento, profundidade, textura, bonecos, luz, contorno, cor),
   com números e não adjetivos, em `references/reports/<tema>.md`.
2. **Uma cópia por dono.** Cada agente cuida dos próprios arquivos numa cópia do projeto (câmera: story.ts; mundo:
   world.ts/lights.ts/shade.ts/grade.ts; materiais: paint.ts/build.ts; bonecos: toon.ts/cast.ts/cardshade.ts; acabamento:
   ink.ts/Pisa.tsx/lensblur.ts). Quando usar vários agentes, divida os arquivos, não só as tarefas.
3. **Junte** com `python scripts/bridge_merge.py`, rode `npx tsc --noEmit` e sincronize todas as cópias.
4. **Confira** com um agente novo: folhas lado a lado, nota de 0 a 10 por área e uma lista numerada de correções.

## Armadilhas
- Materiais do kit Kenney vêm verde-azulados: recolora pelo nome do material.
- Câmera dentro de casa: o filtro de linha de visão remove o que bloqueia a câmera.
- Contorno na mesma passada do desfoque é apagado: o contorno é uma passada própria, antes do desfoque.
- Parâmetros em pixel escalam com a resolução (fotos a 0,5, final a 1,333).
- **Disco:** cada render copia `public/` para a pasta temporária e não apaga. Use `TMPDIR`/`REMOTION_TMP` numa pasta com
  espaço e apague as pastas `remotion-webpack-bundle-*` antigas quando nada estiver renderizando.
- O Remotion grava áudio mudo: junte com `-map 0:v:0 -map 1:a:0`.
- Arquivos `.ts` de rascunho dentro de `out/` quebram o `tsc`: use `.txt`.
- Granulação deixa o arquivo 4x maior e vira borrão no YouTube. Deixe desligada.
- Balanço desenhado com uma corda só parece enforcamento: sempre duas cordas.
- Objeto a menos de ~2 m da lente vira mancha gigante cortada na borda.
- Placa pintada com sol de lado fica cinza e ilegível: use material sem luz na face da placa.
- Espera parada lê como congelada: toda espera precisa de um zoom lento.

## Modo híbrido 2.5D + 3D real (three.js) para cenas de ação — 4ª rodada

Pedido do usuário: "animação fluida e verdadeira, nada estático", rodas de tanque certas, sol no céu, câmera dinâmica, sons que não se repetem. Solução aprovada: **cenas de ação em three.js** (batalhas, tanques, aviões, navios, explosões); mapas, discursos e assinaturas continuam no motor 2.5D. Código: `projeto/src/videos/ww2/three/`.

- **Mesma timeline do filme**: composição `Ww2Film3D` tem a duração do filme; só os quadros dentro de um shot 3D são renderizados (`scripts/render3d.mjs`, um bundle, retomável), montados numa trilha cheia com preto entre eles e sobrepostos ao master 2.5D com `overlay=enable='between(n,a,b)+…'` (`scripts/ww2_splice.sh`). Não precisa renderizar o 2D de novo.
- **Legendas e títulos** dos shots 2D continuam aparecendo sobre o 3D: `overlaysAt(g,t)` em `story.ts` roda o `act` do shot 2D só para coletar os `A.over`.
- **Céu**: domo com shader (gradiente topo/meio/horizonte/chão + disco do sol) e o sol **nunca abaixo de 3°**; a luz direcional usa a mesma direção. Sombra do sol segue o foco do shot (`S.shadowAt`). Para silhuetas contra o pôr do sol use `bigSun`. Reflexos: equiretangular do mesmo céu → PMREM → `scene.environment` (sem isso mar e metal ficam pretos).
- **Tanques**: casco e torre por perfis extrudados com bisel e "taper" (blindagem inclinada) — nada de caixas. Esteira = elos instanciados que deslizam numa curva fechada em volta da roda motriz, roda-guia e rodas de apoio; rodas giram por distância/raio (comprimento de arco do caminho). Suspensão balança com a distância.
- **Aviões**: fuselagem por torno, asas por planta (afilada/elíptica/gaivota invertida) com diedro, hélice com pás + disco borrado. Movimento por função de posição; o nariz segue a velocidade e o banking é um ângulo à parte (`fly`).
- **Personagens**: os mesmos desenhos toon como cards **sem luz** (MeshBasic com tinta do clima: mistura sol+céu, mais escura à noite/fogo) — com luz física ficam pretos no contraluz. Viram para a câmera em Y, projetam a silhueta real na sombra, redesenhados por quadro com fase contínua (pool por pose). Morte: card gira pelos pés com gravidade e quica (`fallK`).
- **Fumaça**: textura de ruído fbm (a de círculos sobrepostos vira "bolhas de sabão" em close). Fumaça preta iluminada por baixo pelo fogo nos primeiros segundos. Destroços escalam com √tamanho da explosão (linear vira dados gigantes). Anel de choque bem fraco, só em explosão no chão.
- **Neblina**: distâncias longas (900–3000 m); neblina curta apaga navios e cidades em cinza chapado.
- **Câmera**: caminhos Catmull-Rom por chaves (sem parar nas chaves), câmera de perseguição (`track`), mão leve + tremor por explosão (`S.shake`). Nunca ponha a câmera a menos de ~3 m de um card (vira silhueta preta tapando a tela) nem dentro de prédios — confira prévias no meio de cada shot (`scripts/stills3d.mjs`, ~8 s por quadro a 0,5×).
- **Custo**: ~2,5–3,5 s/quadro em 1920×1080 com swangle e concorrência 4 (~3 h para ~140 s de ação).
- **Som**: cada estouro/tiro/baque sorteia parâmetros (frequência, decaimento, estalo, cauda de destroços, eco) e cada som entra no estéreo com pan próprio; acrescente apito de chegada antes do impacto, chuva de destroços depois, ricochetes e rangido de esteira.

## Modo estilo palito (HyperFrames + Three.js) — copiar a fórmula de um short de referência
Vem da skill "estilo-palito" (estudada por inteiro). **Nos vídeos de história do usuário, usar só a câmera/dinamismo
(seção "Câmera dinâmica") com os bonecos da skill; o boneco palito deste modo só quando ele pedir o estilo palito inteiro.** Kit: `templates/palito/` (ferramentas, modelo, exemplo, LEIA-ME),
guias: `references/palito/` (estilo-palito, receita, roteiro, voz, render, som + o SKILL original). Teste aprovado:
`projeto/palito-lula/` (Lula em 27 s). Use quando a pessoa manda o link de um short e diz "faz igual a esse".

**O estilo:** personagem PLANO (cabeça redonda grande, olhos de ponto, boca simples, corpo e membros de palito, roupa de cor
forte, contorno escuro grosso) num mundo 3D com profundidade, luz e sombra; câmera NUNCA parada; legenda de UMA palavra
por vez, branca com contorno escuro, no meio-baixo da tela (amarela nas frases-chave); etiquetas amarelas que seguem a peça
(ponto 3D projetado na tela, entram em 3 quadros); a história começa na primeira frase, sem apresentação.

**Régua medida num short de 15 s (a referência da pessoa é que manda):** 450 quadros a 30 fps; 5 cortes fortes (2,4 · 3,6 ·
9,9 · 10,5 · 14,2 s); cada movimento sai rápido e freia em ~14 quadros (expo out) e emenda num deslize lento; voos de
drone, aproximações no rosto, travellings de lado; câmera nunca parada mais de 0,5 s.

**As 8 regras (seguir sempre):**
1. Número, nunca "ficou bonito": toda observação com o segundo ou o quadro.
2. Estude no fps REAL do vídeo (`yt-dlp -F`): estudar a 60 um vídeo de 30 só repete quadro.
3. Custo antes de gastar: `voz.py --custo` mostra os caracteres; esperar o ok. Chave só no `.env` da pasta, nunca no chat.
4. Não copie: da referência vêm fórmula, ritmo, câmera e jeito de desenhar; frases, personagens, história e arquivos são da
   pessoa. Nunca use quadros nem áudio da referência no vídeo.
5. Fatos conferidos (escrever `FATOS.md`); o que for inventado, dizer que é.
6. Testes curtos: fotos soltas / 5 s antes do vídeo inteiro; nunca sobrescrever um render (`v1`, `v2`…).
7. Abra as imagens você mesmo (folhas, mapa de cenas, lado a lado).
8. `registro.md` na pasta do vídeo: uma linha por passo, o que foi feito e quanto tempo levou.

**Começar:** numa mensagem só, perguntar (1) link + quantos segundos (começar com 15), (2) assunto e língua, (3) voz
(ElevenLabs clonada, voz pronta ou gravada), (4) ideia de personagem (foto/desenho) ou se eu proponho.

**Passo a passo** (`$K = templates/palito/ferramentas`, pasta atual = pasta do vídeo):
1. **Estudar:** `python3 $K/baixar.py <link> --pasta referencia` (`--cookies chrome` se pedir login; escreve numeros.md com
   views/curtidas) → `transcrever.py referencia --saida transcricoes` (Whisper, palavra com tempo) → `camera.py
   referencia/<v>.mp4 --saida camera` (por quadro: cortes, movimentos rápidos/min, % parado/lento/rápido, zoom in/out; ignora a
   faixa da legenda) → `quadros.py <v> --por-segundo 6 --ate 15 --saida quadros` (folhas 10x5; 1/s = história, 6/s = ritmo,
   30/s com `--de/--ate` nos cortes) → escrever `estudo.md` / `receita.md` (fórmula do roteiro, câmera, visual, como cada
   peça entra — crescendo/voando/de repente, em quantos quadros, antes/na/depois da palavra —, textos na tela, som, LUFS).
   Receita = o que se repete em TODOS os vídeos do perfil; o que aparece em um só é escolha daquele vídeo.
2. **Roteiro:** uma frase da pessoa para cada frase da referência, mesma FUNÇÃO (não as mesmas palavras), cabendo no mesmo
   tempo (3 s ≈ 8 palavras); tabela tempo | frase da referência | frase nova; nome de cada peça numa frase curta só dele
   (ali a etiqueta aparece e a legenda fica amarela); pedido final próprio ("comenta uma palavra"). `roteiro.txt` = só o que é
   falado, uma frase por linha. Ler em voz alta antes de aprovar.
3. **Voz:** `voz.py roteiro.txt --voz <ID> [--custo]` (ElevenLabs com timestamps; não gera de novo se o roteiro não mudou)
   ou gravada + `transcrever.py`. **Sem rede/sem chave:** `voz_offline.py roteiro.txt --saida voz` (espeak-ng, robótica,
   tempos por sílaba dentro do trecho com voz) só para testar a sincronia; depois trocar e rodar o montar de novo.
4. **Montar:** `montar.py --tempos voz/tempos.json --voz voz/voz.wav --cena cena [--local]` (copia o modelo uma vez, escreve
   `cena/js/tempos.js` e `index.html`; `--local` troca o CDN por `js/three.module.js`+`three.core.js`+`gsap.min.js` do npm:
   `npm i three@0.181.2 gsap@3.14.2`). Depois reescrever `cena/js/cena.js` com o mundo do vídeo:
   - **tudo é função de `t`** (nada de `Math.random`/relógio/estado do quadro anterior; aleatório = `hash(i)`);
   - **tudo entra numa palavra:** `Wd("palavra", n)` = segundo da n-ésima vez que ela é falada (sem acento/maiúscula);
   - cortes em `inicioDaFrase − 0,07 s`; câmera por chaves `K(t, alvo, giro, inclinação, distância, lente)` por cenário;
     alvo pode ser função de `t` (seguir o caminhão); curva = `0,88·expoOut((t−t0)/0,55) + 0,12·u` (sai rápido, freia em
     ~14 quadros, depois desliza) + deriva lenta senoidal + encolher a distância 0,6 %/s → nunca parada;
   - personagem = canvas 512x1024 redesenhado por quadro (respira, pisca a cada ~3 s, pose e emoção mudam na palavra) num
     `PlaneGeometry` com pé em y=0, `MeshBasicMaterial` sem tone map, girando só em Y para a câmera + sombra de contato;
   - mundo = `MeshToonMaterial` (gradiente de 3 degraus) + contorno por casco invertido (normal × 0,035, BackSide, quase
     preto), céu em domo com degradê, névoa = cor do horizonte, sol com sombra seguindo o alvo da câmera;
   - efeitos por tempo: prensa/impacto com tremida (troca de lado a cada quadro, some em 7), flash branco de 0,25 s, faíscas
     e confete balísticos (posição = v·t − g·t²), bandeira de pano por vértices, peças com `pop()`/`voar()` do kit.js.
5. **Conferir antes de renderizar:** fotos no meio de cada frase (`mapa.py --cena cena` com HyperFrames, ou
   `node $K/render_playwright.mjs cena out/mapa --fotos 2.3,7.4,…`) e montar uma tira com ffmpeg `xstack`; olhar tudo.
6. **Render:** `cd cena && npx --yes hyperframes@0.8.181 render . --output ../video-v1.mp4` (preview: `… preview`;
   foto: `… snapshot cena --at 12.5 --no-end --describe false`). **Sem HyperFrames** (CDN/npx bloqueado, sem Chrome):
   `node $K/render_playwright.mjs cena out/video-v1.mp4` — mesmo contrato (`hf-seek` → `quadro(t)`), Chromium do Playwright
   + ffmpeg; ~0,3 s/quadro (27 s = 4 min).
7. **Som:** whoosh curto em cada aproximação/corte, pop quando peça/etiqueta aparece, batida grave em impacto, música calma
   e baixa sob a voz (no HyperFrames: `<audio data-start data-duration data-track-index data-volume>`; música 0,15).
   Bibliotecas grátis: Biblioteca de áudio do YouTube, Pixabay; ou sintetizar (`projeto/palito-lula/som.py`, `templates/audio/`).
   Final em −14 LUFS: `ffmpeg -i v.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=7 v-final.mp4`.
8. **Comparar e corrigir:** `lado_a_lado.py referencia.mp4 video-v1.mp4 --saida lado-a-lado-v1.mp4` + `quadros.py` dos dois
   nos mesmos segundos; `conferir.py video-v1.mp4` (em branco, piscando sozinho, travado > 1 s, cortes); rodar também
   `camera.py` no NOSSO vídeo e comparar os números com os da referência. Dizer o que está igual/diferente com o segundo;
   a cada pedido ("na hora do X falta…"), voltar à referência naquele segundo, listar o que tem lá e refazer só aquilo.

**O que conferir:** nada tampando o que importa (parede, coluna, cacto, grade do caminhão na frente das crianças); os
personagens que a referência mostra numa cena também estão na nossa; ritmo dos cortes batendo segundo a segundo.
**Quando dá errado:** tela preta → abrir o preview e ler o console; peça antes da hora → a palavra aparece antes no roteiro
(`Wd("palavra", 1)`); câmera atravessa parede → afastar o alvo ou esconder a parede.

**Lições do teste do Lula (v1, 27 s):**
- Barba cheia cobrindo o rosto inteiro vira uma bola preta em boneco de cabelo escuro: barba só no terço de baixo
  (elipse em 0,86·r) com bigode separado, olhos e bochechas de pele à mostra.
- Grade alta da carroceria esconde crianças: duas ripas baixas e crianças com 1,3 m de cartão.
- Objeto de cena entre a câmera e o personagem (poste, cacto na beira da estrada do lado da câmera): tirar do lado da câmera.
- Prédio de colunas grandes engole o personagem: câmera a 4–6 m dele com o alvo na altura do peito.
- Números do v1 pelo `camera.py`: 7 cortes, 58 movimentos rápidos/min (~12 quadros cada), um evento a cada 0,8 s.
- Este modo também serve ao fluxo Remotion: `camera.py`, `quadros.py`, `conferir.py` e `lado_a_lado.py` medem e conferem
  qualquer vídeo (referência ou nosso).


## Modo realista (estudo 4 — mundo realista + boneco 2D, igual aos 3 MP4 de referência)
Motor: `projeto/lampiao-ref/` (teste do Lampião) e `projeto/cafe/` (vídeo do café, 20 s). Estudo completo com números:
`references/estudo_realista_3videos.md`. three.js puro + postprocessing, render com `templates/palito/ferramentas/render_playwright.mjs`
(use `TMPDIR=/tmp/rt`: caminho longo derruba o Chromium). Recursos reais: `projeto/lampiao-ref/baixar_recursos.sh`
(Poly Haven CC0 pelo espelho `zuujis-cc0` no GitHub — a Poly Haven direta é bloqueada nesta rede).
- **Mundo:** sem contorno; céu HDRI real (pure sky) no fundo e na luz de ambiente, terra fotografada, modelos escaneados,
  capim/folhas instanciados com vento; sol com sombra suave; `Atmosfera` (névoa pela profundidade, quente para o sol).
- **Luz/cor (medidas):** brilho mediano ~0,50, sombras ~0,13 e frias, saturação p90 ≤ 0,8; ambiente baixo (hemisfério ~0,35,
  IBL ~0,3); `Grade` com split toning; tone mapping NEUTRAL; exposição por plano (varanda/sombra ~1,6–1,75, sol ~1,15–1,3).
- **Boneco:** cabeça branca, rosto NORMAL e sério (sem bochecha rosada), olhos com anel preto e pupila, sobrancelhas grossas;
  braços/pernas = uma curva só (estilo mangueira, sem quina) com contorno preto e miolo escuro; mão de bolinha, pé de bolinha
  esticada. Material Lambert + emissivo 0,85: recebe a luz e a sombra da cena.
- **Gestos:** `gestoD/gestoE` = "queixo", "boca", "cabeca", "chapeu" com cinemática inversa; mão do MESMO lado, cotovelo para
  baixo (pensar/tapar a boca) ou para fora (mãos na cabeça). Teste rápido sem 3D: folha de poses com Playwright.
- **Andar/correr:** `passo(P, t, v, dir, correndo)` — pé de apoio plantado (passada = velocidade real), contato/apoio/impulso/
  balanço, quadril pela geometria da perna, braços ao contrário com atraso; de frente o joelho sobe sem cruzar.
- **Voz:** a do usuário (gravada); sem gravação, Piper `pt_BR-faber-medium` (huggingface) só para teste; tempos com faster-whisper.
