"""ob100 - "100 dias em um unico bloco". One shot per narration sentence (short ones merged), built from
a table of what happens each day (EVENTS) and the words of the sentence (camera + hero action).
Timing: audio/sentences.json from tools/voice_sentences.py."""
import json, math, os, random, re
from shotkit import *
from rbx import voxel as VX, mcsets as MC, oneblock as OB
from mathutils import Vector

V = Video(__file__)
SENTS = json.load(open(os.path.join(V.dir, "audio", "sentences.json"), encoding="utf-8"))
V.end = SENTS[-1]["end"] + 0.6

# ------------------------------------------------------------------------------------------------ the days
# sky, mobs [(kind, role)], tool, flags
N, DU, ST, NE, EN = "night", "dusk", "storm", "nether", "end"
EVENTS = {
    1: dict(), 2: dict(tool="axe"), 3: dict(tool="axe"), 4: dict(tool="axe"),
    5: dict(mobs=[("sheep", "spawn_pet")]), 6: dict(sky=ST, mobs=[("sheep", "pet")]),
    7: dict(sky=N, mobs=[("zombie", "spawn_enemy"), ("sheep", "pet")], tool="sword"),
    8: dict(mobs=[("sheep", "pet")], chest=True), 9: dict(mobs=[("sheep", "pet")]),
    10: dict(sky=DU, mobs=[("sheep", "pet")], vigia_light=True),
    11: dict(tool="pick"), 12: dict(tool="pick"), 13: dict(sky=N, tool="pick"), 14: dict(tool="pick", cellar=True),
    15: dict(tool="sword"), 16: dict(sky=N, mobs=[("spider", "spawn_enemy")], tool="sword"), 17: dict(tool="pick"),
    18: dict(tool="pick"), 19: dict(sky=DU, mobs=[("bat", "bats")]), 20: dict(tool="bow"),
    21: dict(sky=ST), 22: dict(sky=ST), 23: dict(mobs=[("wolf", "spawn_pet")]),
    24: dict(mobs=[("polar_bear", "enemy"), ("wolf", "pet")], tool="sword"), 25: dict(mobs=[("wolf", "pet")]),
    26: dict(sky=ST, mobs=[("wolf", "pet")]), 27: dict(mobs=[("wolf", "pet")]),
    28: dict(sky=N, mobs=[("skeleton", "enemy"), ("skeleton", "enemy"), ("wolf", "pet")], tool="sword"),
    29: dict(sky=DU, mobs=[("wolf", "pet")], vigia_figure=True), 30: dict(sky=DU, mobs=[("wolf", "pet")]),
    31: dict(mobs=[("wolf", "pet")]), 32: dict(mobs=[("wolf", "pet")]), 33: dict(mobs=[("wolf", "pet")]),
    34: dict(sky=N, mobs=[("drowned", "spawn_enemy")], tool="sword"), 35: dict(tool="sword", mobs=[("drowned", "enemy"), ("wolf", "pet")]),
    36: dict(mobs=[("wolf", "pet")]), 37: dict(mobs=[("turtle", "spawn_pet"), ("wolf", "pet")]),
    38: dict(mobs=[("guardian", "tank")], tool="sword"), 39: dict(mobs=[("turtle", "babies"), ("wolf", "pet")]),
    40: dict(sky=N, mobs=[("wolf", "pet")], vigia_light=True, blink=True),
    41: dict(mobs=[("wolf", "pet")]), 42: dict(), 43: dict(mobs=[("parrot", "spawn_parrot"), ("wolf", "pet")]),
    44: dict(sky=N, mobs=[("zombie", "enemy"), ("zombie", "enemy"), ("zombie", "enemy"), ("parrot", "parrot")],
             tool="sword"),
    45: dict(mobs=[("parrot", "parrot")]), 46: dict(mobs=[("parrot", "parrot")], tool="sword"),
    47: dict(mobs=[("parrot", "parrot")]), 48: dict(mobs=[("ocelot", "spawn_pet"), ("creeper", "flee")]),
    49: dict(mobs=[("ocelot", "pet"), ("wolf", "pet"), ("parrot", "parrot")]),
    50: dict(sky=DU, mobs=[("wolf", "pet"), ("ocelot", "pet")], core_glow=True),
    51: dict(mobs=[("wolf", "pet")]), 52: dict(sky=DU, mobs=[("wolf", "pet")]),
    53: dict(mobs=[("husk", "spawn_enemy")], tool="sword"), 54: dict(mobs=[("wolf", "pet")]),
    55: dict(sky=DU, mobs=[("wolf", "pet")]), 56: dict(tool="pick", tnt=True), 57: dict(tool="pick", tnt=True),
    58: dict(mobs=[("rabbit", "pet"), ("wolf", "pet")]), 59: dict(sky=N, mobs=[("wolf", "pet")], vigia_light=True,
                                                                   blink=True),
    60: dict(sky=N, vigia_light=True, blink=True), 61: dict(sky=NE), 62: dict(sky=NE), 63: dict(sky=NE, tool="pick"),
    64: dict(sky=NE, mobs=[("ghast", "ghast")], tool="sword"), 65: dict(sky=NE, mobs=[("piglin", "pet"), ("piglin", "pet")]),
    66: dict(sky=NE, mobs=[("piglin", "enemy")], tool="sword"), 67: dict(sky=NE, pearl=True), 68: dict(sky=NE, tool="pick"),
    69: dict(sky=NE), 70: dict(sky=DU), 71: dict(build=True), 72: dict(build=True),
    73: dict(sky=N, mobs=[("phantom", "flyer"), ("phantom", "flyer")], build=True),
    74: dict(mobs=[("creeper", "bridge_creeper")]), 75: dict(build=True), 76: dict(at_vigia_view=True),
    77: dict(at_vigia=True), 78: dict(at_vigia=True), 79: dict(at_vigia=True), 80: dict(sky=N, footprints=True),
    81: dict(sky=N), 82: dict(sky=N, sneak=True), 83: dict(sky=N, sneak=True),
    84: dict(sky=N, mobs=[("warden", "spawn_boss")]), 85: dict(sky=N, mobs=[("warden", "boss_wander")], sneak=True),
    86: dict(sky=N, mobs=[("warden", "boss_wander")]), 87: dict(sky=N, at_vigia=True),
    88: dict(sky=N, mobs=[("warden", "warden_bridge")]), 89: dict(sky=DU), 90: dict(sky=DU, eye=True),
    91: dict(sky=EN, mobs=[("enderman", "stare"), ("enderman", "stare")]),
    92: dict(sky=EN, mobs=[("enderman", "enemy"), ("enderman", "enemy")], tool="sword"),
    93: dict(sky=EN, mobs=[("shulker", "shulker")], tool="sword"), 94: dict(sky=EN, build=True),
    95: dict(sky=EN, at_vigia=True), 96: dict(sky=EN), 97: dict(sky=N, egg=True),
    98: dict(sky=N, mobs=[("wither", "wither")], tool="sword"), 99: dict(sky=N, mobs=[("wither", "wither")], tool="sword"),
    100: dict(sky="dawn", at_vigia=True, finale=True),
}
# the opening trailer: which day each sentence shows
INTRO_DAYS = [1, 1, 3, 6, 45, 64, 76, 29, 100]


