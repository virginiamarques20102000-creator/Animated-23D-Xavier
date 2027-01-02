# O primeiro dia do vampiro na academia de monstros (short 9:16, 45 s)
Câmera contínua com emendas escondidas (olho, tampa, haltere, faixa da múmia, clarão, estaca), cenário 3D + personagens 2D.
- `filme.py` cenas e câmera (`cam`: golpe rápido e freada) · `lugar46.py` cenário da academia · `atores46.py` personagens
- `canto.py` autotune próprio (nota por sílaba no tempo da batida, 122,7 bpm, lá menor) + coral: só em 5 falas
- `som.py` trilha, efeitos e mistura
Cuidados: cada processo de render usa ~3,3 GB; máximo 4 juntos em 16 GB. Quadro todo preto = pixel inválido (já filtrado com `nan_to_num`).
Música: Kevin MacLeod (CC BY 4.0) nos trechos de cemitério e suspense; batida feita por código.
