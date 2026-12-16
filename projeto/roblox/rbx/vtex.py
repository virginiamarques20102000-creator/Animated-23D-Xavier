"""Pixel textures for the voxel (block world) look, all painted here by code (no game assets).
Runs in any python with numpy + PIL (also inside Blender). make_atlas() -> assets/voxel/atlas.png,
skins painted by paint_skin(kind) -> {part: {face: HxWx3 array}}."""
import os
import numpy as np

T = 16                      # pixels per block tile
COLS, ROWS = 8, 4
TILES = ["grass_top", "grass_side", "dirt", "stone", "cobble", "stone_bricks", "log_side", "log_top",
         "planks", "leaves", "sand", "gravel", "glass", "gate", "lava", "obsidian",
         "coal_ore", "iron_ore", "diamond_ore", "netherrack", "end_stone", "bedrock", "mossy_bricks", "cracked_bricks",
         "wool_red", "farmland", "torch", "chest_side", "chest_front", "chest_top", "water", "dark_planks"]
TILE_INDEX = {n: i for i, n in enumerate(TILES)}


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def _noise(rng, base, var, shape=(T, T)):
    b = hexc(base) if isinstance(base, str) else np.array(base, float)
    k = 1 + rng.uniform(-var, var, shape)
    return np.clip(b[None, None, :] * k[..., None], 0, 255)


def _speck(rng, img, col, n, size=1):
    c = hexc(col)
    for _ in range(n):
        y, x = rng.integers(0, T - size + 1, 2)
        img[y:y + size, x:x + size] = c * rng.uniform(0.85, 1.1)
    return img


def _blobs(rng, img, col, n, hi=None):
    c = hexc(col)
    for _ in range(n):
        y, x = rng.integers(1, T - 3, 2)
        shape = [(0, 0), (0, 1), (1, 0), (1, 1), (1, 2), (2, 1)]
        for dy, dx in shape[:rng.integers(3, 7)]:
            img[y + dy, x + dx] = c * rng.uniform(0.85, 1.1)
        if hi:
            img[y, x] = hexc(hi)
    return img


def _cells(rng, base, edge, n=9, var=0.12):
    """Rounded stones with dark gaps (cobblestone)."""
    pts = rng.uniform(0, T, (n, 2))
    yy, xx = np.mgrid[0:T, 0:T]
    d = []
    for p in pts:
        for oy in (-T, 0, T):
            for ox in (-T, 0, T):
                d.append(np.hypot(yy - p[0] - oy, xx - p[1] - ox))
    d = np.sort(np.stack(d), axis=0)
    img = _noise(rng, base, var)
    gap = (d[1] - d[0]) < 1.3
    img[gap] = hexc(edge)
    shade = np.clip((d[0] / 6.0), 0, 1)[..., None]
    return np.clip(img * (1.08 - 0.25 * shade), 0, 255)


