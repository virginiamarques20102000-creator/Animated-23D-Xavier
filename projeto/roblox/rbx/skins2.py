"""Second cast of themed skins (all built by code): astronaut, chef, cowboy, ninja, robot, pirate,
pop princess, super-heroine. Same names/keys as skins.py so the voices and scripts still match.

    from rbx import skins2
    ch = skins2.make("theo")
"""
import math
from .core import *            # noqa: F401,F403
from . import chars
from .skins import (_m, sneakers, jacket, suit, armor, crown, headband, shades, chain, long_hair, skirt,
                    neon_soles, neon_stripes, blush, NAMES)


def _boots(ch, col, cuff=None):
    M = _m(ch, "boot", col, 0.45)
    for k, piv in enumerate((ch.hpL, ch.hpR)):
        box(f"{ch.name}_boot{k}", (1.1, 1.3, 0.9), (0, -0.1, -1.55), M, 0.1, parent=piv, coll=ch.coll)
        if cuff:
            box(f"{ch.name}_bootc{k}", (1.14, 1.14, 0.18), (0, 0, -1.08), _m(ch, "bootc", cuff, 0.4), 0.04,
                parent=piv, coll=ch.coll)


def _gloves(ch, col):
    M = _m(ch, "glove", col, 0.4)
    for k, piv in enumerate((ch.shL, ch.shR)):
        box(f"{ch.name}_glove{k}", (1.08, 1.08, 0.6), (0, 0, -1.3), M, 0.1, parent=piv, coll=ch.coll)


def _belt(ch, col, buckle):
    box(f"{ch.name}_belt", (2.1, 1.1, 0.3), (0, 0, 0.18), _m(ch, "belt", col, 0.5), 0.04, parent=ch.hip, coll=ch.coll)
    box(f"{ch.name}_buckle", (0.6, 0.1, 0.4), (0, -0.56, 0.18), _m(ch, "buckle", buckle, 0.2, 0.9), 0.04,
        parent=ch.hip, coll=ch.coll)


# ------------------------------------------------------------------ the eight
def _astro(n):
    """Theo: astronaut - white suit, orange stripes, glass bubble helmet, oxygen pack."""
    ch = chars.Char(n, skin="#8a5a3c", shirt="#b9a2ff", pants="#b9a2ff", hair="buzz", hair_color="#1a1210",
                    face="v_theo", sleeves="long")
    Mo = _m(ch, "astro_or", "#9cff2e", 0.4)
    box(f"{n}_chestpad", (1.2, 0.12, 0.8), (0, -0.55, 1.35), _m(ch, "astro_pad", "#3a3c48", 0.4), 0.05,
        parent=ch.hip, coll=ch.coll)
    for k, c in enumerate(("#ff3a3a", "#2ee86a", "#2ad4ff")):
        sphere(f"{n}_btn{k}", 0.1, (-0.35 + k * 0.35, -0.63, 1.38), _m(ch, f"astro_b{k}", c, 0.3, emit=c, estr=3.0),
               parent=ch.hip, coll=ch.coll, seg=8)
    for k, piv in enumerate((ch.shL, ch.shR, ch.hpL, ch.hpR)):
        box(f"{n}_ostr{k}", (1.04, 1.04, 0.22), (0, 0, -0.35 if k < 2 else -0.6), Mo, 0.03, parent=piv, coll=ch.coll)
    _gloves(ch, "#9cff2e")
    _boots(ch, "#efeaff", "#9cff2e")
    box(f"{n}_tank", (1.5, 0.8, 1.7), (0, 0.85, 1.1), _m(ch, "astro_tank", "#efeaff", 0.3, 0.5), 0.2, parent=ch.hip,
        coll=ch.coll)
    sphere(f"{n}_bubble", 1.08, (0, 0, 0.1), mat("bubble", hexc("#d8f4ff"), 0.02, alpha=0.12, spec=1.0),
           parent=ch.head, coll=ch.coll, seg=32)
    cyl(f"{n}_collar", 1.0, 0.3, (0, 0, -0.75), _m(ch, "astro_col", "#efeaff", 0.3, 0.5), 32, parent=ch.head,
        coll=ch.coll)
    return ch


