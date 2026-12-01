# Canal medieval (YouTube, inglês, 16:9): tudo o que foi feito e aprendido

Leia isto primeiro numa sessão nova. Branch mais recente: `ccr-257545c9-hkyeuv` (tem tudo: danca10, vikings, baldwin, sinodo). O projeto modelo para vídeos novos é **`projeto/vikings/`** (seção logo abaixo).

## Decisões do dono do canal
- Canal **100% em inglês**, histórias **medievais**, vídeos **16:9** de ~10 min (+ Shorts cortados deles). Orçamento zero.
- Estilo aprovado: **personagens 2.5D** (bonecos 2D do motor do vídeo do Hitler) + **cenários 3D** medievais renderizados como placas.
  O 3D de personagem (manequim com captura de movimento) foi testado e achado "bugado": não usar.
- Voz: **Kokoro `bm_george`** (britânico), velocidade **0.86–0.92**. Grátis, Apache 2.0, uso comercial ok.
- Identidade: foto de perfil **Elmo do Cavaleiro** (`projeto/danca10/perfil_elmo_2048.jpg`) e capa com exército de cavaleiros
  (`projeto/danca10/capa_canal_elmo.jpg`). Capa sem nome. Nome do canal ainda não decidido
  (sugestões: Toldy, Crooked Crown, Grimvale, Ashcrown). Pediu capa "em 2D" (castelo pintado + cavaleiros boneco + brasão do elmo): não foi feita.
- Thumbnails: estilo **ilustração dramática sem texto** (referência: Agent Flappy): personagem grande no centro com expressão forte,
  multidões dos dois lados, céu vermelho/laranja, fumaça, brasas, estandartes. Exemplo: `projeto/danca10/thumbnail.jpg` (gerada por `src/capa.ts`).
- Não gastar créditos à toa: conferir com folhas de contato antes de renderizar; render em pedaços.

## Vídeo pronto 2: "The Great Heathen Army" (865–878), v2 aprovada — `projeto/vikings/` (USE ESTE COMO MODELO)
11 min 15 s, 16:9, **60 FPS** (o YouTube não mostra mais que 60; 120 FPS não vale o render em dobro). Saída: `out/The_Great_Heathen_Army_v2.mp4` (1 GB) e `_envio.mp4` (114 MB).
Textos: `youtube.md` (títulos, descrição, capítulos, fontes, créditos de música/animações). Capas: `capa/thumbnail_com_titulo.jpg`, `capa/thumbnail_sem_texto.jpg`.

### O que o dono pediu e aprovou (regras para os próximos vídeos)
- **Cenários nunca se repetem**: cada plano usa `S(tipo, luz)`, que gera um id único `tipo.semente@luz` e dá erro se repetir. 25 céus HDRI (tabela `LUZ` em `sets3d.ts`).
- **Personagens únicos**: rosto com traços próprios (olho, vão, sobrancelha, nariz, boca, cicatriz, sardas, rugas, olheira, pintura, tapa-olho) em `toon.ts` (`tracos`/`cara`); figurantes gerados por id (`vkGen`, `ingGen`, `aldGen`), nunca de uma lista curta. Protagonistas com `cara` fixa e capa.
- **Movimento realista**: todo boneco é animado por captura de movimento (Universal Animation Library 1 e 2, Quaternius, CC0), redesenhado no estilo do canal (`src/mocap.ts`). Nada de boneco parado ou "teleportando".
- **Ação mostrada, não narrada**: se diz "flechas", mostrar os arqueiros e o voo da flecha com rastro (`arqueiros`, `flechaVoo`); "capturaram" → corda puxando o prisioneiro (`captura`); "destruíram" → machado na porta, lascas, tochas incendiando telhados (`portaQuebra`, `destrocos`, `OverhandThrow`); batalhas = duelos coreografados (`duelo`, `batalha`).
- **Lugar certo para cada cena**: reis no salão real/conselho ou acampamento de guerra, nunca soltos no gramado.
- **Câmera**: nada de começar pelos pés (sem `pes`/`sobe` com personagens); movimentos alternados sem repetir em sequência (agendador no topo de `fim.ts`); drone (`voa`) usado com moderação.
- **Transições variadas** (`tr` no plano): corte, dissolve, chicote (`whip`), clarão (`flash`), escurecer (`escuro`) e **"volta ao passado"** (`passado`: ondulação + sépia + queima de filme + sino) sempre que a narração fala do passado ou de uma fonte antiga.
- **Visual nostálgico**: tons quentes de filme, bloom suave, poeira e riscos, vazamento de luz, vinheta (fim de `quadro` em `fim.ts`).
- **Falas curtas** dos personagens quando fizer sentido, com legenda, vozes Kokoro diferentes do narrador (Alfred = `bm_fable` mais fina; chefe viking = `bm_lewis` −3,5 semitons; `bm_daniel`, `bf_emma`…). `som/falas.py` encaixa as falas entre as frases e refaz os tempos das palavras.
- **Música real, livre de direitos**: Kevin MacLeod (incompetech.com, CC BY 4.0 — crédito na descrição), uma faixa por capítulo, abaixando sob a voz (`som/som.py`).
- Thumbnail: cena 3D renderizada com bloom (ver "Capa realista"); versões com e sem texto. Título chamativo e honesto (sem números errados).

