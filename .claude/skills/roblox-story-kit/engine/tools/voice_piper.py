"""Narration with Piper (free, MIT; Brazilian voices faber/jeff/cadu/edresson), offline on the CPU.
    python tools/voice_piper.py <slug> [voice e.g. pt_BR-jeff-medium] [length_scale]
writes videos/<slug>/audio/raw.wav. Voices are downloaded once into ~/.cache/piper from HF rhasspy/piper-voices."""
import os, sys, urllib.request, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

CACHE = os.path.join(os.path.expanduser("~"), ".cache", "piper")


def model(voice):
    os.makedirs(CACHE, exist_ok=True)
    lang, name, q = voice.split("-")
    base = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{lang.split('_')[0]}/{lang}/{name}/{q}/"
    for e in (".onnx", ".onnx.json"):
        p = os.path.join(CACHE, voice + e)
        if not os.path.exists(p):
            urllib.request.urlretrieve(base + voice + e, p + ".part"); os.replace(p + ".part", p)
    return os.path.join(CACHE, voice + ".onnx")


def say(text, voice, out, length=1.0):
    from piper import PiperVoice, SynthesisConfig
    v = PiperVoice.load(model(voice))
    with wave.open(out, "wb") as w:
        v.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=length))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    voice = sys.argv[2] if len(sys.argv) > 2 else "pt_BR-jeff-medium"
    length = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    vdir = os.path.join(kit.STUDIO, "videos", slug)
    lines = [l.strip() for l in open(os.path.join(vdir, "script.txt"), encoding="utf-8")
             if l.strip() and not l.lstrip().startswith("#")]
    os.makedirs(os.path.join(vdir, "audio"), exist_ok=True)
    out = os.path.join(vdir, "audio", "raw.wav")
    say(" ".join(lines), voice, out, length)
    print(out, voice, length)


if __name__ == "__main__":
    main()
