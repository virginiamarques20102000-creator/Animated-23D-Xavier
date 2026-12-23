# Vômito no Atlântico — lista de planos (plano novo; áudio pronto em ../audio.wav, tempos em ../cena/dados.js)
Regras: ZERO texto na tela · no espaço só existe a TERRA (sem Lua, sem estação) · Kevin GIGANTE ATRÁS da Terra,
debruçado, boca perto da superfície, vomitando no Atlântico · planos médios/abertos, câmera estável, nada de close colado,
nada de ponta-cabeça · último quadro = primeiro (loop). Estilo visual dos personagens/cenários: definido pelo outro agente.

| Tempo (s) | Fala (dados.js) | Plano |
|---|---|---|
| 0,00–4,15 | s1 cantado "E se o Kevin vomitasse no Oceano Atlântico?" | Espaço, Terra GRANDE no centro com o Atlântico de frente (América do Sul + África nítidas); Kevin gigante atrás, debruçado, boca logo acima da superfície; jato verde contínuo caindo no Atlântico (começa ~0,3 s; antes disso bochecha estufada). Órbita lenta (±0,2 rad) + push-in leve. **Este enquadramento = último quadro.** |
| 4,27–5,47 | n1 "Esse é o Kevin..." (1ª metade) | Plano médio do Kevin atrás da Terra (cabeça, ombros, braços abraçando o planeta), cara de ressaca, limpa a boca na manga. |
| 5,47–6,56 | n1 "...Comeu pastel de rodoviária." | Mesmo plano médio do outro lado; bochecha começando a estufar. |
| 6,56–7,36 | k1 KEVIN "Blééé!" (lip sync) | Golfada; câmera mergulha da órbita até o Atlântico: mancha verde orgânica se espalhando, vista de cima, nuvens. |
| 7,36–8,04 | m1 "É o quê?!" (voz fina) | Jangada no Ceará: pescador de frente, da cintura pra cima, rosto visível, onda verde chegando atrás. |
| 8,04–9,33 | n2 (1ª parte) | Plano aberto: nuvem de cheiro amarelada chegando à costa (falésias/coqueiros), pescador inteiro pequeno no quadro. |
| 9,33–11,37 | n2 (resto) | Pescador inteiro tampando o nariz, careta de nojo, inclinando pra trás. |
| 11,37–13,11 | x1 "Quem pediu macarronada?!" | Senta na jangada com prato de macarrão na mão (delírio), corpo inteiro. |
| 13,11–14,66 | n3 enguias | Mar dos Sargaços aberto (tapete dourado), enguias chegando. |
| 14,66–16,31 | n3 (resto) | Embaixo d'água: enguias + gosma verde chegando. |
| 16,31–17,56 | x2 "...e acham isso?!" | Enguia (plano médio), solta o buquê. |
| 17,56–19,06 | n4 suco gástrico | Recife de coral COLORIDO, água limpa, gosma verde flutuando. |
| 19,06–21,96 | n4 "...o mar tem bicarbonato" | A gosma chia em bolhas e encolhe até sumir (plano médio). |
| 21,96–25,03 | s2 cantado "O mar é antiácido!" | Golfinhos-rotadores saltando/girando em Noronha. |
| 25,03–27,81 | n5 tartaruga | Tartaruga de óculos boiando, plano aberto; joinha no fim. |
| 27,81–29,22 | n6 "Pra encher o Atlântico..." | Espaço: Kevin vomitando sem parar (plano largo, ângulo novo). |
| 29,22–33,23 | n6/n7 a conta | Aproxima do Atlântico: oceano gigante, a mancha quase não cresce. |
| 33,23–35,88 | toque + x4 MÃE (telefone, só voz) | Plano médio do Kevin: para de vomitar, olha pra cima assustado ao ouvir a mãe (sem celular na tela). |
| 35,88–36,78 | k2 KEVIN "Tô sem fome." (lip sync) | Plano médio, cara verde de enjoo. |
| 36,78–39,10 | n8 gás carbônico | Plataforma de petróleo ao entardecer, drone lento, fumaça. |
| 39,10–44,68 | n8 pH + n9 "conchas e corais já sofrem" | O MESMO recife colorido desbotando aos poucos (cores → branco, menos peixes, água mais cinza). |
| 44,68–46,31 | n10 "E a chuva? O vento traz..." | Espaço/aéreo: nuvens saindo do Atlântico e indo pro Brasil (sem o Kevin no quadro). |
| 46,31–47,75 | n10 (resto) | Laje em SP: Dona Rosilene inteira olhando o céu, nuvem chegando. |
| 47,75–48,88 | x5 "Vai chover vômito?!" | Rosilene inteira, mãos pro alto, assustada. |
| 48,88–50,53 | n11 evaporação | Diagrama visual (sem texto): só gotinhas limpas sobem do mar, a gosma fica. |
| 50,53–52,01 | n11 (resto) | Chuva limpa na laje, Rosilene sorri com a mão pra fora. |
| 52,01–54,17 | s3 cantado "Lava a boca, Kevin!" | Kevin atrás da Terra limpando a boca (plano médio). |
| 54,17–56,48 | n12 "E aí: você nadava nesse mar?" | Câmera recua do plano médio até o plano largo do início; bochecha volta a estufar → emenda no 0,0 s. |

Código: `espaco.js` (novo, não renderizado) tem a Terra só no espaço com jato contínuo + respingos + mancha orgânica
recortada nos continentes + nuvens indo pro Brasil, e o recife colorido (leques, galhos, cérebros, tubos, anêmonas, peixes,
raios de luz) com gosma que chia em bolhas e desbotamento por CO2. Kevin atrás da Terra: posar (coluna +0,85 rad, braços
abraçando o planeta) e depois transladar o boneco para a BOCA cair em (0; 1,2; 0,45) com Terra de raio 1 no centro;
plano largo = câmera (0; 0,62; 5,0) olhando (0; 0,68; 0), fov 45, Atlântico virado pra (0; 0,22; 1).
`filme_vomito.js` ainda é a versão REJEITADA (Lua/estação/textos) — reescrever com esta tabela no estilo novo.
