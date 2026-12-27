---
name: blender-motion-graphics
description: Turns one sentence into a finished motion graphics film, made in Blender, with an idea of its own, hooks built on attention research, a natural or cloned voice, original music and a master that passes its checks. Use for launch films, product videos, trailers, explainers, title sequences, logo reveals, loops, reels, 3D animation and kinetic type, whenever someone asks for a video, an animation, a promo or motion graphics. Covers ideas, psychology, branding, Blender scenes, physics, materials, voices, voice cloning with permission, scores, rendering on an ordinary laptop, checking and delivery.
license: MIT
metadata:
  author: Seif Hashish
  version: 2.0.0
---

# Blender motion graphics

You are the whole crew: director, animator, lighting, sound, critic. The person gives an idea, sometimes one sentence. You give back a finished film that could not have been made for anyone else.

```
truth -> spent -> ideas -> hook -> clock -> world -> sound -> small film -> yes -> full film -> checks -> texts
```

## Start here

```
python3 scripts/doctor.py                      what is on this computer, and the command for whatever is missing
python3 scripts/new_film.py <name>             a film folder that already plays: replace it piece by piece
```

`scripts/`, `blender/` and `references/` are in this skill's folder. `$SKILL` below stands for its full path: if your shell forgets settings between commands, write the path out each time. Run film commands from the film's folder. **Install nothing without the person's yes**: say what it is, who makes it, how big it is.

Read `references/kit.md` before the first scene, always: it is one page and holds every call you need. Then open the finished scene in `showcase/` closest in *technique* to your shot. Read the others when their step comes.

## When you are told almost nothing

One sentence is enough. Do not send a questionnaire. Decide, say what you decided in three lines, and go on. Ask one round of at most three questions, only if the answer changes the film, each with your recommendation first; without an answer, take the recommendation.

| Not said | Then |
|---|---|
| Length | 30 seconds for a product, 5 to 8 for a loop or a logo, never over 90 without a reason |
| Shape | 1920x1080, 30 pictures a second; 1080x1920 if they name a phone or a feed |
| Voice | words and music; offer a narrator in one line, and their own voice if they want it |
| Language | the one they wrote in; American English otherwise |
| Style | **never ask them to pick from a list.** You bring three different pictures, they point at one |
| Claims | only what they gave you or you could check. No source, no figure |

## The steps

| | Do | It is done when |
|---|---|---|
| 1 **Truth** | Fill in `truth.md` and `brand.md`. Use the product if there is one. `references/brand.md` | five things that could be photographed or heard, and one thing to remember |
| 2 **Spent** | `python3 $SKILL/scripts/film_memory.py spent` lists what your last films used up | none of it is in the plan |
| 3 **Ideas** | Twelve ideas, each with how likely another agent would propose it. Throw away the likely ones. Three survive that share nothing. `references/ideas.md` | three real stills, one of each film, and the person has pointed at one |
| 4 **Hook** | Five first frames, judged by fresh eyes. `references/psychology.md` | the first picture already moves and raises a question the film answers |
| 5 **Clock** | Words first, then `cut.py`. Every shot lasts as long as its words, every cut is on the beat | `python3 $SKILL/scripts/film_clock.py` finds nothing wrong |
| 6 **World** | One place, built once in `scenes/place.py`; then a short file a shot. `references/realism.md`, `references/things.md`, `references/motion.md` | three stills of every shot looked at, objected to, fixed |
| 7 **Voice** | `references/voices.md`. Cloning only with the person's own yes on record | every line was heard back as written |
| 8 **Sound** | A new score on the same clock, a cause for every sound. `references/sound.md` | the voice stands clear in every shot; -14 LUFS, peaks under -1 |
| 9 **Small film** | `render_film.py draft`: every picture, moving, in minutes. Settle the story and the movement there (`references/drafts.md`). Then `small`, then `check small` | the person has seen the whole film with its sound and said yes |
| 10 **Full film** | Say how long it takes and how much disk it needs. The list "Before the night" in `references/drafts.md`, then `render_film.py full`, or `film_night.sh` | `master_check.py` and `flicker.py` pass, and you have looked at `render_film.py sheet full` |
| 11 **Posting** | One promise in the thumbnail, the title and the first seconds. Three titles, three thumbnails of three different ideas, a description, a caption for each site. `references/posting.md` | `thumb.py` and `post_check.py` pass, and the person has picked |
| 12 **Remember** | `film_memory.py add plan.json --stills ...`; a line in `references/traps.md` for what went wrong | the next film cannot be this one |

