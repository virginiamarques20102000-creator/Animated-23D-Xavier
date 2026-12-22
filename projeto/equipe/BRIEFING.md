# BRIEFING DA EQUIPE — canal "Ciência Emo" (TikTok / Reels / Shorts)

Leia isto inteiro antes de trabalhar. Responda sempre em português do Brasil.

## O canal
Shorts verticais 9:16 (1080×1920), 40–60 s, de **ciência engraçada** (mitos e curiosidades do corpo/mundo)
em **3D low poly estilo PS1/PS2**, clima **nostálgico/dreamcore**, humor brasileiro escrachado (peido, cocô,
xixi, memes). Partes **cantadas** com autotune (WORLD) + efeito **coral**, com batidinha por baixo.
- **Apresentador FIXO = o Doutor Emo** (`criaEmo({ jaleco: true })` em `projeto/chiclete/src/emo.js`):
  franja emo com mecha roxa, delineador, boca roxa com piercing, jaleco branco, camiseta de caveira,
  estetoscópio, crachá "DR. EMO". **A APARÊNCIA DELE NUNCA MUDA.** Ele só narra de outro lugar (sala dele).
- **Cada vídeo:** protagonista NOVO e esquisito (nome brasileiro engraçado), cenário NOVO, paleta de cores NOVA.
- Começa com uma **pergunta esquisita CANTADA em coral** pelo doutor + algo absurdo e um meme ("É o quê?!")
  **antes dos 10 s**. Corte de plano a cada ~1–2 s, soco de zoom, whoosh, onomatopeias grandes em pixel.
- Fatos têm que ser **verdadeiros** (se a ciência não tem certeza, dizer isso).

## Vídeos já feitos (não repetir tema/cenário)
chiclete (7 anos na barriga, dreamcore roxo), cocô quadrado do vombate (Austrália/sonho), peido na ceia de
Natal (sala de jantar anos 90, Tia Neide), arrepio do xixi (banheiro de posto, Seu Valdomiro, verde-água+amarelo).

## Onde está o código (repositório /home/user/Animated-23D-Xavier)
- Projeto mais recente e completo (copiar como base): `projeto/xixi/`
  - `falas.json` + `tts.py` (vozes Fish Audio), `canto.py` (autotune WORLD + coral, aprovado), `mix.py`
    (linha do tempo, efeitos sonoros sintetizados, batidinha, gera `audio.wav` + `cena/dados.js` com tempos T
    e envelope ENV da boca), `musica_nost.py` (trilha), `src/filme_xixi.js` (planos/câmera/textos),
    `src/posto.js` (cenário + personagem), `src/rostofoto.js` (rosto "foto" atual), `src/anima.js`
    (animações GLB transferidas pros bonecos), `src/pos.js` (pós-processamento).
- Motor low poly: `projeto/ps1b/src/motor.js`, corpo/boca/olhos: `projeto/ps1b/src/boneco.js`.
- Efeitos de voz atuais: `projeto/chiclete/efeitos_canto.py` (robo, vibrato, esquilo, monstro, coral, sirene,
  bebado, iodelei, vocoder) e `projeto/chiclete/voz_efeitos.py` (radio, abafado).
- Regras completas da série: `.claude/skills/ciencia-emo/SKILL.md`.
- Build: `cd projeto/chiclete && NODE_DEPS=/tmp/claude-0/s/130717451166/scratchpad/bld/node_modules ENTRADA=../<proj>/src/<filme>.js SAIDA=../<proj>/cena/app.js node build.mjs`
- Quadros de teste: `CENA=/home/user/Animated-23D-Xavier/projeto/<proj>/cena node render.mjs <pasta> --fotos 1,5,9`
  (Playwright Chromium já instalado; não reinstalar). Python tem numpy e pyworld.

## Regras ABSOLUTAS
- **NÃO gastar créditos do ElevenLabs** (nem TTS nem STT). Voz só Fish Audio (modelo grátis
  `s2.1-pro-free`, header `Authorization: Bearer x`) e só quando o coordenador pedir.
- Não clonar/imitar voz de pessoa real; não copiar rosto de pessoa real (só o ESTILO); não recriar personagem
  de jogo/filme existente; não usar áudio/arte com direitos autorais. Assets de fora só com licença livre
  (CC0, CC-BY, MIT, BSD, Apache) e com a licença anotada.
- Conteúdo para TikTok: humor escrachado sim, mas nada que derrube o vídeo nas diretrizes (sem apologia a
  drogas, sem nudez, sem discurso de ódio, sem perigo para crianças).
- Não fazer commit/push nem PR (o coordenador faz). Trabalhar só dentro da pasta indicada para você.
- Arquivos temporários: `/tmp/claude-0/s/130717451166/scratchpad/<seu-nome>/`.
