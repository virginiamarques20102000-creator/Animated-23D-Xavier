"""ultima_mulher_01: "A Ultima Mulher" ep. 1. 9:16, ~58 s. Narrator (male, PT-BR) speaks to "voce".
Look: 3D Roblox-style characters in front of 2D painted backdrops (rbx/ultima.py), red dusk then blue night.
Camera always looks toward +Y (the backdrops); action around the origin."""
from shotkit import *
from rbx import story
from rbx.story import *
from rbx import ultima as U
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)

BED = (4.5, 0.0, 0.0)
SIT = (4.5, 2.0, 0.75)              # her root sitting up in bed (back to the headboard)
TV_LOC, TV_ROT = (-6.0, -4.0, 0.0), 116.0
WIN = (-6.0, 5.6, 0.0)              # in front of the painted window


def tv_frame():
    """World centre of the TV screen and its facing direction."""
    th = math.radians(TV_ROT)
    fwd = Vector((math.sin(th), -math.cos(th), 0))
    right = Vector((math.cos(th), math.sin(th), 0))
    c = Vector(TV_LOC) + fwd * 0.27 + Vector((0, 0, 4.1))
    return c, fwd, right


def room(tv_on=True, screen="tv_news.png"):
    U.quarto(); U.bed(BED); U.tv(TV_LOC, TV_ROT, on=tv_on, screen=screen)


def sit(E, t, **kw):
    E.pose(t, loc=SIT, rot=0, legL=(88, 2), legR=(88, -2), **kw)


def screen_shot(t0, t1, u0, u1, d0, d1, v0=0.0, v1=0.0, lens=35):
    """Camera in front of the TV screen; u = sideways offset, d = distance, v = height offset."""
    c, fwd, right = tv_frame()
    cam = Cam()
    cam.key(t0, tuple(c + fwd * d0 + right * u0 + Vector((0, 0, v0))), tuple(c + right * u0 + Vector((0, 0, v0))), lens=lens)
    cam.key(t1, tuple(c + fwd * d1 + right * u1 + Vector((0, 0, v1))), tuple(c + right * u1 + Vector((0, 0, v1))), lens=lens,
            ease="EASE_IN_OUT")
    cam.handheld(0.5)
    return cam


def men_line(t0, t1, n=7, y=4.0, spread=4.2, expr="smile", seed=1, stagger=1.6):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x = (i - (n - 1) / 2) * spread + rnd.uniform(-0.6, 0.6)
        p = (x, y + (i % 2) * stagger + rnd.uniform(-0.5, 0.5), 0)
        M = U.homem(i, t0, t1, expr)
        M.pose(t0, loc=p, rot=rnd.uniform(-8, 8), armL=(0, 3), armR=(0, 3))
        out.append(M)
    return out


# ================================================================== 1. WAKE UP
@S(1, 0, 2, "INDOOR wakes up: sits up in bed and stretches (armpit hair), yawns")
def s01(t0, t1):
    room(tv_on=False)
    E = U.ela(t0, t1, "sleepy", pack=False)
    sit(E, t0, torso=(0, -62, 0), head=(0, -10, 0), armL=(10, 8), armR=(10, 8))
    sit(E, t0 + 0.35, torso=(0, 4, 0), head=(0, 6, 0))
    E.pose(t0 + 0.55, armL=(12, 160), armR=(12, 160), torso=(0, -6, 0), head=(0, -14, 0))
    E.pose(t1, armL=(8, 168), armR=(8, 168), torso=(0, -8, 0), head=(0, -16, 0))
    E.face(t0, "sleepy"); E.face(t0 + 0.5, "yawn")
    look = (4.5, 2.0, 4.9)
    cam = Cam()
    cam.key(t0, (4.0, -7.6, 5.8), look, lens=26)
    cam.key(t1, (4.3, -5.8, 5.4), look, lens=26, ease="EASE_OUT")
    cam.crash(t0, 18, 24, 0.18)
    cam.handheld(0.6)
    light("face_fill", "AREA", (2, -6, 7), 160, (1.0, 0.75, 0.6), size=4, target=look)
    sfx(t0, "whoosh", 0.5)
    sfx(t0 + 0.5, "yawn_f", 0.6)


@S(2, 2, 5, "INDOOR liga a televisao: TV clicks on with static, then the news")
def s02(t0, t1):
    room(tv_on=True, screen="tv_static.png")
    screen_shot(t0, t1, -0.2, 0.2, 9.0, 6.5, 0.4, 0.2, lens=28)
    E = U.ela(t0, t1, "neutral", pack=False)
    sit(E, t0, armR=(80, -10), armL=(10, 8))
    sfx(t0 + 0.05, "click", 0.8)
    sfx(t0 + 0.1, "static", 0.5)


@S(3, 5, 9, "INDOOR e descobre que e a: her face lit blue by the TV, eyes go wide")
def s03(t0, t1):
    room()
    E = U.ela(t0, t1, "neutral", pack=False)
    sit(E, t0, armL=(30, 10), armR=(30, 10))
    E.pose(t0, head=(-25, 0, 0))
    E.face(t0 + 0.45, "gasp")
    look = (4.5, 1.8, 5.35)
    cam = Cam()
    cam.push(t0, t1, look, 7.0, 5.0, yaw=-35, pitch=2, lens=40, fstop=2.2)
    cam.handheld(0.5)
    light("tv_face", "AREA", (0.0, -2.5, 5.6), 320, (0.45, 0.6, 1.0), size=3, target=look)
    sfx(t0 + 0.45, "sting", 0.7)


