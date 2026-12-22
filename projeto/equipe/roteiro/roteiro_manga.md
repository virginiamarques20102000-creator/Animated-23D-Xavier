# ROTEIRO — "MANGA COM LEITE MATA?" (Ciência Emo)
Agente Roteirista · FASE 2 · 2026-12-22 · segue `manual_retencao.md`
Falas: `falas_manga.json` (24 falas, 144 palavras → estimado ~53–55 s). **2ª metade reescrita com a VIRADA DA MAIONESE — ver seção no fim.** Não gerei áudio.

## REGRA DE VOZ DESTE VÍDEO (retorno do usuário)
- **O efeito principal são as 4 partes CANTADAS com autotune WORLD + CORAL** (igual ao vídeo da ceia da Tia Neide / `canto.py`). Obrigatório.
- Efeitos de fala só **2 no vídeo inteiro** (pra não enjoar):
  - `v1` → **MEGAFONE** (`efeitos_extra.py`, "megafone"): a vó gritando no megafone de quermesse.
  - `v2` → **TELEFONE** ("telefone"): a vó ligando pro padre do orelhão/telefone de disco.
- **Todo o resto é voz normal.** Sem rádio, sem trailer neste vídeo (o "trailer" e o "boletim" viram só texto na tela + som).

## Personagens
- **Doutor Emo** (PT): narra da sala dele; volta a **pílula de miniatura** (doutorzinho no estômago).
- **Seu Jurandir Mangueira** (VALDO): tiozão do interior, 67 anos, regata branca, bermuda, chinelo, bigodão, **cara e bigode amarelos de manga**.
- **Dona Cotinha**, a vó (NEIDE): baixinha, coque, óculos fundo de garrafa, avental de florzinha, **chinelo na mão**, jura que a mistura mata. Ids `v1`–`v3`.
- **Memes (CRIA)**: **vira-lata caramelo** ("É o quê?!"), **galinha** ("Six seven!", balançando as asas alternadas no gesto do 67), **copo americano** com olhinhos ("Menos mil de aura").

## Fatos (verdadeiros)
Nenhum estudo mostrou que a mistura faz mal; vitamina de manga é comum no Brasil; no estômago o ácido e as enzimas misturam tudo numa papa (quimo); se der desconforto, é a lactose (intolerância), com ou sem manga.
**Origem no Brasil Colônia: DEIXEI FORA** (não comprovada, e não combina com o tom escrachado). Se quiser, cabe na descrição, numa frase neutra: "Dizem que o mito vem do Brasil Colônia, mas isso não tem comprovação."

---

## TABELA
Tempos estimados (os reais saem do `mix.py`). Cada linha = 1 plano em `PL`.

**Revisão de retenção (retencao_avancada.md):** começa no meio da ação (chinelo voando), **barra HP do Jurandir** como contador que só fecha no "Tô vivo?" (HP 100%), flash-forward de 0,4 s aos 2 s, pergunta "ELE SOBREVIVE? 👀" na tela antes dos 10 s, `v2` encurtada ("Alô, padre? Ele vai misturar!"). Os planos de 9,8 s em diante deslocam ~1,8 s para trás (total estimado ~51–53 s).

