# MANUAL DE RETENÇÃO — Ciência Emo
Agente Roteirista · v1 · 2026-12-22 · base: vídeo do xixi (`projeto/xixi/falas.json`, `src/filme_xixi.js`)

> Regra-mãe: **o espectador decide se fica em ~1–3 s e decide se SAI a cada momento em que nada muda.**
> Nosso trabalho é nunca deixar passar ~1,5 s sem mudança visual e ~6 s sem uma surpresa nova.
> Metas para medir no TikTok Studio (números de referência de blogs, não oficiais): retenção em 3 s ≥ 70%
> (abaixo de 50% = reescrever o gancho); taxa de conclusão ≥ 50%; meta ideal ≥ 60%.

---

## 1. ESTRUTURA SEGUNDO A SEGUNDO (vídeo de 45–60 s)

O vídeo é uma escada: **gancho → promessa → loop aberto → 4 a 6 viradas → payoff → final que dá loop**.
Cada degrau responde a uma pergunta e abre outra. Nunca responda tudo antes de abrir a próxima pergunta.

| Tempo | Bloco | O que TEM que acontecer | Exemplo (xixi) |
|---|---|---|---|
| **0,0–1,0 s** | **SUSTO VISUAL** (antes de qualquer fala) | A 1ª imagem já é o protagonista em situação absurda + movimento forte (crash zoom, tremedeira, flash). Nada de logo, nada de "oi gente". O 1º quadro precisa funcionar como capa. | Valdomiro no mictório, luz piscando... BRRRR, crash zoom na cara. |
| **1,0–3,5 s** | **PERGUNTA CANTADA EM CORAL** | O doutor canta a pergunta esquisita, escrita GRANDE na tela (2–4 palavras por linha). A pergunta tem que ser algo que a pessoa **já viveu** ("você já...?") ou um **absurdo** ("dá pra...?"). | "Você já tremeu... fazendo xixi?" |
| **3,5–6 s** | **IDENTIFICAÇÃO / "NÃO MENTE"** | Frase curta que acusa o espectador com carinho. Gera "kkkk sou eu" nos comentários. | "Não mente. Aquele arrepio do nada..." |
| **6–9 s** | **MEME "É O QUÊ?!" + ZOOM** | 1º meme obrigatório antes dos 10 s: objeto/bicho que não fala reagindo, voz fininha, trovão baixo. | Mictório arregala o olho: "É o quê?!" |
| **9–13 s** | **NOTÍCIA NO RÁDIO** (efeito rádio) | Apresenta o caso como se fosse plantão jornalístico. A seriedade falsa é a piada. Termina com punch curto ("De novo."). | "Plantão do posto: Seu Valdomiro tremeu no banheiro. De novo." |
| **13–20 s** | **APRESENTAÇÃO DO PROTAGONISTA** | Nome brasileiro + 3 detalhes exagerados em lista de 3 (o 3º é o mais absurdo). Cartão de nome deslizando. | "Dez horas de estrada, três garrafas de café... e a bexiga estourando." |
| **20–24 s** | **PROMESSA / LOOP ABERTO** | Diz que existe explicação (ou nome científico) mas **segura** ("Ou, como a gente chama..."). Aqui o espectador decide ficar até o fim. | "Tem até nome científico... Ou, como a gente chama..." |
| **24–27 s** | **REFRÃO CANTADO 2** (coral + batidinha) | O nome popular vira refrão. É o trecho que as pessoas vão repetir/dublar. | "ARREPIO DO XIXI!" |
| **27–40 s** | **CIÊNCIA EM 3 VIRADAS** (uma a cada ~4–5 s) | Explicação verdadeira, dividida em 3 imagens absurdas (dentro do corpo, doutor miniatura, luzes, sinais). Se a ciência não tem certeza, DIZER. Cada virada muda cenário OU escala OU cor. | Doutor toma pílula e encolhe → bexiga com patinho → luz verde "relaxado" → luz vermelha "alerta" → "CURTO-CIRCUITO!" cantado. |
| **40–46 s** | **2º FATO / "E MAIS:"** | Segundo motivo, mais curto, com nova piada de rádio. "E mais:" é gatilho de retenção (promete bônus). | "O xixi sai a 37 graus..." + rádio: "Sensação térmica: bunda congelada." |
| **46–52 s** | **MORAL + PUNCH FÍSICO** | Moral em 1 frase ("é normal, não é doença") + piada visual imediata (respingo, tombo, POW) + fala de meme de outro personagem. | "Só não treme pro lado errado" → SPLASH → mictório: "Ô, lava a mão, porco!" |
| **52–58 s** | **REFRÃO FINAL CANTADO** | Bordão com o nome do protagonista. Câmera sobe/afasta. | "Treme, treme, Valdomiro!" |
| **últimos 0,5–1 s** | **GANCHO DE LOOP** | A última imagem/som tem que "encaixar" no 1º quadro (mesmo enquadramento, mesmo BRRR) para o replay parecer contínuo. Replay conta como tempo assistido. | Fim no mictório tremendo → recomeça no mictório tremendo. |

