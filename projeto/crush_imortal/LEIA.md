# Crush Imortal (short 1, ~53 s, 9:16, 60 qps)
Novelinha de escola de vampiros em 2D vetorial com câmera em perspectiva. Node + `@napi-rs/canvas` (`npm i @napi-rs/canvas`).
1. Vozes em `v/` (com tempos das palavras em `w.json`/`w2.json`); 2. `node filme.js seq && python env.py && node filme.js t` (linha do tempo a partir das falas);
3. `node filme.js v a1:.5 c2:.8` (prévia em `z.jpg`); 4. `node filme.js r 0 4` … `r 3 4` (4 processos); 5. `python som.py`; 6. `./final.sh saida.mp4`.
`som.py` reaproveita as ferramentas de `../sangue_ancestral/som.py`.

## Versão 2 (Caio protagonista) e episódio longo 16:9
- `cabeca.js`/`bonecos.js`: rosto do protagonista (cachos, olhos verdes com raios e veias), luz quente de um lado e fria do outro.
- `lugares.js`: com `LARGO=1` os cenários saem em 1920x1080; sem a variável, 1080x1920.
- `longo.js`: lê `roteiro2.txt` (não incluído) no formato `quem|[tom] fala|ator:expressão/pose|planos|pausa|chave` e monta sozinho câmera, reações, plateia e boca.
  Planos: `c:ator` perto, `m:ator` médio, `d:a,b` dupla, `x:nome` plano especial. Falas de mais de 3,7 s ganham um corte extra.
- `som_l.py`: música contínua por cena, tema de romance feito por código, efeitos presos ao nome do plano (não ao segundo).
- Prévia: `node longo.js v 12a:.5 40b:.3` faz uma folha de fotos; `node longo.js r p 4` renderiza um quarto; `q t0 t1 nome` refaz só um trecho.

## Episódio 2 (`ep2/`)
- `ep2.js` = motor de `longo.js` + planos próprios; `lug2.js` = cenários novos (diretoria, enfermaria, cozinha, jardim, lago, dormitório, ponte, passagem, relógio). Copiar `cabeca.js`, `lugares.js` e `som.py`/`escuta.py` da pasta de cima.
- O mesmo motor faz o longo e o short: `PF=l_ LARGO=1 node ep2.js …` (16:9) e `PF=s_ ROT=rot_s.txt FPS=60 node ep2.js …` (9:16). No roteiro do short, a 6ª coluna aponta para a voz já gravada do longo.
- `som2.py`: a trilha é uma lista "fala em que entra, faixa, início, volume" e os efeitos saem do nome do plano, então serve para os dois sem mexer.
- `junta.sh prefixo saida fps maxrate [nome:quadroInicial]` junta os 4 pedaços e cobre trechos refeitos.
- Thumbnail: `ep2.js` até `module.exports` + `thumb_c3.js`.
- Versão atual do episódio 2: "caçada ao coração" (continua no segundo em que o episódio 1 acaba, todos com a roupa do baile). Cenas, objetos (sineta, sino com coração, armário, foto que desdobra) e planos ficam no bloco "EPISÓDIO 2 (caçada ao coração)" de `ep2.js`.