@S(4, 9, 15, "unica mulher que sobrou no mundo: she alone in the empty dusk street, camera rises away")
def s04(t0, t1):
    U.rua()
    E = U.ela(t0, t1, "scared")
    E.pose(t0, loc=(0, 0, 0), rot=10)
    E.look(t0 + 0.3, yaw=-30)
    E.look(t0 + 0.9, yaw=25)
    cam = Cam()
    cam.key(t0, (1.5, -9, 4.5), (0, 0, 3.5), lens=30)
    cam.key(t1, (3, -34, 24), (0, 4, 2), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.4)
    sfx(t0, "wind", 0.7)
    sfx(t0, "drone", 0.7)


# ================================================================== 2. THE NEWS
@S(5, 15, 19, "INDOOR No jornal, a noticia: push in on the TV")
def s05(t0, t1):
    room()
    screen_shot(t0, t1, 0.0, 0.0, 7.5, 4.4, 0.0, 0.0, lens=30)
    sfx(t0, "news", 0.6)


@S(6, 19, 24, "INDOOR das tres ultimas mulheres vivas: slide across the three portraits")
def s06(t0, t1):
    room()
    screen_shot(t0, t1, -1.6, 1.6, 2.6, 2.4, -0.1, -0.1, lens=30)


@S(7, 24, 28, "INDOOR duas ja foram capturadas: the two red X")
def s07(t0, t1):
    room()
    screen_shot(t0, t1, -1.4, -0.4, 2.1, 1.8, -0.2, -0.15, lens=32)
    sfx(t0 + 0.15, "stamp", 0.8)
    sfx(t0 + 0.55, "stamp", 0.8)


@S(8, 28, 31, "INDOOR So falta voce: crash zoom into her own portrait")
def s08(t0, t1):
    room()
    c, fwd, right = tv_frame()
    tgt = c + right * 1.5 + Vector((0, 0, -0.1))
    cam = Cam()
    cam.key(t0, tuple(tgt + fwd * 3.2), tuple(tgt), lens=30)
    cam.key(t1, tuple(tgt + fwd * 1.3), tuple(tgt), lens=30, ease="EASE_OUT")
    cam.crash(t0 + 0.05, 24, 34, 0.12)
    cam.handheld(1.0)
    sfx(t0, "hit", 0.9)


@S(9, 31, 33, "INDOOR Pela janela: she runs to the window, back to us")
def s09(t0, t1):
    room()
    E = U.ela(t0, t1, "scared", pack=False)
    E.walk(t0, t1, (0.5, -1.0, 0), (WIN[0] + 1.0, WIN[1] - 1.6, 0), rate=3.0)
    cam = Cam()
    cam.key(t0, (4, -10, 5.5), (0, 0, 4.5), lens=26)
    cam.key(t1, (0, -6, 5.6), (WIN[0] + 1, WIN[1], 5.0), lens=26)
    cam.handheld(0.8)
    light("win_back", "AREA", (WIN[0] + 1, WIN[1] - 0.5, 7.5), 500, (1.0, 0.5, 0.3), size=4, target=(WIN[0] + 1, WIN[1] - 2, 4))
    light("room_fill", "AREA", (3, -8, 7), 150, (0.8, 0.6, 0.7), size=5, target=(-3, 3, 4))
    sfx(t0, "footsteps", 0.6)


# ================================================================== 3. THE MEN IN THE STREET
@S(10, 33, 39, "voce ve os homens na rua: POV from the window, high wide over the men")
def s10(t0, t1):
    U.rua()
    men_line(t0, t1, n=7, y=6, spread=4.4, expr="smile", seed=3)
    cam = Cam()
    cam.key(t0, (0, -30, 15), (0, 6, 2.5), lens=30)
    cam.key(t1, (0, -26, 13.5), (0, 6, 2.6), lens=30, ease="EASE_IN_OUT")
    cam.handheld(0.3)
    sfx(t0, "wind", 0.5)


@S(11, 39, 41, "Todos parados: low angle tracking along the frozen line")
def s11(t0, t1):
    U.rua()
    men_line(t0, t1, n=7, y=6, spread=4.4, expr="smile", seed=3)
    cam = Cam()
    cam.key(t0, (-10, -3, 2.2), (-6, 8, 4.5), lens=24)
    cam.key(t1, (6, -3, 2.2), (10, 8, 4.5), lens=24)
    sfx(t0, "heartbeat", 0.7)


@S(12, 41, 44, "Todos olhando: all heads tilt together and look up at the camera")
def s12(t0, t1):
    U.rua()
    ms = men_line(t0, t1, n=7, y=6, spread=4.4, expr="smile", seed=3)
    for k, M in enumerate(ms):
        tt = t0 + 0.25 + 0.03 * k
        M.pose(t0, head=(0, 0, 0))
        M.look(tt, yaw=0, pitch=-14, roll=(-16 if k % 2 else 14), settle=0.12)
        M.face(tt, "grin")
    cam = Cam()
    cam.key(t0, (0, -22, 10), (0, 6, 4.0), lens=32)
    cam.key(t1, (0, -18, 9), (0, 6, 4.2), lens=32)
    cam.handheld(0.5)
    sfx(t0 + 0.25, "creak", 0.8)


