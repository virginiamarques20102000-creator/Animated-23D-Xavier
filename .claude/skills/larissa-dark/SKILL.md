---
name: larissa-dark
description: Faz vídeos verticais de terror em cartoon 2D sombrio (dark cartoon, contorno preto grosso, cor viva, luz e reflexo) com personagem movido por captura de movimento real e integrado à cena, narração adulta com entonação, trilha de suspense e cortes de trailer. É o padrão APROVADO pelo usuário no vídeo "A Última Porta (Loira do Banheiro)". Use quando pedirem "usa a Larissa dark", "faz no estilo da Larissa dark", "igual ao vídeo da Loira do Banheiro", um novo vídeo de terror ou lenda urbana para TikTok/Shorts/Reels, ou para corrigir andar travado, boneco com cara de montagem, mão ou braço bugado nesse estilo.
---

# Larissa dark — terror 2D com movimento de gente de verdade

Aprovado em 26/12/2026 ("Essa animação ficou top"). O vídeo inteiro está no `kit/`: motor, elenco, 19 movimentos
reais, texturas, efeitos, narração e testes. **Parta dele; não reescreva o motor.**

## O que o usuário exige
- Responder em português. Fazer poucas perguntas, gastar pouco crédito, **sem subagentes**.
- **Um arquivo só** por vídeo. 9:16, 60 fps, 1440x2560, menos de 100 MB. Pronto em cerca de 1 hora.
- Cartoon 2D sombrio: contorno preto grosso, cor chapada, sombra recortada. **Nada de 3D, 2.5D, visual infantil ou
  IA de vídeo** (já recusados). Personagens originais, com o mesmo rosto em todas as cenas.
- Roteiro humanizado: frases de quem viveu aquilo, sem gíria e sem mania de IA. Os 10 primeiros segundos são decisivos.
- Voz adulta e grossa, com entonação. Quando o personagem fala sozinho, a voz muda: mais baixa, trêmula de medo.
- Monstro macabro, demoníaco. Pouco sangue. Todos os personagens adultos; nada de conteúdo sexual.
- **Demônio tem de parecer do inferno**: "fofo" foi recusado (chapéu de festa, cera amarela). Use `inferno.demo`: chifres,
  couro queimado com brasa nas rachaduras, presas tortas, garras, asas rasgadas, fogo nas costelas, olho de bode.
- **Braço e perna de gente**: nem tubo redondo, nem bloco quadrado. `corpo.anat` faz ombro, cotovelo, antebraço, pulso,
  joelho e panturrilha; confira com `corpos.py` e nos closes com o braço bem dobrado.
- **Trocar de lugar o tempo todo**: ele não quer vídeo estático. Ilustre cada frase num ambiente diferente (`casa.py` tem três
  quartos, corredor, cozinha de dia e de noite, fazenda, estrada, rua com chuva, frente da casa e festa), corte a cada ~2 s.
- Personagem sempre se mexendo; câmera e cortes de trailer; corte nos olhos na hora certa; reflexo no olho e na roupa.
- Sem texto na tela. Efeitos sonoros sem exagero. Passo só quando alguém anda, junto com o pé.

## Começar
```bash
bash .claude/skills/larissa-dark/kit/montar.sh <pasta-nova>   # ~25 s; ambiente Python + músicas
cd <pasta-nova>; v/bin/python k29/filme.py c z0 c1:.5 a4:.6    # duas cenas em k29/z0.jpg
```
Rode tudo a partir da pasta montada. O exemplo sai quase idêntico ao vídeo aprovado (som igual byte a byte).
Para um vídeo novo, monte outra pasta e troque roteiro (`fala.py`), cenas (`filme.py`) e som (`som.py`).

