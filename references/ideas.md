# The idea room and the hook test

How a film gets an idea nobody has seen from this skill before, and an opening people stay for.
Weights as in `psychology.md`: **strong**, **fair**, **lore**.

## Why ideas come out the same

- One model asked an open question gives near copies of its own answer, and different models give each other's (a study of 26 thousand open-ended questions, shown at a leading machine-learning conference in 2025). (Strong)
- Asking for several answers *with how likely each is*, and choosing among the unlikely ones, gave 1.6 to 2.1 times the variety in creative writing, without making the answers less accurate. More capable models gained more. (Strong)
- Left alone, a brief comes back with the same look run after run, and banning that look only moves it to the next default. Something from outside breaks the pattern: the product's own world, a real object, a picture the person gives. (Fair: what happened again and again while this skill was made.)

## 1. Fill the room with things from outside

Write down, before any idea:

- **Five true things**: what the product really did in a real run, as things you could photograph or hear. "It made a desk lamp from three words" is one. "Powerful AI" is not.
- **Its world**: what the people who use it touch all day; the materials, places, sounds and hours of that life.
- **What is spent**: the output of `python3 scripts/film_memory.py spent`.
- **One stranger**: a field with nothing to do with software (glass blowing, harbor cranes, pastry, stage magic, bird rings), picked by drawing a random page of any reference work, not by choosing.

## 2. Twelve ideas, then throw the likely ones away

Ask for twelve one-line ideas, each with a number: how likely it is that anyone asked for this film would propose the same thing. Drop everything above one in ten. Drop everything that would still work with another product's logo. Drop everything the film memory has seen.

An idea is one sentence with a picture and a change in it: *loose brass strokes stand in a pool, and from one place only they draw the mark.* A look ("dark and premium"), a list ("show the ten features") or an effect ("particles form the logo") is not an idea.

## 3. Three films, not three titles

Take the three survivors that differ most. Each gets all ten traits of the film memory, in plain words, in its own `plan.json`, and passes `film_memory.py check`. Make one the bold one you would not have picked first. For each, build one real still of its strongest moment, in the medium it will be made in: a Blender frame for a Blender film. Words and mood boards do not show what a film will look like.

Show the person the three stills with two sentences each, the recommendation first. They choose the film; the look and the sound come with it.

## 4. The hook test

What is known:

| Finding | Weight | What to do |
|---|---|---|
| In an eye-tracking experiment with online video ads, surprise gathered attention best and joy kept people watching; the speed of the rise mattered more than its height. | Strong | Put a surprise in the first two seconds and the first small pleasure (a thing clicking into place, a light coming on) by the fifth. |
| Several short pleasures held people better than one long one. | Fair | Space the rewards; never save everything for the end. |
| Headlines that hold back the answer did well in some studies and badly in others; laboratory and field results disagree. | Strong that it is mixed | Never rely on a teasing line. Show something that raises a question, then answer it. |
| Films built on a real result were watched far more than films built on effects. | Fair: one large project's own figures | The opening surprise is something the product did. |

So openings are tested, not chosen by rule. Draw five first frames as real stills, each from a different kind: **a thing doing what it should not**, **a result with no explanation**, **a scale the eye gets wrong**, **an action caught half way**, **a true sentence nobody expects**. None may match an opening the film memory holds.

Give the five stills, in random order and with nothing else, to a fresh reviewer. For each it writes what it thinks it is seeing, what it wants to know next, and the second it would leave. Keep the one where the question is sharpest *and* the film answers it. Then render its first three seconds in motion before building anything after them.

A frame that passes: already moving, one subject, bright enough to read on a phone in daylight, understood with the sound off, no logo, no title card, no typing into an empty box.

## 5. Something new every few seconds

After the opening, write the film as a row of questions and answers: each shot answers the last question and raises the next. Mark the second each reward lands. A stretch of more than five seconds with neither is cut or rebuilt. Vary the size of things (a macro after a wide), the direction of travel and the length of shots; three shots in a row of one kind is a list.

## 6. Open loops

A loop is a thing begun and visibly not finished. It is a tool for wanting the next second, not for being remembered.

| Finding | Weight | What to do |
|---|---|---|
| Taken together, the studies of interrupted tasks show no better memory for the unfinished ones, but a general urge to go back and finish them (review of many studies, 2025). | Strong | Open a loop to make people stay. Never claim it makes a message stick; say the message plainly for that. |
| Changes can go unseen with no cut or flicker to hide them, when they come slowly enough not to catch the eye. | Fair: a well-known study, seen here only in part | A room can change behind a thing the eye is asked to follow, in one unbroken shot. Show it afterward, or it was only a trick. |
| Loops make people watch a video longer. | Lore: one small test by a company on its own videos; no controlled study found | Use them because the film is better told that way, and do not quote a figure. |

How they are built:

- **Make the loop a thing, not a sentence.** A hand that reaches for a coin and is stopped a finger away needs no words, works with the sound off, and is asked again each time the hand is seen.
- **Two loops at most**, opened in the first fifteen seconds. One can be counted ("eleven things changed, you will find ten"): the viewer keeps score.
- **Keep the missing thing in plain sight.** The eleventh change hangs in the back of every shot. Finding out that it was there all along is the reward; pulling it out of a hat is a cheat.
- **Close every loop inside the film**, the big one first and the small one last, on the final beat. A loop left open to sell something is a trick on the viewer.
- **Tie the loop to the product's one idea.** The hand may not take the coin because the product asks first. If the loop would fit any product, find another.

## Sources

- Ghibellini and Meier, a meta-analysis of interrupted and resumed tasks, 2025 (abstract): ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html
- Simons, Franconeri and Reimer, Change blindness in the absence of a visual disruption, Perception 29, 2000 (summary only; read it before leaning on it)
- Artificial Hivemind, open-ended homogeneity of language models, 2025: arxiv.org/abs/2510.22954
- Verbalized Sampling, 2025, published 2026: arxiv.org/abs/2510.01171
- Teixeira, Wedel and Pieters, Emotion-induced engagement in internet video ads, Journal of Marketing Research, 2012
- When curiosity gaps backfire, Scientific Reports: doi.org/10.1038/s41598-024-81575-9

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