@S(13, 44, 46, "pra sua casa: extreme close-up, the grin")
def s13(t0, t1):
    U.rua()
    M = U.homem(0, t0, t1, "grin")
    M.pose(t0, loc=(0, 0, 0), rot=0)
    M.pose(t0, head=(0, -10, 12))
    M.face(t0, eyes="wide", mouth="grin")
    cam = Cam()
    cam.key(t0, (0.3, -7.0, 4.3), (0, 0, 4.7), lens=40, focus=(0, -0.6, 4.7), fstop=2.0)
    cam.key(t1, (0.2, -4.6, 4.5), (0, 0, 4.7), lens=40, focus=(0, -0.6, 4.7), fstop=2.0, ease="EASE_IN")
    cam.handheld(0.6)
    light("creep_key", "AREA", (0, -5, 2.5), 200, (1.0, 0.6, 0.45), size=2, target=(0, 0, 4.7))
    sfx(t0, "sting", 0.9)


@S(14, 46, 50, "INDOOR Voce precisa sair dali: she grabs the backpack, panic, handheld")
def s14(t0, t1):
    room()
    E = U.ela(t0, t1, "terror", pack=True)
    p = (1.0, -1.0, 0)
    E.pose(t0, loc=p, rot=-30)
    E.act(t0 + 0.1, "hands_head", expr="terror")
    E.act(t0 + 0.8, "fists", expr="determined")
    E.look(t0 + 0.4, yaw=40); E.look(t0 + 0.9, yaw=-30)
    cam = Cam()
    cam.push(t0, t1, (1, -1, 4.4), 9, 7, yaw=-25, pitch=6, lens=26, yaw1=-10)
    cam.handheld(2.0)
    light("face_fill", "AREA", (-2, -7, 7), 220, (1.0, 0.7, 0.55), size=4, target=(1, -1, 4.4))
    sfx(t0 + 0.1, "gasp_f", 0.7)


@S(15, 50, 51, "Agora: she bursts out running toward the lens, whip")
def s15(t0, t1):
    U.rua()
    E = U.ela(t0, t1, "terror")
    E.run(t0, t1 + 0.3, (0, 10, 0), (1, -6, 0))
    cam = Cam()
    cam.key(t0, (-6, -14, 3.2), (6, 4, 4), lens=22)
    cam.key(t1, (3, -13, 3.2), (0, 2, 4), lens=22, ease="EASE_IN_OUT")
    sfx(t0, "whoosh", 0.9)
    sfx(t0, "door_slam", 0.8)


# ================================================================== 4. RULE 1
@S(16, 51, 54, "REGRA 1: her silhouette running across the red sky, tracking")
def s16(t0, t1):
    U.rua(houses=False)
    E = U.ela(t0, t1, "terror")
    E.run(t0, t1, (-12, 8, 0), (8, 8, 0))
    cam = Cam()
    cam.key(t0, (-9, -6, 1.2), (-7, 8, 5.5), lens=26)
    cam.key(t1, (5, -6, 1.2), (7, 8, 5.5), lens=26)
    sfx(t0, "boom_low", 0.9)


@S(17, 54, 61, "nunca confie em quem sorri: a man leans slowly into the lens, smile spreading")
def s17(t0, t1):
    U.rua()
    M = U.homem(4, t0, t1, "smile")
    M.pose(t0, loc=(0, 0, 0), rot=0, torso=(0, 0, 0), head=(0, 0, 0))
    M.pose(t1, torso=(0, 22, 0), head=(0, -18, -10))
    M.face(t0, eyes="normal", mouth="smile")
    M.face(t0 + 0.9, eyes="normal", mouth="grin")
    M.face(t0 + 1.6, eyes="wide", mouth="laugh")
    cam = Cam()
    cam.key(t0, (0.4, -9, 4.6), (0, 0, 4.6), lens=36, focus=(0, 0, 4.6), fstop=2.4)
    cam.key(t1, (0.2, -6.2, 4.4), (0, -1.5, 4.3), lens=36, focus=(0, -1.5, 4.3), fstop=2.4)
    cam.handheld(0.4)
    light("creep_key", "AREA", (1.5, -5, 2.0), 220, (1.0, 0.55, 0.4), size=2, target=(0, 0, 4.7))
    sfx(t0 + 0.9, "creak", 0.6)


# ================================================================== 5. JULIA
@S(18, 61, 64, "A Julia confiou: Julia alone, timid, looking at someone off screen")
def s18(t0, t1):
    U.rua()
    J = U.julia(t0, t1, "worried")
    J.pose(t0, loc=(0, 0, 0), rot=15, armL=(20, -20), armR=(20, -20))
    J.look(t0 + 0.4, yaw=25, pitch=6)
    cam = Cam()
    cam.push(t0, t1, (0, 0, 4.4), 9, 7.0, yaw=-10, pitch=4, lens=32, yaw1=-4)
    cam.handheld(0.5)