| Tempo | Fala (quem · efeito) | O que aparece | Câmera | Texto na tela | Som / meme |
|---|---|---|---|---|---|
| 0,0–1,0 | — | **Começa NO MEIO da ação:** o leite já encostando no bigode amarelo do Jurandir e o **CHINELO DA VÓ GIRANDO NO AR** em câmera lenta vindo direto pro copo. No canto, **barra de vida estilo jogo PS1: "JURANDIR HP ???"** piscando vermelha. | Close no copo/bigode → **crash zoom** acompanhando o chinelo (0,12 s) | **MANGA + LEITE = ?** | Chinelo "fuuu" em slow + "Dun!" grave |
| 1,0–3,2 | `s1` Doutor · **CANTADO coral** | Corte no meio da frase: Doutor dançando → **POV de dentro do copo** vendo a boca amarela chegando → **flash-forward de 0,4 s**: Jurandir caído de cara na mesa (é o susto falso do silêncio aos 21 s) | Frente com soco → POV copo (olho de peixe) → flash P&B | **MANGA COM LEITE... MATA?** palavra por palavra | Batidinha entra 0,35 s antes, para seca |
| 3,2–4,6 | `n1` Doutor · normal | Doutor aponta pra câmera, desconfiado; a barra **HP** do Jurandir cai pra 50% com um "bip" | Frente, soco de zoom | **NÃO MENTE.** | Bip de jogo perdendo vida |
| 4,6–6,8 | `v1` Vó · **MEGAFONE** | A vó grita no megafone de quermesse; o chinelo bate no copo, o leite espirra em câmera lenta; **HP cai pra 10%** | **Close extremo** na boca + câmera tremendo | **"MANGA COM LEITE MATA!"** | Microfonia + "PLAFT" do chinelo |
| 6,8–7,7 | `m1` Caramelo · normal (fininha) | O vira-lata caramelo **pula de susto** com as 4 patas no ar, olhos saltando | **Crash zoom** + tremor | **É O QUÊ?!** | Apito + trovão baixo (0,38) |
| 7,7–9,8 | `v2` Vó · **TELEFONE** | A vó no telefone de disco (fio enrolado), sinal da cruz, chinelo ainda na mão | **Câmera de celular** (moldura REC, bateria 3%) com zoom digital pixelado | **LIGANDO PRO PADRE...** + **ELE SOBREVIVE? 👀** | Tu-tu-tu + sino de igreja curtinho |
| 11,6–13,8 | `n2` Doutor · normal | Jurandir faz joinha, sorriso amarelo, bigode pingando | **Drone** rápido do pé de manga até ele → frente | Cartão **SEU JURANDIR MANGUEIRA** / **67 anos** | Whoosh |
| 13,8–14,6 | `m2` Galinha · normal | Galinha balança as asas alternadas (gesto do 67) | Frente, câmera na altura da galinha, soco de zoom | **6 7** gigante | "Cocó!" + pancada de meme |
| 14,6–17,0 | `n3` Doutor · normal | Quintal aberto: 2 mangueiras, varal, caixa d'água, bicicleta, filtro de barro; Jurandir olha o copo com medo | **Whip pan** do galinheiro pro Jurandir | **NUNCA MISTUROU** | Grilos de fim de tarde |
| 17,0–18,8 | `k1` Jurandir · normal | Ergue o copo como troféu, sobe na cadeira de fio | **Contra-plongée** épico, sol estourando no bloom | **+1000 DE AURA** | Acorde épico curto |
| 18,8–21,6 | `n4` Doutor · normal (dramático, devagar) | Câmera lenta: leite entrando na boca; vó caindo de joelhos; caramelo tapa os olhos com a pata | **Dolly zoom** na cara do Jurandir (fov 30→60) → slow 0,3× | Letreiro de cinema **NESTE VERÃO...** | "Whoom" + coração batendo |
| 21,6–22,8 | — silêncio | Jurandir parado, olhos fechados, copo vazio. Nada acontece. | **Câmera de segurança** (CAM 02 · 17:43 · REC), P&B | — | Grilos |
| 22,8–24,0 | `k2` Jurandir · normal | Abre um olho, depois o outro, apalpa a barriga; a barra **HP volta a 100%** com som de "level up" | Close, soco de zoom | **TÔ VIVO?** → **HP 100%** | Level up 8-bit |
| 24,0–26,8 | `n5` Doutor · normal | Lousa: manga + leite = coração; carimbo **MITO** | Frente → close no carimbo | **NENHUM ESTUDO MOSTROU QUE FAZ MAL** + **MITO** | Carimbo "TUM!" |
| 26,8–29,0 | `s2` Doutor · **CANTADO coral** | Doutor dançando / Jurandir dançando em volta da vó de braços cruzados | Frente / giro 360° no quintal | **É MITO, VOVÓ!** | Batidinha |
| 27,2–30,0 | `n21` Doutor · normal | A vó, emburrada, **vira a cabeça devagar** pra câmera; whip pan pra mesa da ceia no quintal, **sol a pino**, travessa de maionese suando | Close da vó → **whip pan** → travelling lento até a travessa | **O PERIGO DA CEIA É...** | Tic-tac + calor "zumbido" |
| 30,0–32,2 | `s5` Doutor · **CANTADO coral** | A maionese low poly **ganha olhos e dentes**, sobe da travessa como vilã; corte: Doutor dançando | **Contra-plongée** na travessa (vilã gigante) → frente | **MAIONESE NO CALOR!** | Batidinha + acorde de vilão |
| 32,2–33,0 | `v4` Vó · normal | A vó **pula** apontando o chinelo pra maionese | Crash zoom | **EU SABIA!** | Pancada de meme |
| 33,0–35,8 | `n22` Doutor · normal | Bactérias verdes brotando na maionese; contador no canto **1 → 2 → 4 → 8...** | Close extremo na superfície da maionese (macro) | **BACTÉRIA: x2 A CADA 20 MIN** | "Pop pop pop" acelerando |
| 35,8–38,6 | `n23` Doutor · normal | Relógio de parede derretendo (dreamcore) em cima da travessa; Jurandir correndo com a travessa pra geladeira antiga | Plano médio → câmera tremendo acompanhando a corrida | **MÁX. 2 H FORA · CALORZÃO: 1 H** | Relógio + passos |
| 38,6–41,2 | `n24` Doutor · normal | Ovo cru com olhinhos maus rachando na tigela da maionese caseira | Close no ovo, plongée | **OVO CRU: RISCO DE SALMONELA** | Casca "créc" |
| 41,2–44,4 | `n25` Doutor · normal | **GLUP** (0,4 s): doutor engole a pílula e encolhe → **barriga**: doutorzinho na manga-boia, de boa; uma gota de leite com cara de vilã passa | Close → **POV miniatura** na barriga | **PIRIRI? PODE SER LACTOSE** | Gole + plim + bolhas |
| 44,4–46,6 | `n26` Doutor · normal | **PRRT**: Jurandir empina, nuvem verde entra na **narina da vó** | **Close extremo da narina** | **PRRT!** | Pum sintetizado + barriga roncando |
| 46,6–47,6 | `v3` Vó · normal | Vó verde, olho lacrimejando, apontando a manga (teimosa) | Crash zoom | **FOI O LEITE, VÓ 😭** | Pancada de meme |
| 47,6–50,4 | `n27` Doutor · normal | Jurandir guarda a maionese na geladeira antiga e fecha com o bumbum; serve vitamina de manga pra vó, que aceita desconfiada | Frente → leve dolly | **MAIONESE NO SOL: NÃO** | Porta de geladeira "tum" |
| 50,4–53,2 | `s4` Doutor · **CANTADO coral** | Todos sambando sob a mangueira; câmera sobe | Drone subindo | **SUA VÓ TAMBÉM JURAVA?** | Batidinha, batida final seca |
| 53,2–53,8 | — | Volta ao 1º quadro: o **chinelo da vó girando no ar** | Igual ao plano 0 (loop) | **MANGA + LEITE = ?** | Mesmo "Dun!" |

