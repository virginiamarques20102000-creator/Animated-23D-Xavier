"""Premium-style outfits for R6 characters, all built by code (no downloaded game assets).

    from rbx import skins
    ch = skins.make("bia")              # Char + accessories
    skins.SKINS.keys()

Body reference (Char): hip at root z=2; torso box 2x1x2 on hip z 0..2, front face y=-0.5;
arms on shL/shR (box 1x1x2, z +0.45..-1.55 under the pivot); legs on hpL/hpR (z 0..-2);
head on neck, local centre 0, radius 0.62, z -0.6..0.6, face toward -Y."""
import math, random
from .core import *            # noqa: F401,F403
from . import chars

FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"


def _m(ch, tag, col, rough=0.5, metal=0.0, emit=None, estr=0.0, coat=0.0):
    return mat(f"{ch.name}_{tag}", hexc(col), rough, metal, emit=hexc(emit) if emit else None, estr=estr)


# ------------------------------------------------------------------ pieces
def sneakers(ch, col="#ffffff", sole="#f4f4f4", accent=None):
    M, Ms = _m(ch, "shoe", col, 0.4), _m(ch, "sole", sole, 0.6)
    Ma = _m(ch, "shoe_acc", accent, 0.4) if accent else None
    for k, piv in enumerate((ch.hpL, ch.hpR)):
        box(f"{ch.name}_shoe{k}", (1.06, 1.3, 0.5), (0, -0.12, -1.72), M, 0.12, parent=piv, coll=ch.coll)
        box(f"{ch.name}_sole{k}", (1.1, 1.36, 0.16), (0, -0.12, -1.98), Ms, 0.05, parent=piv, coll=ch.coll)
        if Ma:
            box(f"{ch.name}_swoosh{k}", (1.08, 0.7, 0.12), (0, -0.2, -1.66), Ma, 0.03, parent=piv, coll=ch.coll,
                rot=(14, 0, 0))


def hoodie(ch, col, string="#ffffff", pocket=True):
    """Hood bunched behind the neck, drawstrings, kangaroo pocket."""
    M = _m(ch, "hood", col, 0.75)
    sphere(f"{ch.name}_hood", 0.78, (0, 0.42, 2.05), M, (1.25, 0.75, 0.55), parent=ch.hip, coll=ch.coll, seg=24)
    Ms = _m(ch, "string", string, 0.5)
    for sx in (-0.28, 0.28):
        box(f"{ch.name}_str{sx}", (0.07, 0.05, 0.6), (sx, -0.53, 1.62), Ms, 0.02, parent=ch.hip, coll=ch.coll)
    if pocket:
        box(f"{ch.name}_pocket", (1.3, 0.05, 0.55), (0, -0.52, 0.42), _m(ch, "pocket", col, 0.85), 0.05,
            parent=ch.hip, coll=ch.coll)
    _cuffs(ch, col)


def _cuffs(ch, col):
    for k, piv in enumerate((ch.shL, ch.shR)):
        box(f"{ch.name}_cuff{k}", (1.06, 1.06, 0.28), (0, 0, -1.35), _m(ch, "cuff", col, 0.8), 0.05, parent=piv,
            coll=ch.coll)


def jacket(ch, col, inner=None, collar=True, metal_zip=True):
    """Open jacket: two front panels over the shirt, raised collar, sleeves in the jacket colour."""
    M = _m(ch, "jacket", col, 0.35, coat=0.4)
    for sx in (-1, 1):
        box(f"{ch.name}_panel{sx}", (0.62, 0.08, 2.02), (sx * 0.7, -0.52, 1.0), M, 0.03, parent=ch.hip, coll=ch.coll)
        box(f"{ch.name}_side{sx}", (0.08, 1.04, 2.02), (sx * 1.02, 0, 1.0), M, 0.02, parent=ch.hip, coll=ch.coll)
        if collar:
            box(f"{ch.name}_collar{sx}", (0.5, 0.2, 0.5), (sx * 0.55, -0.35, 2.1), M, 0.06, parent=ch.hip,
                coll=ch.coll, rot=(0, 0, sx * 20))
    box(f"{ch.name}_jback", (2.04, 0.08, 2.02), (0, 0.52, 1.0), M, 0.02, parent=ch.hip, coll=ch.coll)
    for k, piv in enumerate((ch.shL, ch.shR)):
        box(f"{ch.name}_jsl{k}", (1.04, 1.04, 1.7), (0, 0, -0.4), M, 0.08, parent=piv, coll=ch.coll)
    if metal_zip:
        Mz = _m(ch, "zip", "#c8c8d0", 0.2, 0.9)
        for sx in (-1, 1):
            box(f"{ch.name}_zip{sx}", (0.04, 0.04, 1.9), (sx * 0.4, -0.57, 1.0), Mz, 0.0, parent=ch.hip, coll=ch.coll)


