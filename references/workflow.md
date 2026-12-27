# A whole film in built worlds, from the release to the file

The working order for a film of twenty seconds to three minutes made of Blender shots, words, a narrator if there is one, and
its own score. It has been walked from end to end on a small laptop with 8 GB of memory. For a loop of a few seconds, take
steps 2, 5, 6 and 8 and look at `showcase/`.

```
release -> place -> words -> clock -> one world -> stills -> sound -> small film -> yes -> full film -> checks -> file
```

Each step ends with something the person can see or hear. The dear steps come last, and only after a yes.

| Step | Made | The person gets | With |
|---|---|---|---|
| 1. Release | `truth.md` | what the film will claim, and what stays out | the release page, the product |
| 2. Place | two or three finished stills | a choice of places | `blender/bl_kit.py`, `surfaces.py` |
| 3. Words | `script.md`, `voice/voice.json` | the script; two or three voices | `scripts/voice_words.py` |
| 4. Clock | `cut.py`, `timing.json`, `cut.json` | the length, shot by shot | `scripts/film_clock.py` |
| 5. World | one shared scene file, then a short file a shot | stills of the new shots | `references/realism.md` |
| 6. Sound | `sound/film.wav` | the sound alone, to hear | `references/sound.md` |
| 7. Draft | `out/draft/film.mov` | the whole film moving, minutes after the scenes are written | `scripts/render_film.py draft` |
| 7. Small film | `out/small/film.mov` | the whole film, small, with sound | `scripts/render_film.py small` |
| 8. Full film | `out/full/film.mov` | how long it takes, then the film | `scripts/render_film.py full` |
| 9. Posts | `out/posts.md` | titles, description, chapters, captions, credits, ready to paste | `scripts/post_check.py` |
| 10. Memory | the film's traits, its lessons, its source | what was kept | `scripts/film_memory.py add` |

## 1. The release, and only what is true in it

Read the release page itself, then use the product. Write every large change on one line each, the one thing to
remember, and **what stays out**: claims with no source, words that promise more than the thing does ("safe" where
the page says "in a sandbox"), other companies' names.

- Figures (stars, downloads, awards) are counted from their source, with the day and the way of counting written
  beside them, and counted **again on the day of the last render**. Put the exact figure in the picture, read from
  one small file, and a round one in the voice ("over two hundred"), so a new count never needs a new reading.
- An award stands in the picture with who gave it and when. Open each source. Tell the person which ones it no
  longer shows.

## 2. The place, before anything happens in it

Two or three stills with the light, the lens and one object in them, finished well enough to judge. A place that
looks like a toy costs every shot built in it, so nothing else is made until one is chosen.

## 3. The words

- Two loops, opened in the first fifteen seconds and closed in the last (`ideas.md`, Open loops). Then what a
  stranger must learn, then what is new, then who else thinks so, then both answers.
- The script is a table: time, shot, line. One line is one breath and usually one shot.
- Ask which accent. Speak every line, listen back to each by machine, and send the person the voices to choose from.

## 4. The clock

`cut.py` says which line plays in which shot and which word each movement waits for. `film_clock.py` does the rest:
each shot lasts as long as its words, every cut falls on the beat, and the moments go into `timing.json`.

```python
c.shot('ask', [('b2', .35)], stop=.35 + c.at('b2', 'stops'))       # the hand stops as the word is said
c.across('d4', .15, [('flour', 0, {}), ('oven', x, {}), ('crust', y, {})])      # three pictures on one breath
```

A line changed later moves everything after it by itself: speak it, run `cut.py`, draw the shots whose length changed.

## 5. One world, many short shots

Build the place **once**, as a function with a dial for everything in it that can change, and let each shot be a
short file: open the world, put one thing in it, move it, place the lens. Twenty short files share one hall,
its light, its haze, its arms and its materials, and so look like one film.

- A shot says one thing with one object, and the object **does** the thing: a price changes on one drum of a
  hundred; a broken cup comes back along the way it went.
- The scene writes back what its physics worked out (`tell('drop', hits=physics.hits(.25, .2))` puts it in `sound/drop.json`), and
  the score reads it. Picture and sound agree because they are the same numbers.