@S(19, 64, 70, "Um homem ofereceu comida e abrigo: man holds out bread, points at his door")
def s19(t0, t1):
    U.rua()
    J = U.julia(t0, t1, "worried")
    J.pose(t0, loc=(2.6, 0, 0), rot=-45)
    M = U.homem(3, t0, t1, "smile")
    M.pose(t0, loc=(-2.6, 0, 0), rot=45)
    M.act(t0 + 0.1, "hold")
    bread = box("bread", (0.9, 1.6, 0.6), (0, -1.4, -1.9), mat("bread", hexc("#c8893e"), 0.8), 0.25, parent=M.shR)
    tc = V.t("abrigo") if True else t0
    M.act(tc, "point_l", expr="grin")
    J.face(t0 + 0.8, "neutral"); J.face(tc + 0.4, "smile")
    J.act(t0 + 1.0, "reach")
    cam = Cam()
    cam.key(t0, (0, -12, 4.5), (0, 0, 4.0), lens=26)
    cam.key(t1, (1.5, -10.5, 4.3), (0, 0, 4.0), lens=26)
    cam.handheld(0.5)


@S(20, 70, 72, "Ela foi: from behind, she walks with him to a dark door, his hand on her shoulder")
def s20(t0, t1):
    U.rua()
    J = U.julia(t0, t1, "neutral")
    M = U.homem(3, t0, t1, "grin")
    J.walk(t0, t1 + 0.5, (1.2, -2, 0), (1.0, 12, 0), rate=2.0)
    M.walk(t0, t1 + 0.5, (-1.4, -2.4, 0), (-1.2, 11.6, 0), rate=2.0)
    M.pose(t0 + 0.3, armL=(80, -40))
    M.look(t0 + 0.6, yaw=150, settle=0.5)        # he looks back at the camera
    cam = Cam()
    cam.key(t0, (0, -13, 5), (0, 4, 3.5), lens=28)
    cam.key(t1, (0, -11.5, 4.8), (0, 6, 3.5), lens=28)
    sfx(t0, "footsteps", 0.5)


@S(21, 72, 78, "INDOOR Hoje ela vive acorrentada num porao: basement reveal, chain to her ankle")
def s21(t0, t1):
    U.porao()
    J = U.julia(t0, t1, "lookdown")
    J.pose(t0, loc=(-1.5, 1.0, 0), rot=10, torso=(0, 6, 0), head=(0, 10, 0), armL=(10, 6), armR=(10, 6))
    U.chain("ch_julia", (-7.0, 5.8, 0.6), (-1.0, 0.9, 0.5), size=0.2)
    cyl("cuff", 0.62, 0.35, (-1.0, 0.9, 0.5), mat("chain_iron", hexc("#55585c"), 0.35, metal=0.9), 16)
    cam = Cam()
    cam.key(t0, (-1.0, -5.5, 3.6), (-1.5, 1, 4.2), lens=30)
    cam.key(t1, (-2.5, -12.5, 5.0), (-2.5, 1.5, 3.4), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.4)
    sfx(t0, "chain", 0.8)
    sfx(t0, "drone", 0.6)


@S(22, 78, 83, "INDOOR lavando louca dia e noite: at the sink, scrubbing, tower of plates, tears")
def s22(t0, t1):
    U.porao()
    S_ = U.sink((0.6, -1.6, 0))
    S_.rotation_euler[2] = math.radians(180)
    J = U.julia(t0, t1, "cry")
    J.pose(t0, loc=(0.6, 1.6, 0), rot=0, torso=(0, 10, 0), head=(0, 12, 0))
    t = t0
    while t < t1:
        J.pose(t, armL=(78, -12), armR=(62, -18))
        J.pose(t + 0.16, armL=(70, -22), armR=(74, -8))
        t += 0.32
    J.pose(t0, legL=(0, 0))
    U.chain("ch_julia2", (-6, 5.8, 0.6), (0.2, 1.6, 0.5), size=0.2)
    cam = Cam()
    cam.key(t0, (2.5, -9.5, 6.4), (0.6, 1.2, 4.3), lens=30)
    cam.key(t1, (1.8, -8.2, 6.1), (0.6, 1.2, 4.4), lens=32)
    cam.handheld(0.4)
    for k in range(4):
        sfx(t0 + 0.2 + k * 0.4, "clink", 0.5)


@S(23, 83, 89, "INDOOR sem ver a luz do sol: she looks up at the tiny barred window, low angle")
def s23(t0, t1):
    U.porao()
    J = U.julia(t0, t1, "lookup")
    J.pose(t0, loc=(-1.0, 1.0, 0), rot=0, head=(0, -12, 0))
    J.pose(t1, head=(0, -24, 0))
    J.face(t0 + 0.8, eyes="cry", mouth="frown")
    cam = Cam()
    cam.key(t0, (-0.6, -5.5, 3.6), (-1.0, 1.0, 5.2), lens=30)
    cam.key(t1, (-0.7, -4.4, 3.5), (-1.0, 1.0, 5.3), lens=32)
    light("no_sun", "SPOT", (-1.0, -1.5, 11), 1800, (0.75, 0.8, 1.0), spot=25, target=(-1.0, 1.0, 5))
    cam.handheld(0.4)


# ================================================================== 6. BIA
@S(24, 89, 93, "A Bia tambem confiou: a grinning man takes Bia by the hand")
def s24(t0, t1):
    U.rua()
    B = U.bia(t0, t1, "worried")
    B.pose(t0, loc=(1.8, 0, 0), rot=-60)
    M = U.homem(1, t0, t1, "smile")
    M.pose(t0, loc=(-2.2, 0.6, 0), rot=80)
    M.act(t0 + 0.2, "reach")
    B.act(t0 + 0.5, "reach")
    B.face(t0 + 0.6, "smile")
    cam = Cam()
    cam.key(t0, (0, -10, 4.0), (0, 0, 4.0), lens=28)
    cam.key(t1, (-1, -9, 4.4), (0, 0, 4.0), lens=28)
    cam.handheld(0.5)


