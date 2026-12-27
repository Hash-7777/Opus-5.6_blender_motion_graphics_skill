# Posting: title, thumbnail, description, captions

A film nobody opens was not made. This is step 11: written while the full film draws, checked by `scripts/post_check.py`, posted by the person and never by you.

```
python3 scripts/post_check.py new > out/posts.md            an empty file with every part, to fill in
python3 scripts/thumb.py make still.png "GOT ONE." out/thumb-a.jpg        words on a picture, and the tests a thumbnail has to pass
python3 scripts/thumb.py sheet out/thumb-*.jpg out/thumbs.jpg                   all of them large, small and as wide as a stamp, to choose from
python3 scripts/post_check.py out/posts.md                  lengths, chapters on real cuts, links, repeated words
```

## One promise in three places

The thumbnail, the title and the first three seconds of the film make **one** promise together. The picture shows it, the title names it, the film keeps it at once. Somebody
who clicks on a car coming out of the water and sees a logo first is gone, and a site notices that before you do.

- Write the promise as one sentence before anything else: *an old man catches a sports car*. If it needs an "and", it is two films.
- **The picture and the title never say the same words.** Together they make a question neither asks alone: the picture shows a car on a fishing line and says GOT ONE, the title tells who and how. `post_check.py` finds words that stand in both.
- Everything in both can be seen in the film. A picture may gather two moments into one; it may not show a thing that never happens.

## Titles

Give three, each another kind of promise, and say which one you would take and why.

| Kind | Pattern | When |
|---|---|---|
| **The odd event** | He went fishing and caught a sports car | the film has a story. Nearly always the best one |
| **The unlikely fact** | I typed a film into Blender. It cost $0 in credits. | a number that surprises and is true |
| **The plain result** | Words in, film out: a free motion graphics skill | people already look for it by name |

- **The hook stands in the first 45 letters;** phones cut the rest. The product's name comes after it, behind a bar: `hook | what it is`. That half is for search.
- Things one can see beat words about quality. *Sports car, fish, fire* work. *Amazing, ultimate, next level, game changer* do not, and neither do capitals from end to end.
- Leave one thing out, not everything. A title that says what it is about and holds back how it happened pulls; one that holds back both annoys (psychology.md, the curiosity gap).
- Read it as a tired person on a phone between two other films. Then read it as an expert who looks for a lie. It has to survive both.

## Thumbnails

**A thumbnail is its own picture.** Show three different ideas, never one idea in three colors:

1. **The impossible moment.** The one picture of the film people will tell others about, made simpler: a car on a fishing line.
2. **The change, half way.** One thing that is still the other: it was a fish.
3. **The number.** The hero of the film and one large true figure.

How to build one:

- **One subject, a third to a half of the picture,** cut by nothing important, looking or moving into it. A second thing only if it explains the first (the old man explains the car).
- Start from a finished still, not from a new render: go closer, clear what stands behind the words, calm the ground. On a Mac `scripts/lift.swift` cuts a subject out of a still, so
  two moments can stand in one picture; anywhere else let Blender draw the subject alone on nothing. Then give it what binds it to its new place: the same light from the same side,
  a shadow or a mirror picture below it, something of the place in front of it (spray, grass, smoke). A thing with nothing in front of it floats.
- **One to four words,** as tall as a fifth of the picture, on the quiet side. In the color of the film's own lettering, with a dark edge. No second line unless it is the unit of a number.
- More contrast and color than the film, about a fifth more: it stands among loud neighbors. No arrows, no red circles, no surprised face that is not in the film.
- **Nothing in the lower right corner:** the running time covers it. Nothing important in the outer twentieth.
- **The stamp test.** 168 dots wide: can one say in a second what it is? Then in gray: does the subject still stand out?
- Size: 16:9, 1280x720 at least, larger if the still is larger; under 2 MB passes everywhere.

When the site offers a test of several thumbnails, give it the three ideas. It decides by the time people watch, which is right: a picture that is clicked and left is a bad one.

## Description

Only the first two lines are seen before "more". They do all the work.