| Arquivo em `k29/` | Papel |
|---|---|
| `corpo.py` | **o segredo do movimento**: `Ator`, pés presos, sombra, reflexo, mãos que alcançam, `une` sem furos, `pisadas` |
| `bvh.py` | converte captura `.bvh` em `.npz` |
| `motor.py` | luz, sombra, neblina, foco, reflexo do piso, câmera, cortes (`revela`, `fim`) |
| `elenco.py`, `seres.py`, `bichos.py` | rostos (`cabecaG`, `EST`), pessoas, a Loira, o monstro |
| `inferno.py`, `festa.py` | demônio do inferno (`demo`, `garraD`, `bracoD`); cozinha com bolo, vela, quintal e fumaça |
| `casa.py` | os lugares do vídeo "Não Responde" |
| `parado.py` | mede quais cenas parecem foto (quadros prontos): refaça as que ficarem abaixo de ~8 com `voa()` |
| `corpos.py`, `grande.py`, `tira.sh` | folha de corpos; cenas ampliadas; quadros prontos lado a lado |
| `filme.py` | cenas presas às palavras da narração: `w('n0',5)` é a hora da 6ª palavra da fala n0 |
| `fala.py`, `som.py`, `tex.py` | vozes e tempos das palavras; mixagem; texturas |

## Como o personagem deixa de parecer montagem
Isto resolveu a reclamação "parece uma edição por cima, o andar está horrível":
1. **Movimento gravado, nunca inventado.** `corpo.Ator(q, arquivo, quadro_inicial, n, x, z)` e `.pose(t)`. Balançar
   juntas com seno foi recusado várias vezes.
2. **Velocidade real** (`vel` entre .85 e 1.1). A 0.8 no andar aprovado já parecia câmera lenta.
3. **Pés no piso e tamanho certo**: o movimento anda em milímetros no mundo e a câmera da cena projeta. Não deslize o
   boneco por conta própria.
4. **Sombra das lâmpadas + contato no pé + reflexo que nasce do pé**: `at.cena(cabeca, Ls=[((x,-2780,z),força)…])`.
5. **A luz do lugar pinta o corpo**: esverdeado em cima, escuro perto do piso, contraluz na borda.
6. **Mãos tocam as coisas**: `at.alcanca(lado, ponto_do_mundo)`; em volta da cabeça, alvos em relação a ela.
7. **Closes também usam o corpo real**: `vig()` com `fixa` (segura o rosto no quadro) e `achata(.35)` (o braço que vem
   para a câmera não estica).
8. **Câmera perto**: longe demais, o andar some.

### Movimentos já testados (`cmu/`)
| Ação | Arquivo : quadro inicial | Função |
|---|---|---|
| Andar de frente (aprovado) | `08_04:20`, 220 quadros | `c1` |
| Andar com lanterna, de costas | `08_04:20`, vel .86 | `cst`, `a4` |
| Chegar devagar, com medo | `17_03:520` | `cst`, `e1` |
| Assustado, encolhido | `79_73:150` ou `:200` | `vig` com medo > .55 |
| Falar com as mãos | `18_08` | `vig` |
| Parado, esperando, respirando | `40_10:300`, `:2420`, `:2860` | `vig` |
| Empurrar peso | `81_05:90` (melhor que `82_06`) | `par`, `segura` |

Evite `137_32` em close: o tronco desaba. Outros movimentos: repositório público `una-dinosauria/cmu-mocap`
(anexar com `add_repo` e clonar com `--filter=blob:none --no-checkout`); `git show HEAD:data/NNN/NN_MM.bvh > cmu/NN_MM.bvh`
e `v/bin/python -I k29/bvh.py cmu/NN_MM.bvh`. Compare candidatos com
`v/bin/python k29/andares.py saida 08_04:20:220:3980` (gera `k29/saida.jpg`).

## Passo a passo
1. **Roteiro** de 60 a 100 s em primeira pessoa, abrindo com o fato assustador. Mostrar e esperar o "pode fazer".
2. **Vozes**: editar `L` em `fala.py` e rodar. Usa Fish Audio (`tts.py`), com a emoção entre colchetes; gere 2 ou 3
   tentativas e escolha em `SEQ` no `filme.py`. Os tempos das palavras vão para `w.json`. O modelo de transcrição
   precisa estar em `wh/faster-whisper-small` (Hugging Face, `Systran/faster-whisper-small`). Ao trocar vozes, apague
   `dur.json`. Confira a transcrição: "preciso ir" já foi ouvido como "não preciso".
