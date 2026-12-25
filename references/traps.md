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
- **Letters too thin at phone size.** Look at a still 320 pixels wide.

## Movement

- **It floats.** Something that should fall was eased. Use `physics.py` and real seconds.
- **A jump of one picture.** A value was keyed at the cut on both sides, or an angle passed a full turn. `flash_scan.py` finds it.
- **Smears across the picture.** A thing that starts over at the top was blurred on its way back. Rewrite it as a mesh in `before`, or hide it for that picture.
- **Cloth that explodes or flies off.** It was moved too fast. Slow the body, raise `air_damping` to 2 or 3, make the net finer, and let the cloth lie still for twenty pictures first.
- **A loop with a hiccup.** One movement does not make whole turns, or the blur of the last picture looks past the end.

## Rendering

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

- **"Make it premium"** nearly always means slower lights, fewer things, larger margins and one accent color. It never means gold and lens flare.
- **"It is boring"** is about the first five seconds or a stretch without a reward. Find the second, do not add effects.
- **"It looks cheap"** is about materials, light or typeface, in that order.
- **A yes to a small film is not the last word.** At full size, thin letters, bare models and weak seconds show. Look first.
- **Three stills of three films beat every question.** People choose at once from pictures and cannot answer questions about style.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
