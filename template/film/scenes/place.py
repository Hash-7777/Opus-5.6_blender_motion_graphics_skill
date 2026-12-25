# Copyright (c) 2026 Seif Hashish. MIT License.
"""The place, built once. Every shot opens it and adds one thing. Replace all of this with a place that belongs to your film."""
import json, os, sys
sys.path.insert(0, os.environ.get('KIT', os.path.join(r'{{SKILL}}', 'blender')))
from bl_kit import *
import physics
from surfaces import Surface, plaster, stone

TIMES = json.load(open(os.path.join(FILM, 'timing.json')))


def place(shot, sun=1.0):
    """Opens the room for one shot. Returns the shot's moments. sun may be a function of the frame."""
    t = TIMES[shot]
    start(shot, t['frames'], exposure=.2)
    box('table', (3, 2, .05), (0, 0, -.025), stone('table', '#8f8a82', '#6f6a64', '#4f4a45'))
    box('wall', (6, .05, 3), (0, 1.1, 1.2), plaster('wall', '#c9c2b6', '#a99f90', '#83796a'))
    l = bpy.data.lights.new('sun', 'SUN'); l.angle = math.radians(.8); l.color = (1, .90, .78)
    o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = Vector((.7, .45, -.6)).to_track_quat('-Z', 'Y').to_euler()
    bake(l, 'energy', lambda f: 4.5 * (sun(f) if callable(sun) else sun))
    for i in range(4): box('blind', (.02, 1.4, .10), (-1.1, -.5, .55 + i * .22), mat('blind', '#2a2624', .8))          # something with a shape stands in the light
    sky('flat', (.50, .62, .85), .35)
    area((.9, -1.2, 1.0), (0, 0, .1), 1.2, 6, (.8, .88, 1))
    probe((0, 0, .15), 1.0)
    return t


def ball(x=0, y=0, r=.055, m=None):
    """The hero of the starter: a glazed clay ball. Put your own object here."""
    seg = 48; prof = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-90, 91, 6)]
    from surfaces import stoneware
    return lathe('ball', prof, m or stoneware('clay', '#c8552f', '#8f3418', '#4a1a0c'), 96, 60, (x, y, r))
