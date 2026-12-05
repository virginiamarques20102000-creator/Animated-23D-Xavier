# Roblox Story Kit (free edition)

Makes original Roblox-style 3D story videos from one sentence or a full script: "make a roblox
story about hiccups making you shrink". Claude writes (or takes) the story, Kokoro reads it for free
on the computer, and Claude builds and animates every shot in Blender (blocky characters, sets, fast
camera moves), adds sound effects, music and captions, and hands you an mp4.

Default look: golden hour (very low sun, long shadows, pale clear sky, warm colours). 16:9 or 9:16,
from a 20-second test to a 20-minute video (`videos/<slug>/video.json`).

## What you need

- Blender 5.x (or the `bpy` module on Python 3.11), ffmpeg, Python 3.10+.
- `pip install numpy pillow faster-whisper kokoro-onnx soundfile`
- A graphics card makes the final render ~10x faster; a CPU works (about 8 s per 720p frame).

## Use

- "set up the roblox kit" runs `setup.py`.
- "make me a roblox story about <idea>" or "make this script into a roblox video: ...".
- Example: `videos/sunset_shadow` (20 s, 16:9, golden hour, Kokoro bm_george).

Music: Kevin MacLeod "Monkeys Spinning Monkeys" (incompetech.com), CC BY 4.0: credit
"Music by Kevin MacLeod (incompetech.com)" in the video description.
Adapted from Roblox Story Kit 2.2 (Flashloop edition).
