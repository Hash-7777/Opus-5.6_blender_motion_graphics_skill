# Traps

Each of these cost somebody an evening. Add a line whenever something goes wrong, or whenever the person says what they like or hate: this file is how the skill grows up with its owner.

## Pictures

- **Stripes on the walls, or light through them.** The log says `Shadow buffer full`. Give the shot more (`POOL=1024`, 1536, 2048) or fewer lamps with shadows. `render_film.py` notices and draws those pictures again.
- **Metal looks like gray plastic.** It has nothing to look at. Put a bright card and a dark one behind the lens, then a `probe`.
- **Everything looks like a toy.** Wrong size, saturated paint or light from everywhere. Build at true size, let one lamp do the work, take the colors down.
- **A copy at another size looks rough.** Relief is measured in true meters: shrink its height with the copy (`smaller` in `showcase/globe/scene.py`).
- **The lens cuts through a wall** when it comes very close: bake `clip_start` with the distance.
- **Flicker of thin lines or thousands of dots.** Draw at the size it will be shown at or larger, and never let a pattern get finer than two pixels.
- **A white label nobody can read.** Glare. Rougher face, or move the lamp, not the label.
- **A mirror under a thing.** It was closed below with one flat sheet, and then a lens went there. Look at every model from below and behind before a long render.
- **Red comes out orange, or silver.** The tone curve bends bright reds: take one with a little blue in it. A clear coat at full strength mirrors the sky: .35.
- **White cotton balls instead of water.** Round drops too close to the lens (`references/things.md`).
- **A gray door in a plastic film.** Judge shapes in light gray in a bright plain room; dark paint and pretty light hide dents.
- **The color look ate the end card.** Glow swallows small dark print on white paper. Put the look on the photograph behind, then draw the letters on top.
- **Letters too thin at phone size.** Look at a still 320 pixels wide.

## Movement

- **It leaps like a slide.** Time ran at one speed (`tempo`).
- **A wheel shrinks or vanishes at speed.** It was moved between two pictures in straight lines. Turn it.
- **The change shows a ragged edge.** The finished thing took over at one late moment. Let each part take over as soon as its own plates have landed (`turn_into` does).
- **It floats.** Something that should fall was eased. Use `physics.py` and real seconds.
- **A jump of one picture.** A value was keyed at the cut on both sides, or an angle passed a full turn. `flash_scan.py` finds it.
- **Smears across the picture.** A thing that starts over at the top was blurred on its way back. Rewrite it as a mesh in `before`, or hide it for that picture.
- **Cloth that explodes or flies off.** It was moved too fast. Slow the body, raise `air_damping` to 2 or 3, make the net finer, and let the cloth lie still for twenty pictures first.
- **A loop with a hiccup.** One movement does not make whole turns, or the blur of the last picture looks past the end.

## Rendering

- **Eighteen hours.** Nobody had measured the slowest shot before the start. Measure it, say it, then look for what costs time and cannot be seen: smoke made of many balls, a sky worked out for every ray, relief in layers, haze that turns every surface into a lamp (`blender/quick.py`).
- **The morning shows a fault that a two-minute draft would have shown.** `render_film.py draft` first, always.
- **An alarm that never rings.** Two waiting scripts that look for the same words in the list of programs find each other. Wait for the program's number.
- **The first picture is slow.** The graphics chip prepares its materials once. Measure the second.
- **A time taken from one easy shot is wrong by half.** Measure every shot.
- **Pictures got slower and slower.** Memory ran out: close the other Blender, never run a voice beside it.
- **A film of two halves.** Something was changed while it was being drawn. Finish, or start again.
- **A cloth or a body with a point where hundreds of edges meet** stops the smoothing step for seconds a picture. Build it from an even net.

## Voice and sound

- **One line sounds like a robot.** It was read alone. Read it many times, or in one breath with its neighbor (`voice_tone.py`).
- **A copied voice speaks with the wrong accent.** A copy keeps the accent of the person. Choose a born speaker instead.
- **A figure said as separate digits.** Write it in words for the voice.
- **Nobody hears the music** on a phone: it is all below 400 Hz.
- **Peaks over the limit in the finished file** though the sound file was fine: encoding raises them. Lower the limiter, measure the film.

## People

- **"It looks like a toy"** is about the large shape first, then one even gloss, then size. Go back to photographs, not to the paint.
- **"The viewer is not stupid."** Do not explain that something is drawn. Say what was done.
- **They liked it small and hated it large.** Show the main thing alone, at full size, before a scene is built round it.
- **"Make it premium"** nearly always means slower lights, fewer things, larger margins and one accent color. It never means gold and lens flare.
- **"It is boring"** is about the first five seconds or a stretch without a reward. Find the second, do not add effects.
- **"It looks cheap"** is about materials, light or typeface, in that order.
- **A yes to a small film is not the last word.** At full size, thin letters, bare models and weak seconds show. Look first.
- **Three stills of three films beat every question.** People choose at once from pictures and cannot answer questions about style.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