def varsity(ch, body, sleeves, letter="T", trim="#ffffff"):
    """Letterman jacket: coloured body, contrasting sleeves, striped cuffs, chenille letter."""
    jacket(ch, body, collar=False, metal_zip=False)
    for k, piv in enumerate((ch.shL, ch.shR)):
        box(f"{ch.name}_vsl{k}", (1.06, 1.06, 1.72), (0, 0, -0.4), _m(ch, "vsleeve", sleeves, 0.55), 0.08,
            parent=piv, coll=ch.coll)
        box(f"{ch.name}_vcuff{k}", (1.1, 1.1, 0.2), (0, 0, -1.3), _m(ch, "vtrim", trim, 0.5), 0.04, parent=piv,
            coll=ch.coll)
    box(f"{ch.name}_vwaist", (2.08, 1.08, 0.22), (0, 0, 0.12), _m(ch, "vtrim", trim, 0.5), 0.04, parent=ch.hip,
        coll=ch.coll)
    t = text(f"{ch.name}_letter", letter, (-0.55, -0.6, 1.4), 0.75, _m(ch, "vletter", trim, 0.7), extrude=0.04,
             coll=ch.coll, font=FONT, parent=ch.hip)
    return t


def suit(ch, col="#1b1b22", shirt="#ffffff", tie="#c8261e"):
    jacket(ch, col, collar=False, metal_zip=False)
    box(f"{ch.name}_shirtv", (0.6, 0.05, 0.9), (0, -0.53, 1.5), _m(ch, "suitshirt", shirt, 0.5), 0.02,
        parent=ch.hip, coll=ch.coll)
    box(f"{ch.name}_tie", (0.2, 0.06, 1.1), (0, -0.57, 1.35), _m(ch, "tie", tie, 0.35), 0.03, parent=ch.hip,
        coll=ch.coll)
    for k, piv in enumerate((ch.hpL, ch.hpR)):
        box(f"{ch.name}_shoeD{k}", (1.04, 1.25, 0.4), (0, -0.12, -1.8), _m(ch, "dress", "#121214", 0.2, 0.2), 0.1,
            parent=piv, coll=ch.coll)


def armor(ch, col="#c9ced8", trim="#e2b23a", cape="#b8202c"):
    Ma, Mt = _m(ch, "armor", col, 0.25, 0.9), _m(ch, "armtrim", trim, 0.3, 0.9)
    box(f"{ch.name}_plate", (2.12, 1.14, 1.3), (0, 0, 1.4), Ma, 0.15, parent=ch.hip, coll=ch.coll)
    box(f"{ch.name}_belt", (2.14, 1.16, 0.25), (0, 0, 0.55), Mt, 0.05, parent=ch.hip, coll=ch.coll)
    for sx, piv in ((1, ch.shL), (-1, ch.shR)):
        sphere(f"{ch.name}_pad{sx}", 0.72, (0, 0, 0.3), Ma, (1.0, 1.0, 0.6), parent=piv, coll=ch.coll, seg=20)
    cape_piv = empty(f"{ch.name}_capepiv", (0, 0.55, 2.0), parent=ch.hip, coll=ch.coll)
    box(f"{ch.name}_cape", (2.2, 0.08, 3.6), (0, 0.05, -1.75), _m(ch, "cape", cape, 0.7), 0.03, parent=cape_piv,
        coll=ch.coll, rot=(8, 0, 0))
    noise(cape_piv, "rotation_euler", 0, 0.06, 8)
    return cape_piv


def jersey(ch, col, num, numcol="#ffffff"):
    box(f"{ch.name}_jtrim", (2.06, 1.06, 0.18), (0, 0, 1.95), _m(ch, "jtrim", numcol, 0.5), 0.04, parent=ch.hip,
        coll=ch.coll)
    text(f"{ch.name}_jnum", str(num), (0, -0.56, 1.05), 1.0, _m(ch, "jnum", numcol, 0.6), extrude=0.03, coll=ch.coll,
         font=FONT, parent=ch.hip)
    for k, piv in enumerate((ch.shL, ch.shR)):
        box(f"{ch.name}_band{k}", (1.08, 1.08, 0.3), (0, 0, -1.3), _m(ch, "wband", numcol, 0.6), 0.06, parent=piv,
            coll=ch.coll)