### Pipeline (vikings)
1. Roteiro → `roteiro_en.txt` (anos por extenso: "eight sixty-five"; nomes com Æ simplificados para a voz). Conferir fatos; corrigir atribuições (ex.: episódio da missa em Ashdown é do Asser, não da Crônica).
2. Voz: `python3 som/voz_paragrafos.py roteiro_en.txt som/voz_bruta.wav bm_george 0.86` (parágrafo a parágrafo, pausa entre eles).
3. Tempos: `ffmpeg -i som/voz_bruta.wav -ar 16000 -ac 1 som/voz16.wav` e `python3 ../../voz_kokoro/tempos.py som/voz16.wav roteiro_en.txt som/palavras_narr.json en`.
4. Falas: `python3 som/falas.py` (gera `som/voz_dialogos.wav`, `som/palavras.json`, `som/falas.json`); depois filtro de voz → `som/voz.wav` (comando no histórico do git).
5. Código: `src/cabeca.ts` (imports, tempos F/W), `elenco.ts` (personagens, figurantes, cena `Sc` com `b()`, `p()`, `andar`, `fila`, `tropa`, `duelo`, `batalha`, `arqueiros`, `captura`, `cavaleiro`, `ovelha`), `mapa.ts` (mapa em pergaminho animado), `corpo.ts` (enquadramentos, movimentos, efeitos: fogo, fumaça, brasas, raios de luz, neblina, cartelas, carimbos), `planos.ts` (um `P_`/`M_` por frase ou palavra-chave `w`), `fim.ts` (agendador de câmera/transições, cobertura das placas, quadro final). `./montar.sh` junta tudo e empacota.
6. Placas 3D: `node placas.mjs 0 100` e `node placas.mjs 100 999` (**2 processos cabem** depois que `liberar()` passou a soltar a memória de cada cenário). `FORCAR=1 LISTA=3,7,9 node placas.mjs 0 999` refaz só algumas.
7. Conferir: `node meios.mjs cena > meios.json` + `node render.mjs cena pasta --fotos t1,t2,... --pagina video.html` + folha de contato (PIL). Revisar TODAS as cenas antes do render longo.
8. Som: `node info.mjs` (exporta tipo de cenário/transição de cada plano) e `python3 som/som.py` → `som/mix.wav`.
9. Vídeo: 3 processos `node render.mjs cena out/p_X.mp4 --fps 60 --de A --ate B` (~5 quadros/s cada, ~50 min para 11 min de vídeo), concat + mix + `loudnorm=I=-14:TP=-1.5:LRA=7`; versão de envio 2 passadas 1200k.