@S(25, 93, 97, "Levaram ela pro Galpao: two men drag Bia toward the warehouse at night")
def s25(t0, t1):
    U.galpao()
    B = U.bia(t0, t1, "scream")
    M1 = U.homem(2, t0, t1, "grin"); M2 = U.homem(5, t0, t1, "grin")
    B.walk(t0, t1 + 1, (0, -4, 0), (0, 14, 0), rate=3.2, swing=18)
    M1.walk(t0, t1 + 1, (-3.2, -4, 0), (-3.2, 14, 0), rate=2.4)
    M2.walk(t0, t1 + 1, (3.2, -4, 0), (3.2, 14, 0), rate=2.4)
    B.pose(t0 + 0.05, armL=(60, 70), armR=(60, 70))
    B.look(t0 + 0.3, yaw=160, settle=0.3)
    M1.pose(t0 + 0.05, armL=(60, -60)); M2.pose(t0 + 0.05, armR=(60, -60))
    cam = Cam()
    cam.key(t0, (2, -16, 5), (0, 10, 5), lens=26)
    cam.key(t1, (1, -12, 5), (0, 14, 6), lens=26)
    cam.handheld(0.6)
    light("drag_fill", "AREA", (6, -10, 9), 500, (0.55, 0.6, 1.0), size=6, target=(0, 2, 3))
    sfx(t0, "scream_far", 0.4)
    sfx(t0, "drag", 0.6)


@S(26, 97, 104, "Ninguem fala o que acontece la dentro: man at the door, finger to his lips")
def s26(t0, t1):
    U.galpao()
    M = U.homem(2, t0, t1, "smile")
    M.pose(t0, loc=(0, 30, 0), rot=0)
    M.act(t0 + 0.6, "phone")
    M.pose(t0 + 0.8, armR=(150, -48), head=(0, 4, 0))
    M.face(t0 + 0.6, eyes="normal", mouth="o")
    cam = Cam()
    cam.key(t0, (0, 8, 6.5), (0, 30, 5.5), lens=26)
    cam.key(t1, (0, 22, 5.2), (0, 30, 4.8), lens=30, ease="EASE_IN_OUT")
    light("door_red_key", "SPOT", (0, 26, 5), 1500, (1, 0.2, 0.15), spot=60, target=(0, 30, 4.6))
    sfx(t0 + 0.8, "shh", 0.7)


@S(27, 104, 108, "Ela nunca mais saiu: the red light behind the door pulses and dies")
def s27(t0, t1):
    U.galpao()
    lamp = D.objects["red_door"]
    for k, (dt, e) in enumerate(((0.0, 30000), (0.3, 9000), (0.45, 32000), (0.7, 6000), (0.85, 26000), (1.1, 0))):
        lamp.data.energy = e; lamp.data.keyframe_insert("energy", frame=F(t0 + dt))
    cam = Cam()
    cam.key(t0, (0, -10, 6), (0, 70, 14), lens=24)
    cam.key(t1, (0, -6, 5.5), (0, 70, 14), lens=26)
    sfx(t0 + 1.1, "power_off", 0.8)


# ================================================================== 7. RULE 2
@S(28, 108, 111, "REGRA 2: night street, she walks alone with the backpack, red moon")
def s28(t0, t1):
    U.rua(night=True)
    E = U.ela(t0, t1, "worried")
    E.walk(t0, t1, (-5, 2, 0), (3, 4, 0), rate=2.2)
    E.look(t0 + 0.5, yaw=-40)
    cam = Cam()
    cam.key(t0, (2, -16, 3.0), (-1, 4, 6), lens=24)
    cam.key(t1, (4, -15, 3.0), (2, 4, 6), lens=24)
    light("rim", "AREA", (0, 10, 8), 400, (0.5, 0.6, 1.0), size=6, target=(0, 3, 4))
    sfx(t0, "boom_low", 0.9)


@S(29, 111, 115, "nunca durma duas noites: she sleeps sitting against a wall, hugging her knees")
def s29(t0, t1):
    U.rua(night=True)
    box("wall_a", (14, 1.2, 7), (0, 3.6, 3.5), mat("wall_night", hexc("#3a3540"), 0.9), 0.1)
    E = U.ela(t0, t1, "yawn")
    E.face(t0, eyes="closed", mouth="flat")
    E.pose(t0, loc=(0, 2.0, -1.2), rot=0, legL=(110, 4), legR=(110, -4), armL=(55, -30), armR=(55, -30),
           torso=(0, 6, 0), head=(0, 18, 0))
    cam = Cam()
    cam.push(t0, t1, (0, 2.0, 2.8), 12, 9.5, yaw=-20, pitch=10, lens=30)
    light("moon_key", "AREA", (-5, -5, 8), 260, (0.5, 0.6, 1.0), size=5, target=(0, 2, 2.6))
    sfx(t0, "crickets", 0.5)


