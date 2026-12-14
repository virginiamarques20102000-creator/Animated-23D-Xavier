"""lines.txt + voices_el.txt -> audio/raw.wav with ElevenLabs v3 (audio tags in [..] steer emotion; they are
stripped for script.txt). PAUSE|secs = silence. Cached per line in audio/el/NN.mp3 (delete one to redo it)."""
import json, os, re, subprocess, sys, time, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__)))
TEMPO = {"H": 1.14}
V = dict(l.split() for l in open("voices_el.txt") if l.strip())
os.makedirs("audio/el", exist_ok=True)
lst, script = [], []
for i, line in enumerate(l.rstrip("\n") for l in open("lines.txt") if l.strip()):
    who, text = line.split("|", 1)
    n = f"audio/el/{i + 1:02d}"
    if who == "PAUSE":
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                        "-t", text, n + ".wav"], check=True)
    else:
        script.append(re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", text)).strip())
        if not os.path.getsize(n + ".mp3") if os.path.exists(n + ".mp3") else True:
            body = json.dumps({"text": text, "model_id": "eleven_v3", "language_code": "pt",
                               "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
            for k in range(4):
                try:
                    rq = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V[who]}"
                                                "?output_format=mp3_44100_128", body,
                                                {"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
                    open(n + ".mp3", "wb").write(urllib.request.urlopen(rq, timeout=90).read())
                    break
                except Exception as e:
                    print("retry", n, e); time.sleep(3)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", n + ".mp3", "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                        "silenceremove=stop_periods=-1:stop_duration=0.22:stop_threshold=-40dB:stop_silence=0.16,"
                        f"atempo={TEMPO.get(who, 1.1)},apad=pad_dur=0.12",
                        "-ar", "48000", "-ac", "1", n + ".wav"], check=True)
    lst.append(f"file '{os.path.basename(n)}.wav'")
open("audio/el/list.txt", "w").write("\n".join(lst) + "\n")
open("script.txt", "w").write("\n".join(script) + "\n")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "audio/el/list.txt",
                "-c:a", "pcm_s16le", "audio/raw.wav"], check=True)
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "audio/raw.wav"],
                     capture_output=True, text=True).stdout.strip())