# ------------------------------------------------------------------------------------------------ shots list
def groups():
    """Merge 'Dia N.' and very short sentences with the next one of the same day."""
    out, cur = [], None
    for s in SENTS:
        if cur and (cur["short"] and s["day"] == cur["day"] and s["tag"] == cur["tag"]):
            cur["texts"].append(s["text"]); cur["end"] = s["end"]; cur["short"] = (s["end"] - cur["start"]) < 1.6
            continue
        cur = dict(start=s["start"], end=s["end"], day=s["day"], tag=s["tag"], phase=s["phase"], texts=[s["text"]],
                   idx=s["i"], short=(s["end"] - s["start"]) < 1.6 or s["text"].startswith("Dia "))
        out.append(cur)
    for k, g in enumerate(out):
        g["t0"] = 0.0 if k == 0 else g["start"] - 0.12
        g["t1"] = out[k + 1]["start"] - 0.12 if k + 1 < len(out) else V.end
        g["text"] = " ".join(g["texts"])
        g["k"] = k
    return out


G = groups()
DAY_FIRST = {}
for g in G:
    DAY_FIRST.setdefault((g["tag"], g["day"]), g["k"])


def has(text, *words):
    t = text.lower()
    return any(re.search(r"\b" + w, t) for w in words)


# ------------------------------------------------------------------------------------------------ helpers
def hero_tool(ev, text):
    if has(text, "picareta", "quebr", "cav", "minér", "carv", "ferro", "diamante", "netherite", "restos"):
        return "pick"
    if has(text, "madeira", "árvore"):
        return "axe"
    if has(text, "lut", "derrot", "golpe", "espada", "atac", "venc", "tridente", "afogado", "enfrent"):
        return "sword"
    if has(text, "flecha", "arco"):
        return "bow"
    return ev.get("tool")


def free_spot(g, near, rnd, rmin=1.5, rmax=4.0, z=1):
    for _ in range(60):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(rmin, rmax)
        x, y = near[0] + math.cos(a) * r, near[1] + math.sin(a) * r
        cx, cy = math.floor(x), math.floor(y)
        if g[cx, cy, z - 1] and not g[cx, cy, z] and not g[cx, cy, z + 1]:
            return Vector((cx + 0.5, cy + 0.5, z))
    return Vector((near[0] + 1.5, near[1], z))


def yaw_to(a, b):
    d = Vector(b) - Vector(a)
    return math.degrees(math.atan2(-d.x, d.y)) + 180


def flap(m, t0, t1, parts=("wingR", "wingL"), amp=40, rate=5):
    n = max(2, int((t1 - t0) * rate * 2))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        s = amp if i % 2 else -amp
        m.rot(t, parts[0], 0, s, 0, interp="LINEAR"); m.rot(t, parts[1], 0, -s, 0, interp="LINEAR")


def fly_path(m, t0, t1, c, r, h, a0=0.0, turns=0.25):
    n = max(3, int((t1 - t0) * 3))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        a = a0 + 2 * math.pi * turns * i / n
        p = Vector(c) + Vector((math.cos(a) * r, math.sin(a) * r, h + 0.4 * math.sin(i)))
        m.at(t, tuple(p), yaw=math.degrees(a) + 180 + 90, interp="LINEAR")