### Regras de ritmo
- **Corte de plano a cada 1–2 s.** Plano parado > 2,5 s só se algo dentro dele mudar (zoom, objeto entrando, expressão).
- **Virada a cada 5–7 s:** troca de cenário, de escala (miniatura/gigante), de cor (flash, cinza, neon), de voz (rádio/coral/meme) ou um meme sonoro.
- **3 partes cantadas no mínimo** (abertura, meio, fim), cada uma ≤ 2,5 s. Nunca duas cantadas seguidas sem fala no meio.
- **Nunca começar com o doutor.** O doutor entra no máximo em 1/3 dos planos; o protagonista e o absurdo carregam o vídeo.
- **Duração alvo: 48–55 s.** Se passar de 58 s, cortar a frase mais explicativa, não a piada.

---

## 2. LINGUAGEM DE CÂMERA PARA RETENÇÃO (3D low poly)

Na engine nossa cada plano é uma linha em `PL` (`[início, fim, cena, (t, s) => {...}]`) com `mira()`, `voa()`,
`deFrente()`, `apresenta()`, `povMictorio()` etc. Abaixo, quando usar cada tipo e como fazer.

| Plano | Quando usar | Por quê | Como fazer no motor |
|---|---|---|---|
| **Crash zoom (soco de zoom)** | Início de quase todo plano; susto; revelação; "É o quê?!" | O olho é atraído por mudança brusca de escala; reseta a atenção. | `mira()` com distância indo de ~2,4 → 0,7 em 0,12 s (`ease(clamp((t-t0)/0.12))`) + tremor 5·exp(−4t) + `meme()`. Som: pancada grave/whoosh. |
| **POV** (visão de objeto/bicho) | Mostrar a cara do protagonista "de dentro" da situação (do mictório, da privada, da geladeira, do prato). | Coloca o espectador dentro da cena e mostra a expressão em close sem parecer entrevista. | Câmera no lugar do objeto olhando pra cabeça (`povMictorio(t, s, dist, tremor, roll)`). Leve vinheta/olho de peixe no `pos`. |
| **Dolly zoom (efeito Vertigo)** | Momento de "caiu a ficha"/pânico ("...e a bexiga estourando", "cinco dias depois"). | Sensação de mundo esticando = drama exagerado = cômico. | Afastar a câmera e diminuir o FOV juntos (ou o contrário) mantendo a cabeça do mesmo tamanho: `dist = d0 * tan(fov0/2)/tan(fov/2)`; fov 30→60 em ~0,8 s. |
| **Whip pan (chicote)** | Transição entre cenários/personagens ("enquanto isso...", "do outro lado..."). | Corte invisível e com energia; esconde troca de cena. | Últimos 0,15 s do plano: girar o alvo 60–90° + borrão de movimento + whoosh; plano seguinte começa com o giro terminando. Usar `T.cortes`. |
| **Close extremo de olho / narina / boca** | Reação (olho arregalando), cheiro (narina puxando o pum verde), mentira, nojo. | Micro-expressão em tela cheia é o que vira print/meme; humor de corpo. | Câmera a ~0,15–0,3 do rosto, FOV 30–35, foco no olho; pupila encolhendo/tremendo. Combinar com o agente Low Poly (caretas por palavra). |
| **Plongée** (câmera de cima pra baixo) | Personagem humilhado, pequeno, perdido, encolhido, derrotado. | Deixa o personagem frágil/ridículo. | Câmera 2–3 m acima, olhando pra baixo, FOV 50. Ótimo com trombone triste. |
| **Contra-plongée** (de baixo pra cima) | Personagem "se achando", poder, monstro, objeto gigante, doutor revelando o fato. | Deixa grandioso/épico — e o épico em situação idiota é piada. | Câmera no chão (y≈0,3) olhando a cabeça, FOV 55–60, leve roll. |
| **Câmera tremendo (handheld)** | Tensão, corrida, aperto (bexiga, dor de barriga), arrepio, susto. | Ansiedade = atenção. Diferencia do resto do vídeo. | Ruído em posição/alvo (`Math.sin(t*40)*0.03`), roll pequeno; intensidade cai com o tempo. Não usar > 2 s seguidos (enjoa). |
| **Câmera de segurança (CCTV)** | "Flagra": o protagonista fazendo algo vergonhoso; "registro" do caso; repetir a cena de outro ângulo. | Formato de vídeo de flagra é muito consumido; é engraçado por ser "prova". | Canto alto do cômodo, grande angular (FOV 75–90), sem movimento, preto e branco/verde, scanline, timestamp "CAM 02 03:14" e REC piscando no overlay. 1–2 s. |
| **Câmera de celular (vertical, gravando)** | Alguém filmando o protagonista; "vídeo que viralizou no grupo da família"; testemunha. | Linguagem nativa do TikTok, quebra o 3D "cinematográfico", dá verossimilhança cômica. | Moldura de app (botão REC, tempo, bateria 3%), tremor leve, autofoco (blur → nítido), zoom digital pixelado. |
| **Câmera voando (drone)** | Apresentar cenário novo em 1–1,5 s; final subindo. | Situa o espectador rápido. | `voa(s, dur, p0, p1, a0, a1, fov, ease)`. Nunca mais de 1,5 s. |
| **Plano "de frente" falando** | Doutor ou protagonista falando com a boca visível. | O cérebro presta atenção em boca mexendo. | `apresenta()`/`deFrente()` com soco de zoom leve no começo; quem fala SEMPRE no centro, boca visível. |
| **Câmera lenta + congela (freeze frame)** | Antes do desastre ("e aí... o alívio."), no punch final. | Suspense curto; dá tempo pro riso. | Escalar o tempo da animação por 0,3 por ~0,6 s; freeze com texto "ISSO AQUI É CIÊNCIA" e som de disco arranhando. |

