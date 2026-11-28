# Estudo 4: o visual "mundo realista + boneco chapado" (3 shorts de referência, 22–29 s, 1080x1920, 30 fps)

Os mesmos três shorts dos estudos 2 e 3 (batida na árvore, a bomba que não explodiu, o segundo saque), agora estudados
para copiar o **gráfico**, que ficou longe nas tentativas anteriores (motor `batida`: mundo toon com contorno).
Estudados a 2 quadros/s no vídeo inteiro e a 10 quadros/s nos trechos de física (bomba rolando, batida, tiro,
saque, voos de câmera). Daqui vêm técnicas, nunca personagens, cenários ou frases.

Motor que aplica isto: `projeto/lampiao-ref/` (three.js puro + postprocessing, render com `render_playwright.mjs`).

## 1. Números medidos
| | Batida | Bomba | Saque |
|---|---|---|---|
| Duração | 28,0 s | 22,8 s | 29,2 s |
| Volume | −13,9 LUFS, LRA 2,2 | −13,7 LUFS, LRA 1,7 | −14,0 LUFS, LRA 2,0 |
| Cortes secos | 6 (plano médio 4,5 s) | 5 (3,9 s) | 3 (4,8 s) |
| Golpes de câmera | 1 a cada 0,8–1,5 s | idem | idem |

Quase não há corte seco: a câmera **voa** de um enquadramento ao outro (recuo + subida em ~14 quadros com freada
expo) e as trocas de lugar são **dissolves de 4–5 quadros**. Um "plano" de 9 s é na verdade 6–8 golpes seguidos.

## 2. O mundo (o que faz parecer "caro")
- **Sem contorno no cenário.** Só os bonecos têm linha. O mundo é PBR: luz do sol forte e quente de um lado,
  sombras suaves e longas, céu azul saturado com nuvens de algodão bem brancas, neblina azulada na distância.
- **Nada liso:** chão coberto de capim instanciado (milhares de tufos de lâminas finas, base escura, ponta clara,
  balançando no vento); estrada com textura, sulcos e borda que some no mato; pedrinhas.
- **Árvore herói:** tronco de casca com relevo, galhos curvos, copa de milhares de cachos de folhas recortadas,
  iluminada como uma esfera (topo claro, embaixo escuro) — é o elemento que mais "vende" o realismo.
- **Profundidade:** fundo SEMPRE desfocado nos planos médios e closes (bokeh forte); planos de drone nítidos.
- **Cor:** saturação alta (+25–30 %), contraste leve, bloom só nas luzes (fogueira, sol, lua). À noite: céu azul
  frio, chão quente iluminado pela fonte de luz visível (fogueira/lua).

## 3. Os bonecos
- Cabeça redonda grande **branca** (não cor de pele), sombreado suave embaixo/direita, contorno escuro fino
  (~2,7 % do diâmetro).
- Corpo de feijão estreito (largura ≈ 0,55× a cabeça, altura ≈ 1×), roupa de cor forte **com textura** (listras finas,
  botões, cintos), braços e pernas de palito escuros, mãos de bolinha, pés curtos virados para onde olha.
- Altura total ≈ 3,3 cabeças. Ficam como cartão no mundo 3D, olhando para a câmera, **com sombra real no chão**.
- Perfil: o rosto inteiro desliza para o lado (olhos e boca), o corpo continua de frente.
- Rosto muda a cada 0,5–1,5 s (olhos ponto/meia-pálpebra/choque/espiral; sobrancelha faz metade da emoção).
- Extras: gota de suor, estrelinhas girando, bochecha corada.

## 4. Física (medida a 10 quadros/s)
- **Rolar/arremessar (bomba):** antecipação de ~8 quadros (braço vai para trás, corpo inclina), soltura em 1–2
  quadros, acompanhamento. A câmera **corta para trás do objeto** e o segue enquanto ele se afasta; giro = distância/raio.
- **Batida:** o carro para em ~3 quadros, traseira levanta e cai, pneu voa e rola, folhas caem, poeira.
- **Bala:** câmera acompanha a bala de perto (dissolve de 4 quadros), câmera lenta, rastro de luz.
- **Quedas:** o corpo tomba acelerando (u²) e quica pouco; poeira no toque; estrelinhas depois.
- Tudo com gravidade 9,8 m/s², quiques com restituição 0,3–0,45 e atrito — no nosso motor isso é a função
  `simular()` (passo fixo de 1/600 s pré-calculado, depois amostrado pelo tempo).

