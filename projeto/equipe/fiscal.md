# Relatório do AGENTE FISCAL — 2026-12-22

Legenda: **APROVADO** = pode usar como está · **CORRIGIDO** = tinha problema, o fiscal arrumou · **PROIBIDO** = não usar no vídeo.

## 1. Vozes — `vozes/efeitos_extra.py`
| Item | Resultado |
|---|---|
| Roda limpo do zero (cópia isolada, sem `__pycache__`): `from efeitos_extra import EFEITOS` | **APROVADO** — 16 efeitos carregam; os 16 rodam em `xixi/voz/n1.mp3` sem NaN/Inf e sem clipping. |
| TELEFONE em `n1.mp3` | **APROVADO** — original −15,0 LUFS / pico −1,3 dB; telefone −16,4 LUFS / pico −1,3 dB, 0 amostras clipadas, 0 NaN. Volume parecido (−1,4 dB, normal pra voz de banda estreita). |
| MEGAFONE em `n1.mp3` | **CORRIGIDO** — saía **−8,1 LUFS (≈7 dB mais alto que a voz normal)**: o efeito só normalizava pelo pico e a distorção forte achata a voz (crest 9 dB). Na mixagem ia "estourar" na cara do espectador. Agora `megafone()` usa `_iguala_rms()` (mesmo RMS da voz original, nunca passa do pico original): −12,8 LUFS, pico −5,6 dB, sem clipping. O som (timbre) aprovado pelo usuário não mudou, só o volume. |
| `grava()` | **CORRIGIDO** — sempre renormalizava pro pico 0,89, o que desfaria a correção acima. Agora `grava(y, path, pico=None)` grava SEM normalizar (padrão continua 0,89, compatível). Para mixar com as outras falas use `pico=None`. |
| Licenças citadas | **APROVADO** — `pip show pedalboard` = 0.9.26, licença GPL-3.0 (bate com o arquivo). pyworld 0.3.5 = MIT (LICENSE do pacote), scipy BSD-3. Observação: GPL vale para o SOFTWARE; o áudio que ele gera não fica GPL, pode ir no vídeo monetizado. Só não podemos distribuir um programa fechado que embuta o pedalboard. |

## 2. Animações — `anim/`
### 2a. Licença dos 9 GLB novos — **APROVADO** (provas anotadas em `anim/LICENCAS.md`)
- `UAL_Standard.glb` (Quaternius), `GSK_Humanoid.glb` (GameShipKit), `KQ_Bracos_Cruzados.glb` (KinemIQ): o repositório de origem tem `LICENSE` com o texto integral CC0 1.0 + README confirmando.
- `KayKit_*.glb` (6): CC0 pelo README do espelho (GeorgeQLe) e pela página oficial/OpenGameArt (vistos na busca). O espelho é de terceiro e não tem LICENSE na pasta do pacote; itch.io bloqueado nesta rede. Prova mais fraca, mas consistente → aprovado.

### 2b. Xbot / Michelle / Soldier (Mixamo)
- No three.js esses GLB **não têm licença própria** (MIT cobre só o código); os exemplos dizem apenas "model from mixamo.com". Direitos = Adobe/Mixamo.
- FAQ da Mixamo: uso em filme/vídeo/jogo sem royalties é permitido; **redistribuir os arquivos crus é proibido**. Mas nós não baixamos da Mixamo (pegamos do three.js), então a cobertura é indireta.
- **PROBLEMA SÉRIO:** o repositório `Animated-23D-Xavier` é **PÚBLICO** e tem `Xbot.glb`, `Michelle.glb`, `Soldier.glb` commitados em `projeto/ceia/`, `projeto/coco/` e `projeto/xixi/cena/anim/` → isso é redistribuição dos arquivos.
- **Recomendação:** vídeos antigos já publicados podem ficar (vídeo renderizado não entrega o arquivo; risco baixo). **Vídeos novos: PROIBIDO usar Xbot/Michelle/Soldier** — usar os clipes CC0. Coordenador decide: remover esses 3 GLB do repo público (o histórico do git continua com eles) ou deixar o repo privado.
- `anima.js`: `carregaAnimacoes()` sem opções ainda carrega `xbot` e `samba` (Mixamo). Nos vídeos novos chamar com `so: ["robo","ual","gsk","kk_geral","kk_sim","kk_mov","kk_mov2","kk_esp","kk_ferr","kq_bracos"]`. (Os APELIDOS novos já apontam todos para fontes CC0.)
- Lembrete: `anima.js` carrega `anim/<arquivo>.glb` relativo à pasta `cena/` do vídeo → copiar os 9 GLB de `equipe/anim/` para `<proj>/cena/anim/`.

