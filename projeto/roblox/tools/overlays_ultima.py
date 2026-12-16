"""Title overlays for "A Ultima Mulher" (rule cards, channel tag, end card) burned on the finished video.
    python tools/overlays_ultima.py <slug>
reads  videos/<slug>/out/final.mp4, audio/words.json
writes videos/<slug>/out/final_tiktok.mp4 (+ final_tiktok_phone.mp4)
Cards appear on the word that says them (e.g. "Regra numero um")."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
W, H = 1080, 1920


def f(sz):
    return ImageFont.truetype(FONT, sz)


def card(path, lines, y, sizes, colors, band=None, glow=(200, 0, 0)):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    yy = y
    boxes = []
    for txt, sz, col in zip(lines, sizes, colors):
        ft = f(sz)
        bb = d.textbbox((0, 0), txt, font=ft)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        boxes.append((txt, ft, col, (W - tw) / 2 - bb[0], yy - bb[1], tw, th))
        yy += th + int(sz * 0.28)
    if band:
        top = boxes[0][4] + 0 - 30; bot = yy + 10
        d.rectangle([0, y - 34, W, bot], fill=band)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for txt, ft, col, x, ty, tw, th in boxes:
        gd.text((x, ty), txt, font=ft, fill=glow + (255,))
    g = g.filter(ImageFilter.GaussianBlur(18))
    im = Image.alpha_composite(g, im)
    d = ImageDraw.Draw(im)
    for txt, ft, col, x, ty, tw, th in boxes:
        d.text((x, ty), txt, font=ft, fill=col, stroke_width=10, stroke_fill=(0, 0, 0, 255))
    im.save(path)


def main(slug, src="final.mp4", dst="final_tiktok.mp4"):
    vdir = os.path.join(ROOT, "videos", slug)
    odir = os.path.join(vdir, "overlays"); os.makedirs(odir, exist_ok=True)
    words = json.load(open(os.path.join(vdir, "audio", "words.json"), encoding="utf-8"))
    st = lambda i: words[i]["start"]
    RED = (235, 30, 40, 255); WHITE = (255, 255, 255, 255)
    card(os.path.join(odir, "tag.png"), ["A ÚLTIMA MULHER"], 250, [54], [(255, 255, 255, 215)], glow=(120, 0, 0))
    for n, txt in ((1, "Nº 1"), (2, "Nº 2"), (3, "Nº 3")):
        card(os.path.join(odir, f"regra{n}.png"), ["REGRA", txt], 420, [96, 190], [WHITE, RED])
    card(os.path.join(odir, "regra4.png"), ["REGRA", "Nº 4 ?"], 420, [96, 190], [WHITE, RED])
    card(os.path.join(odir, "segue.png"), ["SEGUE PRA", "PARTE 2"], 470, [110, 150], [WHITE, RED])
    end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                os.path.join(vdir, "out", src)], capture_output=True, text=True).stdout)
    # (png, t0, t1) word indices: 51 "Regra" (1), 108 (2), 118 (3), 162 "Quer" (4), 168 "Me segue"
    items = [("tag.png", 0.0, 4.6),
             ("regra1.png", st(51), st(61)), ("regra2.png", st(108), st(118)), ("regra3.png", st(118), st(126)),
             ("regra4.png", st(162), st(168)), ("segue.png", st(168), end)]
    inputs = ["-i", os.path.join(vdir, "out", src)]
    for p, _, _ in items:
        inputs += ["-loop", "1", "-framerate", "30", "-t", f"{end:.3f}", "-i", os.path.join(odir, p)]
    fl = []
    cur = "0:v"
    for k, (p, a, b) in enumerate(items):
        nxt = f"v{k}"
        # quick punch-in: the card fades in over 0.12 s
        fl.append(f"[{k + 1}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.12:alpha=1[o{k}]")
        fl.append(f"[{cur}][o{k}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[{nxt}]")
        cur = nxt
    fl.append(f"[{cur}]fade=t=out:st={end - 0.8:.3f}:d=0.8[vout]")
    out = os.path.join(vdir, "out", dst)
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fl), "-map", "[vout]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", out], check=True)
    print("done:", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