### Lições técnicas (vikings)
- **Borda preta**: acontecia quando a câmera andava além da placa. Agora `fim.ts` amostra o caminho inteiro da câmera e abre o campo de visão da placa até cobrir (placa mais alta: `MARGEM_V = 1.75`). Movimentos laterais são proporcionais à distância (`0.16 * d`).
- Modelos do Poly Haven vêm em escala real e grande: falésias têm 40–90 m e campos de rocha 20–60 m — usar escala ~1 e longe; pinheiros `fir_sapling*` têm copa de 5 m × escala: tirar árvores de perto da câmera (`|x| < 16 && z < 18`), senão galhos tapam a cena.
- UAL1 e UAL2 têm o mesmo esqueleto com nomes de ossos diferentes (`DEF-hips` × `pelvis`); clipes da UAL2 só animam a cena da UAL2. Limitar o deslocamento do quadril (algumas animações andam sozinhas).
- Cavalos/ovelhas: `Horse.fbx`/`Sheep.fbx` (Quaternius Farm Animals, CC0) renderizados em 3D com a mesma câmera da cena, `MeshToonMaterial` + contorno de tinta 2D; cavaleiro sentado com `Driving_Loop`.
- Wikimedia bloqueia downloads de áudio (429) neste IP; usar incompetech.com direto. Hosts liberados no ambiente: incompetech.com, opengameart.org, quaternius.com, huggingface.co.
- Cabeça do boneco: `bodyFront(..., { soCabeca: true })` desenha só a cabeça (rosto, elmo, barba) para colar no corpo animado.

### Capa realista (`src/capa3d.ts` + `node capa3d.mjs saida.jpg [variante]`)
Three.js com HDRI de pôr do sol, falésias/rochas fotogramétricas, frota, aldeia pegando fogo, guerreiros = manequim da UAL posado (`Sword_Attack` no herói) com elmo, cota de malha, manto, escudo e machado; brasas (sprites aditivos), raios de luz, `UnrealBloomPass`, contraluz e sombras longas; acabamento 2D (céu multiplicado em vermelho, vinheta, grão). Areia **fosca** (senão o sol reflete e estoura). Texto: DejaVu Serif Bold, degradê dourado, contorno escuro e brilho de fogo (PIL). Sem gerador de imagem por IA aqui: realismo vem de render 3D com silhuetas.

## Vídeo pronto: "The Dancing Plague of 1518" (9 min 29 s) — `projeto/danca10/`
- `roteiro_en.txt` (1.600 palavras, gancho com perguntas nos 30 s iniciais), `youtube.md` (título, descrição, 14 capítulos, fontes, tags).
- Fatos conferidos (fonte: John Waller). Corrigido: a torre de Estrasburgo era "uma das mais altas", não "a mais alta" (Lincoln era mais alta até 1548).
- Saída: `The_Dancing_Plague_of_1518_10min.mp4` (490 MB) e `..._envio.mp4` (110 MB, 2 passadas 1400k). Vídeos não vão para o git.

### Como o pipeline funciona (danca10)
1. **Voz**: `voz_kokoro/baixar_modelo.sh` e depois `python3 voz_kokoro/kokoro_voz.py roteiro_en.txt som/voz_bruta.wav bm_george 0.86`.
2. **Tempos das palavras**: `python3 voz_kokoro/tempos.py som/voz16.wav roteiro_en.txt som/palavras.json en` (faster-whisper; `HF_HUB_DISABLE_XET=1`).
3. **Planos**: `src/planos.ts`, um `P_(frase, cenário, x, z, enquadramento, movimento, ação, opções)` por frase/grupo.
   Enquadramentos: geral, medio, close, rosto, alto, baixo, pes, multi. Movimentos: in, out, esq, dir, sobe, desce, fixo.
   Golpe de câmera na palavra `k`. `src/filme.ts` = `cat cabeca.ts elenco(danca1518) spr(danca1518) corpo.ts planos.ts fim.ts` (veja o histórico do git).
4. **Placas 3D** (passo 1): `node placas.mjs 0 200`, que grava `cena/placas/NNN_b.jpg` (fundo) e `NNN_f.png` (frente). **UM processo só**:
   2–3 navegadores 3D juntos estouram a memória (15 GB). ~7 s por placa.
   A placa é fotografada do ponto mais aberto do movimento (`in` no início, `out` no fim) e leva em conta o `shift`, senão aparecem bordas pretas.
5. **Vídeo** (passo 2, só 2D, leve): `node render.mjs cena out/v/a.mp4 --largura 1920 --altura 1080 --pagina video.html --de 0 --ate 285` (2 processos em paralelo ok).
   `render.mjs` espera as imagens carregarem (`window.__seek`).
