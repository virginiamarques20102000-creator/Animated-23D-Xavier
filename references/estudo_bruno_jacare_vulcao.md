# Estudo — vídeos de referência "Bruno" (jacaré e vulcão)

Dois vídeos enviados em 2026-12-15, ambos 576×1024 (9:16), 30 fps:
- **A — Jacaré** (2min43, @vieiratoons): pescaria, jacaré de tênis, corrente humana, comporta, vila.
- **B — Vulcão** (1min39, @omontanha02): pedido de casamento do "véio" com a mãe do Bruno durante uma erupção.

Análise feita com quadros a cada 1 s, detecção de cortes, recortes em quadro a quadro (30 fps) e medição do áudio.

## 1. Ritmo de montagem
| | Vídeo A | Vídeo B |
|---|---|---|
| Cortes de câmera | 40 em 163 s (1 a cada ~4 s) | 15 em 99 s (1 a cada ~6,5 s) |
| Dentro de cada plano | câmera nunca parada: zoom-in lento, balanço de "câmera na mão", chicote rápido entre quem fala | mesmo, com mais zoom de reação no rosto |
| Falas | 1 corte ≈ 1–3 falas; nunca um plano sem alguém falando | idem |

Regra: **cada fala nova = mudança de enquadramento** (corte ou chicote) para o rosto de quem fala.

## 2. Câmera
- Lente grande-angular com distorção forte (olho de peixe leve): horizonte curvo, cabeça perto da câmera fica enorme.
- Muito **POV**: mãos do protagonista segurando a vara/corda em primeiro plano (A, cenas do barco), braço entrando no quadro.
- **Contra-plongée** (de baixo para cima) nos personagens grandes (o vô, o "dois litros") → parecem maiores e mais cômicos.
- Close extremo no Bruno quando ele grita (rosto ocupa 60–80 % da tela).
- Plano geral curto para mostrar a situação (lago, comporta, vila) e logo volta ao close.

## 3. Personagens (design)
- Bonecos 3D de "madeira"/brinquedo: corpo em cilindros e esferas, articulações simples, mãos em luva de 4 dedos.
- **Cabeça de ovo/feijão** grande (≈1/3 da altura), sem pescoço.
- **Bruno**: pele marrom-alaranjada, cabelo black power feito de bolinhas pretas, camiseta vermelha, calça azul. No B ganha gosma verde no rosto/roupa (gag visual contínua).
- Coadjuvantes com 1 marca forte cada: vô com chapéu panamá e bigode branco; "dois litros" com camisa amarela 10 da seleção e boné; ruiva de blusa verde; tia de rosa com lenço; no B, véio de calça de bolinhas vermelhas e mãe de rosa.

## 4. Expressões e boca (sincronização)
- **Rosto em 2D desenhado por cima do 3D** (olhos, boca, sobrancelhas são "adesivos" planos com contorno preto) — é isso que dá o ar de desenho.
- Olhos: brancos enormes, íris marrom com 2 brilhos brancos; no grito os olhos dobram de tamanho e ficam saltados.
- Boca do grito: abertura gigante em "D" deitado, fileira de dentes de cima, **língua rosa grande** e úvula visível. Ocupa metade do rosto.
- Lip-sync **por troca de formato (2–3 poses)**, não por fonema fino: fechada → meio aberta → escancarada. No recorte quadro a quadro a boca muda a cada 2–4 quadros (≈8–12 trocas/s) e fica escancarada nas vogais longas ("BUNDAAAA", "MÃÃÃE").
- Personagens que não falam: boca fechada e piscadas; reagem com sobrancelha.
- Gestos: braço levantado, mão na cabeça, apontar — sempre exagerados e ligeiramente antes da fala.

## 5. Contorno, luz e sombras
- **Contorno preto fino** (toon outline) em personagens e objetos principais; mais grosso no rosto 2D. Cenário com contorno quase invisível.
- Shading em **2 a 3 tons (cel shading)**: luz, meio-tom, sombra — sem degradê realista.
- Luz de sol forte e alta, do alto-esquerda; sombra de contato nítida embaixo dos bonecos.
- A: céu azul limpo, água turquesa com linhas brancas desenhadas e ondas circulares em volta de quem está na água. B: verde saturado com rachaduras de lava laranja brilhando (emissivo), brilhos e partículas, fumaça branca em bolhas.
- Cores muito saturadas, quase sem preto no cenário. Leve desfoque de fundo nos closes.

## 6. Legendas
- A: **uma palavra por vez**, centralizada, fonte bold itálica, **cor por personagem** (laranja = Bruno, verde = vô, rosa = tia, branco = outros) com contorno escuro.
- B: 1–3 palavras, branco com sombra, nome do personagem em mini-rótulo acima ("BRUNO", "PESCADOR", "MÃE DO BRUNO").

## 7. Roteiro (mecânica de humor)
- Abre no meio do perigo, sem apresentação.
- Falas curtíssimas (1–6 palavras), ~27 falas/min.
- Bruno é o que **grita, exagera e afirma com certeza errada** ("Jacaré não usa tênis!", "MINHA IRMÃ?!", "A gente vai virar sopa!").
- Piadas recorrentes que voltam no fim (lagartixa mutante / tênis; no B "aceita esse véio?").
- Escalada de perigo + terceiro que atrapalha + revelação absurda no final.

## 8. A voz do Bruno (medida)
| | Vídeo A (0–6 s) | Vídeo B (MINHA MÃÃÃE) |
|---|---|---|
| Altura (mediana) | **436 Hz** | **434 Hz** |
| Picos | até ~700 Hz | até ~700 Hz |
| Volume integrado | −17,6 LUFS | −14,9 LUFS |

É um grito **muito agudo**, de menino/adolescente forçando a garganta, com as vogais esticadas e quebrando no topo. Uma voz masculina adulta gritando fica em ~300–350 Hz; o Bruno está bem acima disso.

## 9. Testes de voz (2026-12-15)
Frase: "O JACARÉ VAI COMER MINHA BUNDAAAA! SAI, LAGARTIXA MUTANTE!" — ElevenLabs `eleven_v3`, idioma pt, estabilidade 0 (máxima expressividade), tags [shouting]/[screaming]. Todas transcritas corretamente em português.

| Amostra | Altura mediana | Pico |
|---|---|---|
| 1 Liam | 335 Hz | 418 Hz |
| 2 Will | 309 Hz | 390 Hz |
| 3 Harry | 334 Hz | 454 Hz |
| 4 Charlie | 310 Hz | 556 Hz |

Arquivos: `projeto/bruno_grito/amostras_voz/`.

Limitações encontradas:
- Conta ElevenLabs no plano grátis: **não permite criar voz por descrição** (Voice Design) nem clonar; ~8 mil caracteres restantes no mês (dá para ~1 vídeo de 2 min).
- Fish Audio: a busca funciona, mas a geração devolveu "token inválido" — a credencial conectada precisa ser refeita.
- Não clonamos a voz dos vídeos de referência (é a voz de outra pessoa/canal).
