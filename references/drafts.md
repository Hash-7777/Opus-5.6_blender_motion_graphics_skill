# The whole film in two minutes, before the night

A film is judged by its movement, and movement cannot be judged from stills. The draft shows every picture of the film, moving, with its sound, minutes after the scenes are written. Everything below it is about what must be looked at before a long render starts, because a fault found in the morning costs a night.

## The draft

```
python3 $SKILL/scripts/render_film.py draft            every shot, joined with sound/film.wav: out/draft/film.mov
python3 $SKILL/scripts/render_film.py draft open       one shot drawn anew, after a change
```

Blender hands each scene over once: shapes, their places on every picture, the lens, sun, lamps and sky. A hidden browser draws it, a few hundredths of a second a picture, with shadows and with the blur of movement. The scene file does not change. The color of a pattern is read point by point, so give a thing that lives by its markings (an animal, a painted sign) a net fine enough to hold them. Measured on a small laptop: 9.5 seconds of film, 285 pictures, in 24 seconds, everything included.

| True in the draft | Missing in the draft |
|---|---|
| the cuts, the speed, every movement, cloth and other shapes that change, thrown water | fire and smoke (the log names them); clear drops near the lens are only faint dots |
| where light and shadow fall, how bright a picture is | relief, and patterns finer than the net of the mesh: they become their average |
| the painted colors of each thing, spots and stripes and dirt as well, its metal and shine, pictures on screens | soft focus |

**So judge there:** the story, the order, the rhythm, dead seconds, jumps, whether a leap has weight, whether words can be read in time, whether the lens goes through something. **Not there:** surfaces, faces, fire, the last ten percent of the light. Those need one real picture each, in the engine of the film.

Send the person the draft with one honest sentence: *"This is a sketch of the movement. The surfaces come later."* Without a browser of the Chromium family use `glance`; it shows fewer pictures and takes longer.

## Shots the browser should draw for real

Line and blueprint looks (`blender/looks.py`) come out sharper in the browser than in Blender, at about a tenth of a second for a full-size picture. Give the shot a scene of two lines and one entry in `render.json`:

```python
import os, runpy; os.environ['LOOK'] = 'lines'; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'turn.py'))
```
```json
{"turn_lines": {"engine": "browser"}, "blast": {"engine": "cycles", "spp": 12}}
```

Keep fire, smoke, water, paint and skin in Blender: they need light that travels.

## Before the night

Go through this list. Each line was learned from a fault that was found too late.

1. **Every model from below and from behind**, not only from where the first shot stands. A thing closed underneath with one flat sheet turns into a mirror the first time it is seen from there.
2. **One real picture of each shot at full size**, at the moment that is hardest: water closest to the lens, the brightest fire, the smallest letters, metal seen flat.
3. **The way of the lens, after every change of a model:** the smallest distance to anything on its way, on every second picture. Models grow while they are being improved, and lenses then fly through them.
4. **The same engine for the test as for the film.** A quick engine draws drops as diamonds, and somebody then looks for a fault the film never had.
5. **Colors in the engine of the film.** Its tone curve bends a bright red toward orange. Draw three or four versions of the main color in one run, changing only the material, and choose there.
6. **The slowest shot measured, not the average one.** Multiply, say the hours, and offer what would make it shorter: `quick()` as the last line before `go()` (`blender/quick.py`), fewer steps in smoke, fewer passes where nothing is soft. A quality test needs a reference drawn the old, careful way, or it favors the new settings.
7. **Room on the disk, the charger in, one Blender, nothing else open.** Then `film_night.sh`, and a bar the person can look at.

## After it

```
python3 $SKILL/scripts/render_film.py check full      missing, broken, grainy and odd pictures, by number
python3 $SKILL/scripts/render_film.py sheet full      look at every shot with your own eyes
python3 $SKILL/scripts/flicker.py out/full/film.mov   never more than three flashes a second
$SKILL/scripts/deliver.sh out/full/film.mov My-Film   MOV, MP4 and a copy for a phone
```

A fault in ten pictures is ten pictures of work: `redraw`. Say what is wrong and how long the mending takes, and let the person decide; do not start another long render by yourself.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
