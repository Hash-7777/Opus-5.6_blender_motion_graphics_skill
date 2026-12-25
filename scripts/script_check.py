# Copyright (c) 2026 Seif Hashish. MIT License.
"""Reads a film's on-screen words on their own, before there is a picture.

    python3 scripts/script_check.py plan.json --seconds 60 [--name "Product"] [--json]

plan.json is a list of beats (or {"beats": [...]}) in film seconds:

    {"t": 5.0, "kind": "copy", "line": "Ask once. It plans the job.", "role": "promise",
     "readable": 5.3, "read_until": 8.1}
    {"t": 9.4, "kind": "effect", "label": "the patch lifts out of the window"}

`line` holds the actual words a viewer reads as the film's own language (not a label inside the
app). `readable` is the first moment the whole line can be read, `read_until` the first moment it
no longer can. Other kinds (action, effect, brand) mark the picture's big changes.

It prints the words alone in order, each with its reading window against the house rule
(0.8 s + words / 2.5, never under 1.5 s), when the product's name and its promise are first
readable, every stretch with no explaining words, and every big picture change that lands inside
a line's reading window. Read the lines aloud at the planned pace: could a viewer explain the
product from them alone?
"""
import argparse
import json


def needed(words):
    return max(1.5, 0.8 + words / 2.5)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('plan')
    ap.add_argument('--seconds', type=float, required=True, help='length of the film')
    ap.add_argument('--name', help="the product's name, to find when it is first readable")
    ap.add_argument('--gap', type=float, default=3.0, help='report stretches with no words this long or longer')
    ap.add_argument('--json', action='store_true', help='print the findings as JSON')
    a = ap.parse_args()

    data = json.load(open(a.plan))
    beats = sorted(data['beats'] if isinstance(data, dict) else data, key=lambda b: b['t'])
    lines, changes, problems = [], [], []
    for b in beats:
        if b.get('line'):
            start = float(b.get('readable', b['t']))
            end = float(b.get('read_until', start + needed(len(b['line'].split()))))
            if end <= start:
                raise SystemExit(f"read_until must follow readable for: {b['line']}")
            words = len(b['line'].split())
            lines.append({'t': b['t'], 'line': b['line'], 'role': b.get('role', ''), 'from': start, 'to': end,
                          'seconds': round(end - start, 2), 'words': words, 'needs': round(needed(words), 2)})
        elif b.get('kind') in ('effect', 'action', 'brand', 'cut'):
            changes.append(b)

    for ln in lines:
        if ln['seconds'] < ln['needs']:
            problems.append(f"short read: \"{ln['line']}\" has {ln['seconds']} s, needs about {ln['needs']} s")
        for c in changes:
            if ln['from'] + 0.25 < c['t'] < ln['to'] - 0.25 and c.get('kind') in ('effect', 'cut'):
                problems.append(f"big change at {c['t']} s ({c.get('label', c['kind'])}) lands inside \"{ln['line']}\"")

    gaps, cursor = [], 0.0
    for ln in sorted(lines, key=lambda x: x['from']):
        if ln['from'] - cursor >= a.gap:
            gaps.append([round(cursor, 2), round(ln['from'], 2)])
        cursor = max(cursor, ln['to'])
    if a.seconds - cursor >= a.gap:
        gaps.append([round(cursor, 2), round(a.seconds, 2)])

    first_name = next((round(ln['from'], 2) for ln in lines if a.name and a.name.lower() in ln['line'].lower()), None)
    first_promise = next((round(ln['from'], 2) for ln in lines if ln['role'] == 'promise'), None)
    covered = sum(ln['seconds'] for ln in lines)
    result = {'lines': lines, 'gaps_without_words': gaps, 'problems': problems,
              'name_first_readable_s': first_name, 'promise_first_readable_s': first_promise,
              'seconds_with_words': round(covered, 2), 'film_seconds': a.seconds}
    if a.json:
        print(json.dumps(result, indent=1))
        return
    print('The film, read alone:')
    for ln in lines:
        mark = '' if ln['seconds'] >= ln['needs'] else '  (short)'
        print(f"  {ln['from']:6.2f}-{ln['to']:6.2f} s  {ln['line']}{mark}")
    if a.name:
        print(f"name first readable: {first_name if first_name is not None else 'never in the words'}")
    print(f"promise first readable: {first_promise if first_promise is not None else 'no line marked as the promise'}")
    print(f"words on screen for {round(covered, 1)} of {a.seconds} s")
    for g in gaps:
        print(f"no words from {g[0]} to {g[1]} s: is the picture explaining itself there?")
    for p in problems:
        print('check: ' + p)
    if not problems:
        print('no short reads and no big change inside a read')


if __name__ == '__main__':
    main()