3. **Cenas** de 1 a 4 s, cada corte numa palavra. Variar plano aberto, close, olhos e costas.
4. **Ver antes de renderizar**: `bash k29/folha.sh A1 cena:.2 cena:.7 …` e abrir `k29/A1.jpg`.
5. **Testes sem render** (cerca de 1 min): `v/bin/python k29/pulos.py`; e
   `for k in 0 1 2 3; do v/bin/python k29/furos.py $k & done; wait`. Corrija tudo que não for troca de plano proposital.
6. **Som**: `v/bin/python k29/som.py`. Passos vêm de `corpo.pisadas(arquivo, inicio, n, vel)`, com os mesmos valores
   da cena. Duração em `D`.
7. **Render** em segundo plano: `bash k29/render.sh` (~2,4 quadros/s em 4 núcleos; 104 s de vídeo levam ~45 min).
   Correção pedida depois: apague só os quadros das cenas alteradas e rode de novo. Nunca refaça o vídeo inteiro.
8. **Final**: `bash k29/final.sh <segundos> Nome.mp4`; olhar `F1.jpg` e `F2.jpg` quadro a quadro. Volume médio perto
   de −14 dB. Mandar um arquivo só, com descrição e créditos.

## Susto que funciona (modelo: O Passageiro)
- Dois sustos por vídeo: um perto de 2/3 e o mais forte no último segundo, cortando para o preto.
- Ordem: a ameaça aparece, some, o personagem se alivia, a música morre, **0,3 s de silêncio total** (cerca de -67 dB),
  e só então rosto na tela inteira com som no máximo (cerca de -8 dB). `bote(a)` no `som.py` faz o som; o ganho final
  protege o contraste do nivelador.
- Um som comum vira aviso (apito e clique do cinto): plantar cedo e usar logo antes do susto final.
- Esconder a assombração em cenas calmas (vidro, janela, relâmpago) para o público achar e comentar.
- Cada vídeo com lugar, criatura e história totalmente diferentes; só o Caio (EST 13) se repete.
- `carro.py`: interior visto de fora (`cabine`), visão do motorista (`painel`), espelho, túnel, estrada, beco, posto, lava-rápido.

## Duração, luz e trilha (modelo: Câmera 4)
- **Cerca de 40 segundos** por vídeo (pedido de 26/12/2026: vídeo curto viraliza mais). Narração de uns 90 a 100 palavras.
- **Trilha contínua**: uma base inteira por metade do vídeo, camadas entrando por cima; só corta no silêncio antes do susto.
- Cenas claras o bastante para o celular: olhar a folha antes do render e subir `amb` e `lz` do que estiver escuro.
- `predio.py`: guarita, monitores, elevador espelhado, corredor, garagem, escada, fachada na chuva. `cctv()` faz a câmera de segurança.
- `bash k29/ver.sh cena:.5 ...` vê até 27 cenas de uma vez, em 4 processos (`k29/z.jpg`).
- Criatura com cara de boneco engraçado (branca, olho redondo, dente igual): escurecer a pele, entortar olhos e dentes, cabelo na cara.

## Prender até o fim e luz em C++ (modelo: Tem alguém neste quarto)
- Primeira frase dá uma **missão** a quem assiste; a resposta fica à vista desde o primeiro quadro; o último quadro repete o primeiro com algo faltando.
- 25 a 30 s, algo muda a cada 1 a 3 s, susto pequeno antes dos 10 s, susto grande no fim.
- `brilho.cpp` + `brilho.py`: `vol` (feixes), `sup` (luar nas superfícies), `halo`, e desfoque de câmera por profundidade. Compilar com `g++ -O3 -march=native -ffast-math -shared -fPIC -o k29/cpp/brilho.so k29/cpp/brilho.cpp`. Não usar Blender: vira 3D, que o usuário recusou.
- `tr.py` transcreve as falas e grava `w.json`.
- Criatura: olho redondo arregalado e boca em sorriso ficam engraçados. Usar olho leitoso em buraco torto, boca que cai, mechas finas na cara e pele escura.

