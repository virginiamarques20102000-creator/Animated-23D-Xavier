"""YouTube thumbnail for "30 dias no Minecraft": day 1 (hero by his dirt hut) | day 30 (the lit castle),
diagonal split, punchy colour, big outlined labels.   python3 tools/thumb_mc30.py out.png"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

STUDIO = __file__.rsplit("/tools/", 1)[0]
W, H = 1920, 1080
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"


def frame(part, n):
    return Image.open(f"{STUDIO}/videos/mc30_p{part}/frames/{n:04d}.jpg").convert("RGB")


def punch(im, sat=1.45, con=1.18, bri=1.08):
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    return ImageEnhance.Brightness(im).enhance(bri)


def fit(im, w, h, cx=0.5, cy=0.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))


def place(im, zoom, src, dst):
    """Scale im by zoom (relative to filling the frame) and move its point src (fractions) to dst (fractions);
    uncovered areas get a blurred fill."""
    base = fit(im, W, H, zoom=1.3).filter(ImageFilter.GaussianBlur(30))
    s = max(W / im.width, H / im.height) * zoom
    big = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int(dst[0] * W - src[0] * big.width); y = int(dst[1] * H - src[1] * big.height)
    base.paste(big, (x, y))
    return base


def label(img, text, xy, size, fill, anchor="la", rot=0):
    f = ImageFont.truetype(FONT, size)
    pad = size // 2
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = d0.textbbox((0, 0), text, font=f, stroke_width=size // 9)
    L = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    o = (pad - l, pad - t)
    # drop shadow
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((o[0] + size // 14, o[1] + size // 10), text, font=f, fill=(0, 0, 0, 200),
                            stroke_width=size // 9, stroke_fill=(0, 0, 0, 200))
    L = Image.alpha_composite(L, sh.filter(ImageFilter.GaussianBlur(size // 30)))
    d = ImageDraw.Draw(L)
    d.text(o, text, font=f, fill=fill, stroke_width=size // 9, stroke_fill=(0, 0, 0))
    if rot:
        L = L.rotate(rot, resample=Image.BICUBIC, expand=True)
    x, y = xy
    if anchor == "ra":
        x -= L.width
    if anchor == "ma":
        x -= L.width // 2
    img.alpha_composite(L, (int(x), int(y)))


def main(out):
    left = punch(place(frame(1, 3010), 1.5, (0.46, 0.33), (0.24, 0.50)), sat=1.5, bri=1.12)
    right = punch(place(frame(7, 1423), 1.0, (0.5, 0.45), (0.74, 0.45)), sat=1.6, con=1.25, bri=1.25)
    # warm glow on the castle side, cool on day 1, like the trend thumbnails
    glow = Image.new("RGB", (W, H), (255, 150, 40))
    right = Image.blend(right, glow, 0.08)
    # diagonal split: top at 52 %, bottom at 44 %
    m = Image.new("L", (W, H), 0)
    xt, xb = int(W * 0.53), int(W * 0.45)
    ImageDraw.Draw(m).polygon([(xt, 0), (W, 0), (W, H), (xb, H)], fill=255)
    img = Image.composite(right, left, m).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.line([(xt, -10), (xb, H + 10)], fill=(0, 0, 0), width=26)
    d.line([(xt, -10), (xb, H + 10)], fill=(255, 255, 255), width=14)
    # vignette
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([-W * 0.25, -H * 0.3, W * 1.25, H * 1.3], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(img, Image.new("RGBA", (W, H), (0, 0, 0, 255)), Image.eval(v, lambda p: 110 + p * 145 // 255))
    label(img, "DIA 1", (60, 40), 210, (255, 255, 255), rot=4)
    label(img, "DIA 30", (W - 50, 40), 210, (255, 214, 0), anchor="ra", rot=-4)
    # arrow from left to right across the split
    a = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    da = ImageDraw.Draw(a)
    pts = [(760, 860), (960, 860), (960, 800), (1110, 900), (960, 1000), (960, 940), (760, 940)]
    da.polygon(pts, fill=(0, 0, 0, 255))
    a = a.filter(ImageFilter.MaxFilter(17))
    ImageDraw.Draw(a).polygon(pts, fill=(255, 40, 40, 255))
    img.alpha_composite(a)
    img.convert("RGB").save(out, quality=95)
    small = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
    small.save(out.rsplit(".", 1)[0] + "_1280.jpg", quality=92)


main(sys.argv[1])
