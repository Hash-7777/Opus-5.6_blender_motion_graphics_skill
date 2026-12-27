# Cars, animals, people, water, fire: what makes them real

Notes from building each of them until nobody called it a toy any more. The order is always the same: **look at real photographs first and write down what is there**, build the large shape, judge it in plain gray in a plain bright room, then surface, then light, then movement. Put the photograph beside your picture. If the person has photographs of their own, work from those.

Never tell the viewer that a drawn thing is not real; they know. Say what was done ("made from scratch"), or say nothing.

## What says "toy", for everything

- One even gloss over the whole thing. Real things are satin, with a few glossy pieces and wear where hands and roads touch them.
- Boxes with a small bevel, pipes for limbs, balls for eyes and mirrors. Use `form`, `skinned` and rings of points (`blender/matter.py`).
- Parts that lie on each other like lids. Real skins run through: a hood and a roof are one surface, a head and a body are one skin.
- Pretty light and dark colors hide faults until the film shows them. Judge in light gray.
- It was shown small. Show the main thing large and alone before a scene is built round it.

## A car, or any machine with a skin

- **"Boxy" comes from the lines, not from the paint.** Seen from above the sides are never straight: a waist between the wheels, the widest place over the rear wheels, the nose drawn back at its corners. The cabin is little more than half as wide as the body. The sill tucks in.
- Read the lines through your points as smooth curves. Straight pieces between points look dented in every reflection. After cutting a skin into doors and panels, give each panel the smooth light of the whole skin (custom normals).
- The front edge of a hood rolls over within a hand's width. No hard edge between hood and nose.
- A lamp is a dark house, a thin line of light, small framed blocks of glass, a clear cover. Round white bulbs are a toy's.
- Wheels carry half the look: large, thin forked spokes with bright cut faces, a dark barrel behind them, a dished middle, drilled discs. A grille is real honeycomb, not stripes.
- **Paint:** `lacquer`. Metal under a clear coat, a deeper version of the same color where it turns away, never black. A coat at full strength turns a door seen flat into silver.
- **The underside exists.** Trays with beads and bolts, a tunnel, pipes, a shaft, arms, bellows, ribs on the castings. It is dark there and pure metal shows nothing in the dark: metal .3 to .7 with real grays, and a weak soft light from below that stands for the road (`bounce`).
- It sits on springs (`ride` in `blender/physics.py`): it leans, dives and rises on what the wheels meet, and the wheels stay on the road while the body moves over them. A landing or a blast is a kick with a time. A wheel that turns more than half a turn in one picture must be turned, never moved in straight lines, or it shrinks.
- A dark patch under it, or it floats.

## A road

`tarmac(wet)`. Asphalt is stones, not noise, and it needs texture at every size from 4 millimeters to 3 meters, because small stones vanish with distance and a noise cleaner wipes away what is weak. Water lies only in the low places, and stones break its edge.

## An animal

- What a photograph shows and memory does not: the eye is larger, darker and lower than you think, wet, with a ring and a lid. Color edges are broken. The skin is satin with fine grain, wet only in patches.
- Head, body and mouth are one skin. Behind the corner of the mouth a row of points is one ring; in front of it, two.
- It moves by its muscles: a wave runs along the spine, and what the head gains the tail gives (`swim`). Fins, ears, a sail, a tail are springs pushed by the body's own acceleration (`spring`): they lag, overshoot and flutter. Work out every point for every picture and play it back (`play`), so that the blur is right too.
- One slow speed from end to end is a slide, not a leap (`tempo`, see motion.md).

## A person

- From behind or from the side, in side light, with one job in the hands. Hat, hair and hands do the acting; a face full in the picture is the hardest thing there is.
- Give a pose as a few angles for each picture; let arms and legs reach for what they hold and stand on (`reach` finds the elbow).
- Clothes are cloth, solved once for each shot over a hidden body, a little too large for it, held only at cuffs, collar and waist. Collars, belts and straps hide where it is held. Real folds beat any noise.
- A rod, a bow, a branch bends by force times length over its own stiffness (`bent`), worked out for every picture, and swings on when let go (`spring` on the force). A drawn bend looks drawn. What is mounted on it lies along it, on a foot shaped like it, and turns with it.

## Water

**The surface:** `sea` (`blender/daylight.py`), a long swell, small cat's-paws, calm patches, and where something breaks through a mound, rings and foam that tears into lace. Water has hardly a color of its own: it shows what stands round it, so build the other shore first.

**In the air:** `spray`, `crown`, `threads` (`blender/water.py`). Every drop flies by its own gravity and its own air. The first ring is low and torn; a high smooth one is whipped cream. **Close to the lens round drops look like cotton balls:** `beads` there, few and small, clear and stretched along their flight, `away` for what would fly into the lens, and one real picture of that moment before the night.

## Fire and smoke

`fire`, `firelight`, `puffs` (`blender/fire.py`). Solve it once, then play it at any speed: time that stops in the middle of a blast is the shot people remember. A black hole in its middle is too much soot. Its light must reach the ground and every metal thing near it. What it throws is torn sheet, bent the way it was round, and falls by gravity (`scraps`).

## Glass

A single sheet needs its back side told that light is leaving: with a Fresnel node, 1 divided by the index there. Otherwise the pane that happens to be wound the other way becomes a mirror, and one lamp of a pair goes dark. `pane` does it.

## A badge

The product's own mark, traced (`trace_mark.py`), as metal lines on enamel, bent point by point to what it sits on (`badge`). Compare it with the original picture. Its lines, never your idea of them.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
