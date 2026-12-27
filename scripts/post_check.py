#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Checks the texts that go out with a film before anybody pastes them, against the film itself.

  cd <film folder>; python3 <skill>/scripts/post_check.py out/posts.md          exit code 1 when something is wrong
  python3 <skill>/scripts/post_check.py starts                                  every shot's start, to write the chapters from
  python3 <skill>/scripts/post_check.py new > out/posts.md                      a file with every part in it, to fill in. How to write them: references/posting.md

The file has one part a site: "## YouTube" with "### Title", "### Thumbnail" (the words on it), "### Description", "### Tags"; "## Instagram"; "## Facebook".
Chapters are lines like "0:31 What happens there". Checked: the lengths a site accepts, chapters a site takes (the first
at 0:00, at least three, rising, ten seconds each) that start on a cut of this film (cut.json) and lie inside it, links
written out in full, signs a site refuses, long dashes and emoji, names nobody filled in, words the thumbnail and the title both say,
and whether the hook stands where people still see it. Lines marked 'look' are advice, not a fault.
"""
import json, os, re, sys
TITLE, TEXT, TAGS, CAPTION, CAPTION_TAGS, SHORTEST, NEAR = 100, 5000, 500, 2200, 5, 10, 1.0
HOOK, FOLD, THUMB, MANY = 45, 125, 4, 60          # letters of a title a phone shows; of a caption before "more"; words on a thumbnail; hashtags after which a site ignores all
EMPTY = """# Texts for [the film], to paste

Hold until what the film points to is public. How to write each part: references/posting.md

## YouTube

### Title
1. [the odd event, as a sentence] | [what it is]
2. [the unlikely fact, a true number] | [what it is]
3. [the plain result, as people look for it]

### Thumbnail
[one to four words that the title does not say]

### Description
[The hook again, as a sentence, and what this is for a stranger.]

[Where to get it]: https://

NEW
- [what somebody can do now]

WHAT IT COSTS
[The price, and what somebody must already have.]

HOW THIS FILM WAS MADE
[The machine and the hours, from the render.]

0:00 [chapters: post_check.py starts prints the cuts]

[One request.]

Made by [your name]

#[craft] #[subject] #[community]

### Tags
[words, people, type]

## Instagram
[Two short sentences that do not belong together.]

[The turn.]

[What it is, in one sentence.] [One figure that can be checked.] [What it needs.]

[The small thing hidden in the film, as a question.]

Link in my profile.

#[craft] #[craft] #[subject] #[subject] #[community]

## Facebook
[Hook.] [What it is.] https://
[One line of proof.]