**Regras de câmera**
1. Todo plano começa com movimento (soco, chicote ou drone). Plano totalmente parado só o CCTV.
2. Alternar distância: aberto → close → extremo → aberto. Nunca dois closes iguais seguidos.
3. Bicho/objeto principal sempre inteiro na tela quando for apresentado (`verTodo()`).
4. Tremor alto só em pico emocional; depois volta ao calmo (contraste é o que dá o susto).
5. Um ângulo "proibido"/inusitado por vídeo (de dentro da privada, de dentro da boca, do ponto de vista da mosca). Vira assinatura do canal.

---

## 3. ENTONAÇÃO E RITMO DA NARRAÇÃO

**Texto**
- Frases de **3 a 9 palavras**. Uma ideia por frase. Se tem vírgula demais, quebrar.
- **Regra do 3:** listas de três, o terceiro item é o absurdo ("dez horas de estrada, três garrafas de café... e a bexiga estourando").
- Número concreto > adjetivo ("doze graus" > "muito frio"; "37 graus" > "quente").
- Verbos de ação no presente ("ele corre", "ele treme").
- Palavras "engraçadas por som" no fim da frase (bunda, xixi, pum, meleca, sovaco, chulé, cuspe, catota).

**Pausas (marcar com "..." no `falas.json`)**
- **Pausa antes do punch:** "E aí... o alívio." / "Ou, como a gente chama..." → corta direto pro coral.
- **Pausa de 0,3–0,5 s depois de uma pergunta** para o cérebro do espectador responder.
- No mix, entre falas: 0,05–0,15 s (ritmo de TikTok). Silêncio > 0,6 s só como efeito (grilo, constrangimento).

