# Copyright (c) 2026 Seif Hashish. MIT License.
"""The light comes on, and what we took for one thing turns out to be one of many. A single change, seen from one place."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
t = place('turn', sun=lambda f: .06 + .94 * ease(span(sec(f), TIMES['turn']['light'], TIMES['turn']['light'] + .5)))
import random; r = random.Random(3); ball(.06, 0)
taken = [(.06, 0, .055)]
while len(taken) < 60:
    x, y, k = r.uniform(-.95, .95), r.uniform(.12, 1.0), r.uniform(.03, .07)
    if all(math.hypot(x - a, y - b) > k + c for a, b, c in taken): taken.append((x, y, k)); ball(x, y, k)
camera(lambda f: Vector((.06 + .05 * ease(span(sec(f), 0, 3)), lerp(-.55, -.95, ease(span(sec(f), .6, 2.8))), lerp(.12, .42, ease(span(sec(f), .6, 2.8))))), (0, .12, .06), lens=40, fstop=4, focus=(.06, 0, .055))
go('turn')
