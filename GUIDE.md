# Your first film

You need no Blender skills. You describe, choose and say stop. Your agent does the rest.

## 1. Give the skill to your agent

```bash
git clone --depth 1 https://github.com/Hash-7777/Opus-5.6_blender_motion_graphics_skill.git
```

- **An agent with skills:** put the folder where it looks for them (for many that is `~/.claude/skills/`, or `.claude/skills/` in a project). It finds the skill by itself when you ask for a video.
- **Any other agent** that can read files and run commands: open the folder and say *"Read AGENTS.md and make me a film."*

## 2. Let it check your computer

> Run the skill's doctor and tell me what is missing.

| Needed | Size | |
|---|---|---|
| Blender 5 or newer | about 1 GB | free, from blender.org |
| ffmpeg | about 100 MB | free |
| Python with numpy, scipy, pillow | about 200 MB | free |
| A browser built on Chromium | you probably have one | for the quick moving sketch; without it a slower one is drawn |
| A voice engine | 0.4 to 6 GB | only if you want a narrator |

An ordinary laptop is enough. All eight showcase clips were made on a small one with 8 GB of memory and no separate graphics card. Your agent has to ask before it installs anything.

## 3. Say what you want

One sentence works:

> Make a 30 second film for my bakery's new sourdough. People should want to smell it.

> A 6 second loop of my logo for the top of my site. The logo is in this folder.

> A launch film for my app, one minute, in my own voice.

What helps, if you have it: your logo file, real screenshots, one true thing nobody else can say, and where people will see the film. What does not help: naming a style. You will get three real pictures to choose from.

## 4. What happens next

| You get | You do |
|---|---|
| three stills of three different films | point at one |
| the words, and two or three voices if there is a narrator | say what you would never say |
| a moving sketch of the whole film, then the film small, with its sound | **this is the moment to be picky**: name the second |
| a time and a size for the full film | say yes, keep the charger in and the lid open |
| the film, three thumbnails, three titles, and texts for each site | pick, and post it yourself; the skill never posts for you |

A 30 second film takes an hour or two of your agent's work, and one to three hours of drawing at 1080p on a small laptop. It can run overnight, it shows how far it is, and it can be stopped and started again.

## 5. Your own voice

> I want to narrate this myself. Set up my voice.

You read one short passage, about twenty seconds, once. That is all: never the whole script. Your agent makes a copy that reads every line, in your voice, and checks each word.

- Everything stays on your computer. The recording and the copy are never uploaded and never committed.
- Quiet, soft room (a bedroom, not a kitchen). A hand's width from the microphone. Read it the way you want the film to sound.
- A copy keeps your accent. If the film needs another one, ask for a made-up narrator: describe a person, not a style.
- **Somebody else's voice only with their own words of permission for this film.** The tools keep that on record and refuse without it.
- Say in the description that the voice is synthetic.

## 6. Saying what you mean

| Instead of | Say |
|---|---|
| "make it better" | "0:07 to 0:11 is slow" |
| "more premium" | "calmer, fewer things, one color" |
| "more exciting" | "something should happen before second 3" |
| "I don't like the music" | "less busy", "lower", "no drums", or hum a film you like |
| "change the ending" | "end on the bread, not on the name" |

Everything you say about taste is written into the skill's notes, so the second film starts where the first one ended.

## 7. If something goes wrong

- **"Blender was not found."** Tell your agent where it is, or set `BLENDER` to the program.
- **The computer gets hot or slow.** Say *"use at most 80 percent of the graphics chip"* (`GPU_MAX=80`), or let it run at night.
- **The disk is full.** Ask which old pictures may go. Finished films stay.
- **It looks like every other video.** Say so. Ask for the unlikely ideas, the ones it threw away.
- **Your agent cannot see pictures.** It will send you each still and ask. Slower, still good.

## Questions

**Can I use the films commercially?** Yes. The skill is MIT and Blender puts no conditions on what you make with it. If a film uses a font, a photo or a voice engine with its own license, that license applies to that part.

**Does it cost anything?** The skill and its tools are free, and nothing is charged for each video. You need an agent, and that costs what it always costs: Opus needs a Claude plan that includes it.

**Which agent is best?** One that can look at pictures. The better it sees, the better the film.

**Can I sell films made with it, or change the skill?** Both. Keep the copyright line in the files.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