## Gráfico de filme com textura realista (modelo: Um desses quadros) — PADRÃO dos próximos vídeos
Pedido do usuário: cenário com textura, material, luz e névoa "nível GTA 6"; o personagem continua desenhado em 2D.
- Código em `projeto/um_desses_quadros/`. `casa3d.cpp` traça raios com Embree (`apt-get install libembree-dev`): sombra suave, luz rebatida, reflexo no verniz e no vidro, feixe de luar, chuva no vidro.
- Modelos e texturas reais do Poly Haven (CC0) com `pega.py`; papel de parede e retratos com `pinta.py`.
- O Caio recebe as MESMAS luzes da casa (função que "infla" a silhueta em `filme.py`) e entra no traçado como recorte que faz sombra e reflexo.
- Conferir planos com `ver.sh cena:.5 ...` (pare o render antes, senão não cabe no tempo). Render a 810x1440, saída 1080x1920: cerca de 1,3 quadro/s com 4 processos, uns 45 min por minuto de vídeo.
- Vela sempre na mão ou saindo do quadro, nunca flutuando; quem senta na cama precisa de cobertor cobrindo as pernas.
- Folha de todos os planos ANTES do render: procure fresta de luz, soleira sem piso, objeto sem fundo, plano escuro.
- A criatura escondida tem de parecer parte do cenário no começo e mudar um pouco a cada aparição.

## Primeira pessoa no espaço (modelo: Tem alguma coisa comendo as estrelas)
Código em `projeto/comendo_as_estrelas/`. Motor `espaco.cpp`, cerca de 2 quadros por segundo com 4 processos (3.447 quadros em 30 min).
- Primeira pessoa: visor do capacete, luvas e botas à vista, reflexo do rosto no vidro, corte em piscada. Mostrar partes do corpo sempre com forma reconhecível: perna sem bota vista de cima parece tubo.
- Monstro maior que um planeta: primeiro só a FALTA das estrelas, depois a mão, depois os olhos, e a boca só no susto.
- Lembrança carinhosa (quintal, pai) entre as cenas de medo dá a nostalgia e deixa o susto mais forte.
- Voz pelo rádio: outra voz da Fish, faixa 330 a 3.100 Hz, chiado e falhas. Conferir com `escuta.py`: a primeira palavra some se a estática entrar junto.
- Silêncio de quase 1 s antes do susto grande.
- Boneco com o braço levantado precisa de tela larga no recorte (`w=1300`), senão a manga sai cortada em linha reta.
- Folgas fixas de sombra (metros) mancham objetos do tamanho de planeta: usar folga proporcional à distância.