def _chef(n):
    """Caio: chef - white double-breasted jacket, tall toque, red neckerchief, moustache."""
    ch = chars.Char(n, skin="#c99a72", shirt="#1c1c22", pants="#1c1c22", hair="none", face="v_caio",
                    sleeves="long", pants_kind="checker", pants_c2="#f2c230", scale=1.08)
    Mb = _m(ch, "chef_btn", "#f2c230", 0.4)
    for r in range(3):
        for sx in (-0.4, 0.4):
            sphere(f"{n}_cb{r}{sx}", 0.09, (sx, -0.54, 1.6 - r * 0.45), Mb, parent=ch.hip, coll=ch.coll, seg=8)
    box(f"{n}_scarf", (1.4, 0.3, 0.35), (0, -0.48, 1.92), _m(ch, "chef_scarf", "#f2c230", 0.6), 0.1, parent=ch.hip,
        coll=ch.coll)
    Mw = _m(ch, "toque", "#ffffff", 0.7)
    cyl(f"{n}_toq", 0.62, 0.9, (0, 0, 0.95), Mw, 32, parent=ch.head, coll=ch.coll)
    for k in range(5):
        a = k / 5 * math.tau
        sphere(f"{n}_puf{k}", 0.42, (math.cos(a) * 0.38, math.sin(a) * 0.38, 1.55), Mw, parent=ch.head, coll=ch.coll,
               seg=14)
    sphere(f"{n}_pufc", 0.48, (0, 0, 1.65), Mw, parent=ch.head, coll=ch.coll, seg=14)
    box(f"{n}_apron", (1.7, 0.06, 1.6), (0, -0.54, 0.2), _m(ch, "apron", "#2a2a32", 0.7), 0.03, parent=ch.hip,
        coll=ch.coll)
    _boots(ch, "#1a1a1d")
    return ch


def _cowboy(n):
    """Rafa: cowboy - wide brown hat, leather vest over a red check shirt, bandana, gold buckle, boots."""
    ch = chars.Char(n, skin="#a8714a", shirt="#ffffff", pants="#24243a", hair="buzz", hair_color="#1a1210",
                    face="v_rafa", sleeves="long", shirt_kind="checker", shirt_c2="#2ad4c8")
    Mh = _m(ch, "hat", "#f4efe4", 0.6)
    cyl(f"{n}_brim", 1.25, 0.12, (0, 0, 0.62), Mh, 40, parent=ch.head, coll=ch.coll)
    cyl(f"{n}_crownh", 0.62, 0.75, (0, 0, 1.0), Mh, 32, parent=ch.head, coll=ch.coll)
    cyl(f"{n}_hband", 0.64, 0.16, (0, 0, 0.76), _m(ch, "hband", "#2a1a10", 0.5), 32, parent=ch.head, coll=ch.coll)
    Mv = _m(ch, "vest", "#139a8c", 0.55)
    for sx in (-1, 1):
        box(f"{n}_vest{sx}", (0.75, 1.12, 1.9), (sx * 0.65, 0, 1.0), Mv, 0.08, parent=ch.hip, coll=ch.coll)
    sphere(f"{n}_star", 0.18, (0.65, -0.6, 1.5), _m(ch, "sheriff", "#f2c230", 0.2, 0.9), (1, 0.4, 1),
           parent=ch.hip, coll=ch.coll, seg=6)
    cyl(f"{n}_bandana", 0.7, 0.3, (0, 0, -0.62), _m(ch, "bandana", "#ff7a1a", 0.6), 32, parent=ch.head,
        coll=ch.coll)
    _belt(ch, "#3a2414", "#f2c230")
    _boots(ch, "#6a3e1e", "#3a2414")
    return ch


