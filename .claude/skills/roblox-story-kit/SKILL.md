---
name: roblox-story-kit
description: Make an original Roblox-style 3D animated story video ("In this world, X makes you Y" format, first-person narrator) end to end, for free - Kokoro narrator voice (offline), blocky 3D characters, sets and camera animated in Blender from Python, silences cut, sound effects, fast cuts, captions and music. 16:9 or 9:16, any length (20 s test to 20 min). Default look: golden hour (sun very low, long shadows, pale clear sky, warm colours). Also a block-world mode (cube terrain, pixel textures, blocky mobs, a game HUD - "as if I were playing" survival videos) and Brazilian Portuguese narration (Kokoro pm_santa or Piper jeff). Use when the user says "roblox story", "roblox animation video", "make a story video about X", "make a roblox short about X", sends a script to turn into this kind of video, asks for story ideas for this format, or asks to set up / update the kit.
---

# Roblox story kit (free edition: Kokoro + Blender, no paid services)

A complete studio for fast, high-retention Roblox-style story videos. **Kokoro** (free, Apache 2.0,
offline) reads the narration; **Blender**, driven from Python, builds and animates the blocky 3D
characters, sets and camera moves; ffmpeg mixes voice, sound effects and music and burns captions.
One video = one folder `videos/<slug>/`. Nothing here costs money or needs an account.

Adapted from the Flashloop edition (v2.2): every Flashloop step was replaced: voice = Kokoro,
character sheets = character JSON written straight from the description, textures = Pillow
(`tools/make_textures*.py`) or plain materials, cover = a rendered frame + title.

## 0. Before anything

**Workspace.** The kit's code lives next to this file in `engine/`; videos are made in a workspace
(in this repository: `projeto/roblox/`, otherwise `~/RobloxStories` made by `python setup.py`).
Run every command below **from the workspace folder**.

**Machine.** Needs ffmpeg, Python with numpy + Pillow + faster-whisper + kokoro-onnx + soundfile,
and Blender 5.x. In a cloud container without Blender, the `bpy` module works instead:
```
python3.11 -m pip install --break-system-packages bpy numpy pillow     # Blender 5.0 as a module
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgl1 libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1
pip install kokoro-onnx soundfile faster-whisper
```
plus a `/usr/local/bin/blender` wrapper that turns `blender -b --factory-startup -P script.py -- args`
into `python3.11 script.py -- args` (see "CPU / cloud rendering" below). EEVEE then renders on the
CPU through Mesa (llvmpipe).

**Look per video**: `videos/<slug>/video.json`
```json
{"aspect": "16:9", "light": "golden", "length": 20.0, "sun": {"elev": 10, "az": -88, "strength": 14}}
```
- `aspect` "16:9" (1920x1080) or "9:16" (1080x1920, default). Camera lenses keep the vertical field of
  view, so the same shot code works in both; 16:9 just sees more to the sides.
- `light` "golden" = `W.golden_hour()` on every outdoor shot that has no light of its own (a shot whose
  description starts with "INDOOR" is left alone): sun `elev` degrees up (low = long shadows), coming
  from azimuth `az` (0 = from -Y, -90 = from -X), warm orange key, pale clear sky with a peach horizon
  and a glow around the visible sun disc, warm white balance. The sky the camera sees is bright, but it
  lights the scene only weakly, so the sun dominates and the long shadows read clearly.
- `length` = video length in seconds (the last shot holds after the narration ends).

Read `PLAYBOOK.md` in the workspace before writing: numbers to hit, beat sheet, hook checklist,
shot grammar, camera, acting, captions and sound rules. Worked examples:
`videos/laugh_float/shots.py`, `videos/sneeze_teleport/shots.py` (9:16, default light) and
`videos/sunset_shadow/shots.py` (20 s, 16:9, golden hour). Copy their style.

Stories must be original: our own characters, sets and plots, no real Roblox UI, logos, avatars
or game sounds, and no copied plots of other creators' videos.

## How a run goes

The user's request is the brief. Anything it leaves out (idea, story, characters, title) you decide
yourself. Anything it gives (a script, a character, a place, the look, the length) you follow. If the
user sends a full script, use it word for word as `script.txt`. Don't stop to show the script.
Long steps (voice processing, final render) run in the background; carry on when each finishes.

## The pipeline

1. **Script** (`videos/<slug>/script.txt`, `#` lines are notes). Shell: everyday thing + one
   impossible rule. Beat sheet from the playbook: result-first hook line, "You see, in this world,
   ...", society examples (each its own location), "But" pivot, escalation with onomatopoeia,
   "Then I noticed something", payoff, 2-6 word button. ~150-180 words per minute of video.