@S(30, 115, 118, "no mesmo lugar: her eyes snap open, she is up and moving")
def s30(t0, t1):
    U.rua(night=True)
    box("wall_a", (14, 1.2, 7), (0, 3.6, 3.5), mat("wall_night", hexc("#3a3540"), 0.9), 0.1)
    E = U.ela(t0, t1, "neutral")
    E.face(t0, eyes="closed", mouth="flat")
    E.pose(t0, loc=(0, 2.0, -1.2), legL=(110, 4), legR=(110, -4), armL=(70, -30), armR=(70, -30),
           torso=(0, 6, 0), head=(0, 18, 0))
    to = t0 + 0.35
    E.face(to, "shock")
    E.pose(to, head=(0, -4, 0))
    E.pose(to + 0.35, loc=(0, 2.0, 0), legL=(0, 0), legR=(0, 0), armL=(30, 20), armR=(30, 20), torso=(0, 0, 0))
    E.look(to + 0.5, yaw=-40)
    look = (0, 2.0, 3.0)
    cam = Cam()
    cam.key(t0, (0.5, -3.6, 3.2), look, lens=32)
    cam.key(t1, (1.0, -7.0, 4.2), (0, 2, 4.2), lens=30, ease="EASE_OUT")
    cam.crash(to, 30, 40, 0.1)
    cam.handheld(1.0)
    light("moon_key", "AREA", (-5, -5, 8), 260, (0.5, 0.6, 1.0), size=5, target=(0, 2, 3))
    sfx(to, "hit", 0.6)


# ================================================================== 8. RULE 3: THE WHISTLE
@S(31, 118, 121, "REGRA 3: far silhouette of a man under the red moon, fog")
def s31(t0, t1):
    U.rua(night=True)
    M = U.homem(1, t0, t1, "smile")
    M.pose(t0, loc=(0, 14, 0), rot=0)
    cam = Cam()
    cam.key(t0, (0, -16, 3.2), (0, 14, 5), lens=34)
    cam.key(t1, (0, -12, 3.2), (0, 14, 5.2), lens=34)
    light("back_rim", "AREA", (0, 22, 7), 1600, (0.9, 0.3, 0.3), size=4, target=(0, 14, 4))
    sfx(t0, "boom_low", 0.9)


@S(32, 121, 125, "se ouvir um assobio: close on the man whistling, head tilting")
def s32(t0, t1):
    U.rua(night=True)
    M = U.homem(1, t0, t1, "smile")
    M.pose(t0, loc=(0, 0, 0), rot=0)
    M.face(t0 + 0.2, eyes="normal", mouth="o")
    M.pose(t0, head=(0, 0, 0)); M.pose(t1, head=(0, -6, -18))
    cam = Cam()
    cam.key(t0, (0.6, -7.2, 4.2), (0, 0, 4.7), lens=38, focus=(0, -0.6, 4.7), fstop=2.2)
    cam.key(t1, (0.3, -5.6, 4.4), (0, 0, 4.7), lens=38, focus=(0, -0.6, 4.7), fstop=2.2)
    light("under", "AREA", (0, -3, 1.5), 260, (0.7, 0.8, 1.0), size=1.5, target=(0, 0, 4.7))
    sfx(t0 + 0.2, "whistle", 0.9)


@S(33, 125, 126, "corre: she sprints past the lens")
def s33(t0, t1):
    U.rua(night=True)
    E = U.ela(t0, t1, "terror")
    E.run(t0 - 0.2, t1 + 0.2, (-8, 2, 0), (6, -2, 0))
    cam = Cam()
    cam.key(t0, (0, -8, 3.2), (-4, 2, 4.2), lens=22)
    cam.key(t1, (0, -8, 3.2), (5, -1, 4.2), lens=22)
    light("moon_key", "AREA", (-5, -8, 8), 300, (0.5, 0.6, 1.0), size=5, target=(0, 0, 3))
    sfx(t0, "whoosh", 1.0)


@S(34, 126, 130, "Naquela noite, voce ouve: she freezes, head snaps around, eyes wide")
def s34(t0, t1):
    U.rua(night=True)
    E = U.ela(t0, t1, "worried")
    E.pose(t0, loc=(0, 0, 0), rot=-20)
    th = V.t("ouve.") if False else V.w(129)
    E.look(th, yaw=55, pitch=-4, settle=0.12)
    E.face(th, "terror")
    cam = Cam()
    cam.push(t0, t1, (0, 0, 4.6), 7.5, 5.5, yaw=35, pitch=2, lens=34, yaw1=40)
    cam.crash(th, 34, 46, 0.1)
    cam.handheld(1.0)
    light("moon_key", "AREA", (-4, -6, 8), 300, (0.5, 0.6, 1.0), size=5, target=(0, 0, 4.4))
    sfx(t0 + 0.2, "whistle", 0.6)
    sfx(th, "sting", 0.8)


# ================================================================== 9. THE CAR
CAR = (0.0, 0.0, 0.0)
CS = 1.45
SEAT = (-1.1 * CS, 0.2 * CS, 2.6 * CS - 1.5)      # left front seat, her sitting root (car not rotated)


def in_car(E, t, duck=True, **kw):
    E.pose(t, loc=SEAT, rot=0, legL=(88, 3), legR=(88, -3), hipz=-0.35 if duck else 0, **kw)


def night_car():
    U.rua(night=True)
    U.old_car("carro", CAR, 0, scale=CS)


