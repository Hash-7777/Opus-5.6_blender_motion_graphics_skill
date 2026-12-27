# Making a rendered shot look photographed

For shots built in Blender with `blender/bl_kit.py`. `showcase/` holds eight finished ones to read, not to reuse. `references/kit.md` lists every tool with its call.

## When to use it

Use a built world when depth, light or matter tells the story: a result becoming a real object, parts that make sense from one place, a scale the eye enjoys. Use the recorded app when the point is proof. Mix them: `display('take/0001.png', width, frame, take=(frames, first))` plays a real recording on a screen standing in the room, and its light falls on the desk.

The 3D has to say something true. Before building, finish this sentence: *this shot is in 3D because ...* If the answer is "it looks better", cut it.

## What makes the eye believe

In the order that matters. A shot that looks computer-made is nearly always failing one of the first three.

1. **One light with a reason.** A window, a sun, a lamp. Out of doors `daylight(up, turn)` (`blender/daylight.py`): a sun 6 to 15 degrees high and from the side draws every edge. Then a weak second one so shadows are not black. Move it or let it change: a sun crossing a wall and a bulb coming on are the cheapest believable movement there is.
2. **True size and a true lens.** Build in meters. 45 to 85 mm for things on a table, 28 to 40 for places. Let the aperture follow: a small thing close up has a shallow field, a courtyard does not.
3. **Nothing is even.** Take surfaces from `blender/surfaces.py`, or build one with its `Surface`: color, shine and relief vary together, at three sizes at once (across the room, at arm's length, nose to it), and each has a history: thrown, brushed, handled, damp at the foot. Every edge is rounded, by a millimeter on small things, while flat faces stay truly flat.
4. **Things touch and hold each other.** A floating part needs a rod, a wire or a hand. Contact shadows, a foot under a screen, coffee in the cup.
5. **A few ordinary things nearby**, for size, out of focus, in colors from the same family.
6. **Thin things let light through**: china, paper, leaves, cloth (`china`).
7. **Bright pictures.** Expose for the brightest thing that must keep detail. If most of the frame is near black, light the place, not the product.

## Movement

- Every value is a function of the frame through `bake`, so a frame always draws the same picture.
- `ease` for cameras. For **things**, `blender/physics.py`: they fall, strike, rock, swing and settle by the real equations, in real seconds (`sec(f)`). A thing that glides to a stop in the air reads as a cartoon. Keep `land` for lettering and flat graphics.
- **A knock goes somewhere.** What lands shakes what it lands on: the coffee ripples, the screen trembles, the camera feels a millimeter of it. Keep one list of knocks (when, how hard) and feed them all from it, and the sound too.
- Nothing stays perfectly still outdoors, and nothing sways for ever: every movement dies away at its own rate, tall things slowly, short things quickly.
- Motion blur stays on (a half-frame shutter; in bright sun a phone is faster: `scene.render.motion_blur_shutter = .22` for slowed time, or drops and wheels turn to mush). It is most of what makes movement look filmed.
- One camera move with a purpose: it ends where the idea becomes clear. Move the focus as well; shifting it from the real screen to the real thing tells a story with no words.
- Judge every third frame as a moving picture before rendering the rest. Too slow is the usual fault: `PACE=1.3` quickens cameras and `ease`, while anything timed with `sec(f)` keeps its true speed.

## Tools for matter

`blender/matter.py`: wear on edges (`S.edge()`), dirt in folds (`S.hollow()`), brushed shine (`brushed`), light in and through thin things (`under`, `through`), paint (`lacquer`), one sheet of glass (`pane`), a road (`tarmac`), the color of distance (`air`), blocks and skins without a hard corner (`form`, `skinned`), a real badge (`badge`). What each kind of thing needs to stop looking like a toy: `things.md`.

Two layers that nearly touch flicker in small blocks: leave four tenths of a millimeter between them. Things that shine by themselves keep their color up to a strength of about 5; above 10 they burn to white.

## Look, object, fix

Render three frames (start, middle, end) at half size and few rays. Look at them as a photographer would and write the objections down. Before any long render look at one frame of every shot at full size too: thin letters, grain on dark metal and a glare behind a label show only there. Typical ones, with the fix:

| Seen | Fix |
|---|---|
| The subject is cut by the frame | shorter lens or aim lower; check the first and last frames, not only the middle |
| A light comes on and little changes | bring a wall or a table closer to it, let the shade glow, lower the room light |
| Crumbs of a cut-up mark hang in the air | grow the cuts along the strokes (`trace_mark.py --cells`), one rod a part |
| Glare over a screen or a picture | rougher picture faces, larger softer lights, lights that ease off as it is to be read |
| Metal looks like plastic | something to reflect: a sky, a warm wall, a strip of light; then a finer bump |
| Tiles or boxes look like pillows | the flat faces are being shaded round: flat faces flat, only the rounded edge smooth |
| Metal looks like painted card | it faces an empty sky: put something behind the camera for it to look at, dark openings beside light walls |
| Shadows are only soft smudges | one small far light through something with a shape (a window, a branch), plus the weak wide one |
| Fine texture is gone from the soft parts | the noise cleaner ate it: `CLEAN=ACCURATE`, more rays, and put the texture in the color, not only in the relief |
| A thing with no visible means of support or power | a rod under its center of weight, a cable, a hinge |
| Water that only shimmers | rings where something fell, at the speed water allows, and its light on the nearest wall |
| A clean plate on a clean floor | second tone, bump, a neighbor, a shadow from something outside the frame |

Then check the physics on its own, before any full render: play the shot small and quick, and step through the frames around every landing. Ask of each thing: what lets it go, what stops it, where does the energy go, what else would have moved?

## Big dark places: halls, stations, night

- **Haze goes gray** when a strong sun shines through it: black sky turns to fog. Each lamp has its own strength inside the haze (`volume_factor`); give the sun a little, the ceiling almost none, and a sun that lights only the far scenery none at all.
- **Two suns, two worlds.** A planet outside the window needs its own light. Put it in its own collection and link one sun to it and one to the hall, or the sun that suits one burns the other.
- **Dark metal needs pale things to look at.** Struck gold facing a dark room is brown: a soft card behind the lens, a little to one side, so half the relief catches it.
- **Letters over a busy window cannot be read.** Tip the view down until a plain dark floor is behind them, and open the lens so the floor's lines melt.
- **A machine is judged by its joints and its hand.** A seam takes the shell's own round section, a hair larger (a `lathe` ring around it, for example); a flat plate used as a seam shows its corners from every other side. Give each joint a sunk cap with bolts, the hand a rounded head, open ribs, links with pins and ribbed pads, and one material for all its lights, so that cool, red and green can say moving, stopped and allowed. Look at it close from four sides before it goes into a film.
- **A robot arm must be able to get there.** Work its joints out from where its fingers should be, for every frame. If it falls short, its foot stands too far away: measure from shoulder to wrist and move the foot, not the target. Start the search from many poses and keep the one with the least twisted joints. Give it the habits of a machine: a hard stop, one small rock, the faint tremor of a motor that is holding.
- **Grip a turning thing at the two points it turns about.** Then the fingers may close on it while it spins, and its face stays free for the lens.

- **The Earth is a photograph.** Made of noise it is any planet. A public-domain picture of the whole globe, and a sharper one laid over the place the film goes down to, faded in at its edges; the weather over it may be made. Turn it so that the window shows a coast people know. Say where the picture comes from if its terms ask for it.
- **City lights: a map says where, points say how.** A night photograph is soft from near. Use it as a chance map, throw fifty thousand small points by it, of very different brightness, and keep a second channel with the moment each one is lit.
- **Night from orbit.** The sun goes under the edge of the world, not out. The air is dark blue on the night side, orange where the sun stands just behind it. Lamps for things in the foreground must be linked to those things only, or they light a desert.

## A small camera in somebody's hand

It breathes: a few slow sines on place and aim, a little more turn than travel, never at rest (three sines of unrelated speeds, half a degree at most). It sees deep, because its sensor is small: nearly double the f-number a big camera would have. Its picture is soft in contrast and firm at the edges: a gentler view transform while drawing, then once over the joined film a small glow round what is bright, a little sharpening, fine grain (`look.txt`, read by `render_film.py join`). Shots that continue each other share one sway.

## Things held, things people own

- **A grip is two surfaces that touch.** Bring the hand down along the thing's own axis, set the gap to the width at the height of the pads less half a millimeter, keep handles clear of the fingers, and close in time with a small stop.
- **Known objects have known sizes.** A laptop is 312 by 221 by 11 millimeters, its keys sit 19 apart and go down one. Real rows with their real widths and legends, a glass plate, a thin black frame, a hinge, holes for the sound: then nobody asks what it is. No maker's mark.

## Taken apart

An exploded view is made of true parts, not of slices. Give each piece the way it would really go: bolts out of their plate and outward, rings and plates along the joint's axis, shells back along the arm, pads off the fingers, a coin into two faces and its rim. They leave in order, let go with a click, swing a little past their place and breathe; they come home last one first, faster and faster, and the smallest close at the end. The empty space between the pieces is what makes it readable: twice what looks right on paper (`showcase/watch/scene.py`).

The order of the looks matters as much as the order of the parts: real, lines, open, close, gray, color (`motion.md`).

## The product's mark

`python3 blender/trace_mark.py logo.png mark.json` turns the real file into outlines Blender can pull into solid shapes; `--cells 13` cuts it into connected parts. Use it as given: change its material and its light, never its drawing.

## Time, memory and storage

Two engines draw the same scene file. Start with the quick one; most shots never need the other.

| | `ENGINE=eevee` (the default of `render_shot.sh`) | `ENGINE=cycles` |
|---|---|---|
| How | the graphics chip draws the frame at once | follows light ray by ray |
| Cost at full size on a small computer | a few seconds a frame, a third of the memory | several to many times longer |
| Weak at | light that bounces, light through thin or clear things, reflections of what is out of the picture | time |
| Use for | rooms, products, places with few clear things; and always the first small preview | everything whose subject is paint, water, glass, skin, fire or daylight; whole films too, with the settings below |

### A whole film, ray traced, on a small computer

It can be done: 1,374 ray traced pictures at 1920x1080, with a car, a town, water and an explosion, took just under eleven hours on a laptop with 8 GB, about 28 seconds a picture. (The 366 pictures of the same film that were made of lines came out of the browser in minutes.) What made that possible, in the order of what it saved:

1. **Few rays and a good noise cleaner.** `render.json`: `{"*": {"engine": "cycles", "rays": "real"}, "blast": {"rays": "fire"}, "splash": {"rays": "water"}}`. `real` is 11 rays a pixel; held against 80 rays, a test picture was one step in 255 away. The cleaner also looks at the clean color and the slope of every surface (`CLEAN=ACCURATE`), so texture stays. What it does eat is weak texture: make stones and grain a little stronger than you think.
2. **`quick()` before `go()`** leaves out work nobody can see: small glowing things no longer count as lamps, the sky is drawn once and not for every ray, relief in layers becomes one, a hundred puffs of smoke become one box, five bounces instead of seven.
3. **Haze as a color, not as a volume.** `air()` turns far things into the color of the air. A real volume over a landscape costs more than everything else together. Keep real volumes for smoke and fire (`thin_air`).
4. **Light that has a way out.** Every closed glass costs a skin each way. A window is one sheet (`pane`), not a box. Only the shot with drops at the lens gets ten bounces (`"rays": "water"`).
5. **One Blender at a time,** and nothing kept between pictures: on 8 GB the second one halves the speed of both.

Before the night: one picture of **every** shot at full size, its seconds written down, times its length. The slowest shot decides the evening. The first pictures of each shot are looked at while the rest draws, and `check` finds the picture the cleaner missed.

What the ray engine gives for nothing, and the quick one has to be told: light under a car from a sunny road, the red of the paint on the ground beside it, the sky in a wet road, true shadows of clear things. What it does not give here: rings of light thrown by glass and water (switched off, they are noise at 11 rays). Paint them with a lamp.

### What the quick engine must be told

Each of these stands in the showcase scenes (`QUICK` is true when it draws):

- **What shiny things see behind the lens**: `probe(place, reach)` near them, `mirror(place, width, depth)` on still water or a polished floor.
- **Light that has bounced**: a weak wide light where the bounce leaves (under a lampshade, by a sunlit wall). If its middle sits inside an object, switch its shadow off, or that object blocks all of it.
- **China, paper and leaves**: `china(..., lamp=...)` makes them shine by themselves; light passing through comes out as grain.
- **Clear water**: draw the floor in the water, bent by the swell.
- **Shadows under open sky** come out too light: lower the sky, not the sun.

Then render one frame with each engine, put them side by side, and correct the quick one until the difference no longer matters.

- **Preview everything first**: `RES=640x360 SPP=6 STEPS=1` plays whole shots in minutes. Look for dead stretches, jumps and landings there, never in the full render.
- **Let the computer choose the work**: with `SPP=auto` (the default) `render_shot.sh` first runs `scripts/plan_render.py`. It draws three frames of every shot lightly and then twice as carefully, compares them the way an eye would, and gives the careful drawing only to the stretches where a difference shows. It prints the minutes for each shot and the whole film before the long render starts. Tell the person that number.
- **Keep the disk free**: `CLIP=1` turns each shot into a clip as it finishes, counts its frames, and only then removes them.
- With `cycles`, most of the cost is the surfaces, worked out again for every ray. `NOISE=0.13 SPP=20` with the noise cleaner could not be told from twice the rays; compare again on a new scene. Keep persistent data off on a small machine: it filled the memory and doubled the time.
- The first run on a machine prepares the graphics chip and can take a minute or two. It is not the scene.
- Time a frame of **every** shot at full size, add them up, and tell the person before starting; the wide shots cost several times the close ones. A render can stop and go on; `scripts/shot_bar.sh` shows how far it is. One render at a time, and no voice model beside it.

## Honesty

A built world is an illustration. A result shown in it keeps the shape the product really gave, the screens in it are real, and the end card or the description says the scene was rendered.

## On any computer

A film must come out of an ordinary laptop. Plan for the weakest computer in the room, not for a large graphics card: a small, light film that is finished beats a heavy one that never is.

- **Ask the computer, not the person.** `python3 <skill>/scripts/plan_render.py name:frames ...` reports the memory, the free disk and the real minutes. `--minutes 45` (or `MINUTES=45` for `render_shot.sh`) fits the film into that time: first the careful drawing goes, then the picture is drawn smaller and enlarged into the clip. It always says what was given up, and never drops a frame.
- **Let it run beside other work.** The render goes shot by shot, at low priority, and can be stopped and started again at any moment; finished frames and clips are kept. Never run a voice model beside it on a small memory.
- **Spend where the eye is.** Soft wood, cloth and walls need almost no samples; sparkling metal and moving water need twice as many. That is why each shot is measured by itself.
- **What costs time, in order:** samples, then the number of pixels, then surfaces worked out by the scene (each bump is worked out three times). Reflections and saving the file cost little: leave them on. Shadows cost little with two or three lamps and most of the picture with ten: see below.
- **When a picture costs more than two or three seconds, measure before changing anything.** Draw the same frame with one thing switched off at a time (samples, shadows, movement blur, haze, reflections, half the size). In a long hall with twelve lamps, shadows took four fifths of the time; joining a thousand loose bolts into a few hundred parts changed nothing. Then switch off the shadows nobody can see (the far lamps, the sun that lights only a planet), and ask `gi_cubemap_resolution` for 256: the same picture in little more than half the time. At 128 the gold went dark, so stop there and compare the pictures side by side.
- **Through the night, on somebody's own computer.** `GPU_MAX=90` lets the graphics chip rest after every picture, a ninth of the time it has worked, and longer when a Mac says it is hot; the time grows by a tenth. Say how long it will take, that the charger stays in and the lid open, and that it goes on by itself: `scripts/film_night.sh` starts it again if a shot breaks off, and only a stop by hand ends it (exit code 130). Measure the load for a minute at the start instead of trusting the number. To know what to promise: a film of 4,620 pictures at 2560x1440, a hall full of reflections with haze, took 4 to 9 seconds a picture on a small Mac with 8 GB, 20 for the one shot that needed the most careful drawing, and 3.7 MB of disk each: with the rests a little under nine hours, and 17 GB. A person can watch it on `scripts/film_bar.py`.
- **One at a time, or two?** Two frames side by side are quicker only while one of them leaves the graphics chip waiting. A heavy scene at full size fills the chip by itself; then two hold each other up, and the film is finished later than one at a time. It cannot be guessed from the scene, so `plan_render.py` and `render_film.py` measure it before a long render (`JOBS=1`, `LANES=1` or `2` set it by hand). Never a third, and never a preview or a voice beside them.
- **Know when to stop looking for speed.** Once the lamps nobody sees have lost their shadows, switch each effect off once more, one at a time, on a full-size frame. When every one of them saves next to nothing or can be seen to be missing, the cost is the place itself: leave the picture alone, let it run overnight, and say how long it takes.
- **A stronger computer for hire** is worth thinking about for four times the pixels or twice the frames, not for a film that is ready by morning. Untried here: draw ten pictures on it first, count the hours of copying, and never mix two computers inside one shot, because two graphics chips need not draw the same picture.
- **Build light.** One shot of a hundred frames with a slow camera costs a third of three hundred. Share one mesh between copies, keep surfaces made by the scene instead of large pictures, light with few lamps, and cut on the beat instead of holding.
- **Without a usable graphics chip** the planner says so and measures the ray engine on the processor instead. Then keep built worlds for one or two hero shots, and carry the rest with flat drawn shots in the manner of `showcase/flat`, which cost half a second a picture. A single frame drawn well, with a slow move over it, can be a whole shot.
- **What differs between systems.** Clips and delivery files are made by the system's encoder on a Mac and by ffmpeg elsewhere (`scripts/clip.sh`). The listening check (`hear.swift`) and the two newest voice engines need an Apple computer; `kokoro` reads on any processor. On Windows run the scripts in the Bash that comes with Git.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