1. **The hook again, as a sentence,** and what this is, for somebody who has never heard of it.
2. **The link,** written out in full, in the third line at the latest.
3. What is new, in short lines, each one something a person can do now.
4. What it always did. What it costs **and what somebody must already have**. How the film was made: the machine, the hours. True numbers from the render, not from memory.
5. Chapters (`post_check.py starts` gives the cuts). Names that make curious and do not give the ending away.
6. One request, once: a star, a follow, a question. Then who made it, and every credit a license asks for.
7. Three to five hashtags at the very end. A site shows three of them near the title and ignores all when there are more than sixty.

The words people would type to find it stand in the first two sentences as part of real sentences. A row of keywords is against the rules and helps nobody.

## Captions

Every site gets its own text. The same one everywhere reads like an advertisement.

**The first line is everything.** About 125 letters stand there before "more", in some places half of that. It is the story's first sentence, not a greeting and not the product's name.

| Part | Do | For example |
|---|---|---|
| 1 Hook | two short sentences that do not belong together | An old man went fishing. He caught a sports car. |
| 2 Turn | what makes it matter | No camera. No studio. The sea, the fish, the fire: all of it began as words. |
| 3 What it is | one sentence for a stranger | This is the teaser for V2 of my free Blender skill. |
| 4 Proof | one figure that can be checked | One laptop with 8 GB, less than 12 hours. |
| 5 Truth | what it needs | You need a plan that includes the model. |
| 6 A reason to look again | one small thing hidden in the film | The car winks at you once. Tell me the second you saw it. |
| 7 Where | the profile, if links cannot be clicked there | Link in my profile. |

- **Part 6 is the strongest and the most forgotten.** Hide one detail in every film while you plan it (ideas.md). A real question about it brings second viewings and comments that no "what do you think?" ever brings.
- A post on a site where links work is shorter: hook, what it is, link, one line of proof.
- At most five hashtags on a caption, all true: two for the craft, two for the subject, one for the community. More than five may be cut or refused.
- Short lines and empty lines between them. People read captions with the thumb.
- **The first comment** is yours, pinned: the hidden detail again, or the link with one sentence on how to begin.

## Short pieces of the same film

Cut two or three upright pieces of 10 to 25 seconds, each with its **own** hook in the first picture, ending where the long film gets good. Give each its own first line. They go out one a day after the film, not with it.

## The day it goes out

1. What the film points to is live and works: open every link yourself, on a phone, not signed in.
2. The film is up but not listed. Title, description, thumbnail and chapters are in. Play it once from the site itself, with sound.
3. Its link goes where it belongs (the page, the release notes). Then the film is made public, then the captions follow.
4. The person stays for the first hour and answers. Prepare five answers with them: what does it cost, does it run on mine, is this really from words, how long did it take, can I use it for work. Honest and short, also when somebody is rude.

## Afterwards

| What the numbers say | What to change |
|---|---|
| shown often, opened seldom | the thumbnail first, then the title. One of them at a time, and wait two days |
| opened, and left in the first seconds | the promise was another one than the opening. Change the thumbnail to what the film really shows first |
| watched, nobody follows the link | the request comes too late or too small; put the link into the first comment and the third line |
| one second where many go back | that is your next thumbnail and your next short piece |

Write what worked into `film_memory.py`, so that the next film begins there.

## Never

- A claim that is not in `truth.md`, or "free" without what somebody must already have.
- The name of a rival. Name the pain instead: credits for every video, waiting, a camera.
- "Like if you agree", false hurry, a prize nobody gets, a question whose answer nobody wants.
- That the film shows real footage. Say it was made, and with what: that is the part people admire.

## Sources

- Titles 100 letters, descriptions 5,000: support.google.com/youtube/answer/57404. Hashtags, three shown and none above sixty: support.google.com/youtube/answer/6390658
- Thumbnail sizes: support.google.com/youtube/answer/72431. Testing up to three, judged by watch time: support.google.com/youtube/answer/13861714
- When curiosity gaps backfire: doi.org/10.1038/s41598-024-81575-9
- The rest is experience from these films, not research. Where your own numbers say otherwise, believe them.

Limits change. When a site refuses something, believe the site and correct `post_check.py`.

---

By Seif Hashish. Part of the Opus 5.6 Blender Motion Graphics Skill, MIT License.