@S(35, 130, 138, "Voce se esconde dentro de um carro velho: she dives in, wide night shot")
def s35(t0, t1):
    night_car()
    E = U.ela(t0, t1, "terror")
    E.run(t0, t0 + 0.9, (-12, -6, 0), (-4.6, -1.2, 0))
    ti = t0 + 1.0
    E.pose(ti, loc=(-4.0, 0.2, 1.5))
    in_car(E, ti + 0.3, armL=(60, 30), armR=(60, 30))
    cam = Cam()
    cam.key(t0, (-14, -18, 6), (-3, 0, 3), lens=24)
    cam.key(t1, (-11, -15, 5), (-1.5, 0, 3.4), lens=24)
    light("moon_key", "AREA", (-8, -8, 10), 500, (0.5, 0.6, 1.0), size=6, target=(-1, 0, 3))
    sfx(ti, "car_door", 0.9)


@S(36, 138, 140, "sem respirar: inside the car, hands over her mouth, eyes wide")
def s36(t0, t1):
    night_car()
    E = U.ela(t0, t1, "terror")
    in_car(E, t0, armL=(140, -28), armR=(140, -24), head=(0, 6, 0))
    E.face(t0, eyes="scared", mouth="flat")
    hp = Vector(SEAT) + Vector((0, 0, 4.62 - 0.35))
    cam = Cam()
    cam.key(t0, tuple(hp + Vector((-1.2, -4.4, 0.3))), tuple(hp), lens=34, focus=tuple(hp), fstop=2.4)
    cam.key(t1, tuple(hp + Vector((-1.0, -3.8, 0.2))), tuple(hp), lens=34, focus=tuple(hp), fstop=2.4)
    cam.handheld(0.5)
    light("dash_glow", "AREA", tuple(hp + Vector((0.5, -2.5, -1))), 60, (0.45, 0.55, 1.0), size=1.5, target=tuple(hp))
    sfx(t0, "heartbeat", 0.9)


@S(37, 140, 145, "Uma lanterna passa pelo vidro: man with a flashlight walks past the car, beam sweeping")
def s37(t0, t1):
    night_car()
    E = U.ela(t0, t1, "terror")
    in_car(E, t0, armL=(140, -28), armR=(140, -24), head=(0, 10, 0))
    M = U.homem(0, t0, t1, "smile")
    M.walk(t0, t1, (-12, 7, 0), (-6.5, -2, 0), rate=1.6)
    M.pose(t0, armR=(82, 0))
    M.pose(t1, armR=(80, -25))
    U.flashlight(M, energy=9000)
    light("car_rim", "AREA", (8, 6, 9), 500, (0.5, 0.6, 1.0), size=6, target=(-2, 0, 3))
    cam = Cam()
    cam.key(t0, (-17, -13, 5.5), (-6, 3, 4), lens=26)
    cam.key(t1, (-15.5, -12, 5.2), (-5, 1, 4), lens=26)
    sfx(t0, "footsteps", 0.6)


@S(38, 145, 147, "e para: the beam stops dead on her face")
def s38(t0, t1):
    night_car()
    E = U.ela(t0, t1, "terror")
    in_car(E, t0, armL=(140, -28), armR=(140, -24), head=(-12, 6, 0))
    hp = Vector(SEAT) + Vector((0, 0, 4.62 - 0.35))
    spot = light("torch_on_face", "SPOT", tuple(hp + Vector((-4.5, -4.5, 0.6))), 6000, (1, 0.95, 0.8), size=0.2,
                 spot=14, blend=0.3, target=tuple(hp))
    spot.data.energy = 0; spot.data.keyframe_insert("energy", frame=F(t0))
    spot.data.energy = 9000; spot.data.keyframe_insert("energy", frame=F(t0 + 0.12))
    E.face(t0 + 0.12, eyes="wide", mouth="flat")
    cam = Cam()
    cam.key(t0, tuple(hp + Vector((0.4, -5.6, 0.3))), tuple(hp), lens=32, focus=tuple(hp), fstop=2.0)
    cam.key(t1, tuple(hp + Vector((0.3, -5.0, 0.25))), tuple(hp), lens=32, focus=tuple(hp), fstop=2.0)
    cam.crash(t0 + 0.12, 40, 52, 0.1)
    sfx(t0 + 0.12, "sting", 1.0)


@S(39, 147, 152, "Entao voce percebe uma coisa: her eyes slide to the side, camera creeps in")
def s39(t0, t1):
    night_car()
    E = U.ela(t0, t1, "terror")
    in_car(E, t0, armL=(140, -28), armR=(140, -24), head=(-12, 6, 0))
    E.face(t0 + 0.5, eyes="side_l", mouth="flat")
    hp = Vector(SEAT) + Vector((0, 0, 4.62 - 0.35))
    spot = light("torch_on_face", "SPOT", tuple(hp + Vector((-4.5, -4.5, 0.6))), 9000, (1, 0.95, 0.8), size=0.2,
                 spot=14, blend=0.3, target=tuple(hp))
    cam = Cam()
    cam.key(t0, tuple(hp + Vector((0.4, -5.4, 0.2))), tuple(hp), lens=32, focus=tuple(hp), fstop=2.0)
    cam.key(t1, tuple(hp + Vector((0.2, -4.3, 0.15))), tuple(hp), lens=32, focus=tuple(hp), fstop=2.0)
    sfx(t0, "heartbeat", 1.0)


