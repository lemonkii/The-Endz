"""Sights with models of their own (tools/blender/shot_x.py): the city leaves out whatever the map has inside these outlines, and makes their footprint solid. From sights_geo.py"""
import math, json, os
from grid import rect
from shapely.geometry import Polygon, box
F = os.path.dirname(os.path.abspath(__file__)) + '/sights_zone.json'; Z = json.load(open(F)) if os.path.exists(F) else {}
OPEN = {'marble': [(-5571.2, -766.6, .205, [(-8.2, 1.6), (-3.45, 2.3), (3.45, 2.3), (8.2, 1.6)], 12)], 'welling': [(-5010.85, 410.56, -1.5996, [(-6.85, 7.3), (6.85, 7.3)], 15.4)]}          # arches: (x, z, turn, [(across, width of the pier)], depth)
def zones(i, j): b = box(*rect(i, j)); return [q for z in Z.values() for p in z['zone'] for q in [Polygon(p).buffer(0)] if q.intersects(b)]
def _box(k, cx, cy, a, x0, y0, x1, y1, y_, h):             # a solid block in the model's own metres (y north), standing at (cx, cy) and turned a degrees -> (x, z, width, depth, turn, bottom, top) on the map
    X, Y = Z[k]['c']; t = math.radians(a); c, s = math.cos(t), math.sin(t); u, v = (x0 + x1) / 2, (y0 + y1) / 2; return (round(X + cx + u * c - v * s, 2), round(Y - (cy + u * s + v * c), 2), round(x1 - x0, 2), round(y1 - y0, 2), round(t, 4), y_, h)
_d = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
def _disc(k, r, y_, h): return [_box(k, 0, 0, 45 * i, -r * .92, -r * .383, r * .92, r * .383, y_, h) for i in range(4)]          # a round step out of four turned blocks
MORE = [_box('nhm', -12.45, -62.4, 7.64, -11 - i * .5, -7.0 - i * .42, 11 + i * .5, 0, -1, round(.18 * (9 - i), 2)) for i in range(9)]          # the museum's front steps
MORE += [_box('nhm', -12.45, -62.4, 7.64, a, -6.6, b, 0, -1, 40) for a, b in ((-20, -8.6), (7.9, 20))]          # ... and its two towers
MORE += [b for r, h in ((11.9, .25), (11.5, .5), (10.8, .75), (10.3, 1.0), (9.6, 1.25), (9.1, 1.5), (5.6, 5.9)) for b in _disc('victoria', r, -1, h)] + [_box('victoria', 0, 0, -40, -2.2, -2.2, 2.2, 2.2, -1, 17)]
MORE += [_box('victoria', 0, 0, -40, x - 1.1, y - 1.1, x + 1.1, y + 1.1, -1, 4.5) for t in (-45, 45, 135, 225) for x, y in [_d(10.2, t)]]          # the bronze lions round the Victoria Memorial
MORE += [_box('albertm', 0, 0, 3, -17.4 + .8 * i, -17.4 + .8 * i, 17.4 - .8 * i, 17.4 - .8 * i, -1, round(.225 * (i + 1), 3)) for i in range(10)] + [_box('albertm', 0, 0, 3, -7.2, -7.2, 7.2, 7.2, -1, 12)]
MORE += [_box('albertm', 0, 0, 3, x - 2, y - 2, x + 2, y + 2, -1, 5) for t in (-45, 45, 135, 225) for x, y in [_d(17.6, t)]]          # the four corner groups of the Albert Memorial
MORE += [b for r, h in ((4.6, .2), (4.1, .42), (3.6, .6), (3.0, 1.3), (1.7, 6)) for b in _disc('eros', r, -1, h)]
def boxes(i, j): x0, z0, x1, z1 = rect(i, j); return [b for b in MORE if x0 <= b[0] < x1 and z0 <= b[1] < z1]
def solids(i, j):                                          # [rings, height]
    b = box(*rect(i, j)).buffer(5); return [[s[:-1], s[-1]] for z in Z.values() for s in z['solid'] if Polygon(s[0]).buffer(0).intersects(b)]
def piers(i, j): x0, z0, x1, z1 = rect(i, j); return [[*a] for A in OPEN.values() for a in A if x0 <= a[0] < x1 and z0 <= a[1] < z1]
