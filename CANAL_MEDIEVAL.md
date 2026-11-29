# Canal medieval (YouTube, inglês, 16:9): tudo o que foi feito e aprendido

Leia isto primeiro numa sessão nova. Branch: `ccr-f0cdad49-2mzomx`.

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

## Outros projetos desta sessão
- `projeto/medieval2d/`: motor 2D com chapéus medievais (crown, hood, nasal) e objetos de mão (coxa, taça, chifre, saco, tambor, flauta, frasco, sapato, vela). É o motor dos bonecos.
- `projeto/danca1518/`: versão de 3 min do mesmo tema, 100% 2D.
- `projeto/medieval3d/`: testes "The Poison Taster" (bonecos 3D simples e manequim com captura de movimento), descartados.
- `projeto/provador/`: primeiro teste em português, descartado.

## Lições
- Cenários repetidos incomodam o dono: variar lugar, ângulo e luz em todo plano. Interiores lisos parecem genéricos (usar pedra, estandartes, lareira).
- A expressão "feliz" de olho branco ficava estranha; nos bonecos 2D, usar fear/shock/shout para drama.
- Arquivo de vídeo > ~120 MB não chega pelo envio de arquivos: comprimir (2 passadas, 1400k) antes de mandar.
- `SendUserFile` é o caminho para entregar ao dono (ele usa o celular).