def tile(name, seed=None):
    rng = np.random.default_rng(seed if seed is not None else TILE_INDEX.get(name, 0) * 7919 + 13)
    if name == "grass_top":
        return _noise(rng, "#5f9e3b", 0.16)
    if name == "dirt":
        return _speck(rng, _noise(rng, "#7a5536", 0.12), "#5a3c25", 22)
    if name == "grass_side":
        img = tile("dirt")
        top = _noise(rng, "#5f9e3b", 0.14)
        for x in range(T):
            h = 3 + int(rng.integers(0, 3))
            img[:h, x] = top[:h, x]
        return img
    if name == "stone":
        img = _noise(rng, "#7d7d7d", 0.08)
        for _ in range(9):
            y, x = rng.integers(0, T, 2); L = rng.integers(2, 5)
            img[y, x:x + L] = hexc("#686868")
        return img
    if name == "cobble":
        return _cells(rng, "#8a8a8a", "#4d4d4d")
    if name in ("stone_bricks", "mossy_bricks", "cracked_bricks"):
        img = _noise(rng, "#7b7b7b", 0.07)
        for y in (0, 8):
            img[y + 7] = hexc("#4f4f4f")
        img[0:7, 7] = hexc("#4f4f4f"); img[8:15, 0] = hexc("#4f4f4f"); img[8:15, 15] = hexc("#4f4f4f")
        img[0:7, 15] = hexc("#5b5b5b")
        if name == "mossy_bricks":
            _blobs(rng, img, "#4e7a2c", 7)
        if name == "cracked_bricks":
            x = 3
            for y in range(1, 14):
                x = int(np.clip(x + rng.integers(-1, 2), 1, 14)); img[y, x] = hexc("#3a3a3a")
            x = 11
            for y in range(4, 15):
                x = int(np.clip(x + rng.integers(-1, 2), 1, 14)); img[y, x] = hexc("#3a3a3a")
        return img
    if name == "log_side":
        img = _noise(rng, "#6b4f2e", 0.08)
        for x in range(T):
            if rng.random() < 0.35:
                img[:, x] *= 0.78
        for _ in range(10):
            y, x = rng.integers(0, T, 2); img[y:y + 3, x] *= 0.75
        return img
    if name == "log_top":
        yy, xx = np.mgrid[0:T, 0:T]
        r = np.maximum(abs(yy - 7.5), abs(xx - 7.5))
        img = _noise(rng, "#b08b55", 0.06)
        img[(r.astype(int) % 3) == 0] *= 0.8
        img[r >= 7] = hexc("#5c4226")
        return img
    if name in ("planks", "dark_planks", "gate"):
        img = _noise(rng, "#a6834e" if name == "planks" else "#5e4128", 0.07)
        for y in (3, 7, 11, 15):
            img[y] *= 0.68
        for r0, x in ((0, 5), (4, 12), (8, 3), (12, 9)):
            img[r0:r0 + 3, x] *= 0.75
        if name == "gate":
            img[1:3, :] = hexc("#5a5a5a"); img[12:14, :] = hexc("#5a5a5a")
            img[1:3, 3] = img[12:14, 12] = hexc("#2f2f2f")
        return img
    if name == "leaves":
        img = _noise(rng, "#3f7a26", 0.25)
        for _ in range(26):
            y, x = rng.integers(0, T, 2); img[y, x] = hexc("#1f3d12")
        return img
    if name == "sand":
        return _speck(rng, _noise(rng, "#dccf96", 0.06), "#c4b67c", 14)
    if name == "gravel":
        return _cells(rng, "#8a8580", "#5a5550", n=14, var=0.2)
    if name == "glass":
        img = np.full((T, T, 3), hexc("#cfe6ee"))
        img[1:-1, 1:-1] = hexc("#a9cfdc")
        img[3, 3:6] = img[4, 3] = hexc("#ffffff")
        return img
    if name == "lava":
        img = _noise(rng, "#e8661a", 0.18)
        _blobs(rng, img, "#ffb02e", 8, hi="#fff07a")
        return img
    if name == "obsidian":
        img = _noise(rng, "#1a1126", 0.25)
        _blobs(rng, img, "#3b2459", 5)
        return img
    if name in ("coal_ore", "iron_ore", "diamond_ore"):
        img = tile("stone")
        col, hi = {"coal_ore": ("#2a2a2a", None), "iron_ore": ("#d6a47e", "#f0cfb2"),
                   "diamond_ore": ("#4fe3dc", "#d8fffb")}[name]
        return _blobs(rng, img, col, 5, hi)
    if name == "netherrack":
        img = _noise(rng, "#6e2424", 0.18)
        return _speck(rng, img, "#4a1414", 20)
    if name == "end_stone":
        return _speck(rng, _noise(rng, "#dedc9e", 0.07), "#c3c084", 16)
    if name == "bedrock":
        return _cells(rng, "#555555", "#262626", n=12, var=0.3)
    if name == "wool_red":
        return _noise(rng, "#a52a24", 0.07)
    if name == "farmland":
        img = _noise(rng, "#4f3420", 0.1)
        for y in (2, 6, 10, 14):
            img[y] *= 0.7
        return img
    if name == "torch":
        img = np.zeros((T, T, 3))
        img[6:16, 7:9] = hexc("#6b4f2e")
        img[3:6, 7:9] = hexc("#ffd25a"); img[4, 7] = hexc("#fff6b0")
        return img
    if name in ("chest_side", "chest_front", "chest_top"):
        img = _noise(rng, "#9c6a2c", 0.06)
        img[0] = img[-1] = img[:, 0] = img[:, -1] = hexc("#4a3112")
        if name != "chest_top":
            img[5] = hexc("#4a3112")
        if name == "chest_front":
            img[4:8, 7:9] = hexc("#c9c9c9"); img[6, 7:9] = hexc("#5a5a5a")
        return img
    if name == "water":
        img = _noise(rng, "#2f5fd6", 0.08)
        for _ in range(10):
            y, x = rng.integers(0, T, 2); img[y, x:x + 3] = hexc("#5c86ea")
        return img
    return _noise(rng, "#ff00ff", 0)


