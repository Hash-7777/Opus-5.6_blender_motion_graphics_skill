# The showcase

Eight clips of five seconds, made with this skill to show how far apart two films can be. Read them for *how*, never copy them for *what*: each idea is spent.

| Clip | The idea | Why the eye stays | The technique worth taking |
|---|---|---|---|
| [`pins`](pins/scene.py) | a wall turns out to be looking at you | a gaze is hard to ignore; the blink comes when you have relaxed | 22,000 pins in one mesh, one height and one color each, worked out with numpy for every picture |
| [`sand`](sand/scene.py) | a voice draws | order out of a mess, four times | grains follow the true rule of sounding plates; the last state is worked out first, so the loop closes |
| [`globe`](globe/scene.py) | a room that contains itself | a size the eye gets wrong, and no place to stop | the lens falls toward the one point that is the same in every copy; the distance shrinks by the same share every picture |
| [`silk`](silk/scene.py) | nobody was inside | an impossible thing, lit like an ordinary one | cloth solved once against an unseen body, saved, and played back |
| [`watch`](watch/scene.py) | loose parts find their places | a small pleasure each time one lands | a real gear train: tooth counts, speeds and touching circles all agree |
| [`neon`](neon/scene.py) | the word is seen first in the water | a question, then its answer | rings of water as true waves; tubes that strike, stutter and hum |
| [`paper`](paper/scene.py) | a whale made by hand | warmth, and the flaws of a hand | a flat drawing bent along the arc of its own jump; two pictures a pose |
| [`flat`](flat/scene.py) | one dot becomes everything | constant change, always on the beat | shapes that leave at once and arrive softly; delays from the distance to the center |

And one wide loop, [`banner`](banner.avif), from [its own scene](banner/scene.py): four blocks that read TEXT from the front and FILM from the side. Each block is what two letters have in common, one cut through it from the front and one from the right, so it works for any two words of the same length whose letters have ink at every height.

[`sound.py`](sound.py) holds the eight scores, on the same moments as the pictures. The finished clips in 1080p and their sound are on the [media branch](https://github.com/Hash-7777/Opus-5.6_blender_motion_graphics_skill/tree/media/showcase), so that the skill stays small.

```bash
showcase/render.sh                 # draws them all at 1920x1080: about an hour on a small laptop
showcase/render.sh neon            # or one
python3 showcase/sound.py && python3 showcase/clips.py
```

Made by Seif Hashish. MIT.
