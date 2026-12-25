# Copyright (c) 2026 Seif Hashish. MIT License.
"""Something is already falling in the first picture. It lands on the table, on the beat, and rolls to a stop."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
t = place('open'); b = ball()
H = .5 * 9.81 * t['strike'] ** 2                                                  # let go from just high enough to land at that moment
roll = lambda s: .16 * (1 - math.exp(-max(0, s - t['strike']) * 1.6))
bake(b, 'location', lambda f: Vector((-.10 + roll(sec(f)), 0, .055 + physics.fall(sec(f), H, .32))))
bake(b, 'rotation_euler', lambda f: roll(sec(f)) / .055, index=1)
hit = lambda f: .004 * math.exp(-max(0, sec(f) - t['strike']) * 14) * math.sin(max(0, sec(f) - t['strike']) * 90)          # the knock goes into the lens as well
camera(lambda f: Vector((.10 - .03 * sec(f), -.72, .20 + hit(f))), lambda f: Vector((-.02, 0, .085)), lens=50, fstop=3.2, focus=lambda f: Vector((-.10 + roll(sec(f)), 0, .055)))
go('open')