def save_png(arr, path):
    """uint8-able HxWx3 array -> PNG (PIL if present, else Blender's image API)."""
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        from PIL import Image
        Image.fromarray(arr).save(path)
        return
    except ImportError:
        pass
    import bpy
    h, w = arr.shape[:2]
    im = bpy.data.images.new("_tmp_png", w, h, alpha=True)
    rgba = np.concatenate([arr[::-1].astype(np.float32) / 255.0, np.ones((h, w, 1), np.float32)], axis=2)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def make_atlas(path):
    A = np.zeros((ROWS * T, COLS * T, 3))
    for i, n in enumerate(TILES):
        r, c = divmod(i, COLS)
        A[r * T:(r + 1) * T, c * T:(c + 1) * T] = tile(n)
    save_png(A, path)
    return path


def tile_color(name):
    return tile(name).reshape(-1, 3).mean(0) / 255.0


# ---------------------------------------------------------------------------------------------- skins
# Parts are boxes in "model pixels" (a person is 32 tall: head 8, body 12, legs 12). Textures use 2 texture
# pixels per model pixel, so faces are painted at double resolution (head front is 16x16).
PARTS = {  # part: (w, d, h) in model px
    "head": (8, 8, 8), "body": (8, 4, 12), "armR": (4, 4, 12), "armL": (4, 4, 12),
    "legR": (4, 4, 12), "legL": (4, 4, 12),
}
CREEPER_PARTS = {"head": (8, 8, 8), "body": (8, 4, 12), "legFR": (4, 4, 6), "legFL": (4, 4, 6),
                 "legBR": (4, 4, 6), "legBL": (4, 4, 6)}
SKELETON_PARTS = dict(PARTS, armR=(2, 2, 12), armL=(2, 2, 12), legR=(2, 2, 12), legL=(2, 2, 12))


def face_dims(size, face):
    w, d, h = size
    return {"front": (h, w), "back": (h, w), "left": (h, d), "right": (h, d), "top": (d, w), "bottom": (d, w)}[face]


def _fill(rng, size, face, col, var=0.06, s=2):
    hh, ww = face_dims(size, face)
    return _noise(rng, col, var, (hh * s, ww * s))


def paint_skin(kind, seed=1):
    rng = np.random.default_rng(seed)
    out = {}
    if kind == "hero":
        return _hero(rng)
    if kind == "zombie":
        return _zombie(rng)
    if kind == "skeleton":
        return _skeleton(rng)
    if kind == "creeper":
        return _creeper(rng)
    return out


def _part(rng, size, cols, var=0.06):
    """cols: dict face -> color (default key '*')."""
    return {f: _fill(rng, size, f, cols.get(f, cols["*"]), var) for f in
            ("front", "back", "left", "right", "top", "bottom")}


