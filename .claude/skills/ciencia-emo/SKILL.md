---
name: ciencia-emo
description: Faz shorts verticais 9:16 de ~1 min de "ciência engraçada" (mitos e curiosidades) no estilo APROVADO pelo usuário — low poly estilo PS2 com clima nostálgico DREAMCORE (noite roxa, sol gigante com rosto, caminho azul brilhando, cogumelos, gnomo, monstro no trono), protagonista EMO esquisito (Kevin), narração Fish Audio (NUNCA mais ElevenLabs) com efeitos (rádio, abafado) e partes CANTADAS com autotune WORLD + efeito CORAL, memes e humor de peido/cocô. Use quando o usuário disser "ciência emo", "usa a ciência emo", "faz um vídeo igual ao do chiclete dreamcore", ou continuar a série.
---

# Ciência Emo — curiosidades científicas num sonho dreamcore com o Kevin emo

Vídeo modelo APROVADO ("gostei muito, muito mesmo"): **`projeto/chiclete/`**, versão dreamcore
(`engoli_chiclete_dream.mp4`, 60 s): "Engoli um chiclete — fica 7 anos na barriga?". Tudo que fez esse vídeo
está lá; para um vídeo novo, **copie a pasta** (`cp -r projeto/chiclete projeto/<tema>`) e troque roteiro, falas,
melodias, planos e objetos. Não reescreva o motor do zero.

## REGRAS DE SÉRIE (pedido do usuário, vídeo do cocô v2)
- **Só o DOUTOR emo de jaleco se repete.** Cada vídeo tem **cenário completamente diferente** e **protagonista
  novo e esquisito** (outro nome; ex.: Jurandir em `projeto/coco/src/jurandir.js` — careca queimado, vesgo,
  dentuço, narigão com meleca). Não reusar o mundo dreamcore roxo nem o Kevin.
- Sala do doutor: consultório branco (`projeto/coco/src/salas.js` → `criaConsultorio`), igual à foto de perfil.
- **Dinâmico:** plano novo a cada ~1–2 s, "soco" de zoom no começo de cada plano, borrão de movimento +
  whoosh nos cortes (`T.cortes` vem do mix.py), cartões de nome deslizando, contadores, carimbos.
- **Bicho/objeto principal sempre INTEIRO na tela:** usar `verTodo()` (calcula a distância pelo campo de
  visão HORIZONTAL da tela em pé; com fov 40 a largura visível é pequena).
- Sempre gerar folhas de quadros e conferir antes do render final.
- **Bonecos REDONDOS** (pedido do usuário, ref. estilo PS2): `padraoLiso(true)` (ps1b/motor.js) no topo do filme,
  antes de criar qualquer coisa → sombreado liso + mais segmentos nos bonecos.
- **Muita vida:** boca com 5 posições (`fechada/meia/aberta/grito/o`, `boca3`), piscadas, `gestoFala()` troca
  de gesto a cada ~0,9 s com cabeça acompanhando as sílabas, bichos com `userData.anima` (andar, farejar),
  figurantes no fundo (cangurus, pássaros, rolo de capim), capim balançando, som ambiente (vento, passarinhos, moscas).
- Quem está falando fica **no centro do quadro** com a boca visível (nada de plano que mostre só a lousa).
- "É o quê?!": voz FININHA (asetrate ×1.45) + apitinho + trovão BAIXO (ganho ~0.38).

**GANCHO (regra do usuário):** o vídeo COMEÇA com uma pergunta esquisita e engraçada, já CANTADA em coral
pelo apresentador, com a pergunta escrita grande na tela (ex.: "Você já cagou... quadrado?"). Vale piada de
palavra: dizer em inglês, sério ("Anus."), e depois traduzir cantando em coral ("ÂNUUUS!").
Exemplo pronto com o formato novo: `projeto/coco/` (falas.json, tts.py, canto.py, mix.py, src/filme_coco.js,
src/props.js). Para um vídeo novo, prefira copiar `projeto/coco`.
A fórmula antiga abaixo (vídeo do chiclete) continua valendo para o miolo:
1. **Abertura (0–10 s):** câmera desce do céu roxo até o Kevin sentado num cogumelo; narrador apresenta
   ("Esse é o Kevin. Ele é emo, não dorme há três dias... e jura que o sol tá olhando pra ele."); título pixel
   KEVIN + "(emo)"; o sol gigante abre os olhos.