def wings(ch, col="#ffffff", halo=True):
    Mw = _m(ch, "wing", col, 0.6, emit=col, estr=0.25)
    for sx in (-1, 1):
        piv = empty(f"{ch.name}_wingp{sx}", (sx * 0.5, 0.6, 1.6), parent=ch.hip, coll=ch.coll, rot=(0, 0, sx * 25))
        for i in range(4):
            sphere(f"{ch.name}_fe{sx}{i}", 0.5 - i * 0.06, (sx * (0.4 + i * 0.45), 0.1, 0.4 - i * 0.32), Mw,
                   (1.3, 0.25, 0.55), parent=piv, coll=ch.coll, seg=14, rot=(0, sx * (20 + i * 12), 0))
        noise(piv, "rotation_euler", 2, 0.08, 6)
    if halo:
        cyl(f"{ch.name}_halo", 0.55, 0.08, (0, 0, 1.05), _m(ch, "halo", "#ffe27a", 0.2, emit="#ffd040", estr=4.0), 32,
            parent=ch.head, coll=ch.coll)


def crown(ch, col="#f2c230", gem="#e0304a"):
    Mg = _m(ch, "crown", col, 0.2, 1.0)
    cyl(f"{ch.name}_crownb", 0.6, 0.3, (0, 0.05, 0.78), Mg, 32, parent=ch.head, coll=ch.coll)
    for i in range(6):
        a = i / 6 * math.tau
        cyl(f"{ch.name}_cpt{i}", 0.12, 0.4, (math.sin(a) * 0.56, math.cos(a) * 0.56 + 0.05, 1.08), Mg, 8,
            parent=ch.head, coll=ch.coll, r2=0.01)
    sphere(f"{ch.name}_cgem", 0.1, (0, -0.6, 0.8), _m(ch, "cgem", gem, 0.05, emit=gem, estr=2.0), parent=ch.head,
           coll=ch.coll, seg=8)


def headphones(ch, col="#2a2a33", pad="#e8e8ee"):
    M, Mp = _m(ch, "hp", col, 0.3, 0.4), _m(ch, "hppad", pad, 0.6)
    for sx in (-1, 1):
        cyl(f"{ch.name}_ear{sx}", 0.32, 0.22, (sx * 0.72, 0.02, 0.05), M, 24, parent=ch.head, coll=ch.coll,
            rot=(0, 90, 0))
        cyl(f"{ch.name}_earp{sx}", 0.24, 0.06, (sx * 0.84, 0.02, 0.05), Mp, 24, parent=ch.head, coll=ch.coll,
            rot=(0, 90, 0))
    for i in range(9):
        a = math.radians(-80 + 160 * i / 8)
        box(f"{ch.name}_hband{i}", (0.24, 0.2, 0.14), (math.sin(a) * 0.76, 0.02, 0.06 + math.cos(a) * 0.72), M, 0.04,
            parent=ch.head, coll=ch.coll, rot=(0, math.degrees(a), 0))


def shades(ch, col="#101014", frame="#e2b23a"):
    Ml = _m(ch, "lens", col, 0.05, 0.6)
    box(f"{ch.name}_shades", (1.25, 0.08, 0.3), (0, -0.66, 0.14), Ml, 0.08, parent=ch.head, coll=ch.coll)
    box(f"{ch.name}_shframe", (1.3, 0.06, 0.06), (0, -0.67, 0.3), _m(ch, "shframe", frame, 0.2, 0.9), 0.02,
        parent=ch.head, coll=ch.coll)


def cap_back(ch, col, logo="#ffffff"):
    M = _m(ch, "bcap", col, 0.55)
    sphere(f"{ch.name}_bcap", 0.7, (0, 0.04, 0.4), M, (1.02, 1.02, 0.55), parent=ch.head, coll=ch.coll, seg=28)
    sphere(f"{ch.name}_bbrim", 0.5, (0, 0.62, 0.34), M, (0.95, 0.7, 0.1), parent=ch.head, coll=ch.coll, seg=20,
           rot=(10, 0, 0))
    sphere(f"{ch.name}_bbtn", 0.07, (0, 0.04, 0.78), _m(ch, "blogo", logo, 0.4), parent=ch.head, coll=ch.coll, seg=8)


