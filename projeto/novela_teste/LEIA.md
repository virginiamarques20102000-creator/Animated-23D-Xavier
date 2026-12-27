# Novela: teste de 10 segundos (27/12/2026)
Imagem parada gerada por IA + rosto animado, sem IA de vídeo.
1. `g.py`, `g2.py`: imagens com `Lykon/dreamshaper-xl-lightning` (pasta `m`, arquivos fp16; ~40 s cada, CPU). Uma pessoa por imagem: com duas, a IA erra.
2. `prep.py`: apaga o texto falso da carta, aumenta com Real-ESRGAN (`sr/realesr-general-x4v3.pth`, de `leonelhs/realesrgan`) e recorta com BiRefNet (`seg/onnx/model.onnx`, de `onnx-community/BiRefNet_lite-ONNX`).
3. `face.py`: LivePortrait. Código do Space `KwaiVGI/LivePortrait` em `lp/`, pesos em `lpw/`. Em `lp/src/utils/helper.py`, trocar `.cuda(device)` por `.to(device)`.
4. `voz.py` (Fish Audio), `filme.py` (atuação, boca, câmera, luz), `som.py`, `render.sh` (~11 min para 240 quadros).
- Baixar do Hugging Face com `HF_HUB_DISABLE_XET=1`. Precisa de `libegl1`.
- `voz.py` e `som.py` usam `../ld/w`: kit larissa-dark montado (branch claude/inspiring-curie-ks32k3).
- Conferir quadros: `python filme.py ver 1 0 4 0.3 5.1 7.3`.
- Música: "Long Note Two", Kevin MacLeod (incompetech.com), CC BY 4.0, trecho editado.