---

## MELODIAS (formato `MELODIA` do `projeto/xixi/canto.py`, efeito coral)

```python
MELODIA = {
    "s1": [C3, E3, C3, E3, G3, A3, ("*", C4, 1.3, A3)],          # Man-ga com lei-te... ma-TAAA? (sobe = pergunta)
    "s2": [E3, G3, E3, G3, ("*", A3, 1.3, G3)],                  # É mi-to, vo-VÓÓÓ!
    "s3": [C3, E3, G3, E3, G3, A3, ("*", A3, 1.2, G3)],          # Vi-ta-mi-na de man-GAAA!
    "s4": [C3, E3, C3, E3, G3, A3, G3, ("*", C4, 1.4, A3)],      # Man-ga com lei-te, Ju-ran-DIIIR! (mesmo desenho aprovado do "Treme, treme, Valdomiro")
}
```
Se o "ma-TA?" ficar irreconhecível, trocar a última nota por `("*", A3, 1.3, C4)` (sobe no fim, soa mais pergunta).

---

## CARETAS POR FALA (para o agente LOW POLY)

| Fala | Personagem | Expressão | Detalhe |
|---|---|---|---|
| plano 0 | Jurandir | inocente, boca "o" chegando no copo | bigode amarelo pingando |
| plano 0 | Vó | fúria | olhos semicerrados, narina dilatada, chinelo erguido |
| s1 (POV copo) | Jurandir | vesgo olhando o copo de perto | boca aberta esperando o leite |
| v1 | Vó | grito máximo no megafone | boca "grito", dentadura saltando, veia na testa, sobrancelhas em V |
| m1 | Caramelo | choque | olhos esbugalhados, orelha subindo, língua parada pra fora |
| v2 | Vó | desesperada ao telefone | olhos pro céu, lábios tremendo, mão no peito |
| n2 | Jurandir | sorriso amarelo de foto 3x4 | piscadinha, joinha |
| n3 | Jurandir | medo | olhar de canto: copo → vó → copo, suor na testa |
| k1 | Jurandir | coragem heroica | sobrancelha erguida, queixo pra frente, narina inflada |
| n4 | Jurandir | determinação em câmera lenta | olhos fechando devagar, bochecha estufando de leite |
| n4 | Vó | desespero | boca "o" gigante, mãos no rosto |
| silêncio | Jurandir | olhos bem fechados, careta de espera | tique no olho |
| k2 | Jurandir | dúvida → alívio | abre um olho, depois o outro, sorriso crescendo |
| n5 | Doutor | rosto padrão (nunca muda) | boca segue a voz, sobrancelha sobe no "nenhum" |
| s2 | Vó | birra | braços cruzados, bico, olhar de lado |
| n6 | Doutor | olhos arregalados ao encolher | boca "o" no GLUP |
| n7 | Doutorzinho | curtindo | deitado na manga-boia, braços atrás da cabeça |
| n9 | Gota de leite | vilã | sobrancelhas em V, sorrisinho maldoso |
| n10 | Vó | **cheiro de pum** | narina puxando a fumaça verde, olho lacrimejando, boca torcida, pele esverdeando |
| v3 | Vó | acusação teimosa | dedo apontando a manga, um olho fechado de nojo |
| n11 | Jurandir | choque olhando a mancha | olhos arregalados pra baixo, boca "o", manga parada na mão |
| m3 | Copo americano | desprezo | olho semicerrado, uma sobrancelha erguida |
| s4 | Jurandir / Vó | alegria / vó cede e ri | olhos fechados de felicidade; vó sorri banguela |