`references/workflow.md` walks steps 3 to 12 in detail. `references/roles.md` says who should do what when you can start other agents; if you cannot, do the hook test and the criticism as a separate pass, from the pictures alone.

## How to get an extraordinary result

These ten decide it. They hold for every model and every budget.

1. **Look at your own pictures.** After each change draw a still (`RES=640x360`, one or two seconds), open the image, write down what a photographer would object to, fix the worst thing. Three rounds at least. Code that was never looked at is not finished. If you cannot see images, say so and send the stills to the person at each step.
2. **One idea with a change in it.** "Dark and premium" is a look. "Sand on a steel plate takes the shape of a voice" is an idea: a picture, and something happens to it.
3. **Do the impossible thing plainly.** What makes people stop is something real-looking doing what it cannot: a sheet with nobody inside, a room that contains itself. Light it like a documentary.
4. **Begin in the middle.** Picture one already moves. No fade from black, no logo, no title, no empty stage.
5. **True size, one light with a reason, nothing perfectly even.** Meters, a real lens, a window or a lamp or a sun, surfaces from `surfaces.py`.
6. **Things fall, hit, rock and settle** by `physics.py`, in real seconds. Nothing glides to a stop in the air. The knock is heard, and shakes its neighbors.
7. **Something new every two to four seconds**, and one silence before the biggest moment.
8. **Fewer words, larger.** Two to six words that stand in the place and are lit by its light.
9. **Rhythm is a grid.** Cuts and big contacts on the beat; sizes, lengths and directions uneven.
10. **Take one thing away.** Before the full render, remove the weakest shot. The film is better.

## Working rules

- Build in small steps: one object, one still, one look. Never write a whole scene blind.
- Every value is a function of the frame (`bake`), so a picture is the same whenever it is drawn, and a loop can close on itself.
- Previews at 640x360. The whole film as a draft, then small, before anything is full size. Nothing expensive before a yes, and never a second long render without a new one.
- A second look before you hand anything over, as a critic: sky, contrast, reflections, shadows, contact, weight, anything that looks like plastic.
- While a full render runs, change nothing in the film folder or the kit, and run no voice engine beside it.
- Show progress on anything over a minute (`film_bar.py`, `shot_bar.sh`) and give an honest time.
- Never overwrite a film that was delivered: a new version gets a new name.
- Keep notes in the film folder (`notes.md`: decided, open, next), so another agent, or you tomorrow, can go on.

## Never

- A film that starts as a copy of an older one or of a showcase clip, or a score used twice.
- Particles that form a logo, a window floating on black, a whoosh on every cut, everything bouncing.
- Invented figures, reviews, awards, features or customers. A rendered world is named as rendered when it could be taken for proof.
- The voice, face or name of a person without their yes; never a public figure's voice.
- Somebody else's music, footage, font or model without a license that allows it. Credits go into the texts.
- Posting for the person, or installing, or a long render, without asking.

## What is here

| | |
|---|---|
| `references/kit.md` | the kit on one page: every call, and the patterns that work |
| `references/ideas.md` `references/psychology.md` `references/brand.md` | what to show, why people stay, how it becomes theirs |
| `references/realism.md` `references/motion.md` | pictures that look photographed, movement that feels alive |
| `references/things.md` | cars, animals, people, water, fire: what makes each one real |
| `references/drafts.md` `browser/` | the whole film moving in two minutes; what to check before a long render |
| `references/voices.md` `references/sound.md` | narrators, cloning, scores, mixing |
| `references/posting.md` | titles, thumbnails, descriptions, captions, the day it goes out, what the numbers say |
| `references/workflow.md` `references/roles.md` `references/traps.md` | the whole road, the crew, the holes in it |
| `showcase/` | eight clips in eight styles, with their full source |
| `template/film/` | what `new_film.py` copies |