# ------------------------------------------------------------------------------------------------ cameras
def cam_keys(kind, hero_p, focus, R, a0, at_vigia=False):
    """[(pos, look, lens)] at the start and the end of the shot."""
    c = Vector((0.5, 0.5, 0.5)) if not at_vigia else OB.VIGIA + Vector((0.5, 0.5, 0.5))
    d = lambda a: Vector((math.cos(a), math.sin(a), 0))
    hp = Vector(hero_p) + Vector((0, 0, 1.3))
    f = Vector(focus) + Vector((0, 0, 1.1))
    if kind == "drone":
        D0 = 9 + R * 1.7
        return [(c + d(a0) * D0 + Vector((0, 0, D0 * 0.62)), c + Vector((0, 0, -0.5)), 26),
                (c + d(a0 + 0.42) * D0 * 0.93 + Vector((0, 0, D0 * 0.56)), c, 26)]
    if kind == "rise":
        return [(hp + d(a0) * 3.4 + Vector((0, 0, 0.4)), hp, 28),
                (c + d(a0 + 0.5) * (12 + R * 2.2) + Vector((0, 0, 11 + R * 1.4)), c + Vector((0, 0, -1.0)), 24)]
    if kind == "side":
        p = f + d(a0) * 7.0 + Vector((0, 0, 1.2))
        s = d(a0 + math.pi / 2) * 1.5
        return [(p - s, f - s * 0.3, 32), (p + s, f + s * 0.3, 32)]
    if kind == "low":
        return [(Vector(focus) + d(a0) * 5.0 + Vector((0, 0, 0.5)), f + Vector((0, 0, 0.4)), 24),
                (Vector(focus) + d(a0 + 0.35) * 4.6 + Vector((0, 0, 0.45)), f + Vector((0, 0, 0.4)), 24)]
    if kind == "close":
        return [(hp + d(a0) * 3.0 + Vector((0, 0, 0.25)), hp + Vector((0, 0, 0.15)), 38),
                (hp + d(a0 + 0.12) * 2.3 + Vector((0, 0, 0.2)), hp + Vector((0, 0, 0.15)), 38)]
    if kind == "under":
        return [(c + d(a0) * (R + 13) + Vector((0, 0, -R - 7)), c + Vector((0, 0, -1.5)), 26),
                (c + d(a0 + 0.3) * (R + 12) + Vector((0, 0, -R - 5)), c + Vector((0, 0, -0.5)), 26)]
    if kind == "far":
        v = OB.VIGIA.normalized()
        p = c - v * (R + 6) + Vector((0, 0, 3.5)) + d(a0) * 2
        return [(p, OB.VIGIA + Vector((0, 0, 1.5)), 45), (p + v * 1.5 + Vector((0, 0, 0.3)), OB.VIGIA + Vector((0, 0, 1.5)), 55)]
    if kind == "block":
        return [(c + d(a0) * 3.6 + Vector((0, 0, 1.1)), c + Vector((0, 0, 0.1)), 34),
                (c + d(a0 + 0.15) * 2.2 + Vector((0, 0, 0.7)), c + Vector((0, 0, 0.05)), 34)]
    D0 = 30 + R * 2                                     # wide
    return [(c + d(a0) * D0 + Vector((0, 0, 4)), c + Vector((0, 0, -1)), 35),
            (c + d(a0 + 0.15) * D0 * 0.9 + Vector((0, 0, 6)), c, 35)]


def blocked(g, a, b):
    """Any block between camera a and point b (or around the camera itself)?"""
    a, b = Vector(a), Vector(b)
    for dx in (-0.45, 0, 0.45):
        for dy in (-0.45, 0, 0.45):
            for dz in (-0.45, 0, 0.45):
                k = g[math.floor(a.x + dx), math.floor(a.y + dy), math.floor(a.z + dz)]
                if k and k not in ("tall_grass", "flower", "wheat", "carrots", "cobweb"):
                    return True
    n = int((b - a).length * 3) + 1
    for i in range(1, n):
        p = a.lerp(b, i / n)
        if (b - p).length < 0.8:
            break
        k = g[math.floor(p.x), math.floor(p.y), math.floor(p.z)]
        if k and k not in ("tall_grass", "flower", "wheat", "carrots", "cobweb"):
            return True
    return False


def cam_move(g, kind, t0, t1, hero_p, focus, R, a0, at_vigia=False):
    best = None
    for tries in range(12):
        ks = cam_keys(kind, hero_p, focus, R, a0, at_vigia)
        subj = Vector(focus) + Vector((0, 0, 1.2)) if kind in ("side", "low", "close", "rise") else ks[0][1]
        bad = sum(blocked(g, p, subj if kind in ("side", "low", "close", "rise") else look) for p, look, _ in ks)
        if best is None or bad < best[0]:
            best = (bad, ks)
        if bad == 0:
            break
        a0 += math.radians(30)
    ks = best[1]
    cam = Cam(lens=ks[0][2])
    cam.key(t0, tuple(ks[0][0]), tuple(ks[0][1]), lens=ks[0][2])
    cam.key(t1, tuple(ks[1][0]), tuple(ks[1][1]), lens=ks[1][2], ease="EASE_OUT" if kind == "rise" else None)
    return cam


KW = {"zombie": "zumbi", "skeleton": "esquelet", "spider": "aranha", "creeper": "creeper", "sheep": "ovelha",
      "wolf": "lobo|cachorro|bloco latiu|osso", "polar_bear": "urso", "drowned": "afogado", "turtle": "tartaruga",
      "guardian": "guardião|laser", "parrot": "papagaio", "ocelot": "jaguatirica|gato|peixe a ela", "husk": "husk|zumbi",
      "rabbit": "coelho", "ghast": "ghast|bolas de fogo", "piglin": "piglin", "phantom": "phantom|voadoras",
      "warden": "warden", "enderman": "enderm", "shulker": "shulker", "wither": "wither", "bat": "morcego"}


def mentions(text, kind):
    return bool(re.search(KW.get(kind, "#none#"), text.lower()))