2. **Characters.** Write each named character straight into a `Char(...)` call or
   `characters/<key>.json` (used with `from_sheet`), from the user's description or your own design:
   ```json
   {"name": "Maya", "skin": "#EED7BC", "hair": "bob", "hair_color": "#5B3F2E",
    "shirt": "#7EBDE6", "pants": "#31496B", "face": "girl", "sleeves": "short",
    "bolt": null, "vneck": null, "shirt_kind": null, "extras": ["glasses"], "notes": "the best friend"}
   ```
   Rig options: `hair` spiky messy short slick buzz bob bun cap helmet tophat pilot bald none; `face`
   kid hero girl plain mustache villain hero_blood; `sleeves` short long; `shirt_kind`/`pants_kind`
   stripes checker (second colour in `shirt_c2`/`pants_c2`); `bolt` chest lightning colour; `vneck`
   collar colour; `extras` glasses beard collar backpack (`"backpack:TEXT"`). With golden light, warm
   shirt colours (orange, mustard, red, cream) look best. Crowds use `kid(i)`, `townie`, `crowd`.

3. **Voice (Kokoro).**
   ```
   python3 tools/voice_kokoro.py <slug> [voice] [speed] [lang]     # -> audio/raw.wav
   ```
   Default `bm_george` x1.0 (config.json `kokoro_voice`, `kokoro_speed`). English narrators:
   bm_george, bm_lewis, bm_daniel, am_michael, am_adam; Portuguese: `pm_santa 0.9 pt-br` (the user's
   pick for Brazilian Portuguese stories), pm_alex, pf_dora. Over ~5 minutes of text: split the script
   in parts, voice each and join with ffmpeg (concat) before step 4.

