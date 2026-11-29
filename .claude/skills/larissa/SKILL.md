---
name: larissa
description: Faz shorts verticais 9:16 de história (15 s a 10 min) no estilo APROVADO pelo usuário — bonecos 2D de cabeça branca com contorno preto grosso, rosto normal e sério, braços e pernas em curva, gestos e andar realistas, física de objetos — sobre CENÁRIO 2D PINTADO EM CAMADAS com paralaxe (rápido: ~0,22 s por quadro). Referência de estilo: os 3 MP4 que o usuário mandou (batida na árvore, bomba do samurai, segundo saque no velho oeste). Use quando o usuário pedir "usa a Larissa", "faz no estilo da Larissa", "faz um vídeo contando a história de…", "igual ao vídeo do café", ou continuar a série.
---

# Larissa — vídeos de história no estilo aprovado

Projeto de exemplo aprovado: **`projeto/cafe2d/`** (cena da varanda do vídeo "A história do café", aprovada como
"tá ótimo, excelente"). Bonecos e movimento aprovados em `projeto/cafe/` (vídeo do café v1, 20 s). Estudo dos MP4:
`references/estudo_realista_3videos.md` e `references/estudo_animacao_shorts.md`.

## O que o usuário aprovou (seguir sempre)
1. **Cenário 2D pintado em camadas** (não 3D: o 3D leva ~6,5 s/quadro, o 2D ~0,22 s). Planos pintados em metros a
   profundidades z (céu, morros, árvores, casa, varanda, capim na frente), paralaxe real, chão em faixas de perspectiva,
   desfoque por distância ao foco, luz quente de um lado + vinheta. Motor: `projeto/cafe2d/src/motor2d.js`;
   pinturas: `projeto/cafe2d/src/pintura.js`; cena modelo: `projeto/cafe2d/src/teste.js`.
2. **Boneco** (`projeto/cafe2d/src/boneco.js`): cabeça redonda branca; **rosto normal e um pouco sério** — nada de
   cara boba, fofa ou bochecha rosada (`rubor: 0`); olhos = bolinha branca com **anel preto** e pupila; sobrancelhas
   grossas; **contorno preto GROSSO** (cabeça 11 px, corpo 10,5, membros w+13, tinta `#121118`); braços e pernas =
   **uma curva só** (sem quina, sem "W"), contorno preto + miolo escuro; mão = bolinha; pé = bolinha esticada.
   Figurinos de época em `figurinos.js` (sargento, soldado francês, esposa com saia rodada e penteado alto).
3. **Gestos** com cinemática inversa: `gestoD/gestoE` = "queixo" (pensando), "boca" (susto), "cabeca" (mãos na
   cabeça), "chapeu". A mão vai ao **mesmo lado** do rosto; cotovelo para baixo (queixo/boca) ou para fora (cabeça).
4. **Andar realista** `passo(P, t, v, dir, correndo)`: pé de apoio plantado (passada = velocidade real), joelho dobra
   na passada, quadril sobe na passagem e desce no contato, braços ao contrário com atraso. De frente, um joelho sobe
   por vez sem cruzar. Nunca passos travados.
5. **Micro-movimentos**: respirar, piscar a cada ~3 s, cabeça com atraso/mola (`cab`), tremer de susto, suar,
   recuar um passo, olhar para os lados. Toda ação termina numa reação contínua.
6. **Física**: tudo função do tempo; quedas aceleram (u²) e quicam; pêndulo amortecido (cadeados); objetos passam
   de mão em mão num arco; `simular()` em `util.js` para quiques com atrito.
7. **Câmera**: golpes que saem rápido e freiam (`chaves()` — 88 % em ~0,55 s, depois desliza), nunca parada; dissolve
   curto (~5 quadros) entre cenas; tremida nos impactos. Retrato 9:16 é estreito: plano aberto = câmera bem longe.
8. **Luz/cor** (medidas nos MP4): brilho mediano ~0,50, sombras escuras e frias, luzes quentes, sem exagero de brilho.
9. **Legenda**: 1–2 palavras por vez, Montserrat 800 branca com contorno preto, a ~69 % da altura.
10. **Som**: voz na frente; violão/marimba leve por baixo; whoosh em cada golpe de câmera; efeito em cada contato;
    final em −14 LUFS. Exemplo: `projeto/cafe/som/som.py`.