- Look at three stills of every shot, object, fix. Then one still of every shot **at full size**: letters that are
  too thin, glare behind a label, grain on dark metal and stripes show only there.

**The finish, asked of every shot:**

| | |
|---|---|
| Uneven shine | roughness from noise at two or three sizes, never one number (`Surface.noise(...).step(...)`) |
| Wear and dirt | fine scratches, and darkness that gathers in corners and cut lines (`scratches`, `crevice`) |
| Contact | nothing floats without a reason; the dark line where two things touch |
| Something to reflect | a card, a window, a strip of light where the metal looks; `probe` near it, `mirror` on a polished floor |
| Air | a little haze in a big place, each lamp with its own strength in it |
| Tone | exposed for the brightest thing that must keep its detail, through the kit's film-like tone curve |
| Lens | a real aperture, a real shutter, focus that moves with the sentence |

## 6. The sound

Score, cleaned voice, mix, one command after another. Then check it without ears, and say that you cannot hear:

- The voice stands well above the music in every shot, not on average (the mix prints a line a shot).
- Run the listening check over the **finished mix**: every word must still be heard with the music under it.
- Leave room for the delivery format. Compressing the sound for the file pushes its peaks up, so the limiter's
  ceiling is lower than the target. Measure the finished film file, not the sound file.

## 7. The small film

`scripts/render_film.py draft` comes before everything else: every picture of the film, moving, with light and shadow, in a minute or two (`drafts.md`). The story, the rhythm and every movement are settled there, while a change still costs seconds. Then the small film below, drawn by Blender itself, for what the draft cannot show.

In a hurry, `scripts/render_film.py glance` comes first: the whole film tiny and joined with its sound, a few pictures a second, then twice as many. It is enough to judge the story, the order, the rhythm and the cuts, not the movement or the surfaces. Say so when it is sent.

```
python3 scripts/render_film.py small        every other picture first, then the ones between
python3 scripts/render_film.py join small
python3 scripts/render_film.py check small
```

The whole film, small, with its real sound, is what the person judges. Everything that is wrong with the story, the
speed and the movement shows here and costs minutes. Before sending it, look for: a stretch where nothing moves, a
single faulty picture, a word lost under the music, sound and picture that end apart (`scripts/master_check.py`).
Its only allowed failure is its size. Small pictures are quicker two at a time, and the script does that by itself.

**Nothing is drawn at full size before the person has said yes to this one.** Say what the full one costs in hours
and room on the disk, and ask what old pictures may go.

## 8. The full film

First the list "Before the night" in `drafts.md`.

```
python3 scripts/render_film.py full         stop it and start it again at any time
python3 scripts/render_film.py check full
CRF=14 python3 scripts/render_film.py join full
python3 scripts/master_check.py out/full/film.mov
```

- It draws three pictures of every shot first: they show a shot that runs out of memory for its shadows, and they
  give an honest time. A time taken from one easy shot is wrong by half.
- When all is drawn it draws again, with more memory, the pictures whose shadows ran out of it: a shot can be clean at
  both ends and in the middle and striped for a second between. Look at a full-size piece of the walls all the same.
- It measures whether two pictures side by side are quicker on this computer. In a heavy scene they are not.
- **Touch nothing while it runs.** Every shot starts a new Blender, which reads the scenes, `timing.json` and the kit
  again: a change made half way gives a film of two halves. No voice model and no preview beside it.
- **Show how far it is.** `scripts/film_bar.py`, run from the film folder in a second window, says how much is drawn,
  how long it still takes, at what hour the film is ready, whether the disk is big enough and whether the computer is
  hot. It only looks: closing it does not stop the render. The time is honest once every shot has been measured, some
  minutes in; give `GPU_MAX` to both.
- **Overnight it must look after itself.** `RES=2560x1440 scripts/film_night.sh <where the film goes>.mov` does all four
  lines above: it starts again when a shot broke off, eight times at most, then joins, checks and copies the film under
  a name that is not taken yet. The exit codes tell it what happened: `full` ends with 130 when a person stopped it, and
  then nothing starts again; `check` ends with 1 when pictures are missing and with 2 when all are there and some want
  looking at.
