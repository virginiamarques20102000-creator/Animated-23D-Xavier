"""Faces for the "A Ultima Mulher" series (layered atlases, same cell indices as make_faces_layered).
    python tools/make_faces_ultima.py   -> assets/faces/{mulher,moca,creep1..creep5}_{eyes,mouth}.png
mulher  = the heroine (lashes, defined brows, coloured lips)
moca    = the other women (Julia, Bia): same features, softer
creep1..5 = the men: every one a different macabre stare / smile, so no two look alike."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_faces as F
import make_faces_layered as L

C, SS = F.C, F.SS
P, ell, thick_line, arc_pts, poly = F.P, F.ell, F.thick_line, F.arc_pts, F.poly
BLACK, WHITE = F.BLACK, F.WHITE
LIP = (176, 62, 78, 255)
LIP_D = (120, 30, 45, 255)
BAG = (60, 30, 40, 110)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "faces")


# ---------------------------------------------------------------- women
def lashes(d, cx, cy, rx, ry, side, closed=False):
    """Three flicked lashes on the outer top of each eye."""
    for k, a in enumerate((35, 55, 75) if side < 0 else (145, 125, 105)):
        ang = math.radians(a)
        x0 = cx + rx * math.cos(ang); y0 = cy + ry * math.sin(ang) * (0.35 if closed else 1.0)
        x1 = x0 + 0.045 * math.cos(ang) * (1.3 if k == 0 or k == 2 and side > 0 else 1.0)
        y1 = y0 + 0.05 * math.sin(ang)
        thick_line(d, [(x0, y0), (x1, y1)], 6 * SS, BLACK)


def woman_eyes(spec_l, spec_r, kw, style):
    im = L.draw_eyes(spec_l, spec_r, kw, style)
    big = im.resize((C, C), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    ex, ey, size = style.get("eye_x", 0.2), style.get("eye_y", 0.6), style.get("eye_size", 1.12)
    rx, ry = 0.105 * size, 0.125 * size
    for cx, kind, side in ((0.5 - ex, spec_l, 1), (0.5 + ex, spec_r, -1)):
        if kind in ("round", "wide", "spiral", "half", "side", "squint"):
            k = 1.12 if kind in ("wide", "spiral") else 1.0
            lashes(d, cx, ey, rx * k, ry * k * (0.75 if kind == "side" else 1.0), side)
        elif kind in ("closed", "happy"):
            lashes(d, cx, ey - 0.03, rx, ry * 0.5, side, closed=True)
    if kw.get("brows") is None and style.get("thin_brows", True):
        by = ey + 0.21 * size
        for cx, side in ((0.5 - ex, 1), (0.5 + ex, -1)):
            thick_line(d, arc_pts(cx, by - 0.03, 0.085, 0.035, 25, 155), 7 * SS, (55, 35, 30, 255))
    return big.resize((512, 512), Image.LANCZOS)


def woman_mouth(kind, style):
    im = L.draw_mouth(kind, style)
    big = im.resize((C, C), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    my = style.get("mouth_y", 0.26)
    if kind in ("flat", "smile", "smirk", "frown", "wavy"):
        # coloured lips over the line mouth
        w = 0.075
        up = {"smile": 0.03, "smirk": 0.02, "frown": -0.025}.get(kind, 0.0)
        poly(d, [(0.5 - w, my + up), (0.5 - 0.025, my + 0.028), (0.5, my + 0.018), (0.5 + 0.025, my + 0.028),
                 (0.5 + w, my + up), (0.5, my - 0.004)], LIP)
        poly(d, [(0.5 - w, my + up), (0.5, my - 0.004), (0.5 + w, my + up), (0.5 + 0.03, my - 0.035),
                 (0.5 - 0.03, my - 0.035)], LIP)
        thick_line(d, [(0.5 - w, my + up), (0.5, my - 0.004), (0.5 + w, my + up)], 5 * SS, LIP_D)
    return big.resize((512, 512), Image.LANCZOS)


# ---------------------------------------------------------------- men (macabre)
def creep_eye(d, cx, cy, kind, look, sp, side):
    """sp = per-man style dict."""
    rx, ry = 0.11 * sp.get("eye_size", 1.0), 0.12 * sp.get("eye_size", 1.0)
    if sp.get("lopsided") and side < 0:
        rx, ry = rx * 1.25, ry * 1.25
    # dark sunken sockets
    ell(d, cx, cy - 0.01, rx * 1.5, ry * 1.45, (35, 12, 20, 120))
    ell(d, cx, cy - 0.03, rx * 1.3, ry * 1.2, (30, 8, 15, 120))
    thick_line(d, arc_pts(cx, cy - 0.03, rx * 1.05, ry * 0.75, 200, 340), 5 * SS, (70, 30, 40, 170))
    px, py = cx + look[0] * rx * 0.45, cy + look[1] * ry * 0.45
    if kind == "closed":
        thick_line(d, arc_pts(cx, cy + 0.01, rx, ry * 0.4, 200, 340), 10 * SS, BLACK)
        return
    if kind == "slit":          # heavy upper lid
        ell(d, cx, cy, rx, ry * 0.55, (245, 238, 220, 255), BLACK, 9 * SS)
        ell(d, px, cy - 0.005, rx * 0.16, rx * 0.16, sp.get("iris", BLACK))
        thick_line(d, [(cx - rx * 1.05, cy + ry * 0.35), (cx + rx * 1.05, cy + ry * 0.35)], 12 * SS, BLACK)
        return
    if sp.get("hollow"):       # black eyes with a tiny white glint
        ell(d, cx, cy, rx, ry, (12, 8, 10, 255))
        ell(d, px + rx * 0.25, py + ry * 0.3, rx * 0.12, rx * 0.12, (255, 255, 255, 235))
        if kind == "wide":
            ell(d, cx, cy, rx * 1.15, ry * 1.15, (12, 8, 10, 255))
            ell(d, px + rx * 0.25, py + ry * 0.3, rx * 0.12, rx * 0.12, (255, 255, 255, 235))
        return
    k = 1.15 if kind == "wide" else 1.0
    ell(d, cx, cy, rx * k, ry * k, (248, 242, 226, 255), BLACK, 9 * SS)
    # veins
    for a in (10, 165, 200, 340):
        ang = math.radians(a)
        thick_line(d, [(cx + rx * 0.95 * math.cos(ang), cy + ry * 0.95 * math.sin(ang)),
                       (cx + rx * 0.55 * math.cos(ang + 0.2), cy + ry * 0.55 * math.sin(ang + 0.2))],
                   2 * SS, (200, 60, 60, 200))
    iris = sp.get("iris")
    pr = rx * sp.get("pupil", 0.13) * (0.8 if kind == "wide" else 1.0)
    if iris:
        ell(d, px, py, pr * 2.0, pr * 2.0, iris)
    ell(d, px, py, pr, pr, BLACK)


def creep_eyes(idx, sp):
    im = Image.new("RGBA", (C, C), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ex, ey = 0.2, 0.6
    look = {6: (-1, 0), 7: (1, 0), 13: (0, 0.9), 14: (0, -0.9)}.get(idx, sp.get("look", (0, 0)))
    kind = {1: "wide", 3: "closed", 11: "wide", 8: "wide", 2: "slit", 5: "slit"}.get(idx, sp.get("rest", "round"))
    for cx, side in ((0.5 - ex, 1), (0.5 + ex, -1)):
        creep_eye(d, cx, ey, kind, look, sp, side)
    # brows: raised inner = unsettling "friendly" look; or pressed down
    b = sp.get("brows", 15)
    if idx == 10:
        b = -25
    by = ey + 0.2
    for cx, side in ((0.5 - ex, 1), (0.5 + ex, -1)):
        bb = b + (18 if sp.get("lopsided") and side < 0 else 0)
        F.brow(d, cx, by, bb, side, w=sp.get("brow_w", 15))
    if sp.get("scar"):
        thick_line(d, [(0.5 + ex - 0.06, ey + 0.2), (0.5 + ex + 0.07, ey - 0.18)], 7 * SS, (150, 60, 60, 230))
        for t in (0.25, 0.5, 0.75):
            x = 0.5 + ex - 0.06 + 0.13 * t; y = ey + 0.2 - 0.38 * t
            thick_line(d, [(x - 0.025, y - 0.005), (x + 0.025, y + 0.005)], 4 * SS, (150, 60, 60, 230))
    return im.resize((512, 512), Image.LANCZOS)


def grin(d, cy, w, h, teeth=10, curve=0.05, open_=0.0, gums=False):
    """Cheek-to-cheek grin with a row of teeth."""
    n = 40
    top = [(0.5 - w + 2 * w * i / n, cy + curve * (1 - (2 * i / n - 1) ** 2) * -1 + h * 0.5 + curve) for i in range(n + 1)]
    bot = [(0.5 + w - 2 * w * i / n, cy - (h * 0.5 + open_) * math.sin(math.pi * i / n) + curve
            - curve * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    # mouth corners curl up
    poly(d, top + bot, (35, 12, 16, 255))
    # teeth
    tw = 2 * w / teeth
    for k in range(teeth):
        x0 = 0.5 - w + tw * k + tw * 0.06
        xm = x0 + tw * 0.44
        yt = top[int((k + 0.5) / teeth * n)][1] - 0.004
        th = h * (0.5 if open_ > 0 else 0.9) * (0.65 + 0.35 * math.sin(math.pi * (k + 0.5) / teeth))
        poly(d, [(x0, yt), (x0 + tw * 0.88, yt), (x0 + tw * 0.82, yt - th), (x0 + tw * 0.06, yt - th)],
             (236, 228, 196, 255))
    if open_ > 0:
        for k in range(teeth - 2):
            x0 = 0.5 - w + tw * (k + 1) + tw * 0.06
            yb = bot[n - int((k + 1.5) / teeth * n)][1] + 0.004
            poly(d, [(x0, yb), (x0 + tw * 0.88, yb), (x0 + tw * 0.82, yb + h * 0.35), (x0 + tw * 0.06, yb + h * 0.35)],
                 (220, 210, 180, 255))
    thick_line(d, top + bot + [top[0]], 6 * SS, BLACK)
    # dimple creases at the corners
    for s in (-1, 1):
        x = 0.5 + s * (w + 0.01)
        thick_line(d, [(x, cy + h * 0.5 + curve * 2.2), (x + s * 0.03, cy + h * 0.5 + curve * 3.3)], 5 * SS, BLACK)


def creep_mouth(kind, sp):
    im = Image.new("RGBA", (C, C), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    my = 0.27
    W = sp.get("grin_w", 0.24)
    if kind in ("smile", "flat", "smirk", "wavy"):
        # thin stretched smile, too wide
        pts = arc_pts(0.5, my + 0.07, W, 0.09, 200, 340)
        if kind == "smirk" or sp.get("lopsided"):
            pts = [(x, y + 0.03 * (x - 0.5) / W) for x, y in pts]
        thick_line(d, pts, 9 * SS, BLACK)
        for s in (-1, 1):
            e = pts[0] if s < 0 else pts[-1]
            thick_line(d, [e, (e[0] + s * 0.025, e[1] + 0.03)], 6 * SS, BLACK)
    elif kind in ("grin", "open_smile", "laugh", "grimace", "grimace_wide"):
        grin(d, my, W, 0.09, teeth=sp.get("teeth", 10), curve=0.035, open_=0.03 if kind == "laugh" else 0.0)
    elif kind in ("talk", "talk_wide", "o", "ah", "scream", "yawn"):
        grin(d, my, W * (1.0 if kind != "o" else 0.7), 0.11, teeth=sp.get("teeth", 10), curve=0.03,
             open_=0.05 if kind in ("talk", "o") else 0.09)
    else:   # frown -> still smiling (that is what makes it creepy)
        grin(d, my, W * 0.85, 0.07, teeth=sp.get("teeth", 10), curve=0.02)
    if sp.get("stubble"):
        import random
        r = random.Random(4)
        for _ in range(260):
            x = r.uniform(0.18, 0.82); y = r.uniform(0.05, 0.42)
            if abs(x - 0.5) < W + 0.04 and abs(y - my) < 0.08:
                continue
            ell(d, x, y, 0.004, 0.004, (40, 30, 30, 120))
    return im.resize((512, 512), Image.LANCZOS)


CREEPS = {
    "creep1": dict(pupil=0.11, brows=-14, grin_w=0.26, teeth=12),                        # pinprick stare, huge grin
    "creep2": dict(hollow=True, brows=12, grin_w=0.22, teeth=9, brow_w=10),             # black eyes, white glint
    "creep3": dict(lopsided=True, pupil=0.12, brows=-10, grin_w=0.25, teeth=11, scar=True),  # crooked, scar
    "creep4": dict(rest="slit", iris=(120, 40, 30, 255), brows=-6, grin_w=0.21, teeth=8, stubble=True),  # heavy lids
    "creep5": dict(pupil=0.16, iris=(170, 20, 20, 255), brows=-16, grin_w=0.27, teeth=13, look=(0.4, 0.2)),  # red eyes
}


def build_creep(name, sp):
    eyes = [creep_eyes(i, sp) for i in range(16)]
    mouths = [creep_mouth(m, sp) for m in L.MOUTHS]
    a = L.save_atlas(eyes, os.path.join(OUT, f"{name}_eyes.png"))
    b = L.save_atlas(mouths, os.path.join(OUT, f"{name}_mouth.png"))
    bg = Image.new("RGBA", a.size, (225, 190, 160, 255)); bg.alpha_composite(a); bg.alpha_composite(b)
    bg.convert("RGB").resize((1024, 1024)).save(os.path.join(OUT, f"_preview_{name}_layers.jpg"))


def build_woman(name, style):
    eyes = [woman_eyes(l, r, kw, style) for l, r, kw in L.EYES]
    mouths = [woman_mouth(m, style) for m in L.MOUTHS]
    a = L.save_atlas(eyes, os.path.join(OUT, f"{name}_eyes.png"))
    b = L.save_atlas(mouths, os.path.join(OUT, f"{name}_mouth.png"))
    bg = Image.new("RGBA", a.size, (232, 196, 160, 255)); bg.alpha_composite(a); bg.alpha_composite(b)
    bg.convert("RGB").resize((1024, 1024)).save(os.path.join(OUT, f"_preview_{name}_layers.jpg"))


if __name__ == "__main__":
    build_woman("mulher", {"eye_size": 1.08})
    build_woman("moca", {"eye_size": 1.02, "mouth_s": 1.1})
    for n, sp in CREEPS.items():
        build_creep(n, sp)
    print("ok")