## CENÁRIO POR PLANO (para o agente LOW POLY 2 GRÁFICO)
- **Quintal de vó**: cimento vermelho, pé de manga gigante, mesinha xadrez com copo americano e garrafa de leite, cadeira de fio, varal, galinha, caramelo, filtro de barro, caixa d'água, bicicleta. Paleta laranja-manga + verde-folha + céu rosa de entardecer. **Novo objeto**: megafone de quermesse.
- **Cozinha de vó**: azulejo de florzinha, panela de pressão, geladeira antiga, **telefone de disco com fio enrolado**, liquidificador.
- **Estômago**: rosa-salmão com ácido verde-limão; pedaços de manga, ondas de leite, feijão de óculos.
- **Sala do doutor**: como sempre.

---

## CHECKLIST (15 itens do manual)

| # | Item | ✔ | Como |
|---|---|---|---|
| 1 | 1º segundo absurdo + movimento, sem fala, vale como capa | ✔ | Copo na boca + vó com chinelo + crash zoom |
| 2 | Pergunta cantada até 1,5 s, ≤ 6 palavras, escrita grande | ✔ | "Manga com leite... mata?" (4 palavras, 1,0 s) |
| 3 | Identificação / absurdo | ✔ | Mito nº 1 de vó brasileira |
| 4 | Meme de reação antes dos 10 s | ✔ | Caramelo "É o quê?!" a ~7,4 s |
| 5 | Loop aberto antes dos 25 s, fechado depois | ✔ | "Ele vai beber" (17 s) → silêncio → "Tô vivo?" (23 s); o porquê só fecha no estômago (30–42 s) |
| 6 | Corte a cada 1–2 s, virada a cada 5–7 s | ✔ | 26 planos em ~53 s; viradas: megafone, telefone, 67, câmera lenta/CCTV, MITO, pílula, liquidificador, pum, mancha |
| 7 | Protagonista novo, nome de tio, 3 traços, caretas por fala | ✔ | Jurandir Mangueira (bigode amarelo, regata, 67 anos) + tabela de caretas |
| 8 | Cenário e paleta novos, nostálgico BR | ✔ | Quintal de vó laranja/verde/rosa |
| 9 | 3+ cantadas, ≤ 2,5 s, depois de deixa | ✔ | 4 partes em autotune + coral; s3 depois de "todo dia:" |
| 10 | Efeitos de voz + fala de meme de bicho/objeto | ✔ | Só 2 efeitos (megafone `v1`, telefone `v2`), como o usuário pediu; caramelo, galinha, copo |
| 11 | Fato verdadeiro, incerteza dita | ✔ | "Nenhum estudo mostrou"; lactose como causa; origem colonial fora |
| 12 | Frases curtas, números, punch no fim | ✔ | Maior fala: 11 palavras; "67 anos", "Alô, padre?", "Abram as janelas" |
| 13 | 2 comentáveis + nome no refrão final | ✔ | "FOI O LEITE, VÓ 😭" e "SUA VÓ TAMBÉM JURAVA?"; "Manga com leite, Jurandir!" |
| 14 | Loop + 48–58 s | ✔ | Último quadro = primeiro; ~53 s estimado (se passar de 56 s: encurtar o silêncio para 0,8 s e cortar `n8` para "E o Brasil toma:") |
| 15 | Diretrizes / direitos / créditos | ✔ | Sem drogas/álcool, nudez ou ódio; memes refeitos com nossas vozes; nada de ElevenLabs |

