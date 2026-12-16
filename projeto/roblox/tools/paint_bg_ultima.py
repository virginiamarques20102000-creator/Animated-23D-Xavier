"""2D painted backdrops for "A Ultima Mulher" (Pillow + numpy, all drawn by code).
    python tools/paint_bg_ultima.py      -> assets/bg/*.png
Layers with alpha are stacked as cards at different depths in Blender (parallax).
Palette: dead red/orange dusk, purple shadows, sick yellow lights; night = blue-black with a red moon."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "bg")
FACES = os.path.join(ROOT, "assets", "faces")
os.makedirs(OUT, exist_ok=True)
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(sz, bold=True):
    for p in (FONT_B, "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def grad(w, h, stops):
    """Vertical gradient. stops = [(pos 0..1 from top, (r,g,b)), ...]."""
    y = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3), np.float32)
    ps = [s[0] for s in stops]; cs = [np.array(s[1], np.float32) for s in stops]
    for c in range(3):
        out[..., c] = np.interp(y, ps, [cc[c] for cc in cs])
    return out


def grain(arr, amt=6, seed=1):
    r = np.random.default_rng(seed)
    return np.clip(arr + r.normal(0, amt, arr.shape[:2])[..., None], 0, 255)


def to_img(arr, mode="RGB"):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode)


def glow(im, cx, cy, r, color, strength=1.0):
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    g = np.clip(1 - d, 0, 1) ** 2.2 * strength
    a = np.asarray(im).astype(np.float32)
    a[..., :3] = a[..., :3] + g[..., None] * (np.array(color, np.float32) - a[..., :3] * 0.3)
    return to_img(a, im.mode)


def layer(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# ------------------------------------------------------------------ skies
def sky_dusk(w=4000, h=2400):
    a = grad(w, h, [(0, (38, 14, 40)), (0.35, (120, 28, 34)), (0.62, (214, 82, 38)), (0.78, (246, 150, 70)),
                    (1.0, (250, 190, 110))])
    im = to_img(grain(a, 3))
    im = glow(im, w * 0.62, h * 0.8, h * 0.55, (255, 200, 120), 0.8)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([w * 0.62 - 150, h * 0.8 - 150, w * 0.62 + 150, h * 0.8 + 150], fill=(255, 226, 170, 255))
    rnd = random.Random(3)
    for i in range(26):        # long thin cloud streaks lit from below
        y = rnd.uniform(0.12, 0.7) * h; x = rnd.uniform(-0.2, 1.0) * w; L = rnd.uniform(500, 1600)
        t = rnd.uniform(14, 40)
        col = (70 + int(y / h * 150), 20 + int(y / h * 50), 40, 150)
        d.rounded_rectangle([x, y, x + L, y + t], radius=t / 2, fill=col)
        d.rounded_rectangle([x + 20, y + t * 0.6, x + L - 30, y + t], radius=t / 3, fill=(255, 150, 90, 90))
    im = im.filter(ImageFilter.GaussianBlur(3))
    im.save(os.path.join(OUT, "sky_dusk.png"))


def sky_night(w=4000, h=2400):
    a = grad(w, h, [(0, (4, 4, 12)), (0.5, (14, 14, 34)), (0.8, (40, 24, 48)), (1.0, (70, 30, 40))])
    im = to_img(grain(a, 3, 2))
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(7)
    for i in range(500):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h * 0.7); s = rnd.choice((1, 1, 2, 3))
        d.ellipse([x, y, x + s, y + s], fill=(230, 230, 255, rnd.randint(80, 220)))
    im = glow(im, w * 0.3, h * 0.25, 500, (200, 70, 60), 0.6)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([w * 0.3 - 110, h * 0.25 - 110, w * 0.3 + 110, h * 0.25 + 110], fill=(232, 120, 100, 255))
    for (ox, oy, r) in ((-30, -20, 26), (35, 30, 18), (10, 55, 12), (-50, 40, 10)):
        d.ellipse([w * 0.3 + ox - r, h * 0.25 + oy - r, w * 0.3 + ox + r, h * 0.25 + oy + r], fill=(190, 90, 80, 255))
    im.save(os.path.join(OUT, "sky_night.png"))


# ------------------------------------------------------------------ city silhouettes
def skyline(w, h, base, col, rim, seed, hmin, hmax, ruined=0.4, windows=0.0, win_col=(255, 200, 90)):
    im = layer(w, h); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(seed)
    x = -50
    while x < w:
        bw = rnd.uniform(140, 380); bh = rnd.uniform(hmin, hmax)
        top = base - bh
        pts = [(x, base), (x, top)]
        if rnd.random() < ruined:     # broken jagged roof
            n = rnd.randint(4, 8)
            for k in range(1, n):
                pts.append((x + bw * k / n, top + rnd.uniform(0, bh * 0.35)))
        pts += [(x + bw, top + (rnd.uniform(0, bh * 0.2) if rnd.random() < ruined else 0)), (x + bw, base)]
        d.polygon(pts, fill=col)
        d.line(pts[1:-1], fill=rim, width=4)
        if rnd.random() < 0.3:        # antenna / water tank
            ax = x + bw * rnd.uniform(0.2, 0.8)
            d.line([(ax, top), (ax, top - rnd.uniform(40, 120))], fill=col, width=6)
        if windows:
            for wy in np.arange(top + 40, base - 30, 46):
                for wx in np.arange(x + 22, x + bw - 26, 40):
                    if rnd.random() < windows:
                        lit = rnd.random()
                        c = win_col + (int(120 + 120 * lit),) if lit > 0.55 else (col[0] + 12, col[1] + 8, col[2] + 14, 255)
                        d.rectangle([wx, wy, wx + 16, wy + 22], fill=c)
        x += bw + rnd.uniform(-30, 40)
    d.rectangle([0, base, w, h], fill=col)
    return im


def poles_wires(im, base, col, seed, n=6, height=900):
    d = ImageDraw.Draw(im, "RGBA"); w = im.size[0]
    rnd = random.Random(seed)
    xs = sorted(rnd.uniform(0, w) for _ in range(n))
    tops = []
    for x in xs:
        lean = rnd.uniform(-30, 30)
        top = (x + lean, base - height * rnd.uniform(0.85, 1.05))
        d.line([(x, base), top], fill=col, width=16)
        d.line([(top[0] - 70, top[1] + 40), (top[0] + 70, top[1] + 40)], fill=col, width=10)
        tops.append(top)
    for a, b in zip(tops, tops[1:]):
        for k in (-60, 0, 60):
            p0 = (a[0] + k, a[1] + 40); p1 = (b[0] + k, b[1] + 40)
            pts = [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t + 90 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 30)]
            d.line(pts, fill=col, width=3)


def dead_tree(d, x, base, scale, col, seed):
    rnd = random.Random(seed)

    def br(x0, y0, ang, ln, wd, depth):
        x1 = x0 + math.cos(ang) * ln; y1 = y0 - math.sin(ang) * ln
        d.line([(x0, y0), (x1, y1)], fill=col, width=max(2, int(wd)))
        if depth > 0:
            for k in range(rnd.randint(2, 3)):
                br(x1, y1, ang + rnd.uniform(-0.7, 0.7), ln * rnd.uniform(0.55, 0.75), wd * 0.62, depth - 1)
    br(x, base, math.pi / 2 + rnd.uniform(-0.1, 0.1), 260 * scale, 34 * scale, 5)


def houses(w, h, base, wall, roof, rim, seed, lit=0.25):
    """Row of low Brazilian-style houses with walls, gates, broken windows."""
    im = layer(w, h); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(seed)
    x = -40
    while x < w:
        hw = rnd.uniform(380, 620); hh = rnd.uniform(300, 430)
        top = base - hh
        wc = tuple(int(c * rnd.uniform(0.85, 1.1)) for c in wall[:3]) + (255,)
        d.rectangle([x, top, x + hw, base], fill=wc)
        # flat slab roof / tile roof
        if rnd.random() < 0.5:
            d.polygon([(x - 20, top), (x + hw / 2, top - rnd.uniform(90, 140)), (x + hw + 20, top)], fill=roof)
        else:
            d.rectangle([x - 12, top - 26, x + hw + 12, top], fill=roof)
        d.line([(x, top), (x + hw, top)], fill=rim, width=5)
        # stains
        for _ in range(6):
            sx = x + rnd.uniform(0, hw); sy = top + rnd.uniform(10, hh * 0.6)
            d.line([(sx, sy), (sx + rnd.uniform(-6, 6), sy + rnd.uniform(60, 160))], fill=(0, 0, 0, 50), width=rnd.randint(6, 16))
        # windows
        for k in range(rnd.randint(1, 2)):
            wx = x + hw * (0.18 + 0.45 * k); wy = top + hh * 0.25
            if rnd.random() < lit:
                d.rectangle([wx, wy, wx + 110, wy + 120], fill=(250, 190, 90, 255))
                d.line([(wx + 55, wy), (wx + 55, wy + 120)], fill=(40, 25, 20, 255), width=6)
            else:
                d.rectangle([wx, wy, wx + 110, wy + 120], fill=(18, 12, 18, 255))
                d.polygon([(wx + 10, wy + 10), (wx + 70, wy + 40), (wx + 30, wy + 90)], fill=(60, 50, 60, 255))
            d.rectangle([wx - 6, wy - 6, wx + 116, wy + 126], outline=(30, 20, 25, 255), width=6)
        # door / gate
        gx = x + hw * rnd.uniform(0.55, 0.7)
        d.rectangle([gx, base - 210, gx + 120, base], fill=(28, 20, 24, 255))
        # front wall with bars
        d.rectangle([x, base - 120, x + hw, base], fill=tuple(int(c * 0.75) for c in wc[:3]) + (255,))
        for bx in np.arange(x + 10, x + hw, 26):
            d.line([(bx, base - 120), (bx, base - 190)], fill=(25, 18, 22, 255), width=5)
        d.line([(x, base - 190), (x + hw, base - 190)], fill=(25, 18, 22, 255), width=5)
        x += hw + rnd.uniform(0, 30)
    d.rectangle([0, base, w, h], fill=(26, 16, 22, 255))
    return im


def city_layers():
    W, H = 4000, 2400
    sky_dusk(W, H); sky_night(W, H)
    far = skyline(W, H, 1900, (74, 28, 52, 255), (200, 90, 70, 200), 11, 400, 1100, ruined=0.6, windows=0.05)
    far = Image.alpha_composite(far, layer(W, H))
    far.filter(ImageFilter.GaussianBlur(2)).save(os.path.join(OUT, "city_far.png"))
    mid = skyline(W, H, 2000, (40, 16, 32, 255), (230, 110, 60, 230), 23, 300, 800, ruined=0.5, windows=0.08)
    poles_wires(mid, 2000, (25, 10, 20, 255), 5, n=5, height=1000)
    dd = ImageDraw.Draw(mid, "RGBA")
    for i, x in enumerate((420, 1900, 3300)):
        dead_tree(dd, x, 2000, 1.6, (22, 8, 16, 255), i + 3)
    mid.save(os.path.join(OUT, "city_mid.png"))
    hs = houses(W, H, 2150, (150, 96, 92, 255), (70, 30, 32, 255), (255, 150, 80, 220), 31, lit=0.2)
    hs.save(os.path.join(OUT, "houses_dusk.png"))
    # night versions (blue-black, a few sick yellow windows)
    farn = skyline(W, H, 1900, (20, 18, 36, 255), (90, 60, 110, 160), 11, 400, 1100, ruined=0.6, windows=0.04,
                   win_col=(230, 200, 110))
    farn.filter(ImageFilter.GaussianBlur(2)).save(os.path.join(OUT, "city_far_night.png"))
    midn = skyline(W, H, 2000, (10, 9, 20, 255), (60, 50, 90, 200), 23, 300, 800, ruined=0.5, windows=0.03)
    poles_wires(midn, 2000, (6, 6, 12, 255), 5, n=5, height=1000)
    dd = ImageDraw.Draw(midn, "RGBA")
    for i, x in enumerate((420, 1900, 3300)):
        dead_tree(dd, x, 2000, 1.6, (6, 6, 12, 255), i + 3)
    midn.save(os.path.join(OUT, "city_mid_night.png"))


# ------------------------------------------------------------------ interiors
def bedroom_wall(W=3000, H=2000):
    a = grad(W, H, [(0, (52, 40, 48)), (1, (34, 26, 32))])
    im = to_img(grain(a, 5, 4)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 90):        # faded wallpaper stripes
        d.rectangle([x, 0, x + 40, H], fill=(80, 56, 70, 50))
    for k in range(0):               # peeling patches
        rnd = random.Random(k)
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * 0.7)
        d.polygon([(x, y), (x + rnd.uniform(80, 220), y + rnd.uniform(-40, 40)), (x + rnd.uniform(40, 160), y + rnd.uniform(90, 240))],
                  fill=(120, 105, 90, 120))
    # window with the red sky (left)
    wx, wy, ww, wh = 300, 420, 760, 820
    sky = Image.open(os.path.join(OUT, "sky_dusk.png")).crop((1800, 900, 3200, 2400)).resize((ww, wh))
    im.paste(sky, (wx, wy))
    hs = Image.open(os.path.join(OUT, "houses_dusk.png")).crop((800, 1500, 2200, 2400)).resize((ww, int(wh * 0.6)))
    im.alpha_composite(hs, (wx, wy + int(wh * 0.4)))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([wx - 30, wy - 30, wx + ww + 30, wy + wh + 30], outline=(70, 46, 36, 255), width=40)
    d.line([(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], fill=(70, 46, 36, 255), width=24)
    d.line([(wx, wy + wh / 2), (wx + ww, wy + wh / 2)], fill=(70, 46, 36, 255), width=24)
    # torn curtain
    d.polygon([(wx - 60, wy - 60), (wx + 160, wy - 60), (wx + 90, wy + wh + 100), (wx - 60, wy + wh + 100)], fill=(110, 30, 44, 235))
    # her poster: purple circle with the venus symbol and a fist
    px, py = 1700, 380
    d.rectangle([px, py, px + 520, py + 700], fill=(222, 210, 190, 255))
    d.ellipse([px + 80, py + 70, px + 440, py + 430], fill=(120, 50, 150, 255))
    d.ellipse([px + 170, py + 150, px + 350, py + 330], outline=(250, 240, 230, 255), width=26)
    d.line([(px + 260, py + 325), (px + 260, py + 425)], fill=(250, 240, 230, 255), width=26)
    d.line([(px + 205, py + 380), (px + 315, py + 380)], fill=(250, 240, 230, 255), width=26)
    d.text((px + 260, py + 560), "NENHUMA\nA MENOS", font=font(70), fill=(120, 50, 150, 255), anchor="mm", align="center")
    # shelf + photos
    d.rectangle([2350, 900, 2900, 930], fill=(60, 40, 30, 255))
    for k, c in enumerate(((180, 160, 130), (150, 120, 120), (130, 150, 160))):
        d.rectangle([2390 + k * 170, 760, 2520 + k * 170, 900], fill=c + (255,), outline=(40, 30, 25, 255), width=8)
    # floor line
    d.rectangle([0, H - 140, W, H], fill=(40, 28, 26, 255))
    im = glow(im.convert("RGB"), wx + ww / 2, wy + wh / 2, 900, (255, 140, 80), 0.25)
    im.save(os.path.join(OUT, "bedroom.png"))


def basement_wall(W=3000, H=2000):
    a = grad(W, H, [(0, (26, 22, 24)), (1, (16, 14, 16))])
    im = to_img(grain(a, 6, 5)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(9)
    for row, y in enumerate(range(0, H, 70)):          # bricks
        off = 0 if row % 2 else 75
        for x in range(-off, W, 150):
            c = rnd.randint(52, 78)
            d.rectangle([x + 4, y + 4, x + 146, y + 66], fill=(c + 18, c - 6, c - 14, 255))
    for k in range(14):                                # damp stains
        x = rnd.uniform(0, W); y = rnd.uniform(0, H * 0.5)
        d.line([(x, y), (x + rnd.uniform(-10, 10), y + rnd.uniform(200, 700))], fill=(10, 14, 8, 28), width=rnd.randint(40, 120))
    # pipes
    d.rectangle([0, 160, W, 210], fill=(60, 56, 50, 255)); d.rectangle([0, 230, W, 260], fill=(50, 40, 35, 255))
    for x in (500, 1400, 2300):
        d.rectangle([x, 140, x + 30, 280], fill=(40, 36, 32, 255))
    # tally marks scratched on the wall (days in captivity)
    for g in range(9):
        gx, gy = 2100 + (g % 3) * 230, 700 + (g // 3) * 170
        for k in range(4):
            d.line([(gx + k * 34, gy), (gx + k * 34 + 6, gy + 110)], fill=(170, 160, 150, 200), width=8)
        d.line([(gx - 14, gy + 80), (gx + 130, gy + 20)], fill=(170, 160, 150, 200), width=8)
    # tiny barred window high up, no sun
    d.rectangle([900, 330, 1260, 470], fill=(8, 8, 12, 255))
    for x in range(920, 1260, 60):
        d.line([(x, 330), (x, 470)], fill=(60, 56, 50, 255), width=12)
    im = glow(im.convert("RGB"), W * 0.45, H * 0.15, 1300, (230, 190, 120), 0.45)
    im.save(os.path.join(OUT, "basement.png"))


def galpao(W=4000, H=2400):
    im = Image.open(os.path.join(OUT, "sky_night.png")).convert("RGBA")
    far = Image.open(os.path.join(OUT, "city_far_night.png"))
    im.alpha_composite(far)
    d = ImageDraw.Draw(im, "RGBA")
    # the warehouse: corrugated wall, curved roof
    x0, x1, base, top = 700, 3300, 2150, 900
    d.rectangle([x0, top, x1, base], fill=(46, 44, 50, 255))
    d.chord([x0 - 40, top - 420, x1 + 40, top + 420], 180, 360, fill=(36, 34, 40, 255))
    for x in range(x0, x1, 34):
        d.line([(x, top), (x, base)], fill=(30, 28, 34, 255), width=8)
    for k in range(10):                               # rust streaks
        rx = random.Random(k).uniform(x0, x1)
        d.line([(rx, top), (rx + 6, top + random.Random(k + 9).uniform(200, 800))], fill=(110, 50, 30, 120), width=28)
    # big door, a crack of red light
    dx0, dx1 = 1700, 2300
    d.rectangle([dx0, 1350, dx1, base], fill=(20, 18, 22, 255))
    d.rectangle([1995, 1350, 2005, base], fill=(255, 40, 30, 255))
    d.text(((dx0 + dx1) / 2, 1200), "GALPÃO", font=font(150), fill=(200, 190, 170, 230), anchor="mm")
    # red lamp above the door
    d.ellipse([1960, 1270, 2040, 1320], fill=(255, 60, 40, 255))
    # chain fence in front
    for x in range(0, W, 60):
        d.line([(x, 1900), (x + 60, 2200)], fill=(120, 120, 130, 90), width=3)
        d.line([(x + 60, 1900), (x, 2200)], fill=(120, 120, 130, 90), width=3)
    for x in range(0, W, 500):
        d.rectangle([x, 1860, x + 18, 2250], fill=(40, 40, 46, 255))
    d.line([(0, 1880), (W, 1880)], fill=(60, 60, 66, 255), width=10)
    for x in range(0, W, 40):                         # barbed wire
        d.line([(x, 1870), (x + 20, 1850), (x + 40, 1870)], fill=(90, 90, 96, 255), width=4)
    d.rectangle([0, 2250, W, H], fill=(12, 10, 14, 255))
    im = glow(im.convert("RGB"), 2000, 1500, 900, (255, 40, 30), 0.55)
    im.save(os.path.join(OUT, "galpao.png"))


# ------------------------------------------------------------------ TV news + portraits
def portrait(face_style, skin, hair, eyes_cell=0, mouth_cell=0, size=420, long_hair=True, streak=None):
    im = Image.new("RGBA", (size, size), (70, 80, 100, 255))
    d = ImageDraw.Draw(im)
    s = size
    if long_hair:
        d.rounded_rectangle([s * 0.16, s * 0.12, s * 0.84, s * 1.05], radius=s * 0.2, fill=hair)
    d.rounded_rectangle([s * 0.24, s * 0.18, s * 0.76, s * 0.78], radius=s * 0.12, fill=skin)
    d.rectangle([s * 0.1, s * 0.8, s * 0.9, s], fill=(90, 100, 70))
    ea = Image.open(os.path.join(FACES, f"{face_style}_eyes.png"))
    ma = Image.open(os.path.join(FACES, f"{face_style}_mouth.png"))
    for atl, cell in ((ea, eyes_cell), (ma, mouth_cell)):
        c = atl.crop(((cell % 4) * 512, (cell // 4) * 512, (cell % 4) * 512 + 512, (cell // 4) * 512 + 512))
        c = c.resize((int(s * 0.52), int(s * 0.52)))
        im.alpha_composite(c, (int(s * 0.24), int(s * 0.24)))
    d.pieslice([s * 0.2, s * 0.06, s * 0.8, s * 0.5], 180, 360, fill=hair)
    if streak:
        d.pieslice([s * 0.52, s * 0.06, s * 0.68, s * 0.5], 180, 300, fill=streak)
    return im


def tv_news():
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (20, 26, 48, 255))
    a = grad(W, H, [(0, (30, 40, 80)), (1, (10, 14, 30))])
    im = to_img(a).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 0, W, 120], fill=(200, 16, 24, 255))
    d.text((40, 60), "URGENTE", font=font(80), fill=(255, 255, 255, 255), anchor="lm")
    d.text((W - 40, 60), "AO VIVO", font=font(54), fill=(255, 230, 230, 255), anchor="rm")
    d.text((W / 2, 200), "AS 3 ÚLTIMAS MULHERES DO MUNDO", font=font(66), fill=(255, 255, 255, 255), anchor="mm")
    ps = [portrait("moca", (226, 186, 150), (60, 36, 24), 9, 4),
          portrait("moca", (150, 100, 70), (24, 18, 16), 9, 0),
          portrait("mulher", (232, 196, 160), (40, 26, 30), 0, 0, streak=(130, 60, 170))]
    names = ["JÚLIA", "BIA", "???"]
    for k, p in enumerate(ps):
        x = 120 + k * 480; y = 280
        im.alpha_composite(p.resize((400, 400)), (x, y))
        d.rectangle([x, y, x + 400, y + 400], outline=(255, 255, 255, 255), width=8)
        d.rectangle([x, y + 410, x + 400, y + 480], fill=(255, 255, 255, 255))
        d.text((x + 200, y + 445), names[k], font=font(50), fill=(20, 20, 30, 255), anchor="mm")
        if k < 2:
            d.line([(x + 20, y + 20), (x + 380, y + 380)], fill=(220, 10, 20, 255), width=36)
            d.line([(x + 380, y + 20), (x + 20, y + 380)], fill=(220, 10, 20, 255), width=36)
            d.rectangle([x + 40, y + 160, x + 360, y + 240], fill=(220, 10, 20, 255))
            d.text((x + 200, y + 200), "CAPTURADA", font=font(46), fill=(255, 255, 255, 255), anchor="mm")
        else:
            d.rectangle([x - 6, y - 6, x + 406, y + 406], outline=(255, 210, 0, 255), width=14)
    d.rectangle([0, H - 110, W, H], fill=(250, 210, 0, 255))
    d.text((W / 2, H - 55), "SÓ FALTA UMA  •  RECOMPENSA PARA QUEM ENCONTRAR", font=font(44), fill=(20, 20, 20, 255), anchor="mm")
    # scanlines
    for y in range(0, H, 4):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, 40))
    im.convert("RGB").save(os.path.join(OUT, "tv_news.png"))


def textures():
    rnd = random.Random(2)
    # cracked asphalt
    W = 1024
    a = np.full((W, W, 3), 46, np.float32)
    a = grain(a, 12, 8)
    im = to_img(a); d = ImageDraw.Draw(im)
    for k in range(30):
        x, y = rnd.uniform(0, W), rnd.uniform(0, W)
        pts = [(x, y)]
        for j in range(8):
            x += rnd.uniform(-40, 40); y += rnd.uniform(-40, 40); pts.append((x, y))
        d.line(pts, fill=(22, 20, 22), width=rnd.randint(2, 5))
    im.filter(ImageFilter.GaussianBlur(0.7)).save(os.path.join(OUT, "asphalt.png"))
    # dirty concrete floor
    a = np.full((W, W, 3), (70, 64, 58), np.float32); a = grain(a, 10, 9)
    im = to_img(a); d = ImageDraw.Draw(im, "RGBA")
    for k in range(25):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, W), rnd.uniform(30, 140)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(30, 26, 20, 50))
    im.filter(ImageFilter.GaussianBlur(2)).save(os.path.join(OUT, "concrete.png"))
    # wood floor
    a = np.zeros((W, W, 3), np.float32)
    for k in range(8):
        c = np.array((90, 58, 40), np.float32) * rnd.uniform(0.8, 1.1)
        a[:, k * 128:(k + 1) * 128] = c
    a = grain(a, 7, 10)
    im = to_img(a); d = ImageDraw.Draw(im)
    for k in range(9):
        d.line([(k * 128, 0), (k * 128, W)], fill=(30, 18, 12), width=5)
    im.save(os.path.join(OUT, "wood.png"))


if __name__ == "__main__":
    which = sys.argv[1:] or ["city", "rooms", "tv", "tex"]
    if "city" in which:
        city_layers()
    if "rooms" in which:
        bedroom_wall(); basement_wall(); galpao()
    if "tv" in which:
        tv_news()
    if "tex" in which:
        textures()
    print("ok", sorted(os.listdir(OUT)))


def tv_static():
    r = np.random.default_rng(3)
    a = r.integers(0, 255, (900, 1600)).astype(np.float32)
    a = np.repeat(a[:, :, None], 3, 2) * np.array([0.85, 0.9, 1.0])
    for y in range(0, 900, 4):
        a[y] *= 0.6
    to_img(a).save(os.path.join(OUT, "tv_static.png"))


if __name__ == "__main__" and "static" in sys.argv[1:]:
    tv_static()
