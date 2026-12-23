# Estilo REALISTA (PS2) — licenças dos assets

| O quê | Onde está | Autor / fonte | Licença |
|---|---|---|---|
| Malha base `base.obj`, targets (macro + expressões), rig `game_engine` e pesos | `assets/mh/` | MakeHuman / MPFB2 — https://github.com/makehumancommunity/mpfb2 (`src/mpfb/data/`) | **CC0 1.0** (`assets/mh/LICENSE_MPFB2_ASSETS_CC0.md`, cópia do `LICENSE.ASSETS.md` do repo) |
| Texturas de pele `*_diffuse.png` | `assets/mh/` | MakeHuman system assets (espelho https://github.com/dmaugis/makehuman-py3-assets, `base/skins/textures/`, baixado via media.githubusercontent.com) | **CC0** — a própria textura traz o selo "PUBLICDOMAIN MAKEHUMAN.ORG"; o MakeHuman lança os assets das releases com a exceção CC0 (README do espelho: "CC0 exception used in releases") |
| Texturas de foto (azulejos, granito, reboco pintado, madeira) — reduzidas pra 512 px | `assets/tex/` | ambientCG (Lennart Demes), via espelhos https://github.com/zuujis-cc0/ambientcg-materials-tiles, `-granite`, `-painted-plaster`, `-wood` (arquivos `*_1K-JPG_Color.jpg`) | **CC0 1.0** (LICENSE de cada espelho) |
| Animações | `../anim/` (link `cena/anim`) | Quaternius, KayKit, GameShipKit, KinemIQ | CC0 (ver `../anim/LICENCAS.md`) |
| Roupas pintadas, olhos, chinelo, boca, cenários montados, pós, legenda | `ferramentas/`, `src/` | código nosso | nosso |

Ferramenta: Blender como módulo Python (`pip install bpy==5.3.1`, GPL — só ferramenta; o GLB gerado não herda licença).
Rosto: a pele é uma textura CC0 genérica do MakeHuman, repintada (tom, barba, sobrancelha) e numa malha gerada por nós.
Não é cópia de pessoa real nem dos personagens do canal de referência.