@S(40, 152, 157, "Ele nao esta te procurando: the man outside, lit by his own torch, slow grin")
def s40(t0, t1):
    night_car()
    M = U.homem(0, t0, t1, "smile")
    mp = (-7.5, -1.0, 0)
    M.pose(t0, loc=mp, rot=95, armR=(82, 0))
    U.flashlight(M, energy=6000, beam=True)
    M.face(t0 + 0.7, eyes="wide", mouth="grin")
    M.look(t0 + 0.7, yaw=-55, settle=0.6)
    hp = Vector(mp) + Vector((0, 0, 4.7))
    cam = Cam()
    cam.key(t0, tuple(hp + Vector((-2.4, -6.0, 0.3))), tuple(hp), lens=36, focus=tuple(hp), fstop=2.2)
    cam.key(t1, tuple(hp + Vector((-1.8, -4.6, 0.2))), tuple(hp), lens=36, focus=tuple(hp), fstop=2.2)
    light("under", "AREA", tuple(hp + Vector((0.5, -2.5, -3))), 300, (0.9, 0.9, 1.0), size=1.2, target=tuple(hp))
    sfx(t0 + 0.7, "creak", 0.6)


@S(41, 157, 162, "Ele esta chamando os outros: fingers to his mouth, whistles; flashlights turn on in the dark")
def s41(t0, t1):
    night_car()
    M = U.homem(0, t0, t1, "smile")
    mp = (-7.5, -1.0, 0)
    M.pose(t0, loc=mp, rot=-160)
    M.act(t0 + 0.15, "phone")
    M.pose(t0 + 0.3, armR=(150, -40), head=(0, -12, 0))
    M.face(t0 + 0.3, eyes="normal", mouth="o")
    rnd = random.Random(8)
    others = []
    for k in range(6):
        p = (-24 + k * 5.5 + rnd.uniform(-1, 1), 16 + rnd.uniform(-3, 4), 0)
        O = U.homem(k + 4, t0, t1, "grin")
        O.pose(t0, loc=p, rot=U.facing(p, CAR) + rnd.uniform(-10, 10), armR=(82, 0))
        U.flashlight(O, t_on=t0 + 0.6 + k * 0.22, energy=4000)
        O.walk(t0 + 0.6 + k * 0.22, t1 + 1, p, tuple(Vector(p) + (Vector(CAR) - Vector(p)).normalized() * 4), rate=1.4)
        sfx(t0 + 0.6 + k * 0.22, "click", 0.5)
    cam = Cam()
    cam.key(t0, (-13, -14, 5.5), (-6, 8, 5), lens=26)
    cam.key(t1, (-12, -16, 6.5), (-6, 8, 5), lens=24)
    light("rim_m", "AREA", (-12, -6, 8), 600, (0.6, 0.7, 1.0), size=4, target=(-7.5, -1, 4.5))
    sfx(t0 + 0.3, "whistle", 1.0)


@S(42, 162, 168, "Quer saber a regra numero quatro: high wide, the car surrounded by torches, slow orbit")
def s42(t0, t1):
    night_car()
    rnd = random.Random(11)
    for k in range(9):
        a = math.radians(-160 + k * 40 + rnd.uniform(-8, 8))
        r = rnd.uniform(9.5, 12)
        p = (math.cos(a) * r, math.sin(a) * r * 1.1, 0)
        O = U.homem(k, t0, t1, "grin")
        O.pose(t0, loc=p, rot=U.facing(p, CAR), armR=(80, 0))
        U.flashlight(O, energy=3500, beam=(k % 2 == 0))
        O.walk(t0, t1 + 0.5, p, tuple(Vector(p) * 0.75), rate=1.2)
    E = U.ela(t0, t1, "terror")
    in_car(E, t0, armL=(140, -28), armR=(140, -24))
    cam = Cam()
    cam.orbit(t0, t1, (0, 0, 2.5), 30, -25, 10, pitch=30, lens=26, pitch1=36)
    sfx(t0, "drone", 0.8)


@S(43, 168, None, "Me segue: her terrified face, torchlight from every side, fade")
def s43(t0, t1):
    night_car()
    E = U.ela(t0, t1, "terror")
    in_car(E, t0, armL=(60, 30), armR=(60, 30), head=(0, -4, 0))
    E.face(t0, eyes="terror", mouth="grimace")
    E.look(t0 + 0.5, yaw=30, settle=0.1); E.look(t0 + 0.9, yaw=-35, settle=0.1)
    hp = Vector(SEAT) + Vector((0, 0, 4.62 - 0.35))
    for k, (dx, dy) in enumerate(((-6, -2), (5, -3), (-3, 6), (4, 5))):
        s = light(f"torch{k}", "SPOT", tuple(hp + Vector((dx, dy, 0.5))), 0, (1, 0.95, 0.8), size=0.2, spot=18,
                  target=tuple(hp))
        s.data.energy = 0; s.data.keyframe_insert("energy", frame=F(t0 + 0.2 * k))
        s.data.energy = 5000; s.data.keyframe_insert("energy", frame=F(t0 + 0.2 * k + 0.1))
    cam = Cam()
    cam.key(t0, tuple(hp + Vector((0.6, -5.2, 0.2))), tuple(hp), lens=34, focus=tuple(hp), fstop=2.0)
    cam.key(t1, tuple(hp + Vector((0.4, -3.8, 0.1))), tuple(hp), lens=34, focus=tuple(hp), fstop=2.0)
    cam.handheld(1.4)
    sfx(t0, "sting", 0.9)