## Comédia de duplo sentido em POV (modelo: POV: primeira noite como vampiro)
Código em `projeto/primeira_noite_vampiro/`. Cerca de 1 min, personagens 2D (contorno grosso) dentro de cenários 3D realistas.
- **Texto**: a frase é inocente na cena e maliciosa só na cabeça de quem ouve ("Empurra com força, que sai"). Nada de palavra de corpo, aula ou explicação: soou como consulta médica e foi recusado. Sem nudez nem imagem sugestiva. Última fala volta para a primeira (repete sem emenda).
- **POV**: nunca mostrar quem vive a história; mãos em quase todo plano, boca com presas, pálpebras, asas. Um cenário novo a cada 8 a 10 s.
- **Mãos 3D lisas**: dedo = uma curva só (`suave`) com união quase seca entre os pedaços (`c_[8]=.3` em `molda.py`); união macia em cada junta cria gominhos.
- **Enquadrar**: usar `mira(camera, alvo)`; não chutar guinada e inclinação.
- **Segredo do cenário**: esconder a surpresa (parede de troféus) atrás de um pano que cai na virada.
- **Susto**: o silêncio antes tem de caber depois da última palavra (aqui 0,25 s), senão corta a fala.
- **Boneco de costas**: coque no alto da cabeça; no meio da nuca parece um olho.
- **Lápide clara vista de baixo parece segunda lua**: usar cruz escura.
- **Conferir com `ver.sh`**: 12 planos em ~60 s com 4 processos. Render ~1,8 quadro/s.
- **Episódio 2 (dentista)**: código em `projeto/dentista_de_vampiros/`. Abrir já no perigo (broca vindo na câmera na primeira frase) e fechar com um corte que emenda no começo.
- **Porão com névoa baixa** (`fog` ~0,005): névoa alta com luz forte lava a imagem inteira. Feixe de sol = luz direcional forte entrando pela janela.
- **Pernas de quem narra**: tecido bem escuro e azulado; sob sol quente, tecido médio fica cor de pele e parece perna nua.
- **Objeto apontado para a câmera some** (vira uma bolinha): broca e presas entram na diagonal ou em pé.
- **Episódio 3 (sogra lobisomem)**: código em `projeto/sogra_lobisomem/`. Laço perfeito: a mão peluda que tapa a câmera no fim é a mesma imagem que abre o vídeo.
- **Avental, camisa clara e peças compridas**: desenhar em trapézio, com peito e saia separados; uma forma alta e arredondada no meio do corpo lembra outra coisa e muda o tom.
- **Cabelo longo em mechas atrás do corpo**; o cabelo que fecha embaixo do queixo parece véu.
- **Mão 3D saindo de personagem 2D**: tirar o braço desenhado do mesmo lado (`me=(9999,0)`), senão ele fica com três braços.
- **Trocou a voz de uma fala**: apagar `env.json`, senão a boca não acha o áudio e a cena não renderiza.

## Luz de cinema medida (referência do esquilo)
Medidas, metas e código em `projeto/estudo_luz_cinema/` (`cinema.py`). Resumo: sol ou luar forte DENTRO da cena vindo de frente, luz média 0,40 a 0,45, sombra marrom sem preto puro, longe azul-cinza, foco raso, borrão de movimento de meio quadro, algo sempre caindo ou voando, corte em piscada de olho.

## Erros que já aconteceram
- **Braço no volante**: usar o braço do boneco (`ach=1.`, `maos`), nunca braço desenhado por cima (fica com ponta quadrada).
- **Chuva por cima do painel**: dar profundidade com `M.chz`.
- **Lado do giro da câmera**: guinada positiva olha para a esquerda; inclinação positiva olha para baixo.
- **Asa atrás da cabeça vira chapéu**: em plano fechado use `asas=False`.
- **Mudou o código com o render rodando**: os processos usam o código antigo; pare, apague os quadros afetados e reinicie.
- **Vídeo cortado no meio**: um quadro falhou e o ffmpeg parou ali. `confere.py` acusa; só junte com zero faltando.
- **Buraco na manga**: união de formas do Skia falha às vezes. Use sempre `corpo.une`, nunca `OpBuilder` direto.
- **Mão trocando de lado num salto**: o lado do braço vem de `vira`, não da posição na tela.
- **Brilho solto no teto**: copie a lista de luzes (`list(M.emi)`), não a referência.
- **Reflexo deslocado**: espelhar a partir do pé de apoio, não do quadril.
- **Rosto fora do quadro ou mão atrás da cabeça**: só aparece na folha de contato; olhe início, meio e fim da cena.
- Disco: 104 s de quadros ocupam ~3,4 GB.
- Claude não ouve o áudio: diga isso e peça para o usuário conferir no celular.