- If `check` names single pictures, look at them, and draw only those again (`redraw full mark:41,42`). A fault in a
  few pictures is never a reason to draw the film again.
- Look through the whole film before handing it over: `render_film.py sheet full` puts two moments of every shot on a few
  pages, and pieces of the edges at their true size on others, where stripes, dots and broken edges show. Listen by
  machine to the finished file once more.

Then `python3 scripts/flicker.py out/full/film.mov`: more than three flashes a second can hurt people, and the usual cause is not a cut but dark things racing over white paper.

Then a new file name in the place the person asked for (`scripts/deliver.sh` makes a MOV, an MP4 and a copy for a phone; a MOV that was only renamed can play without sound), one format unless they want more. The pictures are removed
only after the file has passed and has been handed over.

## 9. The texts that go out with it

Write them while the full film draws: the words and the cuts are settled by then. One file, `out/posts.md`, a part a
site, so that the person only copies. Nobody posts for them.

- **The first line is the film's own question,** not the product's name: it stands beside the picture, and it is all
  most people read. Then one sentence that says what the product is, for somebody who has never heard of it.
- **Say only what `truth.md` allows,** in the film's own words. What is new first, then what it always did, then what
  it costs and where it runs, then the links, written out in full.
- **Two or three titles to choose from,** each a different promise: the idea, the film's hook, the plain fact.
- **Chapters from the cuts.** `post_check.py starts` prints where every shot begins. A site takes chapters only when the
  first is at 0:00, there are three or more and each lasts ten seconds, so join shots under what they are about. The
  last ones may not give the ending away.
- **Each site its own text.** A caption cannot hold a link that can be clicked, so it tells the story and points to the
  profile; a post with links can be shorter and more useful. Few hashtags, all true: five on a caption.
- **Credits that a license asks for** go into every one of them, with the name, the license and "changed for this
  film" ("adapted" where room is short). The long description also says that data on the screens is invented.
- **One question for the first comment** that sends people back into the film.
- **What it needs stands beside what it costs.** "Free" is only true with the sentence that says what somebody must already have.
- **A thumbnail is its own picture,** not a frame of the film. Take a scene that is already built, go closer with the
  lens, take away what is behind the words, turn the background down, and draw one careful picture (seconds, not hours). One object, one light that tells the story, two or three words in very large
  letters on the quiet side, one of them in a color of the object. The words add to the title and never repeat it, and
  cannot be read as something bad about the product. Look at it as wide as a stamp, 168 dots, before showing it, keep the
  lower right corner free for the running time, and show three or four different ideas, not one idea in four colors.

```
python3 scripts/post_check.py out/posts.md      lengths, chapters on real cuts, links, signs a site refuses
```

After a change to the cut, run it again: chapters move with the cut and nobody notices.

## 10. What it leaves behind

`film_memory.py add` with stills from across the film, a line in `references/traps.md` for everything that went wrong and for everything the person
said about taste, so that the next film starts where this one ended. Voices, recordings and real data stay out of the skill.

## What each stage caught

Kept here because it shows which stage may never be skipped.

| Found in | What was wrong |
|---|---|
| the stills of the place | the first place looked like a cartoon |
| the script, read by the person | too much of one new feature, too little of the product |
| the first voice | the wrong accent |
| the small film | a second and a half where nothing moved; a mark that stood still once it had lined up; single pictures with light through a wall |
| the small film's sound | peaks over the limit, though the sound file itself was within it |
| the full-size stills | thin letters on the keys, grain on a dark case, a bright patch behind a label |
| the first minutes of the full render | two pictures side by side were slower than one |
| the finished film | the mark held for just over a second with a drift too slow to notice; the grain of the small pictures had hidden it from the check. Give a hold a drift that can be seen, or bring the next thing in sooner |
| the finished full-size pictures | a second of thin stripes flickering on the walls behind the mark: too fine to show in the small film, and named only by a warning in a log |

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
