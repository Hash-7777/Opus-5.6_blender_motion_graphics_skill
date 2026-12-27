# Movement that feels alive

Pictures make people stop. Movement makes them stay. These numbers are starting points at 30 pictures a second: try them, look, then change them by a third, not by a hair.

## Time

| Event | Length | |
|---|---|---|
| A thing lands, clicks, snaps | 2 to 5 pictures of approach, 6 to 12 to settle | the settling is what makes it heavy |
| A letter or word arrives | 6 to 10 | from its own side, a little turned, straight within three more |
| Letters one after the other | 2 to 4 apart | on a sixteenth note if there is music |
| Camera starts or stops | 12 to 24 | shorter reads as a mistake, longer as sleep |
| A look held after something new | 20 to 45 | long enough to understand, not to admire |
| A blink, a flicker, a flash | 1 to 4 | |
| Reading a line | 0.8 s and 0.4 s a word | never under 1.5 s |

## Weight

- Things obey `physics.py`; cameras and lettering obey `ease`. Mixing them up is the commonest fault: a stone that eases to a stop floats, a camera that falls makes people ill.
- Before a big move, a small one the other way (2 to 4 pictures). After it, everything loose arrives a little later than what carries it: cable, cloth, hair, water.
- A thing squashes on landing only if it is soft. Metal rings instead, and what it lands on moves.
- Heavy things start slowly and are hard to stop. Light things start at once and are stopped by the air.
- A crowd never moves together. Give each member a delay from its distance to the cause: the wave that runs through it is the movement (`showcase/pins`, `showcase/flat`).

## A leap, a hit, a fall that people feel

One slow speed from end to end looks like a slide. Let time itself run fast and slow (`tempo` in `blender/alive.py`): out of the ground a little faster than life (1.3), almost still at the top for half a second (.2), then the fall at full speed, head first. Show the whole arc inside one picture, burst, hang and fall; then a second lens for the landing. The drums stop while it hangs. Feed the same clock to the body, to its loose parts and to the water, and nothing comes apart. In bright sun a camera has a fast shutter: a blur of a fifth of a picture for slow motion, not a half.

## One thing becomes another

`turn_into` (`blender/change.py`). Nothing is faded and nothing melts. A front runs through both things: ahead of it the old one is whole, behind it the new one stands. The new thing's own skin, in small plates, starts on the old one, turns over and lands where it belongs, so nobody sees the finished thing take over. Slow time to a tenth while it happens, and let the landing run at full speed straight into the next shot, whose lens starts where this one ended.

## Taken apart, on the beat

People follow it when the looks come in this order: **the real thing, its lines, open, close, plain light on gray, color.** The lines (`look_as('lines')`) say "now you see inside", the gray gives the shape back, the color is the reward. Open slowly and close quickly. How the pieces go: `realism.md`, Taken apart.

## The camera is a person

- One purpose a shot, and it ends where the idea becomes clear.
- Speeds that feel right: a slow push covers a tenth of its distance to the subject in three seconds. A reveal covers half of it in two.
- Going deep into something, let the distance shrink by the same share every picture. A straight move in meters crawls at first and crashes at the end.
- Move the focus with the sentence. A shift of focus is a cut nobody sees.
- Whip from one thing to the next in 8 to 12 pictures with the shutter open: the blur is the transition.

## Cuts and passages

| Passage | Works when |
|---|---|
| A straight cut on the beat | always; use it for most of them |
| A match: the same shape, direction or speed on both sides | the two things are the point |
| Through something: a window, a lens, a letter, a drop | the film goes deeper |
| The same place, changed while the eye was busy | there is a reveal later that shows it |
| Light goes out here and on there | the mood turns |
| A dissolve | time passes, and only then |

Never two showy ones in a row. If somebody remembers the transition and not what it joined, cut it.

## Reward

The hand of the maker shows in small exact pleasures: a part that drops into its seat, tiles that turn and suddenly close into rings, a gear that finds its neighbor. Put one every few seconds. Prepare it (nearly, nearly), let it land on the beat, give it its own sound, and hold still for a moment after.

## Loops

A loop that closes is watched again before the viewer decides to. Whole turns and whole sine waves over the length; the state at the end worked out first and used as the beginning; the camera on a closed path; the room in the sound wrapped around (`Sound.save(loop=True)`). Check by laying the last picture over the first.

## Look at it moving

Play every third picture at full speed before drawing the rest. Then ask: where does my eye go in the first half second? What stops moving, and does anything start as it stops? Is there a second in which nothing happens? Would it still be clear upside down, without color? Too slow is the usual answer. `PACE=1.3` quickens cameras and `ease` and leaves falls at their true speed.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
