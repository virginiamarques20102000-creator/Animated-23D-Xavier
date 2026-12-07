"""Pixel textures for the voxel (block world) look, all painted here by code (no game assets).
Runs in any python with numpy + PIL (also inside Blender). make_atlas() -> assets/voxel/atlas.png,
skins painted by paint_skin(kind) -> {part: {face: HxWx3 array}}."""
import os
import math
import numpy as np

T = 16                      # pixels per block tile
COLS, ROWS = 8, 10
TILES = ["grass_top", "grass_side", "dirt", "stone", "cobble", "stone_bricks", "log_side", "log_top",
         "planks", "leaves", "sand", "gravel", "glass", "gate", "lava", "obsidian",
         "coal_ore", "iron_ore", "diamond_ore", "netherrack", "end_stone", "bedrock", "mossy_bricks", "cracked_bricks",
         "wool_red", "farmland", "torch", "chest_side", "chest_front", "chest_top", "water", "dark_planks",
         "crafting_top", "crafting_side", "crafting_front", "furnace_front", "furnace_side", "wool_white", "hay_top", "hay_side",
         "wheat", "carrots", "potatoes", "flower", "tall_grass", "bookshelf", "nether_bricks", "soul_sand",
         "glowstone", "frame_top", "frame_side", "end_portal", "portal", "dark_leaves", "dark_log", "sculk",
         "deepslate", "magma", "iron_block", "gold_block", "diamond_block", "door", "bed_top", "cobweb",
         "snow", "snow_side", "ice", "jungle_log", "jungle_leaves", "cactus_side", "cactus_top", "sandstone",
         "prismarine", "sea_lantern", "melon_side", "melon_top", "tnt_side", "tnt_top", "purpur", "ancient_debris"]