def _hero(rng):
    SK, BEARD, BEARD2, RED, RED2 = "#f0c9a0", "#6e3d1c", "#a8592a", "#d42a1f", "#8e1610"
    OLIVE, OLIVE2, STRAP, PANTS, BOOT = "#6b6a2c", "#4f4e1f", "#3b2716", "#4a3825", "#2a1d12"
    P = {}
    head = _part(rng, PARTS["head"], {"*": SK}, 0.03)
    f = head["front"]  # 16x16
    f[:] = hexc(SK)
    f[0:5] = _noise(rng, RED, 0.06, (5, 16)); f[4] = hexc(RED2)                 # bandana across the forehead
    f[1:4, 13:15] = hexc("#a9dcf2"); f[1, 13] = hexc("#ffffff"); f[3, 14] = hexc("#5f8fa8")   # the little gem
    f[5, 0:2] = f[5, 14:16] = hexc(BEARD2)
    f[5, 3:7] = hexc("#1a1a1a"); f[6, 6:8] = hexc("#1a1a1a")                    # angry brows, down to the middle
    f[5, 9:13] = hexc("#1a1a1a"); f[6, 8:10] = hexc("#1a1a1a")
    f[7:9, 4:6] = hexc("#111111"); f[7:9, 10:12] = hexc("#111111")              # eyes
    f[7, 4] = f[7, 10] = hexc("#5a5a5a")
    f[9:11, 6:10] = hexc("#f08c8c"); f[9, 7] = hexc("#ffc0bd"); f[11, 6:10] = hexc("#d96f6f")   # big pink nose
    f[9:16, 0:3] = _noise(rng, BEARD, 0.12, (7, 3)); f[9:16, 13:16] = _noise(rng, BEARD, 0.12, (7, 3))
    f[12:16, 3:13] = _noise(rng, BEARD, 0.12, (4, 10))
    f[12, 3:13] = hexc("#1a1a1a")                                                # grin
    f[13, 4:12] = hexc("#ffffff"); f[13, 6] = f[13, 9] = hexc("#cfcfcf")
    f[14, 5:11] = hexc("#1a1a1a")
    f[10:12, 2:4] = hexc("#e3a07c")                                              # cheeks
    f[10:12, 12:14] = hexc("#e3a07c")
    for side in ("left", "right"):
        s = head[side]
        s[:] = _noise(rng, BEARD2, 0.12, s.shape[:2])
        s[0:5] = _noise(rng, RED, 0.06, (5, 16)); s[4] = hexc(RED2)
        if side == "left":
            s[9:16, 8:16] = _noise(rng, BEARD, 0.12, (7, 8))
        else:
            s[9:16, 0:8] = _noise(rng, BEARD, 0.12, (7, 8))
        s[7:9, 6:10] = hexc(SK)
    b = head["back"]
    b[:] = _noise(rng, BEARD2, 0.12, b.shape[:2])
    b[0:5] = _noise(rng, RED, 0.06, (5, 16)); b[4] = hexc(RED2)
    b[3:8, 6:10] = hexc(RED2); b[5:12, 7:9] = hexc(RED)                          # knot + tails
    head["top"][:] = _noise(rng, RED, 0.06, head["top"].shape[:2])
    head["bottom"][:] = _noise(rng, BEARD, 0.1, head["bottom"].shape[:2])
    P["head"] = head
    body = _part(rng, PARTS["body"], {"*": OLIVE}, 0.07)
    fr = body["front"]                                                           # 24x16
    fr[0:4] = _noise(rng, OLIVE2, 0.1, (4, 16))                                  # scarf
    fr[4:24, 2:4] = hexc(STRAP); fr[4:24, 12:14] = hexc(STRAP)                    # backpack straps
    fr[10:12, 1:5] = hexc("#8a8a8a"); fr[10:12, 11:15] = hexc("#8a8a8a")         # buckles
    fr[19:21] = hexc(STRAP); fr[19:21, 7:9] = hexc("#b8a040")                    # belt
    body["back"][0:4] = _noise(rng, OLIVE2, 0.1, (4, 16))
    P["body"] = body
    for a in ("armR", "armL"):
        arm = _part(rng, PARTS[a], {"*": OLIVE}, 0.07)
        for fc in ("front", "back", "left", "right"):
            arm[fc][18:24] = _noise(rng, SK, 0.03, (6, arm[fc].shape[1]))
            arm[fc][16:18] = hexc(OLIVE2)
        arm["bottom"][:] = hexc(SK)
        P[a] = arm
    for lg in ("legR", "legL"):
        leg = _part(rng, PARTS[lg], {"*": PANTS}, 0.07)
        for fc in ("front", "back", "left", "right"):
            leg[fc][18:24] = _noise(rng, BOOT, 0.08, (6, leg[fc].shape[1]))
        leg["bottom"][:] = hexc(BOOT)
        P[lg] = leg
    return P


def _zombie(rng):
    SK, SHIRT, PANTS = "#4d8a3e", "#6b5134", "#3a3a46"
    P = {}
    head = _part(rng, PARTS["head"], {"*": SK}, 0.14)
    f = head["front"]
    f[6:10, 3:7] = hexc("#14240f"); f[6:10, 9:13] = hexc("#14240f")             # hollow eyes
    f[7, 4] = f[7, 10] = hexc("#7a1d1d")
    f[11:13, 5:11] = hexc("#2c4a22"); f[13, 6:10] = hexc("#1e3317")
    head["top"][:] = _noise(rng, "#3b6b2f", 0.16, head["top"].shape[:2])
    P["head"] = head
    body = _part(rng, PARTS["body"], {"*": SHIRT}, 0.14)
    for fc in ("front", "back"):
        body[fc][18:24, rng.integers(0, 12):][:, :4] = hexc(SK)                  # torn shirt
        body[fc][0:2] = _noise(rng, SK, 0.1, (2, 16))
    P["body"] = body
    for a in ("armR", "armL"):
        arm = _part(rng, PARTS[a], {"*": SK}, 0.14)
        for fc in ("front", "back", "left", "right"):
            arm[fc][0:8] = _noise(rng, SHIRT, 0.12, (8, arm[fc].shape[1]))
        P[a] = arm
    for lg in ("legR", "legL"):
        leg = _part(rng, PARTS[lg], {"*": PANTS}, 0.12)
        for fc in ("front", "back", "left", "right"):
            leg[fc][20:24] = _noise(rng, "#262626", 0.1, (4, leg[fc].shape[1]))
        P[lg] = leg
    return P