6. **Som**: `python3 som/som.py` (música medieval por seção, efeitos por plano, ducking da voz) → `som/mix.wav`; juntar com ffmpeg + `loudnorm=I=-14:TP=-1.5:LRA=7`.

### Recursos 3D (CC0, NÃO estão no git; baixar de novo)
- **Medieval Village MegaKit** (Quaternius): `git clone https://github.com/J-Ponzo/gltf-medieval-village-megakit`, copiar `glTF/*` para `cena/assets/mvk/`.
  Paredes 2 m × 3,12 m, frente em +z; telhado `Roof_RoundTiles_{largura}x{fundo}` + `Roof_Front_Brick{largura}`. Construtor de casas em `src/sets3d.ts`.
- **Poly Haven** (espelho no GitHub `zuujis-cc0`): HDRIs `polyhaven-hdris-pure-skies/main/<nome>/<nome>_2k.hdr` → `cena/assets/hdr/<nome>.hdr`
  (kloofendal_48d_partly_cloudy, qwantani_dusk_2, kloofendal_overcast, qwantani_night, qwantani_late_afternoon `_puresky`);
  plantas `polyhaven-models-nature/main/<m>/1k/...` → `cena/assets/ph/` (fir_sapling, fir_sapling_medium, boulder_01, dead_tree_trunk, fern_02).
- Cenários prontos em `sets3d.ts`: rua, praca (+palco), catedral, cidade, campo, estrada, rio (ponte), conselho, casa, capela, medicos (+ variantes :noite :tarde :nublado :quente).
- **Universal Animation Library** (manequim com captura de movimento, testado e descartado): `J-Ponzo/gltf-universal-animation-library`.

## Vídeo pronto: "Baldwin IV — The Leper King" (14 min 46 s) — `projeto/baldwin/`
- Roteiro do dono (Montgisard 1177), 277 planos, 16 falas curtas (`som/falas.py`: vozes Kokoro por personagem, Baldwin com eco abafado da máscara).
- Baldwin com **máscara de prata** (`Tracos.mascara` em `medieval2d/src/toon.ts`). A máscara vem do filme *Kingdom of Heaven*; as fontes medievais não citam (está em `youtube.md`).
- Cenários do Levante em `src/levante.ts` (substitui `sets3d.ts`): Jerusalém, Ascalon, Gaza, Cairo, Montgisard, deserto, acampamento, interiores. `S()` dá um id único por plano; `Sc.fig()` faz figurantes únicos.
- Animações: `ehLoop()`. Um golpe só toca uma vez e depois volta para a pose de repouso (acabou o "abaixa e sobe"). Andar só com `anda:true`, e a velocidade do passo é medida (sem "andar parado"). Clipes novos: UAL2 (opengameart) e Horse/Sheep (Farm Animals, opengameart). O itch.io é bloqueado aqui.
- Oclusão 2.5D: um móvel 3D perto do boneco vai para a camada da frente e o esconde. Mesas e tronos perto do boneco = sprite 2D.
- Render: placas em 2 processos (com 3 navegadores a memória estoura e as placas saem brancas; apague as `_b.jpg` < 40 KB e refaça). Vídeo em 60 fps com 3 processos ≈ 75 min.
- Saída: `out/Baldwin_IV_The_Leper_King.mp4` (1,4 GB) e `out/Baldwin_IV_envio.mp4` (2 passadas, 950k, ~115 MB).

## Vídeo 4: "The Cadaver Synod" (Roma, 897; ~30 min) — `projeto/sinodo/` (branch `ccr-257545c9-hkyeuv`, tem tudo dos anteriores)
- Roteiro do dono (3.800 palavras → 29 min de narração, George 0.86). 398 planos, 15 falas (Estêvão VI com eco de basílica, o diácono "defensor", Bóris, Ageltrude, coveiro, multidão, monge, João IX).
- Recursos: `./baixar_recursos.sh` baixa tudo de novo (Poly Haven pelo espelho zuujis-cc0 lendo o `MANIFEST.tsv` de cada repo, 36 céus, MegaKit, UAL1 `.glb` e UAL2 = `UAL2_Standard.glb` da pasta Unreal-Godot do zip — o primeiro .glb do zip é o manequim sem animações).
  Repos do espelho que existem: polyhaven-models-{nature,nature-2..5,furniture,architecture,lighting,weapons}, polyhaven-hdris-pure-skies.
