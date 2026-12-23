# Não olhe para o céu

Cena realista por código (Blender/Cycles em Python), com objetos e texturas escaneados do Poly Haven (CC0) e movimentos do Quaternius UAL (CC0).

1. `baixa.py ativo:tipo:resolução ...` (m = modelo, t = textura, h = céu) baixa para `ph/`
2. Variáveis: `PH` (pasta `ph`), `PAVIO_ANIM` (UAL1 .glb), `OUT0` (saída)
3. `gera_pessoa.py`, `gera_vulto.py`, `gera_cidade.py` criam os `.blend`
4. `teste.py SAIDA LARG ALT AMOSTRAS frente|costas` renderiza; `acabamento.py ENTRADA SAIDA` finaliza