def _ninja(n):
    """Nina: ninja - black gi, red sash, face mask up to the nose, headband with flying tails."""
    ch = chars.Char(n, skin="#f0d2b0", shirt="#3c1a78", pants="#3c1a78", hair="none", face="v_nina", sleeves="long")
    Mk = _m(ch, "ninja", "#3c1a78", 0.6)
    sphere(f"{n}_hood", 0.7, (0, 0.04, 0.15), Mk, (1.02, 1.02, 0.95), parent=ch.head, coll=ch.coll, seg=24)
    Mr = _m(ch, "sash", "#9cff2e", 0.5)
    cyl(f"{n}_hb", 0.7, 0.22, (0, 0, 0.35), Mr, 32, parent=ch.head, coll=ch.coll)
    for k, (dx, ry) in enumerate(((0.15, 20), (-0.12, -25))):
        t = box(f"{n}_tail{k}", (0.2, 1.1, 0.1), (dx, 1.1, 0.25), Mr, 0.03, parent=ch.head, coll=ch.coll,
                rot=(-15, ry, 0))
        noise(t, "rotation_euler", 0, 0.15, 6)
    box(f"{n}_sash", (2.12, 1.12, 0.35), (0, 0, 0.35), Mr, 0.05, parent=ch.hip, coll=ch.coll)
    box(f"{n}_knot", (0.4, 0.2, 0.7), (0.6, -0.6, 0.15), Mr, 0.05, parent=ch.hip, coll=ch.coll)
    box(f"{n}_sword", (0.18, 0.18, 2.6), (0, 0.65, 1.1), _m(ch, "katana", "#2a2a30", 0.3, 0.6), 0.03,
        parent=ch.hip, coll=ch.coll, rot=(0, 35, 0))
    _boots(ch, "#3c1a78", "#9cff2e")
    return ch


def _robot(n):
    """Kenji: robot - chrome body, glowing chest panel and eyes band, antenna with a blinking light."""
    ch = chars.Char(n, skin="#f0cf72", shirt="#d9a21e", pants="#a8741a", hair="none", face="v_kenji", sleeves="long")
    Mc = _m(ch, "chrome", "#ffd45a", 0.2, 0.9)
    box(f"{n}_chest", (1.3, 0.1, 1.0), (0, -0.55, 1.3), _m(ch, "rpanel", "#1a1a24", 0.3), 0.05, parent=ch.hip,
        coll=ch.coll)
    for k, c in enumerate(("#ff3a3a", "#ff2fd0", "#ffe23a", "#2ee86a")):
        box(f"{n}_led{k}", (0.22, 0.06, 0.22), (-0.42 + k * 0.28, -0.62, 1.45), _m(ch, f"rled{k}", c, 0.2, emit=c,
            estr=4.0), 0.02, parent=ch.hip, coll=ch.coll)
    box(f"{n}_visor", (1.2, 0.1, 0.16), (0, -0.62, 0.5), _m(ch, "rvisor", "#ff3a3a", 0.1, emit="#ff3a3a", estr=1.2),
        0.06, parent=ch.head, coll=ch.coll)
    for sx in (-1, 1):
        cyl(f"{n}_ear{sx}", 0.25, 0.25, (sx * 0.7, 0, 0.05), Mc, 16, rot=(0, 90, 0), parent=ch.head, coll=ch.coll)
    cyl(f"{n}_ant", 0.05, 0.7, (0, 0, 0.95), Mc, 8, parent=ch.head, coll=ch.coll)
    sphere(f"{n}_antb", 0.16, (0, 0, 1.35), _m(ch, "rant", "#ff3a3a", 0.2, emit="#ff3a3a", estr=5.0),
           parent=ch.head, coll=ch.coll, seg=10)
    for k, piv in enumerate((ch.shL, ch.shR)):
        sphere(f"{n}_joint{k}", 0.55, (0, 0, 0.1), Mc, parent=piv, coll=ch.coll, seg=16)
    neon_stripes(ch, "#ff3a3a")
    _boots(ch, "#3a2a14", "#ff3a3a")
    return ch


def _pirate(n):
    """Leo: pirate captain - black tricorn hat with skull, eye patch, red coat with gold trim, striped shirt."""
    ch = chars.Char(n, skin="#f1dfc6", shirt="#f4f4f4", pants="#2a2a30", hair="none", face="v_leo",
                    sleeves="long", shirt_kind="stripes", shirt_c2="#16a89a", extras=("beard:#2a1a10",))
    Mh = _m(ch, "tricorn", "#16161c", 0.6)
    cyl(f"{n}_tbrim", 1.05, 0.14, (0, 0, 0.62), Mh, 3, parent=ch.head, coll=ch.coll, rot=(0, 0, 90))
    cyl(f"{n}_tcrown", 0.6, 0.55, (0, 0, 0.9), Mh, 32, parent=ch.head, coll=ch.coll)
    sphere(f"{n}_skull", 0.16, (0, -0.62, 0.9), _m(ch, "skull", "#ffffff", 0.4), (1, 0.4, 1), parent=ch.head,
           coll=ch.coll, seg=10)
    box(f"{n}_patch", (0.36, 0.08, 0.3), (0.26, -0.64, 0.12), Mh, 0.05, parent=ch.head, coll=ch.coll)
    box(f"{n}_strap", (1.3, 0.06, 0.08), (0, -0.62, 0.3), Mh, 0.02, parent=ch.head, coll=ch.coll, rot=(0, -18, 0))
    jacket(ch, "#16245e", collar=True, metal_zip=False)
    Mg = _m(ch, "ptrim", "#f2c230", 0.25, 0.9)
    for sx in (-1, 1):
        box(f"{n}_ptrim{sx}", (0.12, 0.08, 2.0), (sx * 0.42, -0.6, 1.0), Mg, 0.02, parent=ch.hip, coll=ch.coll)
    _belt(ch, "#3a2414", "#f2c230")
    _boots(ch, "#16161c", "#f2c230")
    return ch