4. **Voice processing**:
   ```
   python3 tools/voice_run.py --video <slug> --voice videos/<slug>/audio/raw.wav --speed 1.0
   python3 tools/tighten.py <slug> --max-gap 0.45          # optional, short frantic videos
   ```
   Speeds up (1.0 = keep Kokoro's pace; 1.1-1.25 for frantic shorts), cuts silences, then
   faster-whisper word timestamps aligned to the script (`whisper_model` small.en by default;
   `HF_HUB_DISABLE_XET=1` if the model download stalls). Check `audio/words.json`.

5. **Textures**: signs, boards and screens with Pillow (`tools/make_textures.py`,
   `tools/make_textures2.py` show the pattern) into `assets/tex/<name>.png`, used with
   `img_mat(...)` on a `card(...)`. Short text, big letters.

6. **Sound effects**: the pack in `sfx/` (`aww boing bonk boom buzzer cashier chat cheer click clink
   coin confetti crickets crowd ding door footsteps gasp glitch hammer jet kids_laugh meow paper pigeon
   place poof pop rimshot rise rocket rope sneeze snort sparkle splat stomp teleport thud whoosh wind
   window zombie alarm`). New ones: synthesize with numpy into `sfx/<name>.wav` + `sfx/pack.json`.

7. **Shots** (`videos/<slug>/shots.py`):
   ```python
   from shotkit import *
   from rbx import story
   from rbx.story import *
   V = Video(__file__); story.bind(V)
   @S(1, 0, 7, "HOOK: ...")          # shot = script words 0..7; last shot uses None
   def s01(t0, t1): ...
   ```
   Timing by script word index. Cut on the word that brings a new image (shorts: 50-60 cuts per
   minute; long videos: 20-35), every noun on screen, reaction close-up after every surprise, every
   shot with camera motion. Put `sfx(t, "name")` on every hit, whoosh, poof and reveal.
   **Golden hour blocking** (see `videos/sunset_shadow`): in `W.town`, the sun at `az -88` shines
   straight down the east-west streets; the street at y=-30 itself is in a house shadow, so put the
   action on the sunlit lawn around (0,-40). Light people from 3/4 front: face them toward the sun
   side (`rot` about -45) with the camera between them and the sun (orbit `yaw` -40..-60). Looking
   toward the sun (camera at +X looking -X) gives backlit silhouettes, the sun disc on the horizon and
   shadows running at the lens. A shot can call `golden(elev=..)` itself (lower = longer shadows) and
   even key `golden_sun` rotation to make the sun sink during the shot.

8. **Preview + fix**:
   ```
   python3 tools/blend.py <slug> preview all
   python3 tools/contact.py <slug> all 3 full        # -> videos/<slug>/full.jpg, look at it
   python3 tools/blend.py <slug> still:12.3 14       # one frame of shot 14 at t=12.3s, half res
   ```
   Look at every tile: face lit and visible, subject framed, nothing blocking the lens.

9. **Render**: `python3 tools/blend.py <slug> cues`, then in the background
   `python3 tools/blend.py <slug> final all [samples] [pct]`. With a GPU: defaults (24 samples, 100%).
   On a CPU (cloud): `final all 10 67` (720p, ~8 s/frame on 4 cores: ~1h20 for 20 s); `finish.py`
   upscales to 1080p. A 20-minute video on a CPU is ~36,000 frames: plan it in parts (`final 1-40`,
   `final 41-80` ...) or render on a machine with a GPU. Never run two finals at once.

10. **Finish**: `python3 tools/finish.py <slug>` mixes voice + SFX + music, burns one-word captions
    (`--no-captions` to skip), writes `out/final.mp4`, `out/final_nocaptions.mp4`, `out/final_phone.mp4`.
    Music: the first audio file in `music/` (default Kevin MacLeod "Monkeys Spinning Monkeys", CC BY 4.0:
    credit "Music by Kevin MacLeod (incompetech.com)" in the description), `music_speed` x1.1.

11. **QA the final file**:
    `ffmpeg -i videos/<slug>/out/final.mp4 -vf "fps=1/1.8,scale=384:216,tile=6x4" -frames:v 1 videos/<slug>/qa.jpg`.

12. **Report**: where the video is, what was not checked (you cannot hear the mix: ask the user to
    watch with sound), offer `python3 tools/clean.py <slug>` to delete the rendered frames.

## CPU / cloud rendering

`/usr/local/bin/blender` wrapper for the `bpy` module:
```bash
#!/bin/bash
script=""; rest=()
while [ $# -gt 0 ]; do
  case "$1" in
    -b|--background|--factory-startup) shift;;
    -P|--python) script="$2"; shift 2;;
    --version) exec /usr/bin/python3.11 -c "import bpy;print('Blender',bpy.app.version_string)";;
    --) rest=("$@"); break;;
    *) shift;;
  esac
done
exec /usr/bin/python3.11 "$script" "${rest[@]}"
```
"EGL Error (0x3009)" lines in the log are harmless.

## Toolkit map

- `rbx/core.py` primitives, materials (`mat`, `img_mat`), `card`, `Cam` (push, orbit, crash,
  whip, track, handheld), `sfx`.
- `rbx/chars.py` R6 characters (`Char`, presets `eddie`, `kid(i)`...); options listed in step 2.
- `rbx/acting.py` layered faces: `face(t, "shock")` or `face(t, eyes=, mouth=)`, `blink`,
  `talk` (lip flaps), `act(t, gesture)` with overshoot, `look`, `nod`, `shake`, `jump`, `run`,
  `panic`, `wiggle`, `breathe`. Gestures: idle shock hands_head hands_face cheer point point_l
  shrug recoil lean slump think cross phone reach push hold wave fists facepalm brace.
- `rbx/story.py` cast (eddie, leo, pickle, grandma, pilot, mayor, gus, townie, `from_sheet`),
  `laugh`, `drift`, `dangle`, `fly`, `look_at`, `facing`, `lips`, `class_scene`, `kids_float`,
  `sky_scene`, `cloud_ring`, `town_scene`, `crowd_src` + `crowd` (instanced crowds, cheap),
  `human_chain`, `confetti`, `stars_ring`, `spin`, `puff`.
- `rbx/world.py` (W): `sky`, `space_world`, `sun`, `cloud`, `classroom_day(board=)` (front-row
  desks `E_DESK`/`L_DESK`, hinged window), `town` (school + streets + playground; the area
  around (0,-30) is open street), `comedy_club`, `cockpit`, `tv_room`, `hallway_day`, props
  `pigeon dog car crater toupee`. `W.TEX` = the textures folder.
- `rbx/world2.py` (W2): `cat`, `airliner`, `cabin` (+`seat_root`), `earth`, `moon`,
  `astronaut_helmet`, `pepper_jail`, `flower_shop`, `parking_lot`, `seated_audience`, and the
  teleport kit `poof`, `vanish`, `appear`, `sneeze` (wind-up + CHOO + mist), `tomato`.
- Older sets in `rbx/sets.py` / `rbx/locs.py`: bedroom, mirrors, burning hallway, bathrooms,
  living room, dusk street, dark hall, school corridor, classroom (dim), fire FX in `rbx/fx.py`.
- `tools/kit.py get|set <key>`: settings in `config.json` (Kokoro voice/speed, whisper model, music, Blender path).
- `tools/options.py <slug> <A> <B> [<C> <D>]`: put up to four pictures in one sheet with big A/B/C/D labels
  (for example still renders of character options, if the user wants to choose).
- `W.golden_hour(elev, az, strength, sky_strength, sky_light)` in `rbx/world.py`: the golden-hour light.
- `tools/analyze_inspo.py <folder> <out>`: pacing/cut/word-timing analysis of reference videos
  the user sends, to learn a pattern (never to copy a plot).

## Block-world mode ("as if I were playing" survival videos)

Example: `videos/mc30/` (20 s test, Portuguese, 16:9). Everything is painted by code: never
download textures, sounds or music from a commercial game; the world, mobs and HUD here are our own.
- `rbx/vtex.py`: 16x16 block tiles (grass, stone, cobble, bricks, ores, lava, obsidian, netherrack,
  end stone, chests...) packed in `assets/voxel/atlas.png`; skins painted per kind (`hero` = the
  user's character: red bandana with a gem, ginger beard, big pink nose, angry brows, grin, olive
  outfit with backpack straps; `zombie`, `skeleton`, `creeper`). Edit `_hero` for a new face.
- `rbx/voxel.py` (`VX`, already imported by shotkit): `Grid` (g[x,y,z] = "stone", `fill`,
  `clear`), `terrain(...)` hills + trees with `flat=(cx, cy, r, h)`, `fortress(...)`, `build(g)`
  = one culled mesh per material on the pixel atlas, `cube` (loose animated block), `torch`,
  `Mob(name, kind, loc, yaw)` with `walk(zombie=True)`, `swing`, `pose`, `rot`, `hurt(t)` (red
  flash), `fuse(t0, t1)` (white pulses + swelling), `vanish`, `hold(item)`; `item("sword")`
  pixel items; `debris`, `puffs` (explosion smoke), `flash_light`; `sky("night"|"day"|"dusk")`
  with a square moon/sun and distance haze.
- A block at height h fills h..h+1: **the ground surface is z = h + 1** (z=1 on flat terrain).
  Mobs or cameras at z=0 end up inside the ground.
- In `videos/mc30/shots.py`: `blast(g, cells, t, center)` (blocks leave the grid and fly at t),
  `shake(cam, t0, t1, amp)` (camera shake on delta channels), `pound` (zombies hammering),
  `pov_arm(cam)` (first-person arm + sword) and a layer-by-layer build time-lapse (shot 7).
- `tools/hud.py <slug>`: hotbar, hearts (jiggle when low, white blink on `hurt_at`), food,
  armour, xp/level, durability, crosshair, from `videos/<slug>/hud.json`; writes `frames_hud/`,
  which `finish.py` uses automatically. Put `"caption_y": 0.66` in video.json so captions sit
  above the HUD.
- `tools/make_music.py out.wav seconds [bpm] [stop_at]`: original tense synth bed made by code
  (no licence, no credit needed); pass it with `finish.py --music ... --music-speed 1.0`.

### Portuguese narration
- `tools/voice_piper.py <slug> pt_BR-jeff-medium` (also cadu, faber, edresson-low) or
  `tools/voice_kokoro.py <slug> pm_santa 0.9 pt-br` (pm_alex, pf_dora).
- `videos/<slug>/pron.json` maps how to SAY English game words ({"Creeper": "Críper",
  "Nether": "Néder", "Ender Dragon": "Énder Drégon", "Minecraft": "Máincraft"}); captions keep
  the script's spelling. Without it Kokoro reads "Creeper" as "crepeiro".
- Timing: `WHISPER_MODEL=small` (multilingual) with `voice_run.py --speed 1.08`.
- Render cost in block mode on a CPU: about 12 s per frame at `final all 10 67`.

## Traps already hit (check these in every preview)

- **Camera inside a house / prop**: ground cameras in `town` must stay in the open area
  (x -40..40, y -55..10). Blank single-colour preview tiles almost always mean this.
- **Visibility keys on the same frame**: show/hide keys less than one frame apart collapse into
  one key and the object is hidden for the whole shot. `W2.vanish` keys one full frame earlier.
- **Prop scale**: a Roblox head is ~1.24 wide. Cats and props at 0.5-0.6 scale; never put a
  prop between the lens and the face.
- **Props riding on a character** (cat on head, hats): parent to `ch.head` (see `cat_on_head` in
  sneeze_teleport), never to `ch.root` with a guessed offset.
- **Poofs**: `s=0.6` indoors, 1.5-6 outdoors for vehicles.
- **Framing math**: visible width = 2 x distance x 6.75 / lens. Two characters 3 units apart
  need ~5.5 units of width (lens 20 at distance 8).
- **Brows under hair**: keep the fringe above the brow line or angry reads as "wide".
- **Tall buildings shadow the street**; the town keeps the centre low.
- **No custom attributes on bpy objects** (`obj.head = ...` fails): look things up by name.
- Sky looks pale under AgX: `W.sky()` defaults are already saturated, don't wash them out.
- **Golden hour shade**: a low sun throws 40+ unit shadows from every house; if a face looks dark,
  the character is standing in a building's shadow. Render a top view to find the lit areas.
- **Sun disc**: it must not cast shadows (`golden_hour` already turns that off); a big black band
  across the ground means a large object sits between the sun lamp and the set.
- Long Python in a shell heredoc can fail on Windows: write patch scripts to a file and run them.
