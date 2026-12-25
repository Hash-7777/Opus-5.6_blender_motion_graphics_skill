# For any agent

This folder is a skill: instructions and tools for making motion graphics films in Blender. It is not tied to one model or one program. If you can read files, run commands and, best of all, look at pictures, you can use it.

1. Read `SKILL.md`. It is the whole method on two pages.
2. Run `python3 scripts/doctor.py`. Fix what it names, after asking the person.
3. Run `python3 scripts/new_film.py <name>`, build the starter as it is (three commands, about two minutes), and only then change it.
4. Follow the twelve steps. Open a guide in `references/` when its step comes, not before.

| If you | Then |
|---|---|
| have a small context window | read `SKILL.md` and `references/kit.md` only; keep `notes.md` in the film folder and re-read it instead of the conversation |
| cannot look at images | send the person each still and ask one question about it; lean on `film_memory.py look`, `flash_scan.py`, `pace_review.py`, `master_check.py` |
| cannot start other agents | do the hook test and the criticism yourself in a fresh pass: only the pictures, no plan in sight |
| have a time limit on commands | draw in the background; every renderer here can be stopped and goes on where it was |
| lose the thread | the film folder is the memory: `truth.md`, `plan.json`, `cut.json`, `notes.md` |

A scene is an ordinary Python file that Blender runs without opening a window:

```
KIT=$SKILL/blender RES=640x360 SPP=8 blender -b --factory-startup --python scenes/open.py -- stills 1,45,90
```

The pictures land in `stills/`. Look at them before writing the next line.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