## SUGESTÃO DE LEGENDA (palavras-chave no início)
"Manga com leite faz mal? Mito ou verdade que toda vó brasileira jura… a ciência responde. #mitoouverdade #curiosidades #vocesabia #ciencia #mangacomleite #aprendanotiktok #humorbr #lowpoly #nostalgia"

---

## Revisão da Larissa (2026-12-22)
Roteiro aprovado com ajustes. A estrutura (gancho, meme aos ~7 s, viradas, loop) já estava boa e não mexi nela.

**O que mudou e por quê**
1. **Ciência, `n9`**: era "se a barriga roncar, é o leite". Isso exagera, porque só acontece com quem tem intolerância. Ficou "E mais: deu piriri? Pode ser lactose. Com ou sem manga." O texto na tela mudou junto: **PIRIRI? → INTOLERÂNCIA À LACTOSE → COM OU SEM MANGA**.
2. **Ciência, `n7`**: era "o ácido bate tudo". Quem bate e mistura é o músculo do estômago; o ácido e as enzimas digerem. Ficou "Aqui o **estômago** bate tudo...".
3. **Ciência, `n5`**: "que isso faz mal" virou "que **a mistura** faz mal". Com "isso" dava a entender que o leite nunca faz mal a ninguém, e faz para intolerantes e alérgicos à proteína do leite (APLV).
4. **Diretrizes, `k1`**: "Hoje eu bebo" é bordão de bebida alcoólica e o algoritmo pode ler como álcool. Ficou "Hoje eu **misturo**. Pela ciência!", que também combina mais com o mito.
5. **Religião, `v2`**: a ligação pro padre continua, porque é piada com o exagero da vó e não com a fé. Tirei o sinal da cruz (a vó agora se abana com o pano de prato e põe a mão no peito) e o sino de igreja (agora é um violino dramático curtinho). Assim ninguém lê como deboche de gesto religioso.
6. **Regra do doutor, `s3`**: tirei o "doutorzinho surfando no copo" na cozinha. Fora da sala ele só aparece dentro do estômago, depois da pílula, que é a mesma regra do vídeo do xixi. No lugar, a galinha bica o copo.
7. **Duração e TTS**: o texto tinha 144 palavras, que davam ~56 s pela régua do vídeo anterior (169 palavras = 67 s), no limite. Agora tem **135 palavras (~53,5 s)**:
   - `v2`: "Alô, padre? O Jurandir vai misturar!" O plano já mostra o que ele vai misturar.
   - `n8`: "E o Brasil toma todo dia:"
   - `n2`: "Seu Jurandir Mangueira. Sessenta e sete anos..." O cartão na tela já apresenta o personagem.