def _skeleton(rng):
    B, D = "#d7d6cc", "#8f8e86"
    P = {}
    head = _part(rng, PARTS["head"], {"*": B}, 0.06)
    f = head["front"]
    f[6:10, 3:7] = hexc("#2a2a2a"); f[6:10, 9:13] = hexc("#2a2a2a")
    f[10:12, 7:9] = hexc("#5a5a5a"); f[13, 3:13] = hexc("#3a3a3a")
    for x in range(4, 13, 2):
        f[12:15, x] = hexc("#3a3a3a")
    P["head"] = head
    body = _part(rng, PARTS["body"], {"*": "#3d3d3d"}, 0.05)
    fr = body["front"]
    fr[:, 7:9] = hexc(B)
    for y in range(2, 14, 3):
        fr[y, 3:13] = hexc(B)
    fr[18:24] = hexc("#3d3d3d"); fr[18:20, 4:12] = hexc(D)
    P["body"] = body
    for p in ("armR", "armL", "legR", "legL"):
        P[p] = _part(rng, SKELETON_PARTS[p], {"*": B}, 0.06)
        for fc in ("front", "back", "left", "right"):
            P[p][fc][11:13] = hexc(D)
    return P


def _creeper(rng):
    G = "#4fa83c"
    def mott(shape):
        img = _noise(rng, G, 0.12, shape)
        m = rng.random(shape) < 0.3
        img[m] = hexc("#2f7a24") * rng.uniform(0.8, 1.1, (m.sum(), 1))
        m = rng.random(shape) < 0.12
        img[m] = hexc("#9fd48c")
        return img
    P = {}
    for p, size in CREEPER_PARTS.items():
        P[p] = {fc: mott((face_dims(size, fc)[0] * 2, face_dims(size, fc)[1] * 2)) for fc in
                ("front", "back", "left", "right", "top", "bottom")}
    f = P["head"]["front"]
    K = hexc("#101010")
    f[4:8, 2:6] = K; f[4:8, 10:14] = K                                            # eyes
    f[8:12, 6:10] = K; f[10:14, 4:6] = K; f[10:14, 10:12] = K; f[12:14, 6:10] = K   # mouth
    for p in ("legFR", "legFL", "legBR", "legBL"):
        for fc in ("front", "back", "left", "right"):
            P[p][fc][-2:] = hexc("#1f4a18")
    return P


def pack_skin(skin, path):
    """Pack {part: {face: img}} into one image; returns {(part, face): (u0, v0, u1, v1)}."""
    items = [((p, f), img) for p, faces in skin.items() for f, img in faces.items()]
    W = 256
    x = y = rowh = 0
    place = {}
    for k, img in items:
        h, w = img.shape[:2]
        if x + w > W:
            x, y, rowh = 0, y + rowh + 1, 0
        place[k] = (x, y, w, h)
        x += w + 1
        rowh = max(rowh, h)
    H = 1
    while H < y + rowh + 1:
        H *= 2
    A = np.zeros((H, W, 3))
    for k, img in items:
        x, y, w, h = place[k]
        A[y:y + h, x:x + w] = img
    save_png(A, path)
    uv = {}
    for k, (x, y, w, h) in place.items():
        uv[k] = (x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H)
    return uv


ITEMS = {
    # 16x16 sprites; '.' empty. Colours by letter.
    "sword": ["..............KK", ".............KWK", "............KWLK", "...........KWLK.", "..........KWLK..",
              ".........KWLK...", "........KWLK....", ".......KWLK.....", "..K...KWLK......", "..KK.KWLK.......",
              "...KKWLK........", "...KBBK.........", "..KHBKK.........", ".KHHK.KK........", "KHHK............",
              "KKK............."],
}
ITEM_COLS = {"K": "#1a1a1a", "W": "#e6e6e6", "L": "#9a9a9a", "B": "#6b4f2e", "H": "#4a3420"}
