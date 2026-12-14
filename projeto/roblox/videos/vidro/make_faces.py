"""New expressive eye atlases for the vidro cast (Pillow): big eyes with a coloured iris, pupil and
sparkle, thick brows that change with every state (angry, worried, scared...), lashes for the girls.
Writes assets/faces/v_<key>_eyes.png + v_<key>_mouth.png (mouth copied from an existing style).
Atlas: 4x4 cells of 512 px, state index = row*4 + col (acting.EYE order)."""
import os, shutil
from PIL import Image, ImageDraw

FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "faces")
S = 4                        # supersample
C = 512 * S
EX, EY = (150 * S, 356 * S), 205 * S
RW, RH = 72 * S, 86 * S      # eye half size
INK = (22, 18, 28, 255)
LW = 11 * S

CAST = {  # key: (iris colour, lashes, mouth style, brow colour)
    "theo": ((40, 170, 255), False, "kid", (40, 26, 20)),
    "caio": ((60, 150, 60), False, "mustache", (60, 36, 20)),
    "rafa": ((150, 90, 30), False, "hero", (30, 20, 14)),
    "nina": ((170, 60, 230), True, "girl", (20, 16, 20)),
    "kenji": ((255, 60, 60), False, "plain", (90, 96, 110)),
    "leo": ((30, 200, 170), False, "villain", (30, 20, 14)),
    "bia": ((255, 80, 170), True, "girl", (190, 140, 50)),
    "duda": ((255, 190, 30), True, "girl", (20, 14, 10)),
}

STATES = ["normal", "wide", "half", "closed", "happy", "squint", "side_l", "side_r", "terror", "worried", "angry",
          "scared", "wink", "up", "down", "cry"]


def eye(d, cx, cy, st, side, iris, lashes, brow):
    rw, rh = RW, RH
    if st in ("wide", "terror", "scared"):
        rw, rh = int(RW * 1.12), int(RH * 1.15)
    # brows: (inner dy, outer dy) in px above the eye top; negative = higher
    br = {"angry": (18, -34), "worried": (-40, -8), "scared": (-46, -14), "cry": (-40, -6), "terror": (-50, -30),
          "wide": (-34, -30), "happy": (-30, -26), "closed": (-14, -14), "squint": (4, -4)}.get(st, (-20, -22))
    inner = 1 if side == 0 else -1          # direction toward the nose
    top = cy - rh
    x_in, x_out = cx + inner * rw * 0.15, cx - inner * rw * 1.05
    d.line([(x_out, top + br[1] * S - 26 * S), (cx + inner * rw * 0.9, top + br[0] * S - 26 * S)], fill=brow,
           width=17 * S, joint="curve")
    for x, y in ((x_out, top + br[1] * S - 26 * S), (cx + inner * rw * 0.9, top + br[0] * S - 26 * S)):
        d.ellipse((x - 8 * S, y - 8 * S, x + 8 * S, y + 8 * S), fill=brow)
    if st == "closed" or (st == "wink" and side == 1):
        d.arc((cx - rw, cy - rh * 0.5, cx + rw, cy + rh * 0.6), 20, 160, fill=INK, width=LW + 2 * S)
        return
    if st == "happy":
        d.arc((cx - rw, cy - rh * 0.3, cx + rw, cy + rh * 1.1), 200, 340, fill=INK, width=LW + 2 * S)
        return
    if st == "squint":
        d.line([(cx - rw, cy + 6 * S), (cx + rw, cy - 6 * S * (1 if side else -1))], fill=INK, width=LW + 4 * S)
        return
    box = (cx - rw, cy - rh, cx + rw, cy + rh)
    lid = {"half": 0.5, "angry": 0.28, "side_l": 0.18, "side_r": 0.18}.get(st, 0.0)
    m = Image.new("L", (C, C), 0)
    ImageDraw.Draw(m).ellipse(box, fill=255)
    if lid:
        ImageDraw.Draw(m).rectangle((0, 0, C, cy - rh + 2 * rh * lid), fill=0)
    layer = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box, fill=(255, 255, 255, 255))
    ir = {"terror": 0.32, "wide": 0.5, "scared": 0.42}.get(st, 0.62) * rw
    dx = {"side_l": -0.38, "side_r": 0.38}.get(st, 0.0) * rw
    dy = {"up": -0.4, "down": 0.42, "half": 0.25}.get(st, 0.08) * rh
    ix, iy = cx + dx, cy + dy
    ld.ellipse((ix - ir, iy - ir, ix + ir, iy + ir), fill=(*iris, 255))
    ld.ellipse((ix - ir * 0.72, iy - ir * 0.72, ix + ir * 0.72, iy + ir * 0.72), fill=tuple(int(c * 0.6) for c in iris) + (255,))
    pr = ir * 0.42
    ld.ellipse((ix - pr, iy - pr, ix + pr, iy + pr), fill=INK)
    hs = ir * 0.3
    ld.ellipse((ix + ir * 0.2, iy - ir * 0.62, ix + ir * 0.2 + hs, iy - ir * 0.62 + hs), fill=(255, 255, 255, 255))
    ld.ellipse((ix - ir * 0.5, iy + ir * 0.25, ix - ir * 0.5 + hs * 0.5, iy + ir * 0.25 + hs * 0.5), fill=(255, 255, 255, 230))
    out = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    out.paste(layer, (0, 0), m)
    d._image.alpha_composite(out)
    # outline (+ flat lid line)
    if lid:
        y = cy - rh + 2 * rh * lid
        d.line([(cx - rw * 0.98, y), (cx + rw * 0.98, y)], fill=INK, width=LW + 3 * S)
        d.arc(box, 0, 180, fill=INK, width=LW)
    else:
        d.ellipse(box, outline=INK, width=LW)
    if lashes and not lid:
        for k in range(3):
            ang = [-0.75, -0.45, -0.15][k]
            x0 = cx - inner * rw * (0.55 + 0.15 * k)
            y0 = cy - rh * (0.82 - 0.12 * k)
            d.line([(x0, y0), (x0 - inner * 26 * S, y0 - 22 * S + k * 6 * S)], fill=INK, width=9 * S)
    if st == "cry":
        d.line([(ix, cy + rh * 0.8), (ix, cy + rh * 2.2)], fill=(110, 190, 255, 255), width=16 * S)


for key, (iris, lashes, mouth, brow) in CAST.items():
    big = Image.new("RGBA", (2048 * S, 2048 * S), (0, 0, 0, 0))
    for i, st in enumerate(STATES):
        cell = Image.new("RGBA", (C, C), (0, 0, 0, 0))
        d = ImageDraw.Draw(cell)
        for side, cx in enumerate(EX):
            eye(d, cx, EY, st, side, iris, lashes, brow + (255,))
        big.paste(cell, ((i % 4) * C, (i // 4) * C))
    big.resize((2048, 2048), Image.LANCZOS).save(os.path.join(FD, f"v_{key}_eyes.png"))
    shutil.copyfile(os.path.join(FD, f"{mouth}_mouth.png"), os.path.join(FD, f"v_{key}_mouth.png"))
print("ok")
