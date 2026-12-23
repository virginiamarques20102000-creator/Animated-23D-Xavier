"""O que o sobrevivente faz em cada atuação (a mesma função serve para simular o tecido e para filmar)."""
import math
TIROS = (2.0, 2.75, 3.75, 4.55)
def sv(a, b, x): x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def anda(s, f): r = s.r; r.pose(("Walk_Loop", f, 1)); s.postura(); r.gira("DEF-forearm.R", (1, 0, 0), .10)
def corre(s, f):
    r = s.r; r.pose(("Sprint_Loop", f, .75), ("Jog_Fwd_Loop", f, .25)); r.gira("DEF-spine.002", (1, 0, 0), .10)
def mira(s, t):
    r = s.r; m = [("Pistol_Idle_Loop", t * 24 / 40, 1.0)]
    for q in TIROS:
        x = (t - q) * 24 / 15
        if 0 <= x < 1: w = sv(0, .06, x) * (1 - sv(.7, 1, x)); m = [("Pistol_Idle_Loop", t * 24 / 40, 1 - w), ("Pistol_Shoot", min(x, .999), w)]
    r.pose(*[k for k in m if k[2] > 0]); r.gira("DEF-head", (1, 0, 0), .06)
def fim(s, t):
    r = s.r; r.pose(("Idle_Loop", t * 24 / 60, 1)); a = 1 - .55 * sv(0, 5, t); b = math.sin(t * 2 * math.pi * .78) * a   # respiração pesada
    r.gira("DEF-spine.002", (1, 0, 0), .10 + .05 * b); r.gira("DEF-spine.003", (1, 0, 0), .06 - .035 * b); r.gira("DEF-neck", (1, 0, 0), .22); r.gira("DEF-head", (1, 0, 0), .24 + .02 * b)
    q = sv(4.6, 5.3, t); r.gira("DEF-head", (0, 0, 1), -.30 * q); r.gira("DEF-neck", (0, 0, 1), -.12 * q)
    for k, d in (("L", 1), ("R", -1)): r.gira("DEF-shoulder." + k, (0, 1, 0), -.05 * b * d)
SIM = {"anda": (lambda s, t: anda(s, t * 24 / 32), 96, 32), "corre": (lambda s, t: corre(s, t * 24 / 16), 64, 16), "mira": (mira, 134, 0), "fim": (fim, 175, 0)}