- Cenários em `src/roma.ts`: basílica de Latrão (colunatas com arcos redondos, abside de mosaico dourado — meia-esfera com phiStart = π para ficar do lado de dentro), São Pedro antiga (baldaquino), palácio com afrescos, quarto, cripta, prisão, salão de Spoleto, salão de Plisca, cela, scriptorium, capela; Roma panorâmica (Coliseu em ruína, campanários, Tibre), ruínas do Fórum, rua noturna, Tibre, cemitério, cova aberta, praça de Latrão, muralha Aureliana, Spoleto no morro, Alpes com neve, acampamento franco, campanha romana, via romana, Plisca, Porto.
- `pine_tree_01`/`fir_tree_01` do Poly Haven levam 7 min por placa: usar `abeto()` feito por código. Móvel 3D perto do boneco esconde o boneco (cama do quarto virou sprite `SPR.cama`).
- Elenco: papas com casula de cor própria (Formoso, Estêvão VI, Nicolau I, João VIII, Marino, Estêvão V, Bonifácio VI, Teodoro II, João IX, Sérgio III); Formoso em 4 fases (bispo, exílio, papa, cadáver). Rosto de cadáver = `Tracos.morto` em `medieval2d/src/toon.ts` (órbitas fundas, boca seca).
- Armas novas em `mocap.ts`: pá, lanterna, báculo, corrente; bandeiras papal, Spoleto, franca, búlgara. Clipes UAL2 úteis: `Idle_Lantern_Loop`, `TreeChopping_Loop` (cavar), `Push_Loop`, `Walk_Carry_Loop`, `Spell_Simple_Shoot` (apontar/acusar), `Spell_Simple_Idle_Loop` (bênção).
- Mapa novo (`src/mapa.ts`): velino escuro, costa em tinta dourada, montanhas a pena, rotas em tinta vermelha que escorre, cidades como selos de cera com chama, mancha de sangue que se espalha.
- Efeitos macabros (`corpo.ts`): moscas, sangue, poeira no feixe de luz, relâmpago, pulso vermelho, desabamento com nuvem de poeira (a Latrão desabou em 897), sombra na parede, luz de vela tremendo, reflexos de água.
- Gradação mais escura que os vídeos anteriores (pedido "macabro"): noites multiplicadas por azul 0.62, nublado/tempestade acinzentados, vinheta 0.95. Os efeitos sonoros ficam bem abaixo da voz (ducking 0.62).
- Plano "alto" com câmera reta não mostra quem está no chão: para o tribunal visto de cima usar "multi" (d 13, cy 3.6).
- Thumbnail: plano extra no fim de `planos.ts` com `at: DUR + 4` (fora do vídeo), fotografado em 2560×1440 com `--escala`.
- Ritmo: placas ~15 s cada (a Latrão é pesada), 2 processos ≈ 2 h para 398 placas.

## Outros projetos desta sessão
- `projeto/medieval2d/`: motor 2D com chapéus medievais (crown, hood, nasal) e objetos de mão (coxa, taça, chifre, saco, tambor, flauta, frasco, sapato, vela). É o motor dos bonecos.
- `projeto/danca1518/`: versão de 3 min do mesmo tema, 100% 2D.
- `projeto/medieval3d/`: testes "The Poison Taster" (bonecos 3D simples e manequim com captura de movimento), descartados.
- `projeto/provador/`: primeiro teste em português, descartado.

## Lições (gerais)
- Cenários repetidos incomodam o dono: variar lugar, ângulo e luz em todo plano. Interiores lisos parecem genéricos (usar pedra, estandartes, lareira).
- A expressão "feliz" de olho branco ficava estranha; nos bonecos 2D, usar fear/shock/shout para drama.
- Arquivo de vídeo > ~120 MB não chega pelo envio de arquivos: comprimir (2 passadas, 1400k) antes de mandar.
- `SendUserFile` é o caminho para entregar ao dono (ele usa o celular).