**Onde subir o tom**
- **Sobe:** no item absurdo da lista, no número chocante, no "E MAIS:", no nome do protagonista na apresentação.
- **Desce / sério:** no nome científico ("síndrome do arrepio pós-miccional") — a seriedade é a piada; e na moral ("é normal, não é doença").
- **Sussurro / abafado:** segredo, lembrança, "ninguém te conta isso".
- **Rádio:** notícias, plantão, "boletim do corpo humano", previsão do tempo absurda. Sempre com punch curto no fim.
- Acelerar a narração (atempo ~1.22 como já fazemos) mas **nunca acelerar o punch**: o punch respira.

**Como entram as partes cantadas (coral + autotune WORLD + batidinha)**
- Sempre **depois de uma deixa que fica no ar** ("e dá um..." → "CURTO-CIRCUITO!"). A fala prepara, o coral completa.
- 2 a 5 palavras, que dê pra entender sem legenda; escrever GRANDE na tela palavra por palavra.
- Esticar a **última vogal** (xixiii, circuitooo, Valdomirooo). Nota final mais alta que a primeira na abertura e no fim.
- Batidinha entra 0,35 s antes e para EXATAMENTE quando a frase acaba (com batida final). Nada depois.
- Música de fundo começa junto com a 1ª fala, nunca antes (pedido do usuário).
- Usar o coral nas 3 partes; outros efeitos (robô, esquilo, monstro, bêbado, vocoder) só em **falas de personagem** de 1–2 s, nunca no lugar do coral.

---

## 4. HUMOR BRASILEIRO QUE FUNCIONA NO TIKTOK

### O que está circulando (pesquisa 2026-12-22)
- Retrospectiva TikTok 2026 Brasil: **Morango Cravejado** (trend nº 1), memes do **Haaland**, **"2026 é o novo 2016"** (nostalgia — casa perfeitamente com nosso PS1/PS2), dancinha do **Six Seven / "67"**, música "Peão Todo Tatuado".
- Google 2026: **"67"**, **Mbappé "ditador"**, **"sabor energético"** (futebol + Copa 2026).
- BBB 26: **"Respeita!"**, **"Vamos, tesouro"**.
- Ainda reconhecíveis (2025): "Garçom, tem Pitú?", "Patixa", brainrot italiano, Marisa Maiô.
- Fontes no fim do arquivo. **Usar como referência/paródia de formato, nunca o áudio original** (direitos) — refazemos a frase com nossas vozes e sons sintetizados. O agente de tendências confirma o que ainda está quente antes de cada vídeo; meme velho mata mais do que nenhum meme.

### Tipos de piada que funcionam no nosso formato
1. **Seriedade falsa:** nome científico enorme dito sério → apelido popular cantado ("Síndrome do arrepio pós-miccional... ARREPIO DO XIXI!").
2. **Objeto que fala/reage:** mictório, privada, geladeira, chinelo, pão de forma comentando a cena com voz de cria ("Ô, lava a mão, porco!").
3. **Plantão/rádio exagerado:** notícia banal com tom de tragédia ("Sensação térmica: bunda congelada").
4. **Exagero numérico:** "três garrafas de café", "dez horas de estrada", "o pum viajou a 11 km/h".
5. **Identificação ("não mente"):** situação que todo brasileiro viveu (banheiro de posto, mãe gritando o nome completo, tia do zap, ceia, ônibus lotado, chinelo voando, Wi-Fi caindo, chuveiro elétrico dando choque).
6. **Nostalgia BR:** Tamagotchi, fita VHS, Xuxa/TV Globinho (só referência de clima, sem marca), orelhão, lan house, Nokia, "2026 é o novo 2016".
7. **Escala absurda:** doutor miniatura dentro do corpo, objeto gigante, protagonista encolhendo.
8. **Comédia física com som:** tombo, POW, SPLASH, trombone triste, descarga, PLIM.
9. **Personagem com nome de tio:** Valdomiro, Jurandir, Tia Neide, Seu Cleiton, Dona Creuza, Josivaldo, Rosilene, Gilmar, Edvaldo.
10. **Quebra de expectativa no fim:** moral séria → piada idiota imediata.

