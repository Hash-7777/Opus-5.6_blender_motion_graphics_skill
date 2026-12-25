# Copyright (c) 2026 Seif Hashish. MIT License.
"""The name, as a thing that stands in the place: cut from the same clay, lit by the same sun."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
from surfaces import enamel
t = place('end'); w = words('{{NAME}}', .16, enamel('letters', '#f3ece0', '#d9cdb8'), depth=.05, bev=.004)
bpy.context.view_layer.update(); k = min(1.4, .80 / max(.01, w.dimensions.x)); foot = min(c[1] for c in w.bound_box)          # as wide as the picture allows, its lowest letter on the table
w.scale = (k, k, k); w.location = (0, .1, -foot * k + .001)
ball(.33, -.16, .045)
camera(lambda f: Vector((lerp(-.06, .05, sec(f) / 3.5), -1.25, .22)), (0, .05, .10), lens=50, fstop=4)
go('end')