**Conferido e mantido**
- Nenhuma fala do narrador passa de 10 palavras. Os números estão por extenso ("Sessenta e sete").
- "Aura" é palavra do português e não deve dar problema.
- **"Six seven!"** (`m2`): o Fish multilíngue costuma pronunciar bem. Se sair "sics sevén" estranho, trocar o texto por "Siks séven!". O texto na tela continua **6 7**.
- Megafone (`v1`) e telefone (`v2`) aparecem só 1 vez cada. O resto é voz normal.
- As 4 cantadas usam autotune + coral (efeito principal). O número de notas das melodias bate com as sílabas: s1 7, s2 5, s3 7, s4 8.
- `falas_manga.json` e a tabela batem: 23 falas, mesmos ids, mesma ordem, vozes PT, VALDO, NEIDE e CRIA.
- A origem colonial do mito fica fora, porque não tem comprovação.
- Fontes da checagem:
  - Prefeitura de SP e Tua Saúde (no `tendencias.md`)
  - [Guia da Semana](https://www.guiadasemana.com.br/bem-estar/noticia/mitos-e-verdades-sobre-o-leite): "não há comprovação científica"
  - [Vitat](https://vitat.com.br/leite-faz-mal/): intolerância vem da pouca lactase

---

## AÇÕES CORPORAIS EXAGERADAS POR FALA (para o agente de animação — "personagem mais vivo")
Regra: antecipação → ação → exagero → volta (agacha antes de pular, quica depois de cair). Expressão no máximo.

| Fala | Personagem | Ação do corpo |
|---|---|---|
| plano 0 | Jurandir | corpo inclinado pra frente, pescoço esticado igual tartaruga indo pro copo; quando vê o chinelo, **ombros sobem até a orelha** |
| plano 0 | Vó | **arremesso de chinelo** com o corpo todo (pé de trás levanta, braço gira 2 voltas antes de soltar) |
| s1 | Doutor | dança emo exagerada: bate cabeça, franja voando, aponta pra câmera no "MATA?" |
| v1 | Vó | **pula na ponta dos pés** a cada palavra, megafone tremendo, coque balançando, dentadura escapando 1 cm |
| m1 | Caramelo | **pulo de susto com as 4 patas no ar**, rabo reto, cai de costas |
| v2 | Vó | anda em círculo com o fio do telefone se enrolando nela; sinal da cruz 3 vezes rápido |
| n2 | Jurandir | joinha com o braço todo esticado, **barriga balançando**, pisca com o rosto inteiro apertado |
| m2 | Galinha | asas alternando pra cima e pra baixo (gesto do 67), pescoço indo pra frente e pra trás |
| n3 | Jurandir | **mãos tremendo** segurando o copo, joelhos batendo um no outro, olhar de canto pra vó |
| k1 | Jurandir | **sobe na cadeira de fio** (ela entorta), ergue o copo como taça de Copa, peito estufado |
| n4 | Jurandir / Vó | ele vira o copo inclinando o corpo pra trás até quase cair; ela **cai de joelhos** em câmera lenta, braços pro céu |
| silêncio | Jurandir | **duro feito estátua**, olhos espremidos, só o bigode treme |
| k2 | Jurandir | abre um olho, depois o outro, apalpa a barriga, **pula de alegria** e bate o calcanhar no ar |
| n5 | Doutor | bate o carimbo MITO com o braço todo, o quadro treme |
| s2 | Jurandir / Vó | ele samba em volta dela; ela de braço cruzado, batendo o pé e virando a cara a cada volta |
| n6 | Doutor | engole a pílula jogando a cabeça pra trás, **encolhe girando** igual pião |
| n7 | Doutorzinho | deitado na manga-boia, perna cruzada, depois quase cai quando o ácido faz onda |
| s3 | Vó / Jurandir | os dois viram a vitamina juntos, **bigode de leite** no Jurandir, ela arrota sem querer e tampa a boca |
| n9 | Gota de leite | se infla como vilão, braços cruzados, risada maligna sem som |
| n10 | Jurandir | **empina o bumbum pra trás, se abaixa um pouco, solta o PRRT** (o corpo dá um tranco), cara de alívio |
| n10 | Vó | narina puxando a fumaça verde, **cambaleia pra trás**, se apoia no varal |
| v3 | Vó | aponta a manga com o braço tremendo, outro braço tampando o nariz, um olho fechado |
| n11 | Jurandir | olha a mancha, **abre os braços em câmera lenta**, joelhos dobrando, boca "o" |
| m3 | Copo americano | gira devagar pra encarar a mancha, inclina igual quem julga |
| s4 | Todos | samba em fila embaixo da mangueira; o caramelo de pé nas patas de trás; a vó por fim ri e joga o chinelo pro alto |


---

## VIRADA DA MAIONESE — 2ª metade (2026-12-22, aprovada pelo Thiago; substitui tudo de `n6` em diante nas seções acima)
1ª metade intocada (já gravada): `s1 n1 v1 m1 v2 n2 m2 n3 k1 n4 k2 n5 s2`. Falas novas: `n21 s5 v4 n22 n23 n24 n25 n26 n27`. Reaproveitadas (mesmo texto já gravado): `v3`, `s4`. Saíram: `n6–n11`, `s3`, `m3`.
Total: 24 falas, 144 palavras → estimado ~53–55 s. Se passar de 56 s: cortar `v4` ("Eu sabia!") e encurtar `n21` para "Mas o perigo da ceia é...".
Sem efeito de voz novo (megafone e telefone já usados). Tela limpa: **1 texto por plano**.

### Melodia nova (formato `MELODIA` do `canto.py`, coral)
```python
"s5": [E3, G3, E3, G3, A3, G3, ("*", C4, 1.3, A3)],   # Ma-io-ne-se no ca-LOOOR! (sobe no fim = vilão chegando)
# s2 e s4 continuam com as melodias de cima.
```

### Caretas + corpo (2ª metade)
| Fala | Personagem | Rosto | Corpo |
|---|---|---|---|
| n21 | Vó | emburrada → olho estreito de "eu avisei" | vira a cabeça devagar, braços ainda cruzados, bate o pé |
| s5 | Maionese | vilã: olhos vermelhos, sorriso de dentes pontudos | sobe da travessa se esticando, "braços" de maionese abrindo |
| v4 | Vó | triunfo, boca escancarada | **pula** com os dois pés, aponta o chinelo como espada |
| n22 | Bactérias | carinhas felizes de festa | se multiplicam pulando, chapéu de festa |
| n23 | Jurandir | pânico, olhos saltando | **corre de joelhos altos** com a travessa, escorrega no cimento e salva no último segundo |
| n24 | Ovo cru | olhinhos maus, sobrancelha em V | racha e "sorri" pela rachadura |
| n25 | Doutorzinho | relaxado, piscadinha | deitado na manga-boia, perna cruzada; se assusta quando a gota de leite passa |
| n26 | Jurandir / Vó | ele alívio; ela nojo máximo | ele **empina o bumbum, se abaixa e dá um tranco**; ela puxa a fumaça pela narina e **cambaleia** até o varal |
| v3 | Vó | teimosa, um olho fechado, lágrima | aponta a manga com o braço tremendo, outra mão tapando o nariz |
| n27 | Jurandir / Vó | ele orgulhoso; ela desconfiada → aceita | ele fecha a geladeira com o bumbum; ela cheira o copo e toma de canudinho |
| s4 | Todos | felizes | samba em fila; a vó joga o chinelo pro alto (é o chinelo do loop) |

### Checagem da ciência (fontes)
- **Manga com leite não faz mal**: Prefeitura de SP e especialistas (ver `tendencias.md`/`buscas_brasil.md`). ✔
- **Lactose**: desconforto/diarreia pode vir da intolerância à lactose, com ou sem manga. ✔ (dito como "pode ser").
- **2 h fora da geladeira, 1 h acima de 32 °C (90 °F)**: USDA/FSIS — alimento perecível não deve ficar mais de 2 h na "zona de perigo" (4–60 °C) e 1 h quando passa de 32 °C; vale para pratos com maionese. ✔ [USDA](https://www.usda.gov/article/serve-summer-safe-food-safety-tips-usda) · [FSIS](https://www.fsis.usda.gov/news-events/news-press-releases/usda-urges-consumers-keep-clear-danger-zone-summer) · [FoodSafety.gov](https://www.foodsafety.gov/blog/keep-food-cool-summer-avoid-foodborne-illness)
- **Bactérias dobram em até ~20 min** na zona de perigo: FSIS/USDA ("doubling in as little as 20 minutes"). ✔ Dito como "até", no texto da tela.
- **Maionese caseira com ovo cru → risco de salmonela**: Ministério da Saúde cita molhos com ovo não pasteurizado em surtos de salmonelose; ovo pasteurizado reduz o risco. ✔ Dito como "pode trazer", sem marca, sem alarmismo. [gov.br/saude](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/d/dtha/mitos-e-verdades/comer-massa-de-bolo-crua) · [Tua Saúde 20/12/2026](https://www.tuasaude.com/news/2026/12/20/maionese-fora-geladeira-carnes-alerta-intoxicacao-alimentar-festas/)
- Não afirmamos que maionese industrializada é perigosa (geralmente usa ovo pasteurizado); o risco dela é ficar no sol, como qualquer prato perecível.

### Checklist (2ª metade + vídeo inteiro)
1–5 ✔ intocados (gancho, coral 1 s, É o quê, loops HP/"ele sobrevive?"). 6 ✔ virada a cada ~3 s na 2ª metade (vó → maionese vilã → bactérias → corrida → ovo → barriga → pum → moral). 7 ✔ caretas/corpo acima. 8 ✔ quintal + mesa da ceia no sol (paleta igual). 9 ✔ 3 cantadas em coral (s1, s2, s5) + s4 final = 4. 10 ✔ nenhum efeito novo; vilã maionese + vó como reação. 11 ✔ fontes acima. 12 ✔ falas ≤ 10 palavras. 13 ✔ comentáveis "FOI O LEITE, VÓ 😭" e "SUA VÓ TAMBÉM JURAVA?". 14 ✔ termina no chinelo girando = plano 0; ~54 s. 15 ✔ sem marca, sem alarmismo, sem drogas.