## Lições da série com personagens fixos (sem POV)
- Boneco em pé na tela 9:16: foco de 1200–1500 no plano médio; com 900–1000 ele fica pequeno e o vídeo perde força.
- Susto: o monstro avança para perto da câmera no mesmo instante do som (rosto com ~1/4 da altura da tela).
- Objeto que nasce de outro (gota no dedo): calcular a posição pela malha, não no olho. Taça vazia antes, cheia depois.
- Clarão branco: pico curto (some em ~0,5 s). Luz branca contínua lava as cores e apaga o personagem.
- Névoa quase zero em paisagem grande (0,0009); 0,003 já deixa o castelo cinza.
- `E_` = (paleta de pele, cor do cabelo, penteado, sobrancelha, barba, tamanho); penteados 2 e 4 são femininos.
- Olhar uma foto de cada cena antes de começar o render; corrigir depois custa o dobro.

## Créditos
- **Música (obrigatório na descrição)**: títulos usados, Kevin MacLeod (incompetech.com), CC BY 4.0, trechos editados.
  Baixadas pelo `montar.sh`.
- **Movimento**: mocap.cs.cmu.edu, uso comercial livre. "The data used in this project was obtained from
  mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
- **Efeitos**: OpenGameArt, todos CC0 (licenças conferidas em 26/12/2026). `k25/sfx/baixa_cc0.py`, rodado dentro de
  `k25/sfx`, baixa os pacotes completos.

## Novelinha clara e rápida (crush_imortal)
- Público 14–19: cena clara e colorida, muita gente ao fundo com expressões próprias, corte a cada ~2 s, piada curta, música cômica contínua. Vídeo escuro, lento e com pouca gente foi reprovado.
- Motor `projeto/crush_imortal/`: vetor puro em Node/canvas (sem ray tracing). Um short de 53 s a 60 qps renderiza em ~2,5 min com 4 processos.
- A linha do tempo sai das falas: cada corte é ancorado numa palavra, então trocar a voz não quebra a sincronia.
- Andando de frente, o joelho dobra para a câmera (a perna encurta), nunca para o lado. Mão perto do rosto não pode cobrir a boca de quem fala.
- Plano com fala de mais de 3 s: cortar para a reação de quem escuta.

## Lições da novelinha em 16:9 (estilo aprovado: `projeto/crush_imortal/`)
- Episódio longo: escrever o roteiro com expressão, pose e plano por fala e deixar o motor montar; só os momentos-chave são planos feitos à mão.
- Ver TODOS os planos em folha de fotos antes de renderizar: cabeça cortada em plano médio é o erro mais comum (subir a câmera).
- Objeto na mão precisa ser o da cena (foto antes do bilhete, medalhão só depois de ganhar).
- Romance: mãos, olhares, coração, dança e tema musical próprio; duplo sentido só com vampiro (sangue, morder, estaca, morto).
- Erro em um plano depois de renderizar: refazer só o trecho e sobrepor na montagem.
- Episódio novo da novelinha (`projeto/crush_imortal/ep2/`): escrever o roteiro longo, gravar as vozes, montar os planos e só então tirar o short das mesmas falas; entregar o short primeiro e o longo depois.
- Em 9:16, objetos em close (mão, monitor) precisam de escala ~1,3 a 1,75 e braço comprido até sair do quadro; chapéu alto exige câmera mais alta.
- Susto depois de uma fala: esticar o plano até a fala seguinte (pausa ~1,3 s) para o grito não cair em cima da narração.
- Continuação de série: reler as falas do episódio anterior, começar no segundo exato em que ele parou, manter as roupas e devolver frases dele com outro sentido. Uma ameaça só, com prazo, desde a primeira cena; passeio de cena em cena com conversa foi recusado como "chato".
- Corpo da novelinha: usar a anatomia nova de `ep2/bonecos.js` (`forma`, `manga`, `mecha`, `cabeca`). Braço em cápsula por cima do tronco, ombro em bola, cabeça grande sem pescoço e cabelo de capacete foram recusados ("parece um boneco"). Padrão: cabeça menor com pescoço, ombro costurado na roupa, membro que afina no punho, olho amendoado, contorno fino na cor da pele. Conferir em tamanho real se não sobra um terceiro braço nem mão solta do punho.
