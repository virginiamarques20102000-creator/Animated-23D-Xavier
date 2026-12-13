"""Game HUD over rendered frames (hotbar, hearts, food, armour, xp, crosshair), all pixel art drawn here.
    python tools/hud.py <slug>
reads  videos/<slug>/frames/####.png and videos/<slug>/hud.json
writes videos/<slug>/frames_hud/####.png (finish.py uses frames_hud/ when it exists)
hud.json: [{"t0": 4.06, "t1": 7.8, "hearts": 3.5, "hearts1": 3.0, "food": 1.5, "armor": 4, "xp": 0.35, "level": 7,
            "slot": 0, "dur": 0.1, "cross": true, "hotbar": true}]   (anything not listed = HUD hidden; *1 = value at t1, linear)"""
import glob, json, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from rbx import FPS  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "rbx"))
import vtex  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kit  # noqa: E402

HEART = ["..XX.XX..", ".XRRXRRX.", "XRWRRRRRX", "XRRRRRRRX", "XRRRRRRRX", ".XRRRRRX.", "..XRRRX..", "...XRX...", "....X...."]
MEAT = ["....XXX..", "...XMMMX.", "..XMMWMMX", "..XMMMMMX", ".XXMMMMX.", "XBBXXXX..", "XBX......", ".X.......", "........."]
ARMOR = [".XX...XX.", "XAAXXXAAX", "XAAAAAAAX", ".XAAAAAX.", ".XAAAAAX.", ".XAAAAAX.", ".XAAAAAX.", ".XXXXXXX.", "........."]
PICK = ["...XXXXXXX......", "..XIIIIIIIX.....", "...XXXXIIX......", ".......XBX......", "......XBX.......",
        ".....XBX........", "....XBX.........", "...XBX..........", "..XBX...........", ".XBX............",
        "XBX.............", "XX..............", "................", "................", "................", "................"]
BREAD = ["................", "................", "................", "....XXXXXXX.....", "..XXCCCCCCCXX...",
         ".XCCDCCDCCDCCX..", "XCCCCCCCCCCCCX..", "XCCCCCCCCCCCCX..", ".XXXXXXXXXXXX...", "................",
         "................", "................", "................", "................", "................", "................"]
COLS = {"X": (20, 20, 20), "R": (214, 34, 34), "W": (255, 190, 190), "M": (170, 92, 52), "B": (232, 222, 200),
        "A": (200, 200, 205), "I": (150, 150, 155), "C": (196, 140, 64), "D": (150, 96, 40), "K": (20, 20, 20),
        "L": (154, 154, 154), "H": (74, 52, 32)}