def beanie(ch, col, pom="#ffffff"):
    M = _m(ch, "beanie", col, 0.9)
    sphere(f"{ch.name}_beanie", 0.7, (0, 0.04, 0.42), M, (1.0, 1.0, 0.68), parent=ch.head, coll=ch.coll, seg=28)
    cyl(f"{ch.name}_bfold", 0.71, 0.22, (0, 0.04, 0.32), _m(ch, "bfold", col, 0.95), 32, parent=ch.head, coll=ch.coll)
    sphere(f"{ch.name}_pom", 0.2, (0, 0.04, 0.95), _m(ch, "pom", pom, 0.95), parent=ch.head, coll=ch.coll, seg=12)


def headband(ch, col):
    cyl(f"{ch.name}_hb", 0.645, 0.16, (0, 0, 0.34), _m(ch, "hb", col, 0.7), 40, parent=ch.head, coll=ch.coll)


def chain(ch, col="#f2c230", pendant=None):
    Mg = _m(ch, "chain", col, 0.15, 1.0)
    for i in range(11):
        a = math.radians(-70 + 140 * i / 10)
        sphere(f"{ch.name}_ch{i}", 0.08, (math.sin(a) * 0.55, -0.53, 2.0 - math.cos(a) * 0.55 + 0.2), Mg,
               parent=ch.hip, coll=ch.coll, seg=8)
    if pendant:
        text(f"{ch.name}_pend", pendant, (0, -0.58, 1.48), 0.32, Mg, extrude=0.03, coll=ch.coll, font=FONT,
             parent=ch.hip)


def long_hair(ch, col):
    M = _m(ch, "lhair", col, 0.4)
    sphere(f"{ch.name}_lcap", 0.72, (0, 0.1, 0.32), M, (1.02, 1.0, 0.8), parent=ch.head, coll=ch.coll, seg=32)
    box(f"{ch.name}_lback", (1.3, 0.4, 1.8), (0, 0.5, -0.45), M, 0.18, parent=ch.head, coll=ch.coll)
    box(f"{ch.name}_fringe", (1.15, 0.28, 0.32), (0, -0.48, 0.46), M, 0.12, parent=ch.head, coll=ch.coll)


def ponytail(ch, col, bow="#ff4a8a"):
    M = _m(ch, "ptail", col, 0.4)
    sphere(f"{ch.name}_pcap", 0.72, (0, 0.1, 0.34), M, (1.02, 1.0, 0.72), parent=ch.head, coll=ch.coll, seg=32)
    box(f"{ch.name}_pfr", (1.15, 0.28, 0.3), (0, -0.48, 0.48), M, 0.12, parent=ch.head, coll=ch.coll)
    sphere(f"{ch.name}_ptl", 0.32, (0, 0.85, 0.2), M, (0.9, 0.9, 1.9), parent=ch.head, coll=ch.coll, seg=18,
           rot=(-25, 0, 0))
    sphere(f"{ch.name}_bow", 0.2, (0, 0.72, 0.62), _m(ch, "bow", bow, 0.4), (1.8, 0.6, 0.9), parent=ch.head,
           coll=ch.coll, seg=12)


def skirt(ch, col):
    cyl(f"{ch.name}_skirt", 1.25, 0.9, (0, 0, -0.35), _m(ch, "skirt", col, 0.6), 32, parent=ch.hip, coll=ch.coll,
        r2=1.0)


def neon_soles(ch, col):
    """Glowing sole strips: the premium 'light-up sneakers' touch."""
    Mn = _m(ch, "neonsole", col, 0.3, emit=col, estr=4.0)
    for k, piv in enumerate((ch.hpL, ch.hpR)):
        box(f"{ch.name}_nsole{k}", (1.12, 1.38, 0.06), (0, -0.12, -1.9), Mn, 0.02, parent=piv, coll=ch.coll)


def neon_stripes(ch, col, legs=True):
    """Glowing racing stripes down the sleeves (and legs)."""
    Mn = _m(ch, "neonstripe", col, 0.3, emit=col, estr=3.5)
    pivs = [ch.shL, ch.shR] + ([ch.hpL, ch.hpR] if legs else [])
    for k, piv in enumerate(pivs):
        sx = 1 if k % 2 == 0 else -1
        z = -0.55 if k < 2 else -0.85
        box(f"{ch.name}_nstr{k}", (0.06, 0.24, 1.7 if k < 2 else 1.4), (sx * 0.53, 0, z), Mn, 0.01, parent=piv,
            coll=ch.coll)