## First comment
[The hidden thing again, or how to begin.]
"""
def cut():
    try: c = json.load(open('cut.json')); return [(s['name'], s['start']) for s in c['shots']], c['frames'] / c['fps']
    except (OSError, ValueError, KeyError): return [], None
def clock(t): return f'{int(t) // 60}:{int(t) % 60:02d}'
def part(s, head, level):
    m = re.search(rf'^{"#" * level} {head}\b[^\n]*\n(.*?)(?=^#{{1,{level}}} |\Z)', s, re.M | re.S | re.I); return re.sub(r'^---\s*$', '', m.group(1), flags=re.M).strip() if m else None
def tags(s): return re.findall(r'(?<![\w/&])#\w+', s)
def main(path):
    s = open(path, encoding='utf-8').read(); bad, good, look = [], [], []; shots, whole = cut()
    def rule(ok, yes, no): (good if ok else bad).append(yes if ok else no)
    y = part(s, 'YouTube', 2)
    if y:
        t = [re.sub(r'^(\d+\.|-)\s*', '', l) for l in (part(y, 'Title', 3) or '').splitlines() if l.strip()]; d = part(y, 'Description', 3) or ''; g = part(y, 'Tags', 3) or ''
        rule(t and max(map(len, t)) <= TITLE, f'{len(t)} titles, the longest {max(map(len, t), default=0)} of {TITLE} letters', f'a title is missing or longer than {TITLE} letters')
        late = [x for x in t if len(re.split(r' [|:] |\. ', x)[0]) > HOOK + 5]; late and look.append(f'a phone shows about {HOOK} letters of a title; the hook is longer in: ' + '; '.join(late))
        w = [x for x in (part(y, 'Thumbnail', 3) or '').splitlines() if x.strip()]; plain = lambda x: set(re.findall(r'[a-z0-9$]{3,}', x.lower())) - {'the', 'and', 'this', 'that', 'was', 'for', 'with', 'you', 'your'}
        for x in w: rule(len(x.split()) <= THUMB, f'thumbnail "{x}"', f'thumbnail "{x}": {len(x.split())} words, {THUMB} at most'); both = plain(x) & plain(' '.join(t[:1])); both and look.append(f'thumbnail "{x}" and the first title both say: ' + ', '.join(sorted(both)))
        w or look.append('no "### Thumbnail": write down its words, they belong to the title'); rule(len(tags(d)) <= MANY, f'{len(tags(d))} hashtags under the film', f'{len(tags(d))} hashtags: above {MANY} a site ignores all of them'); len(tags(d)) > 5 and look.append('three to five hashtags are enough under a film'); top = d.split('\n')[:5]; any('https://' in x for x in top) or look.append('no link in the first lines of the description: only they are seen before "more"')
        n = len(d.encode()); rule(0 < n <= TEXT, f'description {n} of {TEXT} bytes', f'description: {n} bytes, {TEXT} at most'); k = sum(len(x.strip()) + 2 * (' ' in x.strip()) + 1 for x in g.split(',')) - 1 if g else 0          # a tag with a space in it counts as if it stood in quotation marks
        rule(k <= TAGS, f'tags {k} of {TAGS} letters', f'tags: {k} letters, {TAGS} at most')
        rule(not re.search('[<>]', ''.join(t) + d), 'no angle brackets', 'an angle bracket in the title or the description: refused')
        C = [(sum(int(v) * 60 ** i for i, v in enumerate(reversed(a.split(':')))), b) for a, b in re.findall(r'^(\d+:\d\d(?::\d\d)?) +(\S.*)$', d, re.M)]
        if C:
            T = [c for c, _ in C]; ends = T[1:] + ([whole] if whole else []); short = [b for (a, b), e in zip(C, ends) if e - a < SHORTEST]
            rule(T[0] == 0 and len(T) >= 3 and T == sorted(set(T)), f'{len(T)} chapters, rising from 0:00', 'chapters: the first must be 0:00, at least three, each later than the one before'); rule(not short, f'every chapter lasts {SHORTEST} seconds or more', 'too short for a chapter: ' + '; '.join(short))
            off = [f'{clock(a)} {b} (nearest cut {clock(min((x for _, x in shots), key=lambda x: abs(x - a)))})' for a, b in C if shots and min(abs(x - a) for _, x in shots) > NEAR]; rule(not off, 'every chapter starts on a cut' if shots else 'no cut.json here: chapters not held against the film', 'not on a cut: ' + '; '.join(off))
    i = part(s, 'Instagram', 2)
    if i: rule(len(i) <= CAPTION, f'Instagram {len(i)} of {CAPTION} letters', f'Instagram: {len(i)} letters, {CAPTION} at most'); rule(len(tags(i)) <= CAPTION_TAGS, f'Instagram {len(tags(i))} hashtags', f'Instagram: {len(tags(i))} hashtags; more than {CAPTION_TAGS} may be cut')
    if i: a = i.strip().split('\n')[0]; len(a) > FOLD and look.append(f'the first line of the caption has {len(a)} letters: about {FOLD} are seen before "more"'); '?' in i or re.search(r'\b(tell me|find|count|spot)\b', i, re.I) or look.append('nothing in the caption asks people to look again')
    rule(y or i or part(s, 'Facebook', 2), 'the parts were found', 'no part named "## YouTube", "## Instagram" or "## Facebook"')
    rule(not re.search('[\u2013\u2014]', s), 'no long dashes', 'a long dash'); rule(not re.search('[\U0001F000-\U0001FAFF\u2600-\u27BF]', s), 'no emoji', 'an emoji')
    bare = re.findall(r'(?<![/\w.@])(?:www\.|github\.com/)\S+', s); rule(not bare, 'links written out in full', 'a link without https:// cannot be clicked: ' + ', '.join(bare)); left = re.findall(r'\[[^\]\n]+\](?!\()|TODO|XXX', s); rule(not left, 'nothing left to fill in', 'still to fill in: ' + ', '.join(left))
    print('\n'.join(['  fine   ' + g for g in good] + ['  look   ' + l for l in look] + ['  WRONG  ' + b for b in bad])); print('Open every link once by hand: this only reads.'); return 1 if bad else 0
if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    if sys.argv[1] == 'new': print(EMPTY); sys.exit(0)
    if sys.argv[1] == 'starts':
        S, w = cut(); print('\n'.join(f'{clock(t):>5}  {n}' for n, t in S) + (f'\n{clock(w):>5}  the end' if w else 'no cut.json in this folder')); sys.exit(0 if S else 1)
    sys.exit(main(sys.argv[1]))