def _princess(n):
    """Bia: pop princess - long golden hair, tiara, pink sparkly gown, star wand."""
    ch = chars.Char(n, skin="#e9bd98", shirt="#6ff0c4", pants="#6ff0c4", hair="none", face="v_bia", sleeves="short")
    long_hair(ch, "#c79bff")
    Mt = _m(ch, "tiara", "#e8f4ff", 0.15, 0.9)
    cyl(f"{n}_tiara", 0.64, 0.14, (0, 0, 0.62), Mt, 32, parent=ch.head, coll=ch.coll)
    for k in range(3):
        cyl(f"{n}_tpt{k}", 0.1, 0.35 if k == 1 else 0.22, (-0.3 + k * 0.3, -0.5, 0.8), Mt, 6, parent=ch.head,
            coll=ch.coll, r2=0.01)
    sphere(f"{n}_tgem", 0.1, (0, -0.6, 0.72), _m(ch, "tgem", "#a24cff", 0.05, emit="#a24cff", estr=3.0),
           parent=ch.head, coll=ch.coll, seg=8)
    cyl(f"{n}_gown", 1.2, 2.2, (0, 0, -1.0), _m(ch, "gown", "#6ff0c4", 0.35, emit="#6ff0c4", estr=0.15), 40,
        parent=ch.hip, coll=ch.coll, r2=1.9)
    cyl(f"{n}_gownb", 1.95, 0.2, (0, 0, -2.0), _m(ch, "gownb", "#ffffff", 0.4), 40, parent=ch.hip, coll=ch.coll)
    Ms = _m(ch, "sparkle", "#ffffff", 0.2, emit="#ffffff", estr=3.0)
    for k in range(10):
        a = k / 10 * math.tau
        sphere(f"{n}_spk{k}", 0.06, (math.cos(a) * 1.45, math.sin(a) * 1.45, -1.3 + (k % 3) * 0.4), Ms,
               parent=ch.hip, coll=ch.coll, seg=6)
    blush(ch)
    return ch


def _hero(n):
    """Duda: super-heroine - blue suit, red cape, gold star emblem and belt, eye mask, red boots."""
    ch = chars.Char(n, skin="#7a4e33", shirt="#18181f", pants="#18181f", hair="bun", hair_color="#14100e",
                    face="v_duda", sleeves="long")
    piv = empty(f"{n}_capepiv", (0, 0.55, 2.0), parent=ch.hip, coll=ch.coll)
    box(f"{n}_cape", (2.3, 0.08, 3.8), (0, 0.05, -1.85), _m(ch, "hcape", "#8a2ae8", 0.6), 0.03, parent=piv,
        coll=ch.coll, rot=(10, 0, 0))
    noise(piv, "rotation_euler", 0, 0.08, 7)
    text(f"{n}_star", "★", (0, -0.56, 1.25), 1.1, _m(ch, "hstar", "#f2c230", 0.2, 0.9), extrude=0.04,
         coll=ch.coll, parent=ch.hip, font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    _belt(ch, "#f2c230", "#8a2ae8")
    cyl(f"{n}_hband", 0.66, 0.16, (0, 0, 0.42), _m(ch, "hbandg", "#f2c230", 0.2, 0.9), 32, parent=ch.head, coll=ch.coll)
    _boots(ch, "#8a2ae8", "#f2c230")
    _gloves(ch, "#8a2ae8")
    return ch


SKINS = {"theo": _astro, "caio": _chef, "rafa": _cowboy, "nina": _ninja, "kenji": _robot, "leo": _pirate,
         "bia": _princess, "duda": _hero}
ORDER = list(SKINS)


def make(key):
    return SKINS[key](NAMES[key])