def blush(ch):
    Mb = _m(ch, "blush", "#ff8aa8", 0.8)
    for sx in (-1, 1):
        sphere(f"{ch.name}_blush{sx}", 0.1, (sx * 0.36, -0.6, -0.12), Mb, (1.3, 0.3, 0.7), parent=ch.head, coll=ch.coll,
               seg=10)


# ------------------------------------------------------------------ the ten contestants
def _bia(n):
    ch = chars.Char(n, skin="#e9bd98", shirt="#ff5aa0", pants="#f4f0ff", hair="none", face="girl", sleeves="long")
    long_hair(ch, "#7a3ad8"); hoodie(ch, "#ff5aa0"); headphones(ch, "#ffffff", "#ff9ac8"); blush(ch)
    sneakers(ch, "#ffffff", "#ff5aa0", "#7a3ad8"); neon_soles(ch, "#ff5aa0")
    return ch


def _leo(n):
    ch = chars.Char(n, skin="#f1dfc6", shirt="#16161c", pants="#1e2230", hair="spiky", hair_color="#f2d04a",
                    face="hero")
    jacket(ch, "#d8262e"); shades(ch); chain(ch, pendant="$")
    sneakers(ch, "#f2c230", "#ffffff", "#d8262e"); neon_soles(ch, "#ff3a3a"); neon_stripes(ch, "#f2c230", legs=False)
    return ch


def _theo(n):
    ch = chars.Char(n, skin="#8a5a3c", shirt="#f4f4f4", pants="#2a3550", hair="none", face="kid")
    varsity(ch, "#1f4fd8", "#ffffff", "T", trim="#f2c230"); cap_back(ch, "#f2c230", "#1f4fd8")
    sneakers(ch, "#ffffff", "#1f4fd8", "#f2c230"); neon_soles(ch, "#3c8cff")
    return ch


def _gabi(n):
    ch = chars.Char(n, skin="#f5d6b8", shirt="#8a3ad8", pants="#8a3ad8", hair="none", face="girl", sleeves="long")
    ponytail(ch, "#f2c25a", "#ffd23c"); crown(ch); skirt(ch, "#c08aff"); blush(ch)
    chain(ch, "#f2c230")
    sneakers(ch, "#ffd23c", "#ffffff"); neon_soles(ch, "#ffd23c")
    return ch


def _caio(n):
    ch = chars.Char(n, skin="#c99a72", shirt="#ff8a2a", pants="#2f4a2f", hair="none", face="kid", sleeves="long",
                    scale=1.08)
    hoodie(ch, "#ff8a2a", "#2f2f2f"); beanie(ch, "#2fa84a", "#ffd23c"); headphones(ch, "#202028", "#ff8a2a")
    sneakers(ch, "#2fa84a", "#ffffff", "#ff8a2a"); neon_soles(ch, "#ff8a2a")
    return ch


def _nina(n):
    ch = chars.Char(n, skin="#7a4e33", shirt="#ff5ac8", pants="#7a2ae0", hair="bob", hair_color="#14100e",
                    face="girl", sleeves="long")
    armor(ch, col="#ff5ac8", trim="#ffd23c", cape="#7a2ae0"); headband(ch, "#20e0ff")
    sneakers(ch, "#ff5ac8", "#ffffff", "#7a2ae0"); neon_soles(ch, "#ff5ac8")
    return ch


def _duda(n):
    ch = chars.Char(n, skin="#f1dfc6", shirt="#ffffff", pants="#e8b830", hair="bun", hair_color="#3a2418",
                    face="girl", sleeves="long")
    suit(ch, "#e8b830", "#ffffff", "#ff2f7a"); shades(ch, "#ff2f7a", "#ffffff"); blush(ch)
    chain(ch, "#ffffff", pendant="*"); neon_soles(ch, "#ff2f7a")
    return ch


def _kenji(n):
    ch = chars.Char(n, skin="#f0d2b0", shirt="#1c1c26", pants="#1c1c26", hair="slick", hair_color="#101014",
                    face="plain", sleeves="long")
    hoodie(ch, "#1c1c26", "#20e0ff"); headband(ch, "#20e0ff")
    box(f"{n}_neon", (2.04, 1.04, 0.1), (0, 0, 0.9), _m(ch, "neon", "#20e0ff", 0.3, emit="#20e0ff", estr=3.0), 0.02,
        parent=ch.hip, coll=ch.coll)
    sneakers(ch, "#1c1c26", "#20e0ff", "#ff2fd0"); neon_soles(ch, "#20e0ff"); neon_stripes(ch, "#ff2fd0")
    return ch