def frame_cam(g, t0, t1, subjects, a0, close=False, high=False, force=False, low=False):
    """Camera that keeps all subjects (points on the ground) in frame with nothing in between; slow dolly."""
    pts = [Vector(p) + Vector((0, 0, 1.0)) for p in subjects]
    C = sum(pts, Vector()) / len(pts)
    span = max([(p - q).length for p in pts for q in pts] + [0.0])
    D = (4.2 if close else 6.0) + span * 1.25
    lens = 34 if close else 30
    sep = (pts[-1] - pts[0]); sep.z = 0
    best = None
    for tries in range(24):
        a = a0 + math.radians(15) * ((tries + 1) // 2) * (1 if tries % 2 else -1)
        for hz in ((0.12, 0.25) if low else (0.55, 0.85) if high else (0.32, 0.55, 0.8)):
            d = Vector((math.cos(a), math.sin(a), 0))
            p0 = C + d * D + Vector((0, 0, D * hz))
            d1 = Vector((math.cos(a + 0.22), math.sin(a + 0.22), 0))
            p1 = C + d1 * D * 0.9 + Vector((0, 0, D * hz * 0.95))
            bad = sum(blocked(g, pp, q) for pp in (p0, p1) for q in pts)
            # the edges of the frame too: no tree trunk or wall filling half the picture
            sd = Vector((-d.y, d.x, 0)) * (0.9 + span * 0.5)
            edge = [C + sd, C - sd, C + Vector((0, 0, 1.2)), C + sd * 0.5 + Vector((0, 0, 0.8)), C - sd * 0.5 + Vector((0, 0, 0.8)),
                    C + sd * 1.9 + Vector((0, 0, 0.6)), C - sd * 1.9 + Vector((0, 0, 0.6)),
                    C + sd * 1.9 + Vector((0, 0, 1.8)), C - sd * 1.9 + Vector((0, 0, 1.8))]
            edge_bad = sum(blocked(g, pp, q) for pp in (p0, p1) for q in edge)
            # prefer looking across the line between subjects (both visible side by side)
            side = abs(d.cross(sep.normalized()).z) if sep.length > 0.5 else 1.0
            score = bad * 10 + edge_bad * 0.6 + (1 - side) * 2 + tries * 0.05
            if best is None or score < best[0]:
                best = (score, p0, p1, bad)
        if best[0] < 1.2:
            break
    if best[3] > 0 and not force:          # no clear view anywhere: let the caller use an aerial shot
        return None
    if low:
        C = C + Vector((0, 0, 1.0))
    cam = Cam(lens=lens)
    cam.key(t0, tuple(best[1]), tuple(C), lens=lens)
    cam.key(t1, tuple(best[2]), tuple(C), lens=lens)
    return cam


def pick_camera(g, text, k, ev, has_enemy, first):
    if has(text, "luz", "vigia", "silhueta", "distante", "ilha do vigia", "sinal", "piscou", "respondeu",
           "olhando para mim", "falar comigo", "alguém estava"):
        return "far"
    if has(text, "símbolo", "simbolo", "contagem", "marcas", "números", "brilhar", "tremer", "mudou", "mudaram",
           "virou", "tinha mudado"):
        return "block"
    if has(text, "vazio", "cair", "caiu", "embaixo", "debaixo", "lado de baixo", "despenc", "desmoron"):
        return ["under", "rise"][k % 2]
    if first:
        return ["drone", "side", "drone", "wide"][k % 4]
    if has_enemy:
        return ["side", "low", "side", "close"][k % 4]
    return ["side", "close", "drone", "low", "side", "drone"][k % 6]


# ------------------------------------------------------------------------------------------------ one shot
def make(gp):
    t0, t1, day, text, k = gp["t0"], gp["t1"], gp["day"], gp["text"], gp["k"]
    intro = gp["tag"] == "intro"
    outro = gp["tag"] == "outro"
    if intro:
        day = INTRO_DAYS[min(len(INTRO_DAYS) - 1, gp["idx"])]
    if outro:
        day = 100
    ev = dict(EVENTS.get(day, {}))
    if intro and day in (45, 64, 76):
        ev["mobs"] = ev.get("mobs", [])[:2]
    rnd = random.Random(k * 31 + 7)
    sky = ev.get("sky", "day")
    if day == 10 and has(text, "noite", "luz", "alguém", "tremer"):
        sky = N
    if day in (6,) and not has(text, "chov", "telhado"):
        sky = "day"

    def extra(g):
        if ev.get("finale") and (has(text, "mundo", "crescer", "montanha", "terminei", "contagem") or outro):
            VX.terrain(g, -40, -34, 40, 34, base=-2, amp=4, scale=0.07, seed=5, flat=(0, 0, 9, 0), depth=3, trees=0.012,
                       keep_clear=lambda x, y: math.hypot(x, y) < 9)
    g, spots = OB.build_world(day, t0, t1, mode=sky, extra=extra)
    # one grid for every check (the Vigia's island is built from its own grid)
    _vg = OB.vigia_island(day)
    gall = VX.Grid(); gall.b = {**_vg.b, **g.b}
    g = gall
    R = OB.radius(day) + (5 if day > 20 else 0)
    core_kind = OB.CORE[OB.phase(day)]
    # --- where the hero stands
    at_vigia = ev.get("at_vigia") or (day == 76 and has(text, "pisei", "ilha"))
    if day == 1:
        hero_p = Vector((0.5, 0.5, 1))
    elif at_vigia:
        hero_p = OB.VIGIA + Vector((-2.5, -3.5, 1))
    elif ev.get("build") or day in (71, 72, 74, 75, 94) or (day == 88):
        cells = spots.get("bridge") or []
        i = max(0, min(len(cells) - 4, len(cells) - 6))
        hero_p = Vector((cells[i][0] + 0.5, cells[i][1] + 0.5, 1)) if cells else Vector((0.5, -1.2, 1))
    elif day in (21, 22, 24, 25, 26, 27, 28) and spots.get("igloo"):
        hero_p = Vector((10.5, -1.5, 1))
    elif 31 <= day <= 40:
        hero_p = Vector((-9.5, -2.5, 1)) if day >= 32 else Vector((0.5, -1.2, 1))
    elif 41 <= day <= 50:
        hero_p = Vector((1.5, -9.5, 1))
    elif 51 <= day <= 60:
        hero_p = Vector((1.5, 9.5, 1))
    elif 61 <= day <= 70:
        hero_p = Vector((8.5, -8.5, 1))
    else:
        hero_p = Vector((0.5, -1.2, 1))
    if not g[math.floor(hero_p.x), math.floor(hero_p.y), 0]:
        hero_p = free_spot(g, (hero_p.x, hero_p.y), rnd, 0.5, 3.0)
    tool = hero_tool(ev, text)
    h = MC.hero_at(tuple(hero_p), yaw=0, tool=tool, sword=False)
    if tool == "bow":
        h.hold(VX.item("bow", "bow"))
    face = Vector((0.5, 0.5, 1)) if not at_vigia else OB.VIGIA + Vector((0.5, 0.5, 1))
    if (face - hero_p).length < 0.3:
        face = hero_p + Vector((0, -1, 0))
    h.at(t0, tuple(hero_p), yaw=yaw_to(hero_p, face))
    h.at(t1, tuple(hero_p), yaw=yaw_to(hero_p, face))
    MC.idle(h, t0, t1, seed=k)
    # --- what happens
    enemies, extras = [], []
    subj = []          # (position, mentioned in this shot?) of every creature in the shot
    mining = has(text, "quebr", "picareta", "cav", "carvão", "ferro!", "diamante", "netherite", "madeira", "obsidiana",
                 "pedra", "areia", "me deu", "do bloco") and not intro
    if mining and not at_vigia and (Vector((0.5, 0.5, 1)) - hero_p).length < 4 and day != 1:
        # walk up to the block and hit it
        p_near = Vector((0.5, -0.9, 1))
        h.walk(t0, t0 + 0.6, tuple(hero_p), tuple(p_near), rate=2.5)
        h.at(t0 + 0.6, tuple(p_near), yaw=yaw_to(p_near, (0.5, 0.5, 1)))
        h.at(t1, tuple(p_near), yaw=yaw_to(p_near, (0.5, 0.5, 1)))
        hero_p = p_near
        tb = OB.core_break(spots, t0 + 0.6, t1, core_kind, seed=k)
        for tt in tb:
            h.swing(tt - 0.18)
            h.swing(tt - 0.55)
    elif day == 1 and has(text, "quebrei", "voltou", "mãos"):
        tb = OB.core_break(spots, t0, t1, core_kind, seed=k)
        for tt in tb:
            h.pose(tt - 0.25, body=(25, 0, 0), armR=(-60, 0, 0)); h.pose(tt, body=(30, 0, 0), armR=(-10, 0, 0))
            h.pose(tt + 0.3, body=(0, 0, 0), armR=(0, 0, 0))
    elif has(text, "constru", "ponte", "aumentar", "telhado", "iglu", "tanque", "cúpula", "farol", "parede", "consertei",
             "reconstru", "plantei", "horta", "fiz ", "coloquei") and not intro:
        # blocks popping in in front of the hero, hero swinging
        fwd = (face - hero_p); fwd.z = 0
        fwd = fwd.normalized() if fwd.length > 0.1 else Vector((0, 1, 0))
        side = Vector((-fwd.y, fwd.x, 0))
        kind = {3: "snow_block", 4: "glass", 6: "sandstone", 7: "cobble", 8: "bricks", 10: "obsidian"}.get(
            OB.phase(day), "planks")
        if has(text, "ponte") and day >= 94:
            kind = "obsidian"
        elif has(text, "ponte") and day >= 25 and day < 31:
            kind = "ice"
        gg = VX.Grid()
        cells = []
        for i in range(5):
            p = hero_p + fwd * (1.6 + 0.0 * i) + side * (i - 2)
            c = (math.floor(p.x), math.floor(p.y), math.floor(p.z) + (1 if i % 2 else 0))
            if not g[c]:
                gg[c] = kind; cells.append(c)
        MC.place_blocks(f"pl{k}_", gg, cells, t0 + 0.4, min(t1 - 0.3, t0 + 0.4 + len(cells) * 0.45))
        n = int((t1 - t0) / 0.45)
        for i in range(n):
            h.swing(t0 + 0.3 + i * 0.45, dur=0.3)
    elif has(text, "corri", "fug", "escap", "atravessei", "voltei"):
        a = rnd.uniform(0, 6.28)
        p2 = free_spot(g, (hero_p.x, hero_p.y), rnd, 2.5, 4.0) if not at_vigia else hero_p + Vector((2, 1, 0))
        h.walk(t0, t1, tuple(hero_p), tuple(p2), rate=3.6, swing=45)
    elif has(text, "olhando", "olhei", "vi ", "observ", "olhar", "pisquei", "luz") or ev.get("vigia_light"):
        h.at(t0 + 0.01, yaw=yaw_to(hero_p, OB.VIGIA))
        h.at(t1, yaw=yaw_to(hero_p, OB.VIGIA))
    if ev.get("sneak"):
        h.pose(t0, body=(22, 0, 0), head=(-15, 0, 0))
    # --- mobs
    roles = ev.get("mobs", [])
    for j, (kind, role) in enumerate(roles):
        name = f"m{j}"
        if role in ("pet", "spawn_pet"):
            p = free_spot(g, (hero_p.x, hero_p.y), rnd, 1.4, 3.2)
            sc = 1.0
            m = VX.Mob(name, kind, tuple(p), yaw=rnd.uniform(0, 360), scale=sc)
            subj.append((p, mentions(text, kind) or role == "spawn_pet"))
            if role == "spawn_pet" and (has(text, "saiu", "apareceu", "do bloco") or gp["texts"][0].startswith("Dia")):
                m.at(t0, (0.5, 0.5, 1.0)); m.walk(t0 + 0.6, t0 + 2.0, (0.5, 0.5, 1.0), tuple(p), rate=2.4)
                MC.appear(m, t0 + 0.5); OB.spawn_fx(f"sp{j}", (0.5, 0.5, 1.3), t0 + 0.5)
                MC.graze(m, t0 + 2.0, t1, seed=j)
            elif kind in ("piglin", "zombie"):
                MC.idle(m, t0, t1, seed=j)
            else:
                MC.wander(m, t0, t1, tuple(p), seed=k + j, r=1.5, speed=0.9)
                MC.graze(m, t0, t1, seed=j)
        elif role == "babies":
            for b in range(3):
                p = free_spot(g, (hero_p.x, hero_p.y), rnd, 1.0, 2.5)
                m = VX.Mob(f"{name}b{b}", kind, tuple(p), yaw=rnd.uniform(0, 360), scale=0.45)
                subj.append((p, True))
                MC.wander(m, t0, t1, tuple(p), seed=k + b, r=1.0, speed=0.5)
        elif role in ("enemy", "spawn_enemy", "flee"):
            a = rnd.uniform(0, 2 * math.pi)
            p0 = free_spot(g, (hero_p.x, hero_p.y), rnd, 2.5, 4.0)
            m = VX.Mob(name, kind, tuple(p0), yaw=yaw_to(p0, hero_p))
            if role == "spawn_enemy" and (has(text, "saiu", "apareceu", "do bloco", "subiu")):
                p0 = Vector((0.5, 0.5, 1.0)); m.at(t0, tuple(p0)); MC.appear(m, t0 + 0.4)
                OB.spawn_fx(f"se{j}", (0.5, 0.5, 1.4), t0 + 0.4)
            stop = hero_p + (p0 - hero_p).normalized() * 1.3
            subj.append((stop if role != "flee" else p0, mentions(text, kind) or role == "spawn_enemy" or True))
            tw = min(t1 - 0.2, t0 + max(1.2, (p0 - stop).length / 1.4))
            if role == "flee":
                p1 = p0 + (p0 - hero_p).normalized() * 3
                m.walk(t0, t1, tuple(p0), tuple(p1), rate=2.0)
            else:
                m.walk(t0, tw, tuple(p0), tuple(stop), rate=2.0, zombie=kind in ("zombie", "drowned", "husk"))
                m.at(tw + 0.01, tuple(stop), yaw=yaw_to(stop, hero_p))
                enemies.append((m, stop, tw))
        elif role == "bats":
            for b in range(5):
                m = VX.Mob(f"{name}b{b}", kind, (0.5, 0.5, 1.5), scale=1.2)
                q = OB.VIGIA + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 3), 4))
                s0 = Vector((0.5 + rnd.uniform(-1, 1), 0.5 + rnd.uniform(-1, 1), 1.3 + b * 0.3))
                tb = t0 + 0.2 * b
                m.at(t0, tuple(s0)); m.at(tb, tuple(s0), yaw=yaw_to(s0, q), interp="LINEAR")
                m.at(t1 + 6, tuple(q), interp="LINEAR")
                flap(m, t0, t1, amp=55, rate=8)
            sfx(t0 + 0.2, "whoosh", 0.4)
        elif role in ("parrot", "spawn_parrot"):
            m = VX.Mob(name, kind, (0, 0, 0), scale=1.0)
            m.root.parent = h.piv["body"]; m.root.location = (0.16, 0.0, 0.42); m.root.rotation_euler = (0, 0, 0)
            flap(m, t0, t0 + 0.8, amp=50, rate=6)
        elif role == "tank":
            tk = spots.get("tank", (-13.5, -0.5)); c = Vector((tk[0], tk[1], 4.2))   # bursts up out of the tank
            m = VX.Mob(name, kind, tuple(c), scale=1.0)
            subj.append((c - Vector((0, 0, 1.5)), True)); m.ground = False
            m.at(t0, tuple(c), yaw=0); m.at(t1, tuple(c + Vector((0.3, 0.2, 0.2))), yaw=60)
            if has(text, "laser", "guardião", "luta"):
                beam = box(f"beam{k}", (0.08, 0.08, 1), tuple(c), mat("beam_m", (1, 0.6, 0.2), emit=(1, 0.5, 0.15), estr=12),
                           bev=0)
                dvec = (hero_p + Vector((0, 0, 1.2))) - c
                beam.scale = (1, 1, dvec.length); beam.location = c + dvec / 2
                beam.rotation_euler = dvec.to_track_quat("Z", "Y").to_euler()
                sfx(t0 + 0.3, "rise", 0.6)
        elif role == "ghast":
            c = hero_p + Vector((-6, 7, 6))
            m = VX.Mob(name, kind, tuple(c), yaw=yaw_to(c, hero_p), scale=1.4)
            subj.append((c - Vector((0, 0, 1.5)), True))
            MC.hover(m, t0, t1)
            tf = t0 + (t1 - t0) * 0.35
            MC.fireball(f"fb{k}", tuple(c + Vector((0, -1.5, 1))), tuple(hero_p + Vector((0.6, 0.6, 1.2))), tf, tf + 0.9,
                        boom=has(text, "rebati", "atirar", "bolas"))
            if has(text, "rebati", "derrub"):
                h.swing(tf + 0.85, big=True)
        elif role == "flyer":
            m = VX.Mob(name, kind, (0, 0, 0), scale=1.6)
            fly_path(m, t0, t1, hero_p, 3 + j, 2.5 + j * 0.5, a0=j * 2.5, turns=0.3)
            subj.append((hero_p + Vector((math.cos(j * 2.5 + 0.9) * (3 + j), math.sin(j * 2.5 + 0.9) * (3 + j), 2.5)), True))
            flap(m, t0, t1, amp=25, rate=2)
        elif role == "bridge_creeper":
            cells = spots.get("bridge") or [(10, 8)]
            i = max(0, len(cells) - 11)
            p = Vector((cells[i][0] + 0.5, cells[i][1] + 0.5, 1))
            m = VX.Mob(name, kind, tuple(p), yaw=yaw_to(p, hero_p))
            subj.append((p, True))
            if has(text, "explos", "buraco"):
                tt = t0 + 0.6
                m.fuse(t0, tt); m.vanish(tt + 0.02)
                MC.explosion(f"ex{k}", tuple(p + Vector((0, 0, 0.5))), tt + 0.02)
        elif role in ("spawn_boss", "boss_wander", "warden_bridge"):
            p = free_spot(g, (hero_p.x, hero_p.y), rnd, 2.5, 4.5)
            m = VX.Mob(name, kind, tuple(p), yaw=yaw_to(p, hero_p), scale=1.0)
            subj.append((p, True))
            if role == "spawn_boss" and has(text, "subiu", "tremeu", "warden"):
                m.at(t0, tuple(p + Vector((0, 0, -3)))); m.at(t0 + 1.8, tuple(p), interp="LINEAR")
            else:
                p2 = free_spot(g, (p.x, p.y), rnd, 1.5, 3.0)
                m.walk(t0, t1, tuple(p), tuple(p2), rate=1.2, swing=20)
            m.ground = False
            if role == "warden_bridge" and has(text, "caiu", "destruir", "precisei"):
                tt = t0 + (t1 - t0) * 0.6
                m.at(tt, tuple(p), interp="LINEAR"); m.at(t1 + 1, tuple(p + Vector((0, 0, -14))), interp="LINEAR")
        elif role == "stare":
            p = free_spot(g, (hero_p.x, hero_p.y), rnd, 2.0, 4.0)
            m = VX.Mob(name, kind, tuple(p), yaw=yaw_to(p, hero_p))
            subj.append((p, True))
        elif role == "shulker":
            p = free_spot(g, (hero_p.x, hero_p.y), rnd, 2.0, 3.5)
            m = VX.Mob(name, kind, tuple(p), yaw=yaw_to(p, hero_p))
            subj.append((p, True))
            m.rot(t0, "lid", 0, 0, 0); m.rot(t0 + 0.6, "lid", -35, 0, 0); m.rot(t1, "lid", -35, 0, 0)
            if has(text, "flutuar", "acertou"):
                h.ground = False
                h.at(t0 + 0.8, tuple(hero_p), interp="LINEAR"); h.at(t1, tuple(hero_p + Vector((0, 0, 2.2))))
        elif role == "wither":
            c = hero_p + Vector((3.0, 4.0, 1.6))
            m = VX.Mob(name, kind, tuple(c), yaw=yaw_to(c, hero_p), scale=1.8)
            subj.append((c + Vector((0, 0, 2.2)), True))
            m.ground = False
            MC.hover(m, t0, t1, amp=0.5)
            for q in range(2):
                tf = t0 + 0.5 + q * (t1 - t0) * 0.45
                if tf + 0.8 < t1:
                    MC.fireball(f"wf{k}_{q}", tuple(c + Vector((0, 0, 1.2))),
                                tuple(hero_p + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 3), 0.3))), tf, tf + 0.8)
            if has(text, "explodiu", "último golpe", "golpe"):
                h.swing(t1 - 1.0, big=True)
                MC.explosion(f"wx{k}", tuple(c), t1 - 0.6, big=1.4)
                m.vanish(t1 - 0.55)
    # fights: the hero hits whatever came close
    for (m, stop, tw) in enemies:
        h.at(tw, yaw=yaw_to(hero_p, stop))
        for q in range(3):
            tt = tw + 0.1 + q * 0.5
            if tt < t1 - 0.2:
                h.swing(tt, big=q == 2); m.hurt(tt + 0.12); sfx(tt + 0.1, "thud", 0.6)
        if has(text, "venci", "derrot", "empurr", "consegui"):
            m.vanish(min(t1 - 0.05, tw + 1.6)); OB.spawn_fx(f"dx{m.name}", tuple(stop + Vector((0, 0, 1))), min(t1 - 0.05, tw + 1.6))
    # --- one-off props
    if ev.get("vigia_figure") or (has(text, "silhueta", "vigia", "ele estava") and day >= 29):
        vp = OB.VIGIA + Vector((-3.5, -3.5, 1))
        vg = VX.Mob("vigia", "vigia", tuple(vp), yaw=yaw_to(vp, hero_p))
        if has(text, "sumido", "pisquei"):
            vg.vanish(t0 + (t1 - t0) * 0.5)
    if day == 100 and (has(text, "vigia", "pessoa", "amigo", "terminei") or outro):
        vp = hero_p + Vector((1.6, 0.6, 0))
        vg = VX.Mob("vigia2", "vigia", tuple(vp), yaw=yaw_to(vp, hero_p))
        MC.idle(vg, t0, t1, seed=3)
        if has(text, "saiu", "acendeu"):
            MC.appear(vg, t0 + 1.0); OB.spawn_fx("vfx", tuple(vp + Vector((0, 0, 1))), t0 + 1.0)
    if ev.get("chest") and has(text, "baú", "mapa"):
        ob = VX.cube("chestpop", "chest", (0.5, 0.5, 1.5)); MC.pop_in(ob, t0 + 0.5); OB.spawn_fx("cfx", (0.5, 0.5, 1.5), t0 + 0.5)
    if day == 27 and has(text, "baú"):
        ob = VX.cube("chest2", "chest", (0.5, 0.5, 1.5)); MC.pop_in(ob, t0 + 0.5)
    if ev.get("tnt") and has(text, "tnt", "explodi", "câmara"):
        p = Vector((1.5, 11.5, 1.5)) + Vector((0, 0, 0))
        tt = t0 + (t1 - t0) * 0.55
        MC.explosion(f"tn{k}", tuple(p), tt, big=0.8)
    if ev.get("pearl") and has(text, "pérola", "atirei", "teletrans"):
        pe = VX.item("pearl", "pearl", px=0.05)
        a = hero_p + Vector((0, 0, 1.6)); b = a + (OB.VIGIA - a).normalized() * 18 + Vector((0, 0, -10))
        pe.location = a; pe.keyframe_insert("location", frame=F(t0 + 0.5))
        pe.location = a + (b - a) * 0.5 + Vector((0, 0, 3)); pe.keyframe_insert("location", frame=F(t0 + 1.4))
        pe.location = b; pe.keyframe_insert("location", frame=F(t1))
        h.swing(t0 + 0.4)
    if ev.get("eye") or (day >= 90 and has(text, "olho")):
        ey = VX.item("eye", "eye", px=0.05)
        c = Vector((0.5, 0.5, 2.0))
        for i in range(int((t1 - t0) / 0.5) + 1):
            ey.location = c + Vector((0, 0, 0.15 * math.sin(i))); ey.rotation_euler = (math.pi / 2, 0, i * 0.5)
            ey.keyframe_insert("location", frame=F(t0 + i * 0.5)); ey.keyframe_insert("rotation_euler", frame=F(t0 + i * 0.5))
    if ev.get("egg") and has(text, "ovo", "toquei", "escureceu"):
        m = mat("egg_m", (0.06, 0.02, 0.1), emit=(0.5, 0.1, 0.8), estr=1.2)
        e = box("egg", (0.7, 0.7, 0.9), (0.5, 0.5, 1.45), m, bev=0.12)
    if ev.get("core_glow") and has(text, "vermelho", "brilhar"):
        ob = spots["core_ob"]
        m = mat("redglow", (1, 0.2, 0.1), emit=(1, 0.15, 0.05), estr=2.0)
        gl = box("coreglow", (1.06, 1.06, 1.06), (0.5, 0.5, 0.5), m, bev=0)
        nd = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        for i in range(int((t1 - t0) / 0.4) + 1):
            nd.inputs["Emission Strength"].default_value = 1.0 + 3.0 * (i % 2)
            nd.inputs["Emission Strength"].keyframe_insert("default_value", frame=F(t0 + i * 0.4))
    if ev.get("blink") and has(text, "piscou", "sinal", "respondeu", "três", "luz"):
        ld = bpy.data.lights.get("vigia_L")
        if ld:
            for i in range(14):
                ld.energy = 9000 if (i % 4) < 2 and i < 12 else 0
                ld.keyframe_insert("energy", frame=F(t0 + 0.3 + i * 0.25))
    # tremors
    cam_kind = pick_camera(g, text, k, ev, bool(enemies) or any(r in ("ghast", "wither", "boss_wander", "spawn_boss")
                                                                 for _, r in roles),
                           gp["texts"][0].startswith("Dia ") or intro)
    if intro:
        cam_kind = ["rise", "under", "wide", "under", "drone", "side", "far", "far", "rise"][min(8, gp["idx"])]
    if outro or (day == 100 and has(text, "mundo")):
        cam_kind = "rise"
    focus = hero_p
    if enemies:
        focus = (hero_p + enemies[0][1]) / 2
    a0 = math.radians((k * 67) % 360)
    shown = [p for p, ment in subj if ment]
    vig_story = cam_kind == "far"
    if shown and not vig_story and not (intro and cam_kind in ("far",)):
        # every creature in this shot is in frame together with the hero
        cam = frame_cam(g, t0, t1, [hero_p] + shown, a0, close=len(shown) == 1 and not intro,
                        high=any(r in ("ghast", "flyer") for _, r in roles),
                        low=any(r == "wither" for _, r in roles))
    elif cam_kind == "block":
        cam = frame_cam(g, t0, t1, [Vector((0.5, 0.5, 0.2)), hero_p] if (hero_p - Vector((0.5, 0.5, 1))).length < 4
                        else [Vector((0.5, 0.5, 0.2))], a0, close=True, high=True)
    elif cam_kind in ("close", "low", "side"):
        cam = frame_cam(g, t0, t1, [hero_p], a0, close=cam_kind == "close")
    else:
        cam = cam_move(g, cam_kind, t0, t1, hero_p, focus, R, a0, at_vigia=at_vigia and cam_kind not in ("far",))
    if cam is None and shown:                  # creatures: a high framed view always works
        cam = frame_cam(g, t0, t1, [hero_p] + shown, a0, high=True)
    if cam is None:
        cam = cam_move(g, "drone", t0, t1, hero_p, focus, R, a0, at_vigia=at_vigia)
    if has(text, "tremer", "tremeu", "chão tremeu", "explodiu", "explosão"):
        MC.shake(cam, t0 + 0.4, min(t1, t0 + 1.8), amp=0.035)
    # HUD + titles
    danger = bool(enemies) or any(r in ("wither", "spawn_boss", "boss_wander", "ghast") for _, r in roles)
    hearts = 10.0 if not danger else max(3.0, 8.0 - (day % 5))
    food = max(3.0, 10.0 - (day % 7))
    if not intro:
        hud(t0, t1, hearts=hearts, food=food, xp=(day % 10) / 10 + 0.05, level=day // 2, armor=min(10, day // 8))
    if gp["texts"][0].startswith("Dia ") and not intro:
        if gp["phase"] and DAY_FIRST.get(("day", day)) == k and (day - 1) % 10 == 0:
            ph = gp["phase"].split(" ", 1)
            hud(max(0.0, gp["start"] - 1.75), gp["start"] + 0.05, title=f"FASE {ph[0]} · {ph[1]}")
        hud(gp["start"] + 0.05, gp["start"] + 1.9, title=f"DIA {day}")
    # sound beds
    if sky in (N, "storm"):
        sfx(t0, "wind", 0.25)
    if danger:
        sfx(t0 + 0.2, "zombie", 0.35) if any(kk in ("zombie", "drowned", "husk") for kk, _ in roles) else None


for gp in G:
    V.shot(gp["k"] + 1, gp["t0"], gp["t1"], gp["text"][:90])((lambda gp=gp: (lambda: make(gp)))())
