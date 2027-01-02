# O Demônio do Ano Novo
Vídeo vertical 2D sombrio, 87 s, 1080x1920, 120 fps (mais uma cópia a 60 fps para postar).
`fala.py` gera as vozes, `som.py` a mixagem, `filme.py ini passo de ate` os quadros (use OPENBLAS_NUM_THREADS=1). `gente`/`tinta` vêm dos projetos anteriores.
Músicas: "Unseen Horrors", "Darkest Child", "Gathering Darkness", "Ossuary 6 - Air", "Nightmare Machine", "Day of Chaos", de Kevin MacLeod (incompetech.com), CC BY 4.0. Efeitos: OpenGameArt, CC0.

## Versão melhorada (120 fps)
- Luz: raios a partir do olho/lua/explosão, contorno colorido nos personagens, teto suave de luz (`q.teto`) para não lavar a pele.
- Chão molhado com reflexo (`q.molha`), nuvens recortadas, brasas, folhas de calendário e fachos de luz com poeira.
- Som: ambientes em estéreo por cenário (`amb`, `zumbe`, `papel`), goteira, brasas e gongo.
- Render: `filme.py <k> 4 0 10440` (4 processos, ~35 min em 4 núcleos).