def _rafa(n):
    ch = chars.Char(n, skin="#a8714a", shirt="#2ee86a", pants="#ffffff", hair="buzz", hair_color="#1a1210",
                    face="kid")
    jersey(ch, "#2ee86a", 9, "#ffffff"); headband(ch, "#ffe23a"); chain(ch, "#f2c230")
    sneakers(ch, "#ffe23a", "#2ee86a", "#2ee86a"); neon_soles(ch, "#ffe23a")
    return ch


def _lia(n):
    ch = chars.Char(n, skin="#f5d6b8", shirt="#bfe6ff", pants="#ffffff", hair="none", face="girl", sleeves="long",
                    shirt_kind="stripes", shirt_c2="#ffffff")
    long_hair(ch, "#bfe6ff"); wings(ch); blush(ch)
    sneakers(ch, "#bfe6ff", "#ffffff"); neon_soles(ch, "#7ad8ff")
    return ch


SKINS = {"bia": _bia, "leo": _leo, "theo": _theo, "gabi": _gabi, "caio": _caio, "nina": _nina, "duda": _duda,
         "kenji": _kenji, "rafa": _rafa, "lia": _lia}
ORDER = list(SKINS)                         # bib numbers 1..10 in this order
NAMES = {"bia": "Bia", "leo": "Leo", "theo": "Theo", "gabi": "Gabi", "caio": "Caio", "nina": "Nina", "duda": "Duda",
         "kenji": "Kenji", "rafa": "Rafa", "lia": "Lia"}


def make(key):
    return SKINS[key](NAMES[key])


def host():
    """The user's own character (keep as is): red bandana with a gem, ginger beard, big pink nose,
    olive outfit with backpack straps, microphone in the right hand."""
    H = chars.Char("Host", skin="#f1d0b0", shirt="#6f7a3a", pants="#4a4a2c", hair="none", face="hero",
                   sleeves="short", extras=("beard:#c8622a",))
    c = H.coll
    Mr = mat("bandana", hexc("#d8262e"), 0.6)
    cyl("Host_band", 0.665, 0.34, (0, 0, 0.36), Mr, 40, bev=0.06, parent=H.head, coll=c)
    sphere("Host_dome", 0.64, (0, 0, 0.42), Mr, (1, 1, 0.5), parent=H.head, coll=c, seg=20)
    for k, (dx, dz, ry) in enumerate(((0.12, 0.32, 25), (-0.12, 0.22, -30))):
        box(f"Host_knot{k}", (0.18, 0.5, 0.12), (dx, 0.86, dz), Mr, 0.05, rot=(0, ry, 0), parent=H.head, coll=c)
    sphere("Host_gem", 0.12, (0, -0.68, 0.38), mat("gem", hexc("#3cd0ff"), 0.05, emit=hexc("#40d8ff"), estr=2.5),
           (1, 0.6, 1.2), parent=H.head, coll=c, seg=8)
    sphere("Host_nose", 0.17, (0, -0.68, -0.05), mat("nose", hexc("#f08a9a"), 0.45), (1.0, 0.8, 0.85), parent=H.head,
           coll=c, seg=16)
    Ms = mat("straps", hexc("#3a3322"), 0.7)
    for sx in (-0.55, 0.55):
        box(f"Host_strap{sx}", (0.24, 0.06, 2.0), (sx, -0.52, 1.0), Ms, 0.02, parent=H.hip, coll=c)
    box("Host_pack", (1.6, 0.7, 1.5), (0, 0.82, 1.1), mat("pack", hexc("#8a6a3a"), 0.7), 0.15, parent=H.hip, coll=c)
    mic = empty("Host_mic", (0, -0.15, -1.45), parent=H.shR, coll=c, rot=(90, 0, 0))
    cyl("Host_mic_h", 0.12, 0.9, (0, 0, 0.3), mat("mic", hexc("#202028"), 0.3, 0.6), 12, parent=mic, coll=c)
    sphere("Host_mic_b", 0.22, (0, 0, 0.82), mat("micb", hexc("#9a9aa8"), 0.4, 0.8), parent=mic, coll=c, seg=12)
    return H