PLANTS = {"wheat", "carrots", "potatoes", "flower", "tall_grass", "cobweb"}   # drawn as two crossed quads, black = see-through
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
    if name == "crafting_top":
        img = tile("planks")
        img[0] = img[-1] = img[:, 0] = img[:, -1] = hexc("#4a3420")
        img[5:11, 5:11] = hexc("#7a5a32"); img[7, 5:11] = img[5:11, 7] = hexc("#4a3420")
        return img
    if name in ("crafting_side", "crafting_front"):
        img = tile("planks")
        img[0:3] = hexc("#6b4f2e"); img[0:3, ::3] = hexc("#4a3420")
        if name == "crafting_front":
            img[5:12, 3:5] = hexc("#5a3c22"); img[5:7, 2:6] = hexc("#9a9a9a")      # hammer
            img[5:13, 11] = hexc("#5a3c22"); img[5:8, 10:13] = hexc("#c9c9c9")      # saw
        else:
            img[6:13, 4:12] = hexc("#5a3c22"); img[8, 5:11] = hexc("#8a8a8a")
        return img
    if name in ("furnace_front", "furnace_side"):
        img = _cells(rng, "#7a7a7a", "#4a4a4a", n=12, var=0.08)
        if name == "furnace_front":
            img[3:7, 4:12] = hexc("#3a3a3a"); img[9:14, 4:12] = hexc("#141414")
            img[11:14, 5:11] = hexc("#e8661a"); img[12, 6:10] = hexc("#ffd25a")
        return img
    if name == "wool_white":
        return _speck(rng, _noise(rng, "#e9e9e9", 0.06), "#cfcfcf", 26)
    if name in ("hay_top", "hay_side"):
        img = _noise(rng, "#c9a63a", 0.12)
        if name == "hay_side":
            for x in range(0, T, 2):
                img[:, x] *= 0.85
            img[3:5] = img[11:13] = hexc("#7a5a22")
        else:
            img[[0, -1]] = hexc("#8a6a22"); img[:, [0, -1]] = hexc("#8a6a22")
        return img
    if name in ("wheat", "carrots", "potatoes", "tall_grass", "flower", "cobweb"):
        img = np.zeros((T, T, 3))
        if name == "cobweb":
            for i in range(T):
                img[i, i] = img[i, T - 1 - i] = img[i, 7] = img[7, i] = hexc("#dcdcdc")
            for r in (3, 6):
                img[7 - r, 7 - r:8 + r] = img[7 + r, 7 - r:8 + r] = hexc("#c8c8c8")
            return img
        stem = {"wheat": "#7a9a2a", "carrots": "#3f8a26", "potatoes": "#3f8a26", "tall_grass": "#5f9e3b", "flower": "#3f7a26"}[name]
        for x in (2, 5, 8, 11, 13):
            h = int(rng.integers(8, 15))
            img[T - h:, x] = hexc(stem) * rng.uniform(0.8, 1.1)
            if name == "wheat":
                img[T - h:T - h + 4, x] = hexc("#d6b648"); img[T - h:T - h + 3, x + 1 if x < 15 else x] = hexc("#b89a30")
            if name == "tall_grass" and x < 15:
                img[T - h // 2:, x + 1] = hexc(stem) * 0.8
        if name == "carrots":
            img[13:16, 4:7] = hexc("#f08a1a"); img[14:16, 10:13] = hexc("#e07a12")
        if name == "potatoes":
            img[13:16, 4:7] = hexc("#c9a55a"); img[14:16, 10:13] = hexc("#b8944a")
        if name == "flower":
            img[:, :] = 0; img[6:16, 7] = hexc("#3f7a26"); img[10, 5:7] = hexc("#3f7a26")
            img[2:6, 6:10] = hexc("#d42a2a"); img[3:5, 7:9] = hexc("#ffd25a")
        return img
    if name == "bookshelf":
        img = tile("planks")
        cols = ["#8a2a2a", "#2a4a8a", "#2a7a3a", "#a08a2a", "#5a2a6a", "#8a5a2a"]
        for y0 in (1, 9):
            img[y0:y0 + 6] = hexc("#3a2614")
            x = 1
            while x < 15:
                w = int(rng.integers(1, 3)); c = hexc(cols[int(rng.integers(0, len(cols)))])
                img[y0 + int(rng.integers(0, 2)):y0 + 6, x:x + w] = c; x += w + 1
        return img
    if name == "nether_bricks":
        img = _noise(rng, "#3a1a1e", 0.12)
        img[[3, 7, 11, 15]] = hexc("#1e0c0e")
        for r0 in (0, 8):
            img[r0:r0 + 3, 5] = img[r0 + 4:r0 + 7, 12] = hexc("#1e0c0e")
        return img
    if name == "soul_sand":
        img = _noise(rng, "#54402f", 0.12)
        for _ in range(4):
            y, x = rng.integers(2, 12, 2); img[y:y + 2, x] = img[y:y + 2, x + 3] = hexc("#2a1e14"); img[y + 3, x:x + 4] = hexc("#2a1e14")
        return img
    if name == "glowstone":
        img = _noise(rng, "#c99a4a", 0.15)
        return _blobs(rng, img, "#ffe08a", 9, hi="#fff6c8")
    if name in ("frame_top", "frame_side"):
        img = _noise(rng, "#5a8a6a" if name == "frame_top" else "#dedc9e", 0.08)
        if name == "frame_top":
            img[4:12, 4:12] = hexc("#2f4f3a"); img[6:10, 6:10] = hexc("#1e2e22")
        else:
            img[:4] = hexc("#3f6a4f"); img[:4, ::4] = hexc("#2a4a36")
        return img
    if name == "end_portal":
        img = _noise(rng, "#0a0f1a", 0.3)
        return _speck(rng, img, "#7fd6c8", 14)
    if name == "portal":
        img = _noise(rng, "#6a1ab8", 0.25)
        for y in range(T):
            img[y, (y * 3 + int(rng.integers(0, 3))) % T] = hexc("#c08aff")
        return img
    if name == "dark_leaves":
        img = _noise(rng, "#2a4a1a", 0.25)
        for _ in range(30):
            y, x = rng.integers(0, T, 2); img[y, x] = hexc("#0f1e08")
        return img
    if name == "dark_log":
        img = _noise(rng, "#3a2a1a", 0.1)
        for x in range(T):
            if rng.random() < 0.35:
                img[:, x] *= 0.75
        return img
    if name == "sculk":
        img = _noise(rng, "#0d2a33", 0.2)
        _blobs(rng, img, "#1fb5c4", 5, hi="#8afaff")
        return img
    if name == "deepslate":
        img = _noise(rng, "#3f3f45", 0.1)
        for y in range(1, T, 3):
            img[y, int(rng.integers(0, 8)):int(rng.integers(8, 16))] = hexc("#2a2a30")
        return img
    if name == "magma":
        img = _noise(rng, "#5a1e0e", 0.15)
        for _ in range(8):
            y, x = rng.integers(0, T - 1, 2); img[y, x:x + 3] = hexc("#ff7a1a"); img[y + 1, x + 1] = hexc("#ffc04a")
        return img
    if name in ("iron_block", "gold_block", "diamond_block"):
        base = {"iron_block": "#d8d8d8", "gold_block": "#f2c83a", "diamond_block": "#5fe6dc"}[name]
        img = _noise(rng, base, 0.05)
        img[0] = img[:, 0] = hexc(base) * 1.15; img[-1] = img[:, -1] = hexc(base) * 0.7
        img[2:5, 2] = hexc("#ffffff")
        return np.clip(img, 0, 255)
    if name == "door":
        img = _noise(rng, "#8a6a3e", 0.07)
        img[:, [0, -1]] = img[[0, -1]] = hexc("#5a4022")
        img[2:7, 3:7] = img[2:7, 9:13] = hexc("#5a4022")
        img[9, 11:13] = hexc("#3a3a3a")
        return img
    if name == "bed_top":
        img = _noise(rng, "#b82a2a", 0.06)
        img[:5] = _noise(rng, "#ececec", 0.04, (5, T))
        img[:, [0, -1]] = hexc("#7a1a1a")
        return img
    if name == "snow":
        return _speck(rng, _noise(rng, "#f2f6fa", 0.04), "#dfe8f2", 14)
    if name == "snow_side":
        img = tile("dirt")
        for x in range(T):
            h = 3 + int(rng.integers(0, 3))
            img[:h, x] = _noise(rng, "#f2f6fa", 0.04, (h, 3))[:, 0]
        return img
    if name == "ice":
        img = _noise(rng, "#8fb8f0", 0.06)
        for k in range(3):
            y = int(rng.integers(2, T - 2)); img[y, 2:T - 3] = hexc("#cfe3ff")
        return img
    if name == "jungle_log":
        img = _noise(rng, "#5a4524", 0.1)
        for x in range(0, T, 4):
            img[:, x] = hexc("#3e2f18")
        _speck(rng, img, "#4f6a2a", 6)
        return img
    if name == "jungle_leaves":
        img = _noise(rng, "#2f8a1e", 0.25)
        for _ in range(26):
            y, x = rng.integers(0, T, 2); img[y, x] = hexc("#1a5a10")
        return img
    if name == "cactus_side":
        img = _noise(rng, "#2f7a2a", 0.08)
        img[:, [0, -1]] = hexc("#1e5a1a")
        for y in range(1, T, 4):
            img[y, 3] = img[y + 2, 11] = hexc("#e8e0a0")
        return img
    if name == "cactus_top":
        img = _noise(rng, "#3c8a32", 0.06)
        img[[0, -1]] = img[:, [0, -1]] = hexc("#1e5a1a")
        return img
    if name == "sandstone":
        img = _noise(rng, "#dccb8e", 0.05)
        img[0:2] = hexc("#e8d8a0"); img[-3:] = hexc("#c8b478")
        return img
    if name == "prismarine":
        img = _noise(rng, "#5aa89a", 0.14)
        _blobs(rng, img, "#3d7f78", 4)
        return img
    if name == "sea_lantern":
        img = _noise(rng, "#cfe9e2", 0.05)
        img[[0, -1]] = img[:, [0, -1]] = hexc("#8fbfb4")
        img[5:11, 5:11] = hexc("#ffffff")
        return img
    if name == "melon_side":
        img = _noise(rng, "#6fa22a", 0.08)
        for x in range(1, T, 3):
            img[:, x] = hexc("#3c6a14")
        return img
    if name == "melon_top":
        img = _noise(rng, "#6fa22a", 0.06)
        img[6:10, 6:10] = hexc("#3c6a14")
        return img
    if name == "tnt_side":
        img = _noise(rng, "#c8321e", 0.06)
        img[5:11] = hexc("#f2f2f2")
        img[6:10, 3:13:3] = hexc("#2a2a2a")
        return img
    if name == "tnt_top":
        img = _noise(rng, "#c8321e", 0.06)
        img[6:10, 6:10] = hexc("#2a2a2a")
        return img
    if name == "purpur":
        img = _noise(rng, "#a77ba7", 0.06)
        img[[0, 8]] = hexc("#8a5f8a"); img[:8, 0] = img[8:, 8] = hexc("#8a5f8a")
        return img
    if name == "ancient_debris":
        img = _noise(rng, "#5e4740", 0.12)
        for y in range(2, T, 4):
            img[y:y + 2, int(rng.integers(0, 12)):][:, :4] = hexc("#7a5e52")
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
    if kind.startswith("hero_"):                  # hero_iron / hero_diamond / hero_gold: the hero in armour
        return _armour(rng, _hero(rng), kind[5:])
    if kind == "zombie":
        return _zombie(rng)
    if kind == "skeleton":
        return _skeleton(rng)
    if kind == "creeper":
        return _creeper(rng)
    fn = globals().get("_" + kind)
    if fn:
        return fn(rng)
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


ARMOUR = {"iron": ("#d8d8d8", "#9a9a9a", "#ffffff"), "diamond": ("#4fe0d8", "#1f9c94", "#c8fffb"),
          "gold": ("#f2d24a", "#b8901c", "#fff4b0")}


def _armour(rng, P, tier):
    """Paint chestplate, sleeves, leggings and boots over the hero skin (face, beard and bandana stay)."""
    A, A2, HI = ARMOUR[tier]
    body = P["body"]
    for fc in body:
        sh = body[fc].shape[:2]
        body[fc][:] = _noise(rng, A, 0.05, sh)
        body[fc][:, 0] = hexc(A2); body[fc][:, -1] = hexc(A2)
    fr = body["front"]
    fr[0:2] = hexc(A2); fr[2, 2:14] = hexc(HI); fr[10:12, 4:12] = hexc(A2); fr[18:20] = hexc(A2)
    fr[4:24, 2:4] = hexc("#3b2716"); fr[4:24, 12:14] = hexc("#3b2716")            # straps still over the plate
    for a in ("armR", "armL"):
        for fc in ("front", "back", "left", "right"):
            arm = P[a][fc]
            arm[0:10] = _noise(rng, A, 0.05, (10, arm.shape[1])); arm[10:11] = hexc(A2); arm[1, :] = hexc(HI)
        P[a]["top"][:] = hexc(A)
    for lg in ("legR", "legL"):
        for fc in ("front", "back", "left", "right"):
            leg = P[lg][fc]
            leg[0:14] = _noise(rng, A, 0.05, (14, leg.shape[1])); leg[14] = hexc(A2)
            leg[18:24] = _noise(rng, A2, 0.06, (6, leg.shape[1])); leg[18] = hexc(HI)
        P[lg]["bottom"][:] = hexc(A2)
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


# ---------------------------------------------------------------------------------------------- rigs
# kind -> parts {part: (w, d, h) px}, lay {part: (pivot px, mesh centre px rel. pivot[, parent part])},
# gait [(part, sign, axis)] for walk cycles. Faces -Y.
def _quad(body, head, leg, hip, hx, hy, head_piv, head_c):
    return ({"body": body, "head": head, "legFR": leg, "legFL": leg, "legBR": leg, "legBL": leg},
            {"legFR": ((-hx, -hy, hip), (0, 0, -leg[2] / 2)), "legFL": ((hx, -hy, hip), (0, 0, -leg[2] / 2)),
             "legBR": ((-hx, hy, hip), (0, 0, -leg[2] / 2)), "legBL": ((hx, hy, hip), (0, 0, -leg[2] / 2)),
             "body": ((0, 0, hip), (0, 0, body[2] / 2)), "head": (head_piv, head_c)},
            [("legFR", 1, 0), ("legBL", 1, 0), ("legFL", -1, 0), ("legBR", -1, 0)])


_BIPED_LAY = {"legR": ((-2, 0, 12), (0, 0, -6)), "legL": ((2, 0, 12), (0, 0, -6)),
              "body": ((0, 0, 12), (0, 0, 6)), "head": ((0, 0, 24), (0, 0, 4)),
              "armR": ((-6, 0, 22), (0, 0, -4)), "armL": ((6, 0, 22), (0, 0, -4))}
_BIPED_GAIT = [("legR", 1, 0), ("legL", -1, 0)]
RIGS = {
    "pig": _quad((10, 16, 8), (8, 8, 8), (4, 4, 6), 6, 3, 5, (0, -8, 12), (0, -4, 0)),
    "cow": _quad((12, 18, 10), (8, 6, 8), (4, 4, 12), 12, 4, 6, (0, -9, 20), (0, -3, 0)),
    "sheep": _quad((11, 17, 10), (6, 7, 7), (4, 4, 12), 12, 3.5, 5.5, (0, -8.5, 20), (0, -3.5, 0)),
    "villager": ({"head": (8, 8, 10), "nose": (2, 2, 4), "body": (8, 6, 18), "arms": (10, 4, 4),
                  "legR": (4, 4, 12), "legL": (4, 4, 12)},
                 {"legR": ((-2, 0, 12), (0, 0, -6)), "legL": ((2, 0, 12), (0, 0, -6)),
                  "body": ((0, 0, 6), (0, 0, 9)), "head": ((0, 0, 24), (0, 0, 5)),
                  "nose": ((0, -4, 3), (0, -1, -1), "head"), "arms": ((0, -4, 19), (0, -1, 0))},
                 _BIPED_GAIT),
}
_sp = {"head": (8, 8, 8), "body": (10, 12, 8)}
_sp_lay = {"head": ((0, -1, 7), (0, -4, 0)), "body": ((0, 0, 7), (0, 6, 1))}
_sp_gait = []
for i, y in enumerate((-2, 0, 2, 4)):
    for side, sx in (("R", -1), ("L", 1)):
        nm = f"leg{side}{i}"
        _sp[nm] = (14, 2, 2)
        _sp_lay[nm] = ((sx * 4, y, 7), (sx * 7, 0, 0))
        _sp_gait.append((nm, (1 if (i + (side == "L")) % 2 else -1), 2))
RIGS["spider"] = (_sp, _sp_lay, _sp_gait)


# --- nether / end mobs
_gh = {"body": (16, 16, 16)}
_gh_lay = {"body": ((0, 0, 22), (0, 0, 8))}
_gh_gait = []
for i, (tx, ty) in enumerate(((-5, -5), (0, -5), (5, -5), (-5, 0), (0, 0), (5, 0), (-5, 5), (0, 5), (5, 5))):
    nm = f"t{i}"
    _gh[nm] = (2, 2, 8 + (i * 5) % 7)
    _gh_lay[nm] = ((tx, ty, 22), (0, 0, -(8 + (i * 5) % 7) / 2))
    _gh_gait.append((nm, 1 if i % 2 else -1, 0))
RIGS["ghast"] = (_gh, _gh_lay, _gh_gait)
_bl = {"head": (8, 8, 8), "ring": (1, 1, 1)}
_bl_lay = {"ring": ((0, 0, 14), (0, 0, 0)), "head": ((0, 0, 22), (0, 0, 4))}
for i in range(8):
    a = i * math.pi / 4
    nm = f"rod{i}"
    _bl[nm] = (2, 2, 8)
    _bl_lay[nm] = ((math.cos(a) * 6, math.sin(a) * 6, 2 if i % 2 else -3), (0, 0, 0), "ring")
RIGS["blaze"] = (_bl, _bl_lay, [])
RIGS["enderman"] = ({"head": (8, 8, 8), "body": (8, 4, 12), "armR": (2, 2, 30), "armL": (2, 2, 30),
                     "legR": (2, 2, 30), "legL": (2, 2, 30)},
                    {"legR": ((-2, 0, 30), (0, 0, -15)), "legL": ((2, 0, 30), (0, 0, -15)),
                     "body": ((0, 0, 30), (0, 0, 6)), "head": ((0, 0, 42), (0, 0, 4)),
                     "armR": ((-5, 0, 41), (0, 0, -14)), "armL": ((5, 0, 41), (0, 0, -14))}, _BIPED_GAIT)
RIGS["wither_skeleton"] = ({"head": (8, 8, 8), "body": (8, 4, 12), "armR": (2, 2, 12), "armL": (2, 2, 12),
                            "legR": (2, 2, 12), "legL": (2, 2, 12)},
                           {"legR": ((-2, 0, 12), (0, 0, -6)), "legL": ((2, 0, 12), (0, 0, -6)),
                            "body": ((0, 0, 12), (0, 0, 6)), "head": ((0, 0, 24), (0, 0, 4)),
                            "armR": ((-5, 0, 22), (0, 0, -4)), "armL": ((5, 0, 22), (0, 0, -4))}, _BIPED_GAIT)


RIGS["warden"] = ({"head": (16, 16, 16), "body": (18, 10, 20), "armR": (8, 8, 28), "armL": (8, 8, 28),
                   "legR": (6, 6, 13), "legL": (6, 6, 13)},
                  {"legR": ((-5, 0, 13), (0, 0, -6.5)), "legL": ((5, 0, 13), (0, 0, -6.5)),
                   "body": ((0, 0, 13), (0, 0, 10)), "head": ((0, 0, 33), (0, 0, 8)),
                   "armR": ((-13, 0, 31), (0, 0, -13)), "armL": ((13, 0, 31), (0, 0, -13))}, _BIPED_GAIT)


def _warden(rng):
    D, T = "#0f2a33", "#1c4a55"
    P = {k: _part(rng, v, {"*": D}, 0.1) for k, v in RIGS["warden"][0].items()}
    for k in P:
        for fc in P[k].values():
            h, w = fc.shape[:2]
            for _ in range(max(2, h * w // 60)):
                y, x = rng.integers(0, h), rng.integers(0, w)
                fc[y:y + 2, x:x + 2] = hexc(T)
    f = P["body"]["front"]
    f[6:14, 4:14] = hexc("#5fd6e0"); f[8:12, 6:12] = hexc("#c8fbff")      # glowing sculk heart in the ribs
    hf = P["head"]["front"]
    hf[:] = _noise(rng, D, 0.1, hf.shape[:2])
    hf[18:24, 6:26] = hexc("#0a1a20")                                      # no eyes, a wide dark mouth
    for side in ("left", "right"):
        P["head"][side][4:14, 2:10] = hexc("#3fb8c4")                       # the antler-like "ears"
    return P


def _ghast(rng):
    W = "#eeeeee"
    P = {k: _part(rng, v, {"*": W}, 0.04) for k, v in RIGS["ghast"][0].items()}
    f = P["body"]["front"]
    f[5:7, 2:6] = hexc("#5a5a5a"); f[5:7, 10:14] = hexc("#5a5a5a")             # closed, sad eyes
    f[6:8, 3:5] = hexc("#b03030"); f[6:8, 11:13] = hexc("#b03030")             # tear streaks
    f[10:13, 5:11] = hexc("#3a3a3a")                                           # mouth
    for k in P:
        if k.startswith("t"):
            for fc in P[k].values():
                fc[-2:] = hexc("#c8c8c8")
    return P


def _blaze(rng):
    Y, Y2 = "#f0c040", "#c07818"
    P = {k: _part(rng, v, {"*": Y2 if k.startswith("rod") else Y}, 0.12) for k, v in RIGS["blaze"][0].items()}
    f = P["head"]["front"]
    f[:] = _noise(rng, Y, 0.15, f.shape[:2])
    f[6:8, 2:6] = hexc("#2a1a08"); f[6:8, 10:14] = hexc("#2a1a08")
    f[11:13, 4:12] = hexc("#7a4010")
    return P


def _enderman(rng):
    B = "#151515"
    P = {k: _part(rng, v, {"*": B}, 0.06) for k, v in RIGS["enderman"][0].items()}
    f = P["head"]["front"]
    f[9:11, 1:6] = hexc("#e070ff"); f[9:11, 10:15] = hexc("#e070ff")
    f[9:11, 3:4] = hexc("#ffffff"); f[9:11, 12:13] = hexc("#ffffff")
    return P


def _wither_skeleton(rng):
    B, D = "#262626", "#101010"
    P = {k: _part(rng, v, {"*": B}, 0.08) for k, v in RIGS["wither_skeleton"][0].items()}
    f = P["head"]["front"]
    f[6:10, 3:7] = hexc(D); f[6:10, 9:13] = hexc(D); f[13, 3:13] = hexc("#0a0a0a")
    for x in range(4, 13, 2):
        f[12:15, x] = hexc("#0a0a0a")
    fr = P["body"]["front"]
    fr[:, 7:9] = hexc("#3a3a3a")
    for y in range(2, 14, 3):
        fr[y, 3:13] = hexc("#3a3a3a")
    return P


def _pig(rng):
    PK = "#eea0a0"
    P = {k: _part(rng, v, {"*": PK}, 0.07) for k, v in RIGS["pig"][0].items()}
    f = P["head"]["front"]
    f[8:14, 4:12] = hexc("#e57f8e"); f[10:12, 5:7] = f[10:12, 9:11] = hexc("#8a3a4a")       # snout
    f[5:7, 1:3] = hexc("#ffffff"); f[5:7, 13:15] = hexc("#ffffff"); f[5:7, 2] = f[5:7, 13] = hexc("#101010")
    for lg in ("legFR", "legFL", "legBR", "legBL"):
        for fc in ("front", "back", "left", "right"):
            P[lg][fc][-2:] = hexc("#b87070")
    return P


def _cow(rng):
    BR = "#4a3424"
    P = {k: _part(rng, v, {"*": BR}, 0.1) for k, v in RIGS["cow"][0].items()}
    for k in ("body", "legFR", "legBL"):
        for fc in P[k].values():
            h, w = fc.shape[:2]
            for _ in range(3):
                y, x = rng.integers(0, max(1, h - 4)), rng.integers(0, max(1, w - 4))
                fc[y:y + int(rng.integers(3, 8)), x:x + int(rng.integers(3, 8))] = hexc("#e8e8e8")
    f = P["head"]["front"]
    f[10:16, 4:12] = hexc("#c9a58a"); f[12:14, 5:7] = f[12:14, 9:11] = hexc("#5a3a2a")
    f[0:5, 6:10] = hexc("#e8e8e8"); f[5:7, 2:4] = f[5:7, 12:14] = hexc("#101010")
    P["head"]["top"][0:2, 0:3] = P["head"]["top"][0:2, -3:] = hexc("#d8d0c0")             # horns
    return P


def _sheep(rng):
    W, SK = "#e6e6e6", "#c9a88e"
    P = {k: _part(rng, v, {"*": W}, 0.08) for k, v in RIGS["sheep"][0].items()}
    for fc in P["body"].values():
        _speckle = rng.random(fc.shape[:2]) < 0.2
        fc[_speckle] = hexc("#cfcfcf")
    f = P["head"]["front"]
    f[3:14, 2:10] = hexc(SK); f[6:8, 2:4] = f[6:8, 8:10] = hexc("#101010"); f[11:13, 5:7] = hexc("#e8a0a0")
    for lg in ("legFR", "legFL", "legBR", "legBL"):
        for fc in ("front", "back", "left", "right"):
            P[lg][fc][8:] = hexc(SK)
    return P


def _spider(rng):
    DK = "#2e2622"
    P = {k: _part(rng, v, {"*": DK}, 0.12) for k, v in RIGS["spider"][0].items()}
    f = P["head"]["front"]
    for (y, x) in ((5, 3), (5, 11), (7, 5), (7, 9), (4, 6), (4, 8), (8, 2), (8, 12)):
        f[y:y + 2, x:x + 2] = hexc("#d42020")
    f[5, 3] = f[5, 11] = hexc("#ff8a8a")
    for fc in P["body"].values():
        h, w = fc.shape[:2]
        fc[h // 3:h // 3 + 2, w // 4:3 * w // 4] = hexc("#5a1a14")
    return P


def _villager(rng):
    SK, ROBE = "#b5835a", "#6b4a2e"
    P = {}
    P["head"] = _part(rng, RIGS["villager"][0]["head"], {"*": SK}, 0.06)
    f = P["head"]["front"]
    f[8:9, 2:14] = hexc("#4a2e1a")                                             # unibrow
    f[9:11, 3:5] = f[9:11, 11:13] = hexc("#ffffff"); f[9:11, 4] = f[9:11, 11] = hexc("#2a8a3a")
    f[15:17, 5:11] = hexc("#8a5a3a")
    P["head"]["top"][:] = _noise(rng, "#5a3a22", 0.1, P["head"]["top"].shape[:2])
    P["nose"] = _part(rng, RIGS["villager"][0]["nose"], {"*": "#a8744c"}, 0.05)
    P["body"] = _part(rng, RIGS["villager"][0]["body"], {"*": ROBE}, 0.1)
    for fc in P["body"].values():
        if fc.shape[0] > 20:
            fc[:4] = hexc("#4a321e")
    P["arms"] = _part(rng, RIGS["villager"][0]["arms"], {"*": ROBE}, 0.1)
    P["arms"]["front"][:, 6:14] = hexc(SK)
    for lg in ("legR", "legL"):
        P[lg] = _part(rng, (4, 4, 12), {"*": "#4a321e"}, 0.1)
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
ITEMS["pick"] = ["................", "....KKKKKK......", "...KWWWWWLK.....", "..KLKKKKKWLK....", "..KK....KBWLK...",
                 ".......KBK.KLK..", "......KBK...KK..", ".....KBK.....K..", "....KBK.........", "...KBK..........",
                 "..KBK...........", ".KHK............", "KHK.............", "KK..............", "................",
                 "................"]
ITEMS["axe"] = ["................", ".......KKKK.....", "......KWWWLK....", ".....KWLLLLK....", ".....KWLKBKK....",
                "......KKBKK.....", ".......KBK......", "......KBK.......", ".....KBK........", "....KBK.........",
                "...KBK..........", "..KHK...........", ".KHK............", "KHK.............", "KK..............",
                "................"]
ITEMS["bow"] = ["................", ".........KKK....", "........KBBSK...", ".......KB..S....", "......KB...S....",
                "......KB....S...", ".....KH.....S...", ".....KH.....S...", ".....KH.....S...", ".....KH.....S...",
                "......KB....S...", "......KB...S....", ".......KB..S....", "........KBBSK...", ".........KKK....",
                "................"]
ITEMS["shield"] = ["................", "...KKKKKKKKKK...", "...KIBBBBBBIK...", "...KBBBBBBBBK...", "...KBBBBBBBBK...",
                   "...KBBBIIBBBK...", "...KIIIIIIIIK...", "...KBBBIIBBBK...", "...KBBBBBBBBK...", "...KBBBBBBBBK...",
                   "....KBBBBBBK....", ".....KBBBBK.....", "......KIIK......", ".......KK.......", "................",
                   "................"]
ITEMS["arrow"] = ["................", "................", "................", "................", "................",
                  "................", "................", "SS..........KK..", ".SHHHHHHHHHHKKK.", "SS..........KK..",
                  "................", "................", "................", "................", "................",
                  "................"]
ITEMS["pearl"] = ["................"] * 4 + ["......KKKK......", ".....KGGGGK.....", "....KGTGGGGK....", "....KGGGGGGK....",
                                              "....KGGGGTGK....", "....KGGGGGGK....", ".....KGGGGK.....", "......KKKK......"] + ["................"] * 4
ITEMS["eye"] = ["................"] * 4 + ["......KKKK......", ".....KGGGGK.....", "....KGGTTGGK....", "....KGTKKTGK....",
                                            "....KGTKKTGK....", "....KGGTTGGK....", ".....KGGGGK.....", "......KKKK......"] + ["................"] * 4
ITEMS["rod"] = ["..............KK", ".............KYK", "............KYK.", "...........KYK..", "..........KYK...",
                ".........KYK....", "........KYK.....", ".......KYK......", "......KYK.......", ".....KYK........",
                "....KYK.........", "...KYK..........", "..KYK...........", ".KYK............", "KYK.............", "KK.............."]
ITEM_COLS = {"G": "#1f6f5a", "T": "#6fe0c0", "Y": "#f0b030", "S": "#e8e8e8", "I": "#9a9a9a", "K": "#1a1a1a", "W": "#e6e6e6", "L": "#9a9a9a", "B": "#6b4f2e", "H": "#4a3420"}
TIERS = {"wood": ("#c29a5c", "#8a6a3e"), "stone": ("#a3a3a3", "#6a6a6a"), "iron": ("#e6e6e6", "#9a9a9a"),
         "diamond": ("#8af7f0", "#2bb3ab"), "gold": ("#ffe46a", "#c9a227")}


# ---------------------------------------------------------------------------------------------- "100 dias" mobs
RIGS["wolf"] = _quad((6, 12, 6), (6, 6, 6), (2, 2, 8), 8, 2, 4.5, (0, -7, 12), (0, -2, 0))
RIGS["polar_bear"] = _quad((14, 22, 14), (8, 8, 8), (5, 5, 10), 10, 4.5, 7, (0, -12, 18), (0, -3, 0))
RIGS["ocelot"] = _quad((4, 14, 6), (5, 5, 4), (2, 2, 6), 6, 1.5, 5, (0, -8, 10), (0, -2, 0))
RIGS["turtle"] = _quad((14, 16, 4), (6, 5, 5), (3, 3, 2), 2, 5, 6, (0, -9, 3), (0, -2, 1))
RIGS["rabbit"] = _quad((5, 8, 5), (5, 5, 5), (2, 2, 3), 3, 1.5, 3, (0, -5, 7), (0, -1, 1))
RIGS["parrot"] = ({"body": (4, 4, 7), "head": (3, 4, 3), "wingR": (1, 3, 6), "wingL": (1, 3, 6)},
                  {"body": ((0, 0, 0), (0, 0, 3.5)), "head": ((0, -1, 7), (0, -1, 1.5)),
                   "wingR": ((-2.5, 0, 6), (0, 0, -3)), "wingL": ((2.5, 0, 6), (0, 0, -3))},
                  [("wingR", 1, 1), ("wingL", -1, 1)])
RIGS["bat"] = ({"body": (3, 3, 5), "head": (4, 3, 3), "wingR": (8, 1, 5), "wingL": (8, 1, 5)},
               {"body": ((0, 0, 0), (0, 0, 2.5)), "head": ((0, 0, 5), (0, 0, 1.5)),
                "wingR": ((-1.5, 0, 4), (-4, 0, -1)), "wingL": ((1.5, 0, 4), (4, 0, -1))},
               [("wingR", 1, 1), ("wingL", -1, 1)])
RIGS["phantom"] = ({"body": (5, 9, 3), "head": (7, 5, 3), "wingR": (12, 7, 1), "wingL": (12, 7, 1), "tail": (3, 8, 2)},
                   {"body": ((0, 0, 0), (0, 0, 1.5)), "head": ((0, -4.5, 1.5), (0, -2.5, 0)),
                    "wingR": ((-2.5, 0, 2), (-6, 0, 0)), "wingL": ((2.5, 0, 2), (6, 0, 0)),
                    "tail": ((0, 4.5, 1.5), (0, 4, 0))},
                   [("wingR", 1, 1), ("wingL", -1, 1)])
RIGS["shulker"] = ({"base": (16, 16, 8), "lid": (16, 16, 8), "head": (6, 6, 6)},
                   {"base": ((0, 0, 0), (0, 0, 4)), "lid": ((0, 8, 8), (0, -8, 4)), "head": ((0, 0, 6), (0, 0, 3))}, [])
RIGS["guardian"] = ({"body": (12, 12, 12), "eye": (4, 1, 4), "tail": (4, 10, 4)},
                    {"body": ((0, 0, 0), (0, 0, 6)), "eye": ((0, -6.5, 6), (0, 0, 0)), "tail": ((0, 6, 6), (0, 5, 0))},
                    [("tail", 1, 2)])
for _i in range(8):
    _a = _i * math.pi / 4
    RIGS["guardian"][0][f"sp{_i}"] = (2, 2, 4)
    RIGS["guardian"][1][f"sp{_i}"] = ((math.cos(_a) * 7, math.sin(_a) * 7, 6 + (4 if _i % 2 else -4)), (0, 0, 0))
RIGS["wither"] = ({"ribs": (6, 4, 12), "spine": (2, 2, 10), "hip": (2, 2, 6), "arm": (20, 3, 3),
                   "head": (8, 8, 8), "headR": (6, 6, 6), "headL": (6, 6, 6)},
                  {"hip": ((0, 0, 14), (0, 0, -3)), "spine": ((0, 0, 14), (0, 0, 5)),
                   "ribs": ((0, 0, 18), (0, 0, 4)), "arm": ((0, 0, 28), (0, 0, 1.5)),
                   "head": ((0, 0, 30), (0, 0, 4)), "headR": ((-9, 0, 29), (0, 0, 3)), "headL": ((9, 0, 29), (0, 0, 3))},
                  [])


def _biped(rng, SK, SHIRT, PANTS, eyes="#14240f", var=0.12):
    P = {}
    head = _part(rng, PARTS["head"], {"*": SK}, var)
    f = head["front"]
    f[6:9, 3:7] = hexc(eyes); f[6:9, 9:13] = hexc(eyes)
    f[11:13, 5:11] = hexc("#2a2a2a")
    P["head"] = head
    P["body"] = _part(rng, PARTS["body"], {"*": SHIRT}, var)
    for a in ("armR", "armL"):
        arm = _part(rng, PARTS[a], {"*": SK}, var)
        for fc in ("front", "back", "left", "right"):
            arm[fc][0:8] = _noise(rng, SHIRT, var, (8, arm[fc].shape[1]))
        P[a] = arm
    for lg in ("legR", "legL"):
        P[lg] = _part(rng, PARTS[lg], {"*": PANTS}, var)
    return P


def _drowned(rng):
    P = _biped(rng, "#5aa5a0", "#3d7f78", "#2f5a6a", eyes="#c8f0ff")
    return P


def _husk(rng):
    return _biped(rng, "#a89468", "#6a5a3e", "#4a4030", eyes="#2a2010")


def _piglin(rng):
    P = _biped(rng, "#e8a0a0", "#6a4a2a", "#3a2a1a", eyes="#ffffff", var=0.08)
    f = P["head"]["front"]
    f[7:9, 4] = f[7:9, 11] = hexc("#101010")
    f[10:14, 5:11] = hexc("#d07a80"); f[11:13, 6] = f[11:13, 9] = hexc("#6a2a30")
    f[13:16, 3:4] = f[13:16, 12:13] = hexc("#f0e8c0")            # tusks
    P["body"]["front"][8:10] = hexc("#e8c040")                     # gold belt
    return P


def _wolf(rng):
    G = "#d8d4cc"
    P = {k: _part(rng, v, {"*": G}, 0.07) for k, v in RIGS["wolf"][0].items()}
    f = P["head"]["front"]
    f[4:6, 2:4] = f[4:6, 8:10] = hexc("#101010"); f[8:12, 4:8] = hexc("#bdb5aa"); f[8:10, 5:7] = hexc("#202020")
    P["head"]["top"][0:3, 0:3] = P["head"]["top"][0:3, -3:] = hexc("#a8a098")
    P["body"]["top"][0:6] = hexc("#c0281e")                       # red collar band near the head
    return P


def _polar_bear(rng):
    W = "#f0f0ea"
    P = {k: _part(rng, v, {"*": W}, 0.05) for k, v in RIGS["polar_bear"][0].items()}
    f = P["head"]["front"]
    f[5:7, 2:4] = f[5:7, 12:14] = hexc("#101010"); f[10:14, 5:11] = hexc("#e0e0d8"); f[10:12, 7:9] = hexc("#202020")
    return P


def _ocelot(rng):
    Y = "#e0b04a"
    P = {k: _part(rng, v, {"*": Y}, 0.08) for k, v in RIGS["ocelot"][0].items()}
    for fc in P["body"].values():
        h, w = fc.shape[:2]
        for _ in range(h * w // 20):
            y, x = rng.integers(0, h), rng.integers(0, w); fc[y, x] = hexc("#6a4a1a")
    f = P["head"]["front"]
    f[3:5, 1:3] = f[3:5, 7:9] = hexc("#3aa040")
    return P


def _turtle(rng):
    P = {k: _part(rng, v, {"*": "#6aa04a"}, 0.08) for k, v in RIGS["turtle"][0].items()}
    for fc in P["body"].values():
        h, w = fc.shape[:2]
        fc[:] = _noise(rng, "#3a6a2a", 0.15, (h, w))
    f = P["head"]["front"]
    f[3:5, 1:3] = f[3:5, 9:11] = hexc("#101010")
    return P


def _rabbit(rng):
    P = {k: _part(rng, v, {"*": "#d8c098"}, 0.08) for k, v in RIGS["rabbit"][0].items()}
    f = P["head"]["front"]
    f[3:5, 1:3] = f[3:5, 7:9] = hexc("#101010"); f[6, 4:6] = hexc("#e8a0a0")
    return P


def _parrot(rng):
    P = {k: _part(rng, v, {"*": "#e02a1a"}, 0.08) for k, v in RIGS["parrot"][0].items()}
    for w in ("wingR", "wingL"):
        for fc in P[w].values():
            fc[fc.shape[0] // 2:] = hexc("#2a5ae0")
    f = P["head"]["front"]
    f[2:4, 0:2] = f[2:4, 4:6] = hexc("#101010"); f[4:6, 2:4] = hexc("#e8c040")
    return P


def _bat(rng):
    return {k: _part(rng, v, {"*": "#3a2e26"}, 0.1) for k, v in RIGS["bat"][0].items()}


def _phantom(rng):
    P = {k: _part(rng, v, {"*": "#3a4a7a"}, 0.1) for k, v in RIGS["phantom"][0].items()}
    f = P["head"]["front"]
    f[2:4, 2:5] = f[2:4, 9:12] = hexc("#7aff5a")
    return P


def _shulker(rng):
    P = {k: _part(rng, v, {"*": "#a77ba7"}, 0.06) for k, v in RIGS["shulker"][0].items()}
    P["head"] = _part(rng, (6, 6, 6), {"*": "#e8e0a0"}, 0.04)
    f = P["head"]["front"]
    f[4:6, 2:4] = f[4:6, 8:10] = hexc("#1a1a1a")
    return P


def _guardian(rng):
    P = {k: _part(rng, v, {"*": "#5aa89a"}, 0.12) for k, v in RIGS["guardian"][0].items()}
    for k in P:
        if k.startswith("sp"):
            P[k] = _part(rng, (2, 2, 4), {"*": "#e8d8b0"}, 0.04)
    P["eye"] = _part(rng, (4, 1, 4), {"*": "#f0f0f0"}, 0.02)
    P["eye"]["front"][2:6, 2:6] = hexc("#c04a1a")
    P["tail"] = _part(rng, (4, 10, 4), {"*": "#e0a040"}, 0.1)
    return P


def _wither(rng):
    B = "#262626"
    P = {k: _part(rng, v, {"*": B}, 0.12) for k, v in RIGS["wither"][0].items()}
    for h in ("head", "headR", "headL"):
        f = P[h]["front"]
        n = f.shape[0]
        f[n // 3:n // 3 + 2, 1:n // 2 - 1] = hexc("#e8e8e8"); f[n // 3:n // 3 + 2, n // 2 + 1:n - 1] = hexc("#e8e8e8")
        f[2 * n // 3:2 * n // 3 + 1, 2:n - 2] = hexc("#bcbcbc")
    for fc in P["ribs"].values():
        for y in range(1, fc.shape[0], 4):
            fc[y] = hexc("#5a5a5a")
    return P


def _vigia(rng):
    """The Watcher: a lonely survivor in a long grey hooded coat, pale blue eyes."""
    P = _biped(rng, "#d8b090", "#4a4f58", "#33363d", eyes="#9ad8ff", var=0.07)
    h = P["head"]
    for side in ("left", "right", "back", "top"):
        h[side][:] = _noise(rng, "#3a3e46", 0.08, h[side].shape[:2])
    f = h["front"]
    f[0:4] = _noise(rng, "#3a3e46", 0.08, (4, 16)); f[:, 0:2] = hexc("#3a3e46"); f[:, 14:16] = hexc("#3a3e46")
    f[10:16, 3:13] = _noise(rng, "#8a8a8a", 0.15, (6, 10))                       # grey beard
    f[11, 5:11] = hexc("#2a2a2a")
    for a in ("armR", "armL"):
        for fc in ("front", "back", "left", "right"):
            P[a][fc][18:24] = _noise(rng, "#d8b090", 0.04, (6, P[a][fc].shape[1]))
    P["body"]["front"][:, 7:9] = hexc("#2a2d33")
    return P