### 2c. Clipes vistos nas provas (`foK_00`, `foT_00`, `foT_01`)
| Clipe | Situação |
|---|---|
| `sentado` (kk:Sit_Chair_Idle) | **PROIBIDO sem cadeira** — o boneco fica sentado NO AR, flutuando ~meio corpo acima do chão. Só usar com cadeira/banco posicionado na altura do quadril. |
| `escorregar` (gsk:slide-loop) | **Usar com cuidado** — no ponto do loop o boneco "pula" de agachado pra em pé num quadro (a referência de madeira faz o mesmo). Não deixar o loop fechar na tela; usar só um trecho ou trocar o plano antes. |
| `ressuscitar` (kk:Skeletons_Death_Resurrect) | Usável, mas o tronco fica torto/cabeça caída de forma estranha no meio — só em plano rápido. |
| `tremer_frio` (mao:) | OK — antebraços encostam na frente da barriga, sem atravessar de forma feia. |
| `desmaiar` (kk:Death_A), `cair_pra_tras` (gsk:knockdown), `susto`, `vomitar`, `provocar`, `sorrateiro`, `pulo`, `pulo_longo`, `sentado_chao`, `levantar_da_cama`, `acordar_do_chao`, `cavar`, `peixe_puxando`, `comemorar`, `tchau`, `engatinhar`, `pensando`, `pegar_do_chao`, `brotar_do_chao`, `desmaiar_lento` | **APROVADOS** — sem braço atravessando o corpo nem boneco flutuando/ajoelhado errado. (Nos clipes KayKit a postura de perna fica mais aberta/agachada que o normal; é o estilo do rig chibi, aceitável.) |

## 3. Rosto e cenário
| Arquivo | Resultado |
|---|---|
| `rosto/rostolowpoly.js` | **APROVADO** — só importa `three`. Builda limpo a partir de `projeto/chiclete/build.mjs`. |
| `cenario/quintal.js` | **APROVADO** — importa `three` e `../../ps1b/src/motor.js` (relativo, dentro do repo; as 9 funções importadas existem no motor). Builda limpo. |
| `anim/anima.js` | **APROVADO** — só `three` e `three/examples/jsm/...`. Builda limpo. |
| `rosto/exemplo_teste.js`, `anim/filme_teste.js` (arquivos de teste) | **CORRIGIDO** — importavam por caminho absoluto `/home/user/Animated-23D-Xavier/...`; trocado para caminhos relativos (`../../ps1b/src/...`, `../../xixi/src/posto.js`, `./anima.js`, `./rostolowpoly.js`). Buildam limpo. |
| `/tmp` nos bundles | Só aparece em comentários do esbuild apontando para `NODE_DEPS` (node_modules do three) — normal, não é import do código. |

## Resumo
- Aprovado: telefone, os outros 15 efeitos (rodam limpos), 9 GLB CC0, rostolowpoly.js, quintal.js, anima.js, maioria dos clipes.
- Corrigido: volume do megafone (+7 dB → igualado), `grava(pico=None)`, imports absolutos nos 2 arquivos de teste, provas de licença no LICENCAS.md.
- Proibido: Xbot/Michelle/Soldier (Mixamo) em vídeos novos; `sentado` sem cadeira. Cuidado com o loop do `escorregar`.
- Nenhum crédito de API de voz gasto. Nenhum commit feito.