### Bordões e reações de meme (nossas versões, vozes Fish + som sintetizado)
- "É o quê?!" (voz fininha + trovão baixo) — **assinatura, todo vídeo**.
- "Não mente." / "Confessa." / "Todo mundo já..."
- "Eita, que fedô!" / "Ô, lava a mão, porco!" / "Respeita!" (paródia BBB, se ainda quente)
- "Tá de brincadeira, né?" / "Mano do céu..." / "Que isso, meu filho?" / "Sai daqui, satanás!"
- "Plantão do ___:" (rádio) / "Boletim do intestino:" / "Previsão do tempo: chuva de xixi."
- Onomatopeias em pixel grandes: BRRR!, PRRT!, GLUP!, PLIM!, SPLASH!, POW!, TUN TUN TUUUN, CRÁS!
- Sons: pancada grave de meme, arranhão de disco, grilos, trombone triste, "vine boom" sintetizado, risada de plateia curta sintetizada.

### Palavras engraçadas (funcionam no fim da frase)
xixi, cocô, pum/peido (no texto falado preferir "pum" e "puzão"), bunda, sovaco, chulé, meleca, catota, cuspe, arroto, remela, cecê, barrigudo, banguela, piriri, caganeira, bufa, "tá tremendo igual vara verde", "suando igual tampa de marmita".

### "Comentáveis" (fazem a pessoa comentar — colocar 1 no meio e 1 no fim)
- Pergunta que divide: "Você lava a mão ANTES ou DEPOIS?" / "Time arrepio ou time não sente nada?"
- Acusação: "Marca aquele amigo que treme." / "Seu tio faz isso, confia."
- Erro proposital pequeno (que não seja erro científico!): personagem conta errado, escreve "CIENSSIA" num cartaz → pessoas corrigem nos comentários.
- Desafio: "Comenta 🥶 se você tá lendo isso no banheiro."
- Final aberto: "No próximo: dá pra espirrar de olho aberto?" (gera "parte 2!").
- Nome do protagonista repetido no refrão final → vira comentário ("TREME TREME VALDOMIRO kkkk").

### Limites (não negociáveis)
- **Nada de drogas** (nem "maconha de 20/30", nem piada de "ficar chapado", nem bebida exaltada). O usuário citou "gin de 10, maconha de 20" como *tipo* de humor: aproveitar o **formato** (preço absurdo + item ridículo) com coisas inofensivas: "Café de 10, xixi de 20", "Coxinha de 5, piriri de 50", "Banheiro de posto: entrada 2 reais, trauma grátis".
- Sem nudez (bunda só de calça/cueca de desenho, nunca anatomia), sem ofensa a grupos, sem zoar aparência real de gente real, sem desafio perigoso que criança possa imitar (comer coisa, prender respiração, choque).
- Fato científico verdadeiro; dúvida da ciência dita como dúvida.

---

## 5. CHECKLIST — 15 ITENS (todo roteiro passa por aqui antes de virar vídeo)

