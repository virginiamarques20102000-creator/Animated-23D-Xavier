"""Join the parts of a long block-world video into ONE film with a movie-trailer finish.
    python tools/film.py <out.mp4> <slug1> <slug2> ... [--title "30 DIAS|NO MINECRAFT" --title-part 0 --title-at 26.3]
                         [--title-len 4.6] [--music-db -12] [--skip-audio] [--only-part N]

For each part (videos/<slug>/frames/####.jpg|png, hud.json, audio/voice.wav, audio/cues.json, music/score2.wav):
  1. audio: tools/mix.py with the part's score (music/score2.wav, made by tools/make_score2.py)  -> audio/mix.m4a
  2. picture: game HUD drawn inside the letterbox, cinematic day titles (the HUD's pixel titles are replaced),
     the film title over the cold open, then a colour grade, vignette and 2:1 letterbox bars    -> out/film_part.mp4
Then every part is joined with short cross-dissolves, and an end card closes the film."""
import argparse, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
sys.path.insert(0, STUDIO); sys.path.insert(0, HERE)
from rbx import FPS  # noqa: E402
import hud  # noqa: E402

W, H = 1920, 1080
BAR = int(os.environ.get("RBX_BAR", "60"))   # letterbox bars (2:1 picture); RBX_BAR=0 = full 16:9
FONT_HEAVY = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_LIGHT = "/usr/share/fonts/opentype/inter/InterDisplay-Light.otf"
GRADE = ("eq=contrast=1.07:saturation=1.10:gamma=0.97,"
         "colorbalance=rs=-0.04:gs=-0.01:bs=0.05:rh=0.05:gh=0.02:bh=-0.04,"
         "vignette=angle=PI/5:mode=forward")


def find_font(name):
    for root, _, files in os.walk("/usr/share/fonts"):
        if name in files:
            return os.path.join(root, name)
    return None


def font(path_name, size):
    p = path_name if os.path.exists(path_name) else find_font(os.path.basename(path_name))
    return ImageFont.truetype(p or find_font("DejaVuSans-Bold.ttf"), size)


def spaced(draw_txt, f, track):
    """Width of letter-spaced text."""
    return sum(f.getlength(c) for c in draw_txt) + track * (len(draw_txt) - 1)