11. **Voz**: SEMPRE a voz clonada do próprio usuário (amostra de referência: 58 s de fala limpa, enviada por ele em
    28/11/2026). Como ele faz os vídeos:
    - **Narração pronta (o jeito de sempre):** ele gera a narração com a voz clonada dele (ElevenLabs) e manda o MP3,
      como em `projeto/public/trincheiras_narracao.mp3`, `ww2_narracao.mp3` e `narracao.mp3` (Lampião). Usar intocada.
    - **Eu gero:** ElevenLabs com o ID da voz dele (`templates/palito/ferramentas/voz.py roteiro.txt --voz <ID> --custo`;
      chave só no `.env`, pedida por formulário seguro, nunca no chat). Uso comercial liberado no plano pago.
    - **Prévia offline (só teste, licença NÃO comercial):** XTTS-v2 (coqui-tts num venv Python 3.11 com uv,
      `torch<2.9`, `transformers<4.57`, `HF_HUB_DISABLE_XET=1`, `COQUI_TOS_AGREED=1` só com o ok do usuário) com a
      amostra de referência em mono 24 kHz. O modo Auto da sessão bloqueia esse comando: pedir para trocar para
      "Accept edits" e aprovar.
    - A amostra NÃO vai para o git (repositório público = qualquer um clonaria a voz). Fica fora do repo; se a sessão
      nova não tiver, pedir para ele mandar o áudio de novo.
    - Antes do vídeo longo: prévia de ~10 s com a voz (resumo da história) para ele aprovar a narração.
    - Sem voz nenhuma: Piper `pt_BR-faber-medium` só para acertar a sincronia, avisando, e trocar depois.
    Tempos das palavras com faster-whisper (`HF_HUB_DISABLE_XET=1`, áudio passado como array numpy).

## Passo a passo
1. **História**: fato real e visual; roteiro ~3,2 palavras/s; mostrar ao usuário antes. Fatos conferidos.
2. **Voz** → `som/voz.wav` + `som/palavras.json`.
3. **Cenas**: uma por frase; para cada uma, planos pintados (pintura.js), posições dos bonecos, chaves de câmera nas
   palavras-chave, gestos e física. Copiar `projeto/cafe2d/` para `projeto/<nome>/`.
4. **Conferir** com fotos: `TMPDIR=/tmp/rt node templates/palito/ferramentas/render_playwright.mjs cena out/f --fotos 1.0,2.5,...`
   (caminho curto no TMPDIR senão o Chromium cai) e montar folha com ffmpeg `hstack`; olhar cada uma.
   Poses novas: folha de teste 2D só do boneco (sem cenário) com Playwright, como em `/tmp/rt/teste/`.
5. **Render**: `node templates/palito/ferramentas/render_playwright.mjs cena out/video-mudo.mp4` (bundle antes com
   `../node_modules/.bin/esbuild src/<cena>.js --bundle --format=esm --outfile=cena/js/cena.js`); som com
   `python3 som/som.py`; juntar e `loudnorm=I=-14:TP=-1.5:LRA=7`.
6. **Vídeos longos (10 min)**: render em pedaços (`--de/--ate`), dá para dividir entre várias sessões; ~1 h no 2D.
7. Mandar o vídeo ao usuário (ele usa só o celular) e listar com honestidade o que está diferente dos MP4.

## Cuidados aprendidos
- Colunas/objetos em primeiro plano escondem personagens: conferir com fotos.
- Personagem em piso elevado precisa do piso desenhado (quadrilátero em perspectiva), senão flutua.
- Tinta de luz forte deixa a cabeça bronzeada: usar tons claros (`#fff3e4`).
- Não copiar personagens, cenários ou frases dos MP4 de referência: só o estilo.

## Vídeo longo de exemplo: Canudos (`projeto/canudos/`, ~14 min, 111 frases, 116 planos)
- Estrutura reaproveitável: `src/sertao.js` (céus por clima, serra, caatinga, mandacaru, casa de taipa, igreja,
  palácio, bandeira, canhão, fumaça, fogo), `src/figurinos.js` (Conselheiro, sertanejos, soldados, oficiais,
  políticos), `src/planos.js` (16 tipos de plano: vila, retrato, marcha, procissão, pregação, governo, família,
  construção, emboscada, batalha, queda, símbolos, papel, cerco, céu, contraste) e `src/filme.js` (ROTEIRO =
  [parte, tipo, opções, palavra de corte]). Novo vídeo = trocar o roteiro, as partes e a lista ROTEIRO.
- **Câmera por foco** (`camera()` em `base.js`): cada chave tem `fy, fz, yf` = o ponto (altura fy, profundidade fz)
  cai na altura yf da tela. Sem isso a câmera alta olha só para o céu.
- **9:16 é estreito**: a 7 m da câmera só cabem ±1,4 m de largura (fov 40). Grupos: câmera a 8–14 m; retrato a ~3 m
  com fy ≈ 1,1–1,3 (a cabeça do boneco fica a 1,28 m do chão). A deriva da câmera é proporcional à distância.
- Multidão: sprite em cache por pose (12 fases do passo) quando o boneco é pequeno na tela.
- **Voz XTTS frase por frase**: o modelo às vezes fala "ponto" ou inventa sons depois da última palavra.
  `som/montar_voz.py` alinha a transcrição (faster-whisper) com o roteiro, escolhe a tomada com o texto completo e
  sem sobra, e corta 0,14 s depois da última palavra. Se ainda sobrar, gerar de novo SEM o ponto final no texto.
  Anos por extenso no texto falado (1897 → "mil oitocentos e noventa e sete"); a legenda mostra o número.
- Ordem: partes → voz (2 tomadas, ~7 s cada) → montar_voz → fotos de conferência → `som/som.py` → render em 4
  pedaços paralelos (`--de/--ate`, ~0,25 s/quadro cada) → juntar com o mix → −14 LUFS.