2. **Notícia no rádio** (efeito rádio AM): apresenta o mito. Meme "É O QUÊ?!" com zoom e pancada grave.
3. **Lembrança abafada** (passa-baixa + eco, onda de sonho na imagem) → **PARTE CANTADA 1 em coral** (quem
   espalha o mito: ex. a mãe gigante no céu, em sépia, com balão de pensamento) → "tun tun tuuun" + zooms.
4. **Desmentindo:** arranhão de disco, imagem fica cinza, carimbo MITO; explicação científica curta e certa,
   mostrada dentro do corpo / no mundo do sonho (estômago roxo com ácido ciano, objeto com olhos esbugalhados,
   amiguinho: o feijão). Fala fofa do narrador ("até fez amizade com um feijão").
5. **Comédia física:** "2 DIAS DEPOIS" com céu de galáxia; grilos; PRRT (pum); o gnomo diz uma fala de meme
   e desmaia; Kevin corre pelo caminho brilhante; **PARTE CANTADA 2 em coral** no clímax (trono-privada,
   suor, tremor, nuvens verdes, descarga, PLIM).
6. **Moral + piada final:** alívio; **PARTE CANTADA 3 em coral** com a piada ("Só não engole a caixa
   inteira!"); bola gigante, POW, trombone triste; frase final absurda do narrador ("nunca confie num sol que
   sorri") enquanto a câmera sobe até o sol sorrindo.
Regras: fatos verdadeiros; nada repetitivo; humor de peido/cocô e reações de meme; frases curtas.

## Personagens (REGRA DO USUÁRIO — não misturar!)
1. **APRESENTADOR = o cientista/doutor emo de jaleco branco** (`criaEmo({ jaleco: true })` em `src/emo.js`):
   rosto e cabelo emo (franja no olho, mecha roxa, delineado borrado, olheira, piercings), jaleco branco
   aberto com camiseta de caveira, estetoscópio, crachá, SEM munhequeira vermelha. É ELE QUE CONTA A
   HISTÓRIA (narrador). Aparece **só em alguns trechos**, de **outro lugar**: o **laboratório emo**
   (`src/lab.js`, `criaLab()/quadroLab()`: azulejo iluminado de roxo, letreiro neon "CIÊNCIA EMO",
   frascos borbulhando, cérebro no pote, caveira, velas, pôster de coração partido, quadro-negro com o
   desenho do assunto, lâmpada piscando). Nunca aparece do lado do protagonista. Boca segue a voz
   (`apresenta(t, s, gesto)` em `filme_dream.js`: gestos "fala", "aponta", "quadro", "masca").
   Trechos dele no vídeo modelo: "Esse é o Kevin." (aponta), "Calma. Isso é mentira." (+ carimbo MITO),
   fim da explicação (aponta pro quadro), "Ou seja: pode mascar tranquilo.", a moral final.
2. **PROTAGONISTA = outro personagem, FEIO, ENGRAÇADO e ESQUISITO** que vive a história (no modelo: Kevin,
   `src/kevin.js`, `criaKevin()`): pele amarelada oleosa, cheio de espinhas, meleca verde 3D pendurada
   no nariz (`userData.meleca(comp)`, escorre e ele funga), monocelha, orelhas de abano, aparelho nos
   dentes, cabelo seboso espetado de pontas verdes, camiseta de caveira, munhequeiras. Ele NÃO narra.
   Para histórias novas pode inventar outro protagonista feio/engraçado, sempre esquisito.
Canal: **Ciência Emo** — foto de perfil (apresentador no consultório branco) e capa em
`projeto/chiclete/canal/`, feitas por `src/fotos.js` + `cena_fotos/` (`#perfil` 1080×1080, `#capa` 1920×1080).
Base de corpo, poses e boca: `projeto/ps1b/src/boneco.js`. Motor low poly: `projeto/ps1b/src/motor.js`.

## Mundo dreamcore (`src/sonho.js`, `criaSonho()` / `quadroSonho()`)
Céu nebulosa roxa com raios (ou galáxia espiral), névoa FogExp2(0x160a3a, 0.013), caminho de cáusticas
Voronoi ciano animado, pedras laranja e flores azuis brilhando, cogumelos pintados, casas tortas com
janelas acesas, árvores escuras, pedras flutuando (y0 + sin, nunca acumular), espinhos de bala de milho,
**sol gigante com rosto** (`esferaRosto`, UV plano, MeshBasic, fog:false; rostos dorme/olha/sorri), gnomo,
trono-privada com monstro azul e velas, cabeça gigante da "mãe" no céu (MeshBasic, sem luz forte).
Estômago: `src/estomago.js` com `criaEstomago({dream:true})`.
Pós-processamento `src/pos_dream.js`: bloom 0.6 / limiar 0.72, aberração cromática 5, saturação 1.35,
barril, onda de sonho, chiado/scanline. Planos e textos: `src/filme_dream.js` (~29 planos ligados aos tempos T).

### Lições de luz (erros já corrigidos — não repetir)
- Rosto em esfera com UV esférico estica → usar `esferaRosto` (UV plano).
- PointLight forte (900) em rosto gigante estoura tudo de branco → cabeça gigante em MeshBasic, sem luz.
- Estômago estourado rosa/branco → lanterna ~2.2, exposição 0.75, bloom 0.3.
- Objeto pequeno (rádio) dentro do chapéu do cogumelo → conferir altura/câmera nos quadros de teste.
- Personagem pequeno no quadro → câmera mais perto; sempre fazer folha de quadros antes do render.

## Vozes (ATUAL — projeto/coco/tts.py, só Fish Audio)
- **REGRA ABSOLUTA: não gastar NENHUM crédito do ElevenLabs** (nem TTS nem STT).
- Fish: POST `https://api.fish.audio/v1/tts`, headers `Authorization: Bearer x`, `model: s2.1-pro-free`.
  Narrador/apresentador PT `df1fa6d2ae194b3ebcbae60df48fde35`; inglês sério `ab0a257bb27f46a0aa3ed176d8fc0230`;
  Kevin (adolescente) `e17ceb745a0c463a953ad4cf37a3c9d4`. Narração acelerada com atempo 1.22 no mix.
- Fish não dá tempo de cada letra: `canto.py` acha as sílabas por vales de energia (picos ≥110 ms), distribui
  as notas proporcionalmente, descarta pedaços finais fracos/curtos (respiração) para esticar a sílaba certa e
  limita a aperiodicidade dos frames esticados. Notas C3–A3 (voz ~110 Hz). Usuário aprovou (teste D).
- Sem STT disponível (whisper bloqueado): avisar o usuário que as falas não foram conferidas por máquina.

## Vozes (ANTIGO — vídeo do chiclete)
- **Narrador:** ElevenLabs `eleven_v3`, voz Charlie `IKne3meq5aSn9XLyUdCD`, `language_code: pt`,
  `mp3_44100_128`, endpoint **`/with-timestamps`** (precisa do tempo de cada letra para o canto).
  `tts.py <ids>` gera `voz/<id>.mp3` + `voz/<id>.json`. Chave: o proxy injeta; usar `xi-api-key: x`.
  Tags v3 no texto ajudam ("[excited]"). Conferir cada fala com o Scribe STT; se ouvir errado
  (ex.: "ele sai" → "Elisa"), mudar o texto ("Ele... sai no banheiro!") e regerar.
- **Falas de meme (outras vozes):** Fish Audio (`tts_meme.py`), header `model: s2.1-pro-free`,
  `Authorization: Bearer x`; vozes "alex jovem" `4b02d057165c4798b0ceba194b765e90` ("É o quê?!") e
  "De cria de 15 anos" `c74381a8036d42ef99d61279c3bf220c` ("Eita, que fedô!").
- Nunca clonar voz de canal de referência nem imitar pessoa real; não copiar áudio de meme real
  (todos os efeitos são sintetizados por código).
- Créditos ElevenLabs são limitados (~10 mil caracteres/mês): gerar só as falas novas.

## Efeitos na voz (`voz_efeitos.py`, campo `tipo` em `falas.json`)
- `radio`: faixa 450–3000 Hz, saturação, chiado, estalos, 60 Hz, estática de sintonizar no começo.
- `abafado`: passa-baixa 750 Hz + eco.
- **EFEITO DE CANTO PADRÃO (aprovado pelo Thiago, "usar sempre"):** o de `projeto/unico_normal/canto.py` (fala `s2`, 33–39 s
  do vídeo). Copiar esse arquivo e trocar só `MELODIA` e `SILABAS`. O que faz soar cantado:
  1. Fala do Fish grátis, voz `PT`, velocidade 0,85, e sem acelerar na mixagem.
  2. UMA nota por sílaba, com os tempos marcados à mão no espectrograma (nunca a divisão automática `--mostra`, que corta demais).
  3. Notas da escala da música do vídeo; em mi menor: mi3–si3.
  4. `coral_menor`: principal + terça + quinta + oitava abaixo, com a terça DENTRO do tom (o `coral` antigo usa sempre terça
     maior e desafina com música menor; para outro tom, ajustar a lista de notas que pedem terça maior).
  5. Sílaba tônica final esticada ~1,1 s; a frase começa em cima da batida (`cur = ceil(cur / BT_) * BT_` no mix.py).
  Não abrir todo vídeo com pergunta cantada: ele achou os vídeos repetitivos. Usar o canto como refrão no meio ou no clímax.
- `cantado` + `"efeito": "coral"`: **autotune WORLD aprovado** (pyworld harvest/cheaptrick/d4c): cada
  pedaço do texto vira uma nota fixa (dict `MELODIA`, pedaços que juntos formam o texto exato) e a vogal
  marcada com `(nota, segundos, nota_final)` é esticada repetindo os frames do meio. Depois
  `efeitos_canto.aplica_efeito("coral", ...)`: voz + terça (+4 st, ×1.004, 12 ms, 0.55) + quinta
  (+7 st, ×0.996, 20 ms, 0.55) + oitava abaixo (−12 st, 0.35), reverb.
  Notas em Dó maior (G3 A3 B3 C4 D4 E4), combinando com a trilha. Se a palavra cantada ficar
  irreconhecível ("Só não" → "Senão"), trocar as notas e conferir com STT.
- Outros efeitos prontos em `efeitos_canto.py` (robo, vibrato, esquilo, monstro, sirene, bebado,
  iodelei, vocoder) — o usuário ESCOLHEU o coral; usar coral nas 3 partes cantadas salvo pedido.
- `normal`: sem efeito (narrador).

## Batidinha nas partes cantadas
`mix_dream.py` põe uma batida lo-fi boom-bap (92 BPM: bumbo, caixa, chimbal, baixo C-A-F-G) por baixo
de cada parte cantada (f3, f7, f9), entrando 0,35 s antes e **parando exatamente quando a frase acaba**
(com uma batida final), nada tocando depois.

## Efeito ROCK (testado, NÃO usar no vídeo)
Existe em `efeitos_canto.py` (`rock`, `rock_grito`, `rock80`) e `rock_demo.py`, mas o usuário disse que o
som do vídeo "já tá ótimo": **coral + batidinha**, sem guitarra. O efeito principal é sempre o CORAL.

## Créditos
O usuário pediu para NÃO gastar créditos do ElevenLabs: reaproveitar as vozes já geradas em `voz/`;
falas novas curtas só pelo Fish Audio, e só se precisar.

## Música e sons
- Trilha original dreamcore: `python3 musica_dream.py trilha_dream.wav 66` — 62 BPM, pad desafinado com
  fita gasta, acordes Fmaj7–Em7–Am7–Cmaj7, "coral" de vogal com vibrato e glides, caixinha de música,
  reverb longo, **sem bateria**.
- `mix_dream.py`: monta a linha do tempo em sequência (`fala(id, gap)` e `fx(nome, sinal, t)`), efeitos
  feitos por código (boom de meme, arranhão de disco, dun-dun-duuun, grilos, puns, apito, porta, descarga,
  plim, trombone triste, "enche"/POW), abaixa a música sob a voz, gera `audio_dream.wav` e
  `cena_dream/dados.js` (ENV da boca + tempos T usados pelos planos). Ajustar o filme pelos T, não o contrário.

## Passo a passo
```bash
cd projeto/<tema>
# deps (uma vez, no scratchpad): npm i three@0.187 esbuild ; pip install pyworld numpy
python3 tts.py n1 f1 f2 ...            # falas (narrador)   | python3 tts_meme.py  (memes Fish)
python3 voz_efeitos.py                 # voz/<id>_fx.wav (rádio/abafado/coral)
python3 musica_dream.py trilha_dream.wav 66
python3 mix_dream.py                   # audio_dream.wav + cena_dream/dados.js (duração ~60 s)
NODE_DEPS=<scratch>/node_modules ENTRADA=src/filme_dream.js SAIDA=cena_dream/app.js node build.mjs
CENA=cena_dream node render.mjs <scratch>/fotos --fotos 2,6,10,12,21,29,38,43,50,58   # CONFERIR quadros
# render final em 3 partes paralelas (~9 min para 60 s), depois junta com o áudio:
CENA=cena_dream node render.mjs d1.mp4 --de 0 --ate 20 & ... --de 20 --ate 40 & ... --de 40 --ate 61 & wait
ffmpeg -f concat -safe 0 -i lista.txt -i audio_dream.wav -map 0:v -map 1:a -c:v libx264 -crf 20 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-1 -t <dur> -movflags +faststart saida.mp4
```
Render: Playwright Chromium + swiftshader, 1080×1920, 30 fps, `window.__seek(t)`. Sempre montar uma folha
de quadros (hstack) e olhar antes do render final; depois do final, olhar de novo alguns quadros.
Entregar com SendUserFile e explicar em português: personagem, elementos dreamcore, partes em coral, memes.
MP4/WAV não vão pro git (são pesados); o código, falas e vozes mp3 sim.

## Regras da versão 4 (vídeo do cocô v4 — pedido do usuário depois do v3)
Referência pronta: `projeto/coco` (`src/filme_coco.js`, `src/sonho.js`, `src/anima.js`, `musica_nost.py`, `mix.py`).
- **O DOUTOR NUNCA MUDA**: sempre `criaEmo({ jaleco: true })` sem mexer na aparência (franja emo com mecha roxa,
  delineador, boca roxa com piercing, pescoço longo, jaleco branco, camiseta de caveira, estetoscópio, crachá
  "DR. EMO"). Pode reconstruir o movimento, nunca o visual.
- **Animações prontas**: `src/anima.js` carrega GLBs de exemplo do three.js (baixados de raw.githubusercontent.com,
  pasta `cena/anim/`: RobotExpressive CC0 + Xbot/Michelle) e transfere o movimento pros nossos bonecos por
  DIREÇÃO dos ossos (braços/pernas) + rotação de quadril/coluna/cabeça. Clipes: Dance, Death, Idle, Jump, No,
  Punch, Running, Sitting, Standing, ThumbsUp, Walking, WalkJump, Wave, Yes, agree, headShake, idle, run,
  sad_pose, sneak_pose, walk, SambaDance. Uso: `aplicaPose(bon, poseSeq([[clipe, t0, {desde, vel, segure}]...], t), extra)`.
  O giro do corpo é travado (±0,35 rad) pra quem dança ficar de FRENTE; a cabeça é limitada a 0,45 rad.
  Pro doutor cantar use **SambaDance** (Dance do robô deixa os braços em T). Toques à mão por cima (comer, olhar pra baixo).
- **Mais DREAMCORE / psicodélico / estranho**: o cenário dos bichos e do protagonista vira mundo de sonho
  (areia rosa-lilás, céu de fim de tarde eterno com estrelas, lua com anel, olho gigante que segue a câmera,
  portas soltas com luz, cubos/objetos flutuando, caminho xadrez, piscininha de azulejo, TV de tubo chiando,
  colunas gregas, arco-íris). Banheiro = "poolroom" de azulejo infinito. Intestino psicodélico (dream:true).
- **Sala do doutor emo + medicina**: paredes roxo-escuras, piso xadrez, neon "CIÊNCIA EMO", cruz de farmácia
  rachada em neon rosa, esqueleto com franja emo, maca de lençol preto + travesseiro de caveira, soro roxo,
  monitor cardíaco com batimento rosa, raio-x, pôster de coração partido, rosas pretas no vidro, velas, luzinhas.
- **Mais low poly + nostálgico, mas nítido**: 3D renderizado em 540×960 e ampliado pixelado
  (`#gl{image-rendering:pixelated}`), posterização (22 níveis), linhas de VHS, fita ondulando, carimbo
  "PLAY ▶ / SP 0:xx / DEZ. 19 1998". Texto 2D continua em 1080×1920 nítido. Variação de cor psicodélica
  (`psico`) SÓ oscilando, nunca acumulando com o tempo (senão a pele fica verde).
- **Música nostálgica que "passa um sentimento"**: `musica_nost.py` (pad de fita desafinado, coral de vogal,
  caixinha de música, Ebmaj7–Dm7–Cm9–Bbmaj7, sem bateria). A batidinha continua só sob as partes cantadas.
- **Palavreado escrachado** (bosta, cagão, otário, "tô cagando sangue", bactérias peidando) pra fazer rir.
- **40–60 s**, engraçado do início ao fim; os **10 primeiros segundos** são os mais importantes: objeto
  absurdo caindo do céu + pergunta cantada em coral + doutor dançando + bicho + "É o quê?!" antes de 10 s.
- **Sem vazamento entre planos**: onomatopeias só aparecem dentro do plano em que começaram (`PLANO`), e o
  apresentador fica sempre centralizado de frente (bug do "segundo 53" do v3).
