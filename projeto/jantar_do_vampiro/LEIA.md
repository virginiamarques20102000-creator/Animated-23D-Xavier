# Jantar do vampiro (short 9:16, 72 s, 60 fps)
Cenário e personagens em 3D com contorno (2.5D), luz por raio (Embree) e som feito por código.
- `monta.py`: monta os corpos; `tinta.py`: pinta pele, roupa e cabelo; `gente3d.py`: poses e expressões
- `lugar48.py`: prédio, corredor e sala; `filme.py`: cenas e câmera; `som.py`: trilha, efeitos e mistura
- `gente.cpp`: motor de imagem; `render.sh` e `final.sh`: gerar e fechar o vídeo

Corpos, roupas e cabelos: dados CC0 derivados do MakeHuman (não incluídos aqui).

## Versão 2 (cenários em alta)
- `novo.py` + `pinta49.py`: cenários refeitos (salão com lareira, lustre, cidade à noite, corredor, prédio e piscina), modelos e texturas PBR CC0 do Poly Haven (`baixa.py`).
- `gente.cpp`: 8 luzes, luz rebatida, reflexo, oclusão de ambiente, vidro e brilho emissivo; render nativo em 1080x1920.
- `canto_n.py`: coral natural (nota por sobreposição de ciclos, deslize entre notas, vibrato e coro).
- `render.sh`: carrega a cena uma vez e divide em 4 processos que compartilham a memória.
