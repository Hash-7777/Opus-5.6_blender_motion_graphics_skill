# Sound

Half of what people call production value is heard. `scripts/sound_kit.py` holds the players: struck things, strings, choir, piano, bass, drums, rain, cloth, impacts, a room and a master. It holds no piece, on purpose. `showcase/sound.py` is eight very different ones, to read, never to run again.

## Compose for this film

1. **Tempo from the picture.** Take the distance between the two moments that matter most and choose the tempo that puts both on a beat. 120 to the minute gives a beat every 15 pictures.
2. **A key and four chords** nobody used last time (`film_memory.py spent`). Minor is not deeper than major. Try a chord with its ninth or fourth before adding instruments.
3. **Three players at most** at any one time: something low, something in the middle that carries the pulse, one color on top.
4. **A phrase of three to five notes** that belongs to the brand. Asked at the first surprise, answered at the end, in another instrument in between.
5. **The shape**: almost nothing, a pulse, more, a breath of silence, the largest moment, less than you began with.

```python
s = Sound(end, seed=4)
s.pad(0, 6, ['A2', 'E3', 'B3'], .3)
for i in range(12): s.at(i * .5, s.struck(('E5', 'B4', 'F#5')[i % 3], 'glass'), .15, pan=.4 * (-1) ** i, room=.5)
s.at(hit, s.impact(), .8, room=.3); s.silence(hit - .5, hit)
s.speak(1.2, 'voice/raw/a1.wav')
s.save('sound/film.wav')
```

## A cause for every sound

- Read the moments from `timing.json`, the same file the scenes read. `physics.hits(height, bounce)` gives every strike and how hard it was.
- Make the knock from the thing struck: small and hard is high and short, large and wooden low and short, brass rings, cloth breathes.
- A crowd of pieces is a crowd of clicks (`grains`), louder where the picture moves more. One stock whoosh never sounds like it.
- Nothing sounds without something moving, and nothing large moves in silence unless the silence is the point.
- A place has a sound: rain, a hall, a room at night. Very low, all the way through, and it is what makes the cut to silence work.

## Under a voice

- The voice is the loudest thing for as long as somebody speaks. `speak` and `save` make the music step back and leave the voice its own band.
- Compose around it: long notes under words, movement in the gaps between them.
- Keep something of the music above 500 Hz: a bed of only low notes vanishes on a phone.

## What sounds cheap

A plucky tune with fast arpeggios. A boom and a riser on every cut. A piano that plays the emotion the picture already has. Shimmer that wavers like sheet metal. Two chords for ninety seconds. The same tune as last time.

## Check what you cannot hear

Say plainly that you cannot hear, then measure:

- `save` prints loudness and true peak: -14 LUFS, at or under -1 dBTP. Encoding raises peaks, so measure the finished film again (`master_check.py`).
- Loudness of every second: the opening quieter than the peak, and one real hole before it.
- Voice against music in every **shot**, not on average.
- A picture of the frequencies (`ffmpeg -i film.wav -lavfi showspectrumpic=s=1200x500:scale=log spec.png`): kicks as posts at the bottom, chords as lines, no wall of noise above.
- The words, heard back by machine from the **finished mix** (`voice_words.py` does it for single lines on a Mac).

Then ask the person to listen, and to name the second that is wrong, not the feeling.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