## 5. Som
Voz na frente o tempo todo; música leve e saltitante (marimba/pizzicato) por baixo; whoosh em cada golpe de câmera;
efeito em cada contato (passos, tapa, toc, baque, boing cartunesco); no clímax a música **corta seco** e entra um
boom grave. Final em −14 LUFS com pouca variação (LRA ~2).

## 6. Legenda
Uma a duas palavras por vez (palavra curta vai junto da seguinte), branca, fonte grossa arredondada (Montserrat
ExtraBold), contorno preto e sombra suave, centralizada a ~69 % da altura. Troca exatamente na palavra, sem animação.

## 7. Como fazer aqui (receita do `lampiao-ref`)
1. Voz: `som/voz.wav` + tempos das palavras (faster-whisper com `HF_HUB_DISABLE_XET=1`, áudio passado como array).
2. Cena: `src/main.js` (planos, câmera `camKeys`, física), `src/mundo.js`, `src/boneco.js`, `src/texturas.js`.
3. `../node_modules/.bin/esbuild src/main.js --bundle --format=esm --outfile=cena/js/cena.js`
4. Fotos: `node ../../templates/palito/ferramentas/render_playwright.mjs cena out/fotos --fotos 0.5,2.2,...`
   (use `TMPDIR=/tmp/rt`: caminho longo derruba o Chromium com "Socket path too long").
5. Vídeo: o mesmo sem `--fotos` (~7 s/quadro em 1080x1920 na nuvem); som: `python3 som/som.py`; juntar e
   `loudnorm=I=-14:TP=-1.5:LRA=7`.

## Cuidados aprendidos
- Retrato 9:16 tem campo de visão horizontal estreito (fov 40 vertical ≈ 23° horizontal): confira com projeção
  quem cabe no quadro antes de renderizar (um soldado "sumiu" por estar na borda).
- Cartão que tomba no próprio plano afunda metade no chão: levante ~0,34 m quando deitado.
- Luz pontual da fogueira em capim com normal para cima vira tapete laranja: alcance curto e intensidade baixa.
- Manchas de mato pintadas no chão só de longe (some a menos de ~20 m da câmera), escuras e saturadas; claras
  demais parecem neve.

## 8. Luz e cor medidas pixel a pixel (2ª rodada, sem a faixa da legenda)
| | luma p5/50/95 | saturação média / p90 | sombras (RGB) | meios | luzes |
|---|---|---|---|---|---|
| Batida (dia) | 0,14 / 0,50 / 0,86 | 0,31 / 0,63 | 37,40,33 | 128,127,110 | 226,222,212 |
| Bomba (noite) | 0,13 / 0,26 / 0,65 | 0,37 / 0,66 | 35,32,43 | 76,64,74 | 195,182,162 |
| Saque (sol/pôr do sol) | 0,17 / 0,55 / 0,83 | 0,44 / 0,78 | 60,43,59 | 127,141,163 | 225,216,198 |
| Nosso 1º teste | 0,24 / 0,66 / 0,84 | 0,46 / 0,92 | 105,67,24 | 181,166,136 | 232,217,192 |
| Nosso após ajuste | 0,12 / 0,47 / 0,67 | 0,51 / 0,84 | 58,38,18 | 132,119,95 | 191,179,153 |

**O que faz parecer real (e como fazemos):**
- **Sombras escuras e frias**, nunca alaranjadas: pouca luz de ambiente (hemisfério ~0,35, IBL ~0,3) e split toning
  (sombras × [0,8 0,9 1,24]). Ambiente forte demais = imagem lavada, sem volume.
- **Luz de ambiente fotografada (HDRI)** para reflexos e preenchimento: `quarry_01` (dia) e `spruit_sunrise`
  (amanhecer), baixados do repositório do three.js no GitHub (a Poly Haven está bloqueada nesta rede).
- **Perspectiva aérea**: névoa pela profundidade real, quente na direção do sol e fria do lado oposto (`Atmosfera`).
  Forte demais (>0,6) deixa tudo leitoso.
- **O boneco recebe luz**: material Lambert + parte emissiva (0,85). De frente para o sol fica branco; contra a luz
  fica azulado; na sombra da árvore escurece; perto da fogueira, quente. Recebe e projeta sombra.
- **Poeira no ar** pegando a luz (pontos aditivos perto da câmera), principalmente contra o sol.
- Tone mapping NEUTRAL + curva em S própria; ACES deixava os brancos do boneco cor de creme.
- Falta para chegar mais perto: oclusão de ambiente (contato), raios de sol volumétricos e modelos fotoescaneados
  (precisam de acesso à Poly Haven / ambientCG).
