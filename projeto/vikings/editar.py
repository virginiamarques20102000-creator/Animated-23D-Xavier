import sys, re
"""troca entradas inteiras de planos.ts: a chave é o começo da linha do plano (único)."""
def troca(s, chave, novo):
    ls = s.split("\n"); idx = [i for i, l in enumerate(ls) if l.startswith("  " + chave)]
    assert len(idx) == 1, (chave, len(idx)); i = idx[0]; j = i + 1
    while j < len(ls) and ls[j].startswith("    "): j += 1
    ls[i:j] = ["  " + n for n in novo.strip("\n").split("\n")]; return "\n".join(ls)
