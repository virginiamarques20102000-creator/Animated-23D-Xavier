"""Narration with Kokoro (free, Apache 2.0, commercial use OK), offline on the CPU.
    python tools/voice_kokoro.py <slug> [voice] [speed] [lang]
reads  videos/<slug>/script.txt (lines starting with # are notes)
writes videos/<slug>/audio/raw.wav  -> then run tools/voice_run.py as usual.
voice  default from config.json "kokoro_voice" (bm_george = British male storyteller); others: am_michael,
       am_adam, bm_lewis, bm_daniel, bf_emma, af_heart ... Portuguese: pm_santa / pm_alex / pf_dora with lang pt-br.
The model (325 MB) and each voice are downloaded once into ~/.cache/kokoro.
Needs: pip install kokoro-onnx soundfile"""
import os, sys, urllib.request
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

HF = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/"
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")


def fetch(rel, dst):
    if not os.path.exists(dst):
        print("downloading", rel, "...", flush=True)
        urllib.request.urlretrieve(HF + rel, dst + ".part"); os.replace(dst + ".part", dst)
    return dst


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    c = kit.cfg()
    slug = sys.argv[1]
    voice = sys.argv[2] if len(sys.argv) > 2 else c["kokoro_voice"]
    speed = float(sys.argv[3]) if len(sys.argv) > 3 else float(c["kokoro_speed"])
    lang = sys.argv[4] if len(sys.argv) > 4 else {"a": "en-us", "b": "en-gb", "p": "pt-br", "e": "es",
                                                   "f": "fr-fr", "i": "it", "j": "ja", "z": "cmn", "h": "hi"}[voice[0]]
    os.makedirs(CACHE, exist_ok=True)
    model = fetch("onnx/model.onnx", os.path.join(CACHE, "model.onnx"))
    vb = fetch(f"voices/{voice}.bin", os.path.join(CACHE, voice + ".bin"))
    vp = os.path.join(CACHE, f"voices_{voice}.npz")
    if not os.path.exists(vp):  # kokoro-onnx reads an npz of float32 (510, 1, 256) style vectors
        np.savez(vp, **{voice: np.fromfile(vb, dtype=np.float32).reshape(-1, 1, 256)})
    from kokoro_onnx import Kokoro
    import soundfile as sf
    vdir = os.path.join(kit.STUDIO, "videos", slug)
    lines = [l.strip() for l in open(os.path.join(vdir, "script.txt"), encoding="utf-8")
             if l.strip() and not l.lstrip().startswith("#")]
    text = " ".join(lines)
    # videos/<slug>/pron.json {"Creeper": "Críper"}: how to SAY a word (captions keep the script's spelling).
    pp = os.path.join(vdir, "pron.json")
    if os.path.exists(pp):
        import json, re
        for a, b in json.load(open(pp, encoding="utf-8")).items():
            text = re.sub(r"(?<!\w)" + re.escape(a) + r"(?!\w)", b, text)
    k = Kokoro(model, vp)
    os.makedirs(os.path.join(vdir, "audio"), exist_ok=True)
    out = os.path.join(vdir, "audio", "raw.wav")
    audio, sr = k.create(text, voice=voice, speed=speed, lang=lang)
    sf.write(out, audio, sr)
    print(f"{out}  {voice} x{speed} {lang}  {len(audio) / sr:.2f}s, {len(text.split())} words")


if __name__ == "__main__":
    main()
