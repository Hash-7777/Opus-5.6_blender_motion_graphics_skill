# Copyright (c) 2026 Seif Hashish. MIT License.
"""The film's clock: every shot is as long as its words need, every cut falls on the beat, and every movement can
be tied to the word that names it. Import it in a small cut.py in the film's folder:

  import os, sys; sys.path.insert(0, os.path.join(os.environ['SKILL'], 'scripts'))
  from film_clock import Clock
  c = Clock()                                      # reads voice/voice.json and voice/raw/<line>.words.json
  c.shot('ask', [('b2', .35)], stop=.35 + c.at('b2', 'stops'))
  c.save()                                         # timing.json for the scenes and the score, cut.json for the edit

  python3 scripts/film_clock.py [film folder]      prints the finished cut as a table and names what looks wrong

The words come first (scripts/voice_words.py speaks each line and writes when each word is really said), then the
shots, then the pictures and the music. Change a line and run cut.py again: everything after it moves by itself.
timing.json holds {shot: {"frames": n, moment: seconds from the shot's start, ...}}; cut.json holds the shots in
order with their start, their length and the lines that play in them.
"""
import json, math, os, sys

def plain(s): return ''.join(q for q in s.lower() if q.isalnum())

class Clock:
    def __init__(self, voice='voice', layout='landscape', fps=30, beat=.5, size='1920x1080'):
        """beat: the grid the cuts fall on, in seconds; half a second is a beat at 120 to the minute. size: 1080x1920 for a phone."""
        self.size = size
        self.fps, self.beat, self.now, self.shots, self.moments = fps, beat, 0.0, [], {}
        spec = os.path.join(voice, 'voice.json'); self.lines = json.load(open(spec))[layout] if os.path.exists(spec) else {}          # a film without a voice has only least= and its moments
        self.words = {k: json.load(open(os.path.join(voice, 'raw', k + '.words.json'))) for k in self.lines}

    def length(self, line): return self.words[line][-1][2]
    def at(self, line, word, n=1, end=False):
        """When the n-th 'word' of a line is said, in seconds from the line's start (end=True: when it is over)."""
        hit = [w for w in self.words[line] if plain(w[0]) == plain(word)]
        if len(hit) < n: raise KeyError(f'line {line} does not say "{word}"' + (f' {n} times' if n > 1 else '') + ': ' + ' '.join(w[0] for w in self.words[line]))
        return hit[n - 1][2 if end else 1]
    def whole(self, seconds): return math.ceil(seconds / self.beat - .1) * self.beat          # up to the next beat; a hair over one does not cost another

    def _add(self, name, frames, lines, moments):
        if name in self.moments: raise ValueError(f'two shots are called {name}')
        tidy = lambda v: [round(x, 3) for x in v] if isinstance(v, (list, tuple)) else round(v, 3) if isinstance(v, float) else v
        self.moments[name] = {'frames': frames, **{k: tidy(v) for k, v in moments.items()}}
        self.shots.append({'name': name, 'start': round(self.now, 3), 'frames': frames, 'lines': [[k, round(self.now + s, 3)] for k, s in lines]}); self.now += frames / self.fps

    def shot(self, name, lines=(), tail=.4, least=0, **moments):
        """lines: [(line, when it starts in the shot)]. The shot lasts until the last word plus 'tail', and at least
        'least' seconds, rounded up to the beat. Everything else is a moment, in seconds from the shot's start."""
        need = max([s + self.length(k) for k, s in lines], default=-tail) + tail
        self._add(name, round(self.whole(max(need, least)) * self.fps), lines, moments)

    def across(self, line, lead, parts, tail=.5):
        """One breath over several pictures. parts: [(shot, when it is cut to, {its moments})]; the first starts at 0,
        the others at a second counted from there (usually lead + at(line, word), a shade before the word)."""
        cut = [round(t * self.fps) / self.fps for _, t, _ in parts] + [self.whole(lead + self.length(line) + tail)]
        for i, (name, _, moments) in enumerate(parts): self._add(name, round((cut[i + 1] - cut[i]) * self.fps), [(line, lead)] if i == 0 else [], moments)

    def save(self, folder='.'):
        json.dump(self.moments, open(os.path.join(folder, 'timing.json'), 'w'), indent=1)
        json.dump({'fps': self.fps, 'size': self.size, 'frames': sum(s['frames'] for s in self.shots), 'shots': self.shots}, open(os.path.join(folder, 'cut.json'), 'w'), indent=1)
        print(f'{self.now:.1f} s, {len(self.shots)} shots: ' + ' '.join(f"{s['name']}:{s['frames'] / self.fps:.1f}" for s in self.shots))

def table(folder='.'):
    cut, tm = (json.load(open(os.path.join(folder, n))) for n in ('cut.json', 'timing.json')); fps = cut['fps']; odd = []; run = 1; voice = json.load(open(os.path.join(folder, 'voice', 'voice.json'))) if os.path.exists(os.path.join(folder, 'voice', 'voice.json')) else {}
    text = next((v for v in voice.values() if isinstance(v, dict) and any(l[0] in v for s in cut['shots'] for l in s['lines'])), {})
    for i, s in enumerate(cut['shots']):
        long = s['frames'] / fps; print(f"{int(s['start'] // 60)}:{s['start'] % 60:04.1f}  {s['name']:12}{long:5.1f} s  " + ' / '.join(text.get(k, k) for k, _ in s['lines']))
        out = [k for k, v in tm[s['name']].items() if k != 'frames' for x in (v if isinstance(v, list) else [v]) if isinstance(x, float) and x > long]
        if out: odd.append(f"{s['name']}: {', '.join(sorted(set(out)))} falls after the shot is over")
        run = run + 1 if i and abs(long - cut['shots'][i - 1]['frames'] / fps) < .26 else 1
        if run == 4: odd.append(f"{s['name']}: the fourth shot in a row of the same length, which reads as a list")
    print('\n'.join('look at  ' + o for o in odd) or 'nothing looks wrong')

if __name__ == '__main__': table(sys.argv[1] if len(sys.argv) > 1 else '.')