| # | Item | Passou? |
|---|---|---|
| 1 | O 1º segundo tem imagem absurda + movimento ANTES da fala, e funciona como capa sem som. | ☐ |
| 2 | A pergunta cantada em coral entra até 1,5 s, tem ≤ 6 palavras e está escrita grande na tela. | ☐ |
| 3 | A pergunta é "você já...?" (identificação) ou absurdo claro — dá vontade de responder. | ☐ |
| 4 | Meme "É o quê?!" (ou outro de reação) antes dos 10 s. | ☐ |
| 5 | Existe um loop aberto ("ou, como a gente chama...", "a ciência tem uma teoria...") antes dos 25 s, e ele só fecha depois. | ☐ |
| 6 | Nenhum plano > 2,5 s sem mudança; corte a cada 1–2 s; virada a cada 5–7 s. | ☐ |
| 7 | Protagonista NOVO, nome de tio brasileiro, 3 traços exagerados, expressão hilária a cada fala (lista de caretas para o agente Low Poly). | ☐ |
| 8 | Cenário NOVO, paleta NOVA, nostálgico/BR reconhecível; não repete chiclete, vombate, ceia, posto. | ☐ |
| 9 | 3 partes cantadas em coral (abertura, meio, fim), cada uma ≤ 2,5 s, entrando depois de deixa. | ☐ |
| 10 | Pelo menos 2 falas com efeito de voz (rádio/abafado) e 1 fala de personagem-meme (objeto/bicho). | ☐ |
| 11 | Fato científico verdadeiro, conferido em fonte; incerteza dita como incerteza; nada de mito apresentado como fato. | ☐ |
| 12 | Frases curtas (≤ 9 palavras), números concretos, punch no fim da frase, pausa antes do punch. | ☐ |
| 13 | 2 "comentáveis" (um no meio, um no fim) e o nome do protagonista no refrão final. | ☐ |
| 14 | Último quadro encaixa no primeiro (loop); duração 48–58 s. | ☐ |
| 15 | Diretrizes: sem drogas, nudez, ódio, perigo para crianças, áudio/arte com direito autoral, voz/rosto de pessoa real; nenhum crédito ElevenLabs. | ☐ |

---

## 6. MODELO DE ROTEIRO (tabela)

Colunas: **tempo | fala (quem fala, efeito de voz) | o que aparece | câmera | texto na tela | som/meme**.
Os `id` da fala viram entradas em `falas.json` (`tipo`: normal / radio / abafado / cantado; `voz`: PT, CRIA, protagonista...).
Os tempos são estimados; os reais vêm do `mix.py` (`T`). Cada linha = 1 plano em `PL`.

| Tempo | Fala (quem · efeito) | O que aparece | Câmera | Texto na tela | Som / meme |
|---|---|---|---|---|---|
| 0,0–1,0 | — | [protagonista em situação absurda, já em ação] | Crash zoom 2,4→0,7 m em 0,12 s + tremor | [onomatopeia: ex. BRRR!] | Pancada grave + [som da ação] |
| 1,0–3,5 | `s1` Doutor · CANTADO coral | Doutor dançando no consultório / corte pro rosto do protagonista em POV no meio | Frente com soco leve → POV do [objeto] | [PERGUNTA EM 2 LINHAS] palavra por palavra | Batidinha entra 0,35 s antes, para no fim |
| 3,5–6,0 | `n1` Doutor · normal | Plano aberto do cenário, protagonista de costas | Drone curto lateral | "NÃO MENTE." | Ambiente do cenário |
| 6,0–7,2 | `m1` [objeto] · voz fininha | Objeto arregala os olhos | Crash zoom no objeto | "É O QUÊ?!" | Apito + trovão baixo (0,38) |
| 7,2–10,5 | `r1` Doutor · RÁDIO | Radinho tremendo com a voz / protagonista olha sem graça | Close no rádio → close no rosto (contra-plongée) | Faixa vermelha "PLANTÃO DO ___" | Estática de sintonizar |
| 10,5–16 | `n2` Doutor · normal | Apresentação: protagonista faz tchau; 3 detalhes (lista de 3) | Frente + dolly zoom no 3º item | Cartão "SEU ___" deslizando | Whoosh em cada corte |
| 16–20 | `n3` + `k1` protagonista | Ação principal do caso (corre, come, entra) + reação dele | Câmera tremendo / CCTV 1 s | Onomatopeia | Porta/POW/PRRT |
| 20–23 | `n4` Doutor · sério | Doutor na lousa com o nome científico | Plongée leve no quadro → frente | Nome científico em letra de livro | "Tun tun tuuun" |
| 23–25,5 | `s2` Doutor · CANTADO coral | Doutor e protagonista dançando (corte entre os dois) | Frente aberto / giro | APELIDO POPULAR enorme | Batidinha |
| 25,5–29 | `n5` Doutor · normal | Doutor toma pílula e ENCOLHE / entra no corpo | Close no rosto → whip pan | "A CIÊNCIA NÃO TEM CERTEZA" (se for o caso) | GLUP! + PLIM! |
| 29–37 | `n6`, `n7` Doutor · normal | Dentro do corpo: 3 viradas visuais (cor, escala, luz) | POV miniatura, plongée, tremor crescente | Palavras-chave (RELAXADO / ALERTA) | Sirene, faíscas |
| 37–39 | `s3` Doutor · CANTADO coral | Clímax visual (faíscas/explosão/chuva) | Câmera girando + flashes | PALAVRA DO CLÍMAX | Batidinha |
| 39–45 | `n8` + `r2` Doutor · normal + RÁDIO | "E mais:" 2º fato + piada de rádio com número absurdo | Close → CCTV ou câmera de celular | "E MAIS:" + número grande | Estática, efeito do fato (neve, vapor) |
| 45–50 | `n9` Doutor · sério → punch | Moral + desastre físico do protagonista | Frente → freeze frame no desastre | Comentável: "TIME ___ OU TIME ___?" | Disco arranhando / SPLASH |
| 50–51,5 | `m2` [objeto/figurante] · cria | Fala de meme reagindo | Crash zoom | Fala escrita grande | Pancada de meme |
| 51,5–55 | `s4` Doutor · CANTADO coral | Todos dançando; câmera sobe | Drone subindo | "[BORDÃO COM NOME DO PROTAGONISTA]" | Batidinha, batida final seca |
| 55–55,5 | — | Volta ao enquadramento do 1º quadro | Igual ao plano 0 | — | Mesmo som do início (loop) |