EMPTY = (60, 60, 60)
GLYPHS = {  # 5x7 pixel font (title cards)
    "D": ["XXXX.", "X...X", "X...X", "X...X", "X...X", "X...X", "XXXX."],
    "I": ["XXX", ".X.", ".X.", ".X.", ".X.", ".X.", "XXX"],
    "A": [".XXX.", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"],
    "F": ["XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "X...."],
    "M": ["X...X", "XX.XX", "X.X.X", "X.X.X", "X...X", "X...X", "X...X"],
    "0": [".XXX.", "X...X", "X..XX", "X.X.X", "XX..X", "X...X", ".XXX."],
    "1": ["..X..", ".XX..", "..X..", "..X..", "..X..", "..X..", "XXXXX"],
    "2": [".XXX.", "X...X", "....X", "..XX.", ".X...", "X....", "XXXXX"],
    "3": [".XXX.", "X...X", "....X", "..XX.", "....X", "X...X", ".XXX."],
    "4": ["...X.", "..XX.", ".X.X.", "X..X.", "XXXXX", "...X.", "...X."],
    "5": ["XXXXX", "X....", "XXXX.", "....X", "....X", "X...X", ".XXX."],
    "6": ["..XX.", ".X...", "X....", "XXXX.", "X...X", "X...X", ".XXX."],
    "7": ["XXXXX", "....X", "...X.", "..X..", ".X...", ".X...", ".X..."],
    "8": [".XXX.", "X...X", "X...X", ".XXX.", "X...X", "X...X", ".XXX."],
    "9": [".XXX.", "X...X", "X...X", ".XXXX", "....X", "...X.", ".XX.."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}


def title_img(txt, px):
    """Pixel text with the game's hard drop shadow."""
    gl = [GLYPHS.get(c, GLYPHS[" "]) for c in txt.upper()]
    W = sum(len(g[0]) + 1 for g in gl) + 1
    im = Image.new("RGBA", ((W + 1) * px, 9 * px), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for off, col in ((1, (62, 62, 62, 255)), (0, (255, 255, 255, 255))):
        x = 0
        for g in gl:
            for r, row in enumerate(g):
                for c, ch in enumerate(row):
                    if ch == "X":
                        X, Y = (x + c + off) * px, (r + off) * px
                        d.rectangle([X, Y, X + px - 1, Y + px - 1], fill=col)
            x += len(g[0]) + 1
    return im


def draw_title(im, seg, t):
    W, H = im.size
    k = (t - seg["t0"]) / max(1e-6, seg["t1"] - seg["t0"])
    age = t - seg["t0"]
    left = seg["t1"] - t
    px = int(H / 1080 * 22)
    ti = title_img(seg["title"], px)
    # pop: overshoot then settle; fade out in the last 0.35 s
    sc = 1.0 if age > 0.3 else (0.4 + 0.75 * (age / 0.22) if age < 0.22 else 1.15 - 0.15 * (age - 0.22) / 0.08)
    a = max(0.0, min(1.0, left / 0.35, age / 0.08))
    ti = ti.resize((max(1, int(ti.width * sc)), max(1, int(ti.height * sc))), Image.NEAREST)
    if a < 1:
        ti.putalpha(ti.getchannel("A").point(lambda v: int(v * a)))
    y = int(H * seg.get("title_y", 0.38)) - ti.height // 2
    # dark band behind it
    band = Image.new("RGBA", im.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bh = int(px * 13 * min(1.0, age / 0.15))
    bd.rectangle([0, y + ti.height // 2 - bh // 2, W, y + ti.height // 2 + bh // 2], fill=(0, 0, 0, int(95 * a)))
    im.alpha_composite(band)
    im.alpha_composite(ti, (W // 2 - ti.width // 2, y))
    return im


def sprite(rows, s, fade=None, cols=COLS, half=False):
    h, w = len(rows), max(len(r) for r in rows)
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == ".":
                continue
            col = cols.get(c, (255, 0, 255))
            if fade and c != "X":
                col = EMPTY
            if half and c != "X" and x >= w // 2:
                col = EMPTY
            d.rectangle([x * s, y * s, x * s + s - 1, y * s + s - 1], fill=col + (255,))
    return im


def tile_icon(name, size):
    a = vtex.tile(name)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((size, size), Image.NEAREST)
    # little 3D look: darker right/bottom edge
    return im.convert("RGBA")


def lerp(seg, key, t):
    a = seg.get(key)
    b = seg.get(key + "1", a)
    if a is None:
        return None
    k = (t - seg["t0"]) / max(1e-6, seg["t1"] - seg["t0"])
    return a + (b - a) * min(1, max(0, k))


def draw(frame, seg, t, fi):
    W, H = frame.size
    s = H / 1080.0
    im = frame.convert("RGBA")
    if "title" in seg:
        return draw_title(im, seg, t).convert("RGB")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    px = max(1, int(round(4 * s)))           # icon pixel size
    slot = int(round(84 * s))
    hx = W // 2 - slot * 9 // 2
    hy = H - slot - int(14 * s)
    bar = seg.get("hotbar", True)            # "hotbar": false = no item squares (hearts/food/xp stay where they are)
    # hotbar
    if bar: d.rectangle([hx - 4 * s, hy - 4 * s, hx + slot * 9 + 4 * s, hy + slot + 4 * s], fill=(0, 0, 0, 110), outline=(30, 30, 30, 220), width=int(3 * s))
    for i in range(9 if bar else 0):
        x = hx + i * slot
        d.rectangle([x + 2 * s, hy + 2 * s, x + slot - 2 * s, hy + slot - 2 * s], outline=(140, 140, 140, 200), width=max(1, int(3 * s)))
    sel = int(seg.get("slot", 0))
    x = hx + sel * slot
    if bar: d.rectangle([x - 4 * s, hy - 4 * s, x + slot + 4 * s, hy + slot + 4 * s], outline=(255, 255, 255, 255), width=max(2, int(5 * s)))
    icons = [("sword", None), ("pick", None), ("bread", 1), ("cobble", 23), ("planks", 9), ("torch", 4), (None, None), (None, None), (None, None)]
    font = kit.font("arialbd.ttf", int(30 * s))
    for i, (nm, cnt) in enumerate(icons):
        if not nm or not bar:
            continue
        x = hx + i * slot
        isz = int(slot * 0.8)
        if nm == "sword":
            ic = sprite(vtex.ITEMS["sword"], max(1, round(isz / 16)), cols={k: tuple(int(c) for c in vtex.hexc(v)) for k, v in vtex.ITEM_COLS.items()})
        elif nm == "pick":
            ic = sprite(PICK, max(1, round(isz / 16)))
        elif nm == "bread":
            ic = sprite(BREAD, max(1, round(isz / 16)))
        else:
            ic = tile_icon(nm, int(isz * 0.8))
        ov.alpha_composite(ic, (int(x + (slot - ic.width) / 2), int(hy + (slot - ic.height) / 2)))
        if cnt and cnt > 1:
            tx, ty = x + slot - 30 * s, hy + slot - 34 * s
            d.text((tx + 2 * s, ty + 2 * s), str(cnt), font=font, fill=(40, 40, 40, 255))
            d.text((tx, ty), str(cnt), font=font, fill=(255, 255, 255, 255))
    dur = lerp(seg, "dur", t)
    if dur is not None and bar:
        x = hx + 12 * s
        d.rectangle([x, hy + slot - 16 * s, x + slot - 24 * s, hy + slot - 9 * s], fill=(0, 0, 0, 255))
        col = (int(255 * (1 - dur)), int(255 * dur), 0, 255)
        d.rectangle([x, hy + slot - 16 * s, x + (slot - 24 * s) * dur, hy + slot - 12 * s], fill=col)
    # xp bar
    xp = lerp(seg, "xp", t) or 0.0
    by = hy - 20 * s
    d.rectangle([hx, by, hx + slot * 9, by + 10 * s], fill=(0, 0, 0, 200))
    d.rectangle([hx + 2 * s, by + 2 * s, hx + 2 * s + (slot * 9 - 4 * s) * xp, by + 8 * s], fill=(128, 255, 32, 255))
    lvl = seg.get("level")
    if lvl is not None:
        txt = str(lvl)
        tw = d.textlength(txt, font=font)
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            d.text((W / 2 - tw / 2 + ox * s, by - 30 * s + oy * s), txt, font=font, fill=(0, 0, 0, 255))
        d.text((W / 2 - tw / 2, by - 30 * s), txt, font=font, fill=(128, 255, 32, 255))
    # hearts (jiggle when low), food (right, from the right), armour (above hearts)
    hearts = lerp(seg, "hearts", t)
    rnd = random.Random(fi)
    icw = 9 * px
    rowy = by - 14 * s - icw
    hurt = seg.get("hurt_at")
    blink = hurt is not None and 0 <= t - hurt < 0.6 and int((t - hurt) * 10) % 2 == 0
    if hearts is not None:
        for i in range(10):
            v = hearts - i
            jig = rnd.randint(-2, 2) * px // 2 if hearts <= 4 else 0
            hs = sprite(HEART, px, fade=v <= 0, half=0 < v < 1)
            if blink:
                hs = sprite(["".join("W" if c in "RW" else c for c in r) for r in HEART], px, fade=False)
            ov.alpha_composite(hs, (int(hx + i * (icw - px)), int(rowy + jig)))
    food = lerp(seg, "food", t)
    if food is not None:
        for i in range(10):
            v = food - i
            jig = rnd.randint(-2, 2) * px // 2 if food <= 3 else 0
            ms = sprite(MEAT, px, fade=v <= 0, half=0 < v < 1)
            ov.alpha_composite(ms, (int(hx + slot * 9 - (i + 1) * (icw - px)), int(rowy + jig)))
    armor = seg.get("armor")
    if armor is not None:
        for i in range(10):
            v = armor - i
            a = sprite(ARMOR, px, fade=v <= 0, half=0 < v < 1)
            ov.alpha_composite(a, (int(hx + i * (icw - px)), int(rowy - icw - 4 * s)))
    if seg.get("cross"):
        c = (255, 255, 255, 210); L = int(16 * s); w2 = max(1, int(2 * s))
        d.rectangle([W / 2 - w2, H / 2 - L, W / 2 + w2, H / 2 + L], fill=c)
        d.rectangle([W / 2 - L, H / 2 - w2, W / 2 + L, H / 2 + w2], fill=c)
    im.alpha_composite(ov)
    return im.convert("RGB")


def main():
    slug = sys.argv[1]
    vdir = os.path.join(ROOT, "videos", slug)
    segs = json.load(open(os.path.join(vdir, "hud.json")))
    out = os.path.join(vdir, "frames_hud"); os.makedirs(out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(vdir, "frames", "*.png")))
    for f in files:
        fi = int(os.path.basename(f)[:-4])
        t = (fi - 1) / float(FPS)
        act = [s for s in segs if s["t0"] <= t < s["t1"]]
        act.sort(key=lambda s: "title" in s)                 # titles on top
        dst = os.path.join(out, os.path.basename(f))
        if os.path.exists(dst):
            os.remove(dst)
        if not act:
            os.link(f, dst) if hasattr(os, "link") else Image.open(f).save(dst)
            continue
        im = Image.open(f)
        for seg in act:
            im = draw(im, seg, t, fi)
        im.save(dst, compress_level=1)
    print(f"hud: {len(files)} frames -> {out}")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--test":       # python tools/hud.py <slug> --test frame.png t
        segs = json.load(open(os.path.join(ROOT, "videos", sys.argv[1], "hud.json")))
        t = float(sys.argv[4])
        im = Image.open(sys.argv[3]).resize((1920, 1080))
        for seg in sorted([s for s in segs if s["t0"] <= t < s["t1"]], key=lambda s: "title" in s):
            im = draw(im, seg, t, 1)
        im.save("/tmp/claude-0/s/719644009468/scratchpad/hud_test.png")
    else:
        main()