def text_layer(lines):
    """lines: [(text, font, track, rgb, y_centre)] -> RGBA layer with a soft glow."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for txt, f, track, col, yc in lines:
        x = W / 2 - spaced(txt, f, track) / 2
        asc, desc = f.getmetrics()
        y = yc - (asc + desc) / 2
        for c in txt:
            d.text((x, y), c, font=f, fill=col + (255,))
            x += f.getlength(c) + track
    glow = lay.filter(ImageFilter.GaussianBlur(14))
    ga = np.array(glow); ga[..., 3] = (ga[..., 3] * 0.55).astype(np.uint8)
    out = Image.alpha_composite(Image.fromarray(ga), lay)
    return out


_CACHE = {}


def day_card(txt):
    if txt not in _CACHE:
        f = font(FONT_LIGHT, 118)
        lay = text_layer([(txt.upper(), f, 34, (245, 238, 220), H * 0.45)])
        d = ImageDraw.Draw(lay)
        tw = spaced(txt.upper(), f, 34)
        y = int(H * 0.45 + 92)
        d.rectangle([W / 2 - tw / 2, y, W / 2 + tw / 2, y + 3], fill=(245, 238, 220, 200))
        _CACHE[txt] = lay
    return _CACHE[txt]


def main_title(top, bottom):
    key = ("T", top, bottom)
    if key not in _CACHE:
        _CACHE[key] = text_layer([(top, font(FONT_HEAVY, 200), 18, (255, 246, 228), H * 0.44),
                                  (bottom, font(FONT_LIGHT, 64), 40, (235, 225, 205), H * 0.44 + 150)])
    return _CACHE[key]


def fade_amount(t, t0, t1, fin=0.6, fout=0.7):
    return max(0.0, min(1.0, (t - t0) / fin, (t1 - t) / fout))


def put(im, lay, a, scale=1.0):
    if a <= 0:
        return im
    if abs(scale - 1) > 1e-3:
        w, h = int(W * scale), int(H * scale)
        lay = lay.resize((w, h), Image.BICUBIC).crop(((w - W) // 2, (h - H) // 2, (w - W) // 2 + W, (h - H) // 2 + H))
    if a < 1:
        arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
    im.alpha_composite(lay)
    return im


def darken(im, a, k=0.45):
    if a <= 0:
        return im
    ov = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * k * a)))
    im.alpha_composite(ov)
    return im


def frame_files(vdir):
    fdir = os.path.join(vdir, "frames")
    fs = sorted((f for f in os.listdir(fdir) if f.split(".")[0].isdigit() and os.path.getsize(os.path.join(fdir, f)) > 1024),
                key=lambda f: int(f.split(".")[0]))
    return [os.path.join(fdir, f) for f in fs]


def part_audio(slug, music_db):
    vdir = os.path.join(STUDIO, "videos", slug)
    adir = os.path.join(vdir, "audio")
    src = os.path.join(vdir, "music", "score2.wav")
    if not os.path.exists(src):
        k = int(slug.rsplit("p", 1)[-1]) if slug.rsplit("p", 1)[-1].isdigit() else 7
        subprocess.run([sys.executable, os.path.join(HERE, "make_score2.py"), src, os.path.join(vdir, "score.json"), str(k)], check=True)
    for f in os.listdir(adir):
        if f.startswith("music."):
            os.remove(os.path.join(adir, f))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "2", "-ar", "44100", os.path.join(adir, "music.wav")], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "mix.py"), "--video", slug, "--music-db", str(music_db),
                    "--sfx-db", "-12"], check=True)
    return os.path.join(adir, "mix.m4a")


def part_video(slug, title=None):
    """title: (t0, t1, top, bottom) of the film title in this part."""
    vdir = os.path.join(STUDIO, "videos", slug)
    segs = json.load(open(os.path.join(vdir, "hud.json")))
    titles = [s for s in segs if "title" in s]
    huds = [s for s in segs if "title" not in s]
    files = frame_files(vdir)
    mix = os.path.join(vdir, "audio", "mix.m4a")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mix],
                               capture_output=True, text=True).stdout)
    out = os.path.join(vdir, "out", "film_part.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    vf = GRADE + (f",drawbox=x=0:y=0:w=iw:h={BAR}:color=black:t=fill,drawbox=x=0:y=ih-{BAR}:w=iw:h={BAR}:color=black:t=fill" if BAR else "")
    step = int(os.environ.get("RBX_STEP", "1"))
    if step > 1:      # every Nth frame was rendered: pick the nearest one to each output time, write at FPS/step
        have = {int(os.path.basename(f).split(".")[0]): f for f in files}
        n_out = int(dur * FPS / step) + 1
        picked = []
        for k in range(n_out):
            fi = k * step + 1
            for d in (0, 1, -1, 2, -2, 3, -3):
                if fi + d in have:
                    picked.append((fi, have[fi + d])); break
        files_t = picked
    else:
        files_t = [(int(os.path.basename(f).split(".")[0]), f) for f in files]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS / step), "-i", "-", "-i", mix, "-vf", vf, "-c:v", "libx264", "-preset", os.environ.get("RBX_PRESET", "medium"),
                           "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", out],
                          stdin=subprocess.PIPE)
    last = None
    for fi, f in files_t:
        t = (fi - 1) / float(FPS)
        im = Image.open(f).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        act = [s for s in huds if s["t0"] <= t < s["t1"]]
        if act:                                         # the game HUD sits inside the letterbox
            band = im.crop((0, BAR, W, H - BAR))
            for seg in act:
                band = hud.draw(band, dict(seg, cross=False), t, fi)   # no first-person crosshair
            im.paste(band, (0, BAR))
        im = im.convert("RGBA")
        for s in titles:
            if s["t0"] - 0.1 <= t < s["t1"] + 0.6:
                a = fade_amount(t, s["t0"] - 0.1, s["t1"] + 0.6)
                im = darken(im, a, 0.35)
                im = put(im, day_card(s["title"]), a, 1.0 + 0.03 * (t - s["t0"]) / max(0.5, s["t1"] - s["t0"]))
        if title and title[0] <= t < title[1]:
            a = fade_amount(t, title[0], title[1], 0.25, 0.9)
            im = darken(im, a, 0.55)
            im = put(im, main_title(title[2], title[3]), a, 1.0 + 0.05 * (t - title[0]) / (title[1] - title[0]))
        last = im.convert("RGB")
        ff.stdin.write(last.tobytes())
    # hold the last frame if the audio is a little longer
    n_need = int(round(dur * FPS / step)) - len(files_t)
    for _ in range(max(0, n_need)):
        ff.stdin.write(last.tobytes())
    ff.stdin.close(); ff.wait()
    print(f"film: {slug} -> {out} ({len(files)} frames, {dur:.1f}s)", flush=True)
    return out, dur


def _to60_chunk(job):
    src, fps, t0, n, dst = job
    if os.path.exists(dst):
        return dst
    tmp = dst + ".tmp.mp4"
    subprocess.run(["nice", "-n", "5", "ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.4f}", "-i", src, "-t", f"{n / FPS:.4f}", "-an",
                    "-vf", (f"scale={os.environ.get('RBX_TO60_SCALE')},") * bool(os.environ.get("RBX_TO60_SCALE")) + f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=obmc:me_mode=bilat:me=epzs:search_param=8:vsbmc=0"
                    ":scd=fdiff:scd_threshold=8" + (",scale=1920:1080:flags=lanczos" if os.environ.get("RBX_TO60_SCALE") else ""),
                    "-c:v", "libx264", "-preset", os.environ.get("RBX_PRESET", "medium"), "-crf", "16", "-pix_fmt", "yuv420p", "-threads", "1", tmp], check=True)
    os.replace(tmp, dst)
    return dst


def to60(src, fps=60, chunk=480):
    """Motion-interpolated copy (24 -> 60 fps): new in-between frames, cuts are left alone. Done in 20 s chunks
    in parallel (minterpolate is single threaded); every chunk and the result are written atomically, so a
    container restart resumes where it stopped."""
    out = src.replace(".mp4", f"_{fps}.mp4")
    if os.path.exists(out):
        return out
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_packets", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip())
    cdir = src.replace(".mp4", f"_{fps}_chunks")
    os.makedirs(cdir, exist_ok=True)
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                        "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split("/")
    sfps = float(r[0]) / float(r[1] if len(r) > 1 else 1)
    jobs = [(src, fps, a / sfps, min(chunk, n - a) * FPS / sfps, os.path.join(cdir, f"{a // chunk:04d}.mp4")) for a in range(0, n, chunk)]
    from multiprocessing import Pool
    with Pool(int(os.environ.get("RBX_TO60_JOBS", os.cpu_count() or 4))) as pool:
        files = pool.map(_to60_chunk, jobs, chunksize=1)
    lst = os.path.join(cdir, "list.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    tmp = out.replace(".mp4", ".tmp.mp4")
    has_audio = "audio" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", src],
                                         capture_output=True, text=True).stdout
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst]
    cmd += (["-i", src, "-map", "0:v", "-map", "1:a", "-c:a", "copy"] if has_audio else [])
    subprocess.run(cmd + ["-c:v", "copy", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out)
    print(f"film: {out}", flush=True)
    return out


def teaser_video(path):
    """The opening montage (tools/teaser.py clips): hard cuts, one slide wipe (before -> after), a white
    flash at the end; trailer drums on every cut, braams at the start and the flash, whooshes."""
    tdir = os.path.join(STUDIO, "videos", "mc30_p0")
    clips = json.load(open(os.path.join(tdir, "clips.json")))
    frames = []                                     # (clip index, file)
    for c in clips:
        d = os.path.join(tdir, "clips", f"c{c['clip']:02d}")
        fs = [os.path.join(d, f) for f in sorted(os.listdir(d))]
        if c["transition"] == "flash":                 # last clip in slow motion (0.75x) to land the last line
            fs = [fs[int(j * 0.75)] for j in range(int(len(fs) / 0.75))]
        frames.append(fs)
    import make_score2 as M
    import soundfile as sf
    SLIDE = 8
    # timeline of frames, with the slide transitions overlapping
    seq, cut_frames, n = [], [], 0
    for i, c in enumerate(clips):
        fs = frames[i]
        start = len(seq)
        if i > 0 and clips[i - 1]["transition"] == "slide":
            start -= SLIDE
            for j in range(SLIDE):                  # overlap: next clip slides in from the right
                seq[start + j] = ("slide", seq[start + j][1], fs[j], (j + 1) / (SLIDE + 1))
            seq += [("one", f) for f in fs[SLIDE:]]
        else:
            seq += [("one", f) for f in fs]
        cut_frames.append(start)
    total = len(seq)
    secs = total / FPS
    # sound
    sr = M.SR
    a = np.zeros(int((secs + 1.0) * sr))
    M.add(a, 0, M.braam(0.45, 4.0))
    for k, root in ((0, 45), (1, 41), (2, 40), (3, 45)):
        M.add(a, int(k * secs / 4 * sr), M.strings(M.hz(root - 12), secs / 4 + 0.4, amp=0.10, att=0.4, bright=420))
    for i, f0 in enumerate(cut_frames):
        t = f0 / FPS
        M.add(a, int(t * sr), M.taiko(0.55, 56))
        M.add(a, int((t + 0.42) * sr), M.taiko(0.3, 80))
    fl = (total - 7) / FPS
    M.add(a, int((fl - 1.6) * sr), M.riser(1.6, 0.16))
    M.add(a, int(fl * sr), M.braam(0.5, 1.2))
    a = M.reverb(a, 2.2) * 0.35 + a
    wh, wsr = sf.read(os.path.join(STUDIO, "sfx", "whoosh.wav"))
    if wh.ndim > 1:
        wh = wh.mean(1)
    if wsr != sr:
        wh = np.interp(np.arange(0, len(wh), wsr / sr), np.arange(len(wh)), wh)
    for f0 in cut_frames[1:]:
        M.add(a, int(max(0, f0 / FPS - 0.25) * sr), wh * 0.35)
    a = a[:int(secs * sr)]
    a = np.tanh(a * 1.4) / 1.4
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.85
    # narration (videos/mc30_p0/audio/lineN.wav, one line per clip, starting just after its cut)
    voice = np.zeros_like(a)
    vend = 0.0
    for i, f0 in enumerate(cut_frames):
        lp = os.path.join(tdir, "audio", f"line{i}.wav")
        if not os.path.exists(lp):
            continue
        v, vsr = sf.read(lp)
        if v.ndim > 1:
            v = v.mean(1)
        if vsr != sr:
            v = np.interp(np.arange(0, len(v), vsr / sr), np.arange(len(v)), v)
        st = max(f0 / FPS + 0.2, vend + 0.15)          # never over the previous line
        M.add(voice, int(st * sr), v / (np.max(np.abs(v)) + 1e-9) * 0.9)
        vend = st + len(v) / sr
    if np.any(voice):
        env = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.25 * sr)) / int(0.25 * sr), "same")
        a = a * (1 - 0.55 * np.minimum(1, env * 3)) + voice
        a = a / max(1.0, np.max(np.abs(a)) / 0.95)
    a[-int(0.3 * sr):] *= np.linspace(1, 0.6, int(0.3 * sr))
    wav = path + ".wav"
    sf.write(wav, np.stack([a, a], 1), sr)
    vf = GRADE + (f",drawbox=x=0:y=0:w=iw:h={BAR}:color=black:t=fill,drawbox=x=0:y=ih-{BAR}:w=iw:h={BAR}:color=black:t=fill" if BAR else "")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-vf", vf, "-c:v", "libx264", "-preset", "medium",
                           "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                           "-t", f"{secs:.3f}", path], stdin=subprocess.PIPE)

    def img(f):
        im = Image.open(f).convert("RGB")
        return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
    for i, item in enumerate(seq):
        if item[0] == "one":
            im = img(item[1])
        else:
            _, fa, fb, k = item
            A, Bm = img(fa), img(fb)
            e = k * k * (3 - 2 * k)
            x = int(W * (1 - e))
            im = A.copy(); im.paste(Bm.crop((0, 0, W - x, H)), (x, 0))
        # punch-in zoom on the first frames after each cut (the reference's snappy starts)
        for f0 in cut_frames:
            if 0 <= i - f0 < 5:
                z = 1.0 + 0.04 * (1 - (i - f0) / 5)
                w2, h2 = int(W * z), int(H * z)
                im = im.resize((w2, h2), Image.BICUBIC).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
        if i >= total - 7:                           # white flash out
            k = (i - (total - 7)) / 6
            im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), min(1.0, k))
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    os.remove(wav)
    print(f"film: teaser {path} {secs:.1f}s", flush=True)
    return path, secs


def end_card(path, top, bottom, secs=6.0):
    lay = main_title(top, bottom)
    n = int(secs * FPS)
    sys.path.insert(0, HERE)
    import make_score2 as M
    sr = M.SR
    a = np.zeros(int((secs + 0.5) * sr))
    for k, nn in enumerate((48, 55, 60, 64, 67, 72)):
        M.add(a, int(k * 0.09 * sr), M.piano(M.hz(nn), 3.5, 0.5))
    a = M.reverb(a, 3.0) * 0.9 + a * 0.6
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.5
    a[-int(1.5 * sr):] *= np.linspace(1, 0, int(1.5 * sr))
    wav = path + ".wav"
    import soundfile as sf
    sf.write(wav, np.stack([a, a], 1), sr)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", os.environ.get("RBX_PRESET", "medium"), "-crf", "16",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{secs:.3f}", path],
                          stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        im = put(im, lay, fade_amount(t, 0.3, secs - 0.2, 1.2, 1.6), 1.0 + 0.04 * t / secs)
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    os.remove(wav)
    return path, secs


def join(parts, out, xf=0.6, vbit=None):
    """Cross-dissolve every part into the next (picture and sound)."""
    inputs, fc = [], []
    for p, _ in parts:
        inputs += ["-i", p]
    vprev, aprev, off = "0:v", "0:a", 0.0
    for i in range(1, len(parts)):
        off += parts[i - 1][1] - xf
        fc.append(f"[{vprev}][{i}:v]xfade=transition=fade:duration={xf}:offset={off:.3f}[v{i}]")
        fc.append(f"[{aprev}][{i}:a]acrossfade=d={xf}[a{i}]")
        vprev, aprev = f"v{i}", f"a{i}"
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs +
                   ["-filter_complex", ";".join(fc), "-map", f"[{vprev}]", "-map", f"[{aprev}]",
                    "-c:v", "libx264", "-preset", "medium"] + (["-b:v", vbit, "-maxrate", vbit, "-bufsize", "8M"] if vbit else
                    ["-crf", "19", "-maxrate", "12M", "-bufsize", "24M"]) + ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(f"film: {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("slugs", nargs="+")
    ap.add_argument("--title", default="30 DIAS|NO MINECRAFT")
    ap.add_argument("--title-part", type=int, default=0); ap.add_argument("--title-at", type=float, default=26.3)
    ap.add_argument("--title-len", type=float, default=4.6)
    ap.add_argument("--music-db", type=float, default=-12)
    ap.add_argument("--skip-audio", action="store_true"); ap.add_argument("--only-part", type=int, default=None)
    ap.add_argument("--reuse", action="store_true", help="reuse out/film_part.mp4 when it exists")
    ap.add_argument("--no-teaser", action="store_true")
    ap.add_argument("--vbit", default=None, help="final video bitrate, e.g. 2900k, to fit a size limit")
    ap.add_argument("--fps", type=int, default=0, help="e.g. 60: motion-interpolate every part before joining")
    o = ap.parse_args()
    top, bottom = o.title.split("|")
    parts = []
    for k, slug in enumerate(o.slugs):
        if o.only_part is not None and k != o.only_part:
            continue
        vdir = os.path.join(STUDIO, "videos", slug)
        fp = os.path.join(vdir, "out", "film_part.mp4")
        if o.reuse and os.path.exists(fp):
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fp],
                                     capture_output=True, text=True).stdout)
            parts.append((fp, d)); continue
        if not o.skip_audio:
            part_audio(slug, o.music_db)
        ttl = (o.title_at, o.title_at + o.title_len, top, bottom) if k == o.title_part else None
        parts.append(part_video(slug, ttl))
    tz = os.path.join(STUDIO, "videos", "mc30_p0", "clips.json")
    if o.only_part is None and not o.no_teaser and os.path.exists(tz):
        tp = os.path.join(STUDIO, "videos", "mc30_p0", "out", "teaser.mp4")
        os.makedirs(os.path.dirname(tp), exist_ok=True)
        if o.reuse and os.path.exists(tp.replace(".mp4", f"_{o.fps}.mp4" if o.fps else ".mp4")):
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", tp],
                                     capture_output=True, text=True).stdout)
            parts.insert(0, (tp, d))
        else:
            parts.insert(0, teaser_video(tp))
    if o.fps:
        res = []
        for p, d in parts:
            q = p.replace(".mp4", f"_{o.fps}.mp4")
            if not (o.reuse and os.path.exists(q)):
                q = to60(p, o.fps)
            res.append((q, d))
        parts = res
    if o.only_part is None:
        ec = end_card(os.path.join(STUDIO, "videos", o.slugs[-1], "out", "end_card.mp4"), top, bottom)
        if o.fps:
            ec = (to60(ec[0], o.fps), ec[1])
        parts.append(ec)
        join(parts, o.out, vbit=o.vbit)