### Lista de caretas por fala (entregar junto ao agente Low Poly)
Formato: `id da fala → personagem → expressão → detalhe` (ex.: `k1 → Valdomiro → alívio (olhos fechados, boca "o") → no "brrr" vira susto, olhos arregalados, dentes batendo`).

### Lista de cenários por plano (entregar ao agente Low Poly 2 Gráfico)
Formato: `bloco → cenário → paleta → objeto-piada nostálgico BR` (ex.: `gancho → banheiro de posto → verde-água + amarelo → radinho de pilha, azulejo rachado`).

---

### Fontes da pesquisa (2026-12-22)
- [Retrospectiva TikTok 2026: as trends do Brasil — cut.pro](https://cut.pro/pt-BR/blog/tiktok-retrospectiva-2026-trends-brasil)
- [Memes mais buscados no Google 2026 — Itatiaia](https://www.itatiaia.com.br/ciencia-e-tecnologia/memes-mais-buscados-google-2026-mbappe-sabor-energetico/)
- [BBB 26: relembre os memes — Estado de Minas](https://www.em.com.br/cultura/2026/04/7402993-bbb-26-relembre-os-memes-que-marcaram-a-edicao.html)
- [Trends que dominaram 2026 — Midiamax](https://midiamax.com.br/midiamais/2026/fez-alguma-relembre-trends-dominaram-redes-sociais-2026/)
- [TikTok Next 2026 Trend Report PT-BR](https://ads.tiktok.com/business/library/TikTok_Next_2026_Trend_Report_PT_BR.pdf)
- [Patixa, Pitú e mais memes de 2025 — BNews](https://www.bnews.com.br/noticias/entretenimento/patixa-marisa-maio-e-tem-pitu-confira-os-maiores-memes-de-2025.html)
- [8 coisas que todo TikTok viral faz nos primeiros 3 s (2026) — Opus](https://www.opus.pro/pt-br/blog/viral-tiktoks-first-3-seconds-2026)
- [Como viralizar no TikTok — Inteligência Setorial](https://inteligenciasetorial.com.br/como-viralizar-video-no-tiktok/)
- [Regra dos 3 segundos — Dynamoi](https://dynamoi.com/pt/learn/tiktok-music-promotion/what-is-the-3-second-rule-on-tiktok)
- [Guia de retenção e tempo assistido — Socialkit](https://socialk.it/pt/blog/tiktok-retention-watch-time-guide)
