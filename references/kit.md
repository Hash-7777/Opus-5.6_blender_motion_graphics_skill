# The kit on one page

A scene builds a place, moves a few things and ends with `go('name')`. Meters, seconds, degrees for lenses, Z is up, -Y is toward the lens.

```python
"""What happens in this shot, in one sentence."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *                # the lens, light, materials, objects and time
from surfaces import Surface, plaster, oak, stoneware, brass
import physics                      # how things fall, rock, swing and settle

start('drop', 90, exposure=.2)                                    # name, pictures (30 a second)
box('table', (2, 1, .04), (0, 0, -.02), oak('wood'), .004)        # size, place, material, rounded edge
b = lathe('cup', [(0,.004),(.03,.004),(.04,.09),(.043,.09),(.036,0),(0,0)], stoneware('clay'))
bake(b, 'location', lambda f: Vector((0, 0, physics.fall(sec(f) - .3, .25, .18))))      # let go at 0.3 s from 25 cm
area((-.8, -.5, 1), (0, 0, .05), .3, 25, (1, .9, .78)); sky('flat', (.4, .5, .7), .3); probe((0, 0, .1), .6)
camera(lambda f: Vector((.02 * sec(f), -.6, .2)), (0, 0, .05), lens=60, fstop=4)
go('drop')
```

## Draw it

```
stills 1,45,90      quick looks, into stills/          frames 1 90 3      every third picture, then "frames 1 90" for the rest
render_film.py draft   the whole film moving, in a minute or two
RES=640x360 SPP=8   a look                             RES=1920x1080 SPP=16   for real       POOL=1024   if the log says "Shadow buffer full"
```

## Calls

| Time | |
|---|---|
| `sec(f)` | the second of a picture; use it for anything that falls or swings |
| `span(f, a, b)` | 0 before a, 1 after b, straight between |
| `ease(t)` `land(t)` `lerp(a, b, t)` `mix(p, q, t)` | soft at both ends; quick then soft (lettering only); between numbers; between points |
| `bake(ob, 'location', fn)` `bake(ob, 'rotation_euler', fn, index=2)` | writes fn(frame) on every picture; works on lamps and material inputs too |

| Things | |
|---|---|
| `box(name, size, loc, mat, bevel)` `lathe(name, [(radius, height)...], mat)` `tube(name, points, radius, mat)` | |
| `outline(name, [loop, hole...], depth, mat)` `mesh(name, verts, faces, mat)` `words('text', size, mat, font)` | outline and words stand upright, facing the lens |
| `display('screen.png', width, mat)` | a thin screen with a real picture; `take=(frames, first)` plays a recording on it |
| `python3 blender/trace_mark.py logo.png mark.json`, then `mark('mark.json')` | a real logo as outlines for `outline` |

| Light and lens | |
|---|---|
| `area(loc, aim, size, watts, color)` | small and far makes sharp shadows, large and near soft ones |
| `sky('flat', color, strength)` `sky(hdri='studio.exr')` | Blender brings city, courtyard, forest, interior, night, studio, sunrise, sunset |
| `probe(loc, reach)` `mirror(loc, w, d)` | what shiny things see; a true mirror for water or a polished floor |
| `camera(pos, aim, lens, fstop, focus, roll)` | each a value or a function of the frame |

| Matter | |
|---|---|
| `plaster oak paper cloth stoneware enamel brass alloy stone linoleum weave` | ready surfaces with wear, at true size |
| `mat(name, '#hex', rough, metal, coat=, bump=, rough_var=)` `glow(name, '#hex', strength)` `china(name)` `screen_mat(name, image)` | |
| `S = Surface('mine')`; `S.noise(scale)` `S.cells(scale)` `S.scratches()` `S.crevice()`; `.step(a, b)`; `S.done(S.color(base, (amount, second)...), rough, [(relief, meters)])` | your own; ordinary sums work on every part |

| Physics | |
|---|---|
| `fall(t, height, bounce)` `hits(height, bounce)` | where it is; when it strikes, for the sound |
| `tell('drop', hits=hits(.25, .2))` | writes moments to `sound/drop.json`, so that the score strikes with the picture |
| `rattle` `swing` `sway` `snap` `cup_waves` `ring` | a plate settling, a lamp swinging, a stem in wind, a magnet closing, coffee trembling, rings on water |
| `thrown(t, place, speed, floor=0)` `ride(way, seconds)` | a piece in the air until it lies; a body on springs over its wheels |
| `bent(foot, way, length, pull)` `reach(shoulder, hand, upper, lower, side)` `swim(places, t)` | a rod under load; where the elbow is; a body that swims |

| More, each `from <file> import ...` | |
|---|---|
| `alive`: `tempo([(1, 1.3), (30, .2), (60, 1.1)], 1)` `spring` `play` `phone` `pull` | time that runs fast and slow; loose parts that lag; a shape with every point given; a hand-held lens; moving focus |
| `change`: `front = turn_into([cup], [bell], 12, 60)` | one thing becomes another, plate by plate |
| `looks`: `look_as('lines')`, or `LOOK=lines` when drawing | the same shot in lines, print, clay or heat |
| `daylight`: `daylight(11, 205)` `sea((0, 4), clock)` `bounce(at)` | sun, air and clouds; water with foam where something broke through; light from the ground |
| `matter`: `lacquer` `pane` `tarmac` `brushed` `through` `under` `air` `form` `skinned` `badge` | paint, a sheet of glass, road, brushed metal, thin and waxy things, distance, soft blocks and skins, a mark as a badge |
| `water`: `spray(crown(place), clock, wet())` `beads(rows, clock, clear())` `away` | drops by the hundred thousand; real clear ones near the lens (`ENGINE=cycles`) |
| `fire`: `fire(place, moment, 'sim/blast')` `firelight` `puffs` `scraps` | a solved fireball at any speed, its light, smoke left behind, what it throws (`ENGINE=cycles`) |
| `quick`: `quick()` just before `go()` | the same picture in less time, for `ENGINE=cycles` |

## Patterns worth knowing

- **Thousands of things as one.** One mesh, its points moved with numpy before every picture: `go('name', before)` calls `before(frame)`. Forty thousand grains cost two seconds a picture (`showcase/sand`, `showcase/pins`).
- **A loop without a seam.** Every movement is a sine or a whole number of turns over the length, or the state at the end is worked out first and used as the beginning (`showcase/sand`).
- **A fall without an end.** Copies of the world inside itself, and the distance to the one fixed point shrinking by the same share every picture (`showcase/globe`).
- **Cloth once.** Solve it, save the points to a file, play them back: the picture never waits for the solver (`showcase/silk`).
- **Moving meshes have no motion blur.** Use blur for things moved with `bake`; switch it off for meshes rewritten in `before`.
- **Two pictures a pose** reads as made by hand (`showcase/paper`).
- **The whole film** is `cut.py` for the times, a scene file a shot, `sound/score.py` on the same times, and `render_film.py` for the rest.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
