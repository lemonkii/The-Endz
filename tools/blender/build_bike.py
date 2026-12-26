"""The hire bike. Front faces -Y, wheels on z = 0. Parts the game turns: bike_wheel (twice), bike_steer (bars, fork, basket), bike_crank. blender -b --factory-startup --python build_bike.py"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bl import *; reset()
B = mat('bike_bits', 'bike_bits'); CW = mat('cut_wheel', 'cut_wheel', alpha=True); CB = mat('cut_crate', 'cut_crate', alpha=True); c = lambda i, a=.04, b=.04, x=.96, y=.96: ((i % 4 + a) / 4, 1 - (i // 4 + 1 - b) / 4, (i % 4 + x) / 4, 1 - (i // 4 + 1 - y) / 4); RED, RUB, CHR, SAD, BLK, CRE, LOGO, REAR, LAMP = [c(i) for i in range(9)]; R = .335; FY, BY = -.56, .52
def tube(m, a, b, r0, uv, r1=None, n=7, cap=True):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.orthogonal().normalized(); t = d.cross(s); r1 = r1 or r0; P = lambda p, r, k: p + (s * math.cos(2 * math.pi * k / n) + t * math.sin(2 * math.pi * k / n)) * r
    for k in range(n): u0, u1 = uv[0] + (uv[2] - uv[0]) * k / n, uv[0] + (uv[2] - uv[0]) * (k + 1) / n; m.quad(B, P(a, r0, k), P(a, r0, k + 1), P(b, r1, k + 1), P(b, r1, k), (u0, uv[1], u1, uv[3]))
    if cap: m.poly(B, [P(b, r1, k) for k in range(n)], [(uv[0], uv[1])] * n); m.poly(B, [P(a, r0, k) for k in range(n)][::-1], [(uv[0], uv[1])] * n)
def arcstrip(m, cy, cz, r, a0, a1, w, uv, n=9):
    for i in range(n):
        t0, t1 = [math.radians(a0 + (a1 - a0) * j / n) for j in (i, i + 1)]; p = lambda t, x, q=0: (x, cy + (r + q) * math.cos(t), cz + (r + q) * math.sin(t)); m.quad(B, p(t0, w), p(t1, w), p(t1, -w), p(t0, -w), uv); m.quad(B, p(t0, -w, -.006), p(t1, -w, -.006), p(t1, w, -.006), p(t0, w, -.006), BLK)
f = Mesh('bike_body'); BB, ST, SAT, HT, HB = (0, .04, .30), (0, .24, .80), (0, .285, .93), (0, -.40, .88), (0, -.445, .70)
tube(f, BB, ST, .024, RED); tube(f, ST, SAT, .015, CHR); tube(f, (0, .10, .47), HT, .030, RED) if 0 else None; tube(f, BB, HB, .034, RED); tube(f, (0, .135, .52), (0, -.41, .84), .026, RED); tube(f, HT, HB, .030, RED)
for s in (1, -1): tube(f, (s * .03, BB[1], BB[2]), (s * .062, BY, R), .013, RED); tube(f, (s * .02, ST[1], ST[2] - .06), (s * .062, BY, R), .011, RED)
arcstrip(f, BY, R, R + .035, -20, 165, .045, RED); m = f; m.box(B, -.055, .52, .60, .055, .55, .70, REAR, BLK, BLK); m.box(B, -.045, .12, .335, -.075, .50, .385, BLK) if 0 else m.box(B, .055, .02, .27, .085, .56, .37, BLK, BLK, BLK)
q = [(-.075, .40, .955), (.075, .40, .955), (.018, .12, .945), (-.018, .12, .945)]; lo = [(x * .8, y, z - .055) for x, y, z in q]; f.quad(B, q[1], q[0], q[3], q[2], SAD); [f.quad(B, lo[(i + 1) % 4], lo[i], q[i], q[(i + 1) % 4], SAD) for i in range(4)]; f.quad(B, *lo[::1], SAD)
f.box(B, -.028, -.20, .50, .028, .0, .66, LOGO, LOGO, RED); tube(f, (-.10, .20, 0.015), (-.03, .10, .30), .009, CHR)
w = Mesh('bike_wheel'); w.quad(CW, (.010, R, -R), (.010, -R, -R), (.010, -R, R), (.010, R, R)); w.quad(CW, (-.010, -R, -R), (-.010, R, -R), (-.010, R, R), (-.010, -R, R)); n = 20
for k in range(n):
    a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; P = lambda t, x, r=R: (x, r * math.cos(t), r * math.sin(t)); w.quad(B, P(a, .019, R - .012), P(b, .019, R - .012), P(b, 0), P(a, 0), RUB); w.quad(B, P(b, -.019, R - .012), P(a, -.019, R - .012), P(a, 0), P(b, 0), RUB); w.quad(B, P(a, .010, R - .035), P(b, .010, R - .035), P(b, .019, R - .012), P(a, .019, R - .012), RUB); w.quad(B, P(b, -.010, R - .035), P(a, -.010, R - .035), P(a, -.019, R - .012), P(b, -.019, R - .012), RUB)
tube(w, (-.05, 0, 0), (.05, 0, 0), .022, CHR)
s_ = Mesh('bike_steer'); O = Vector((0, -.42, 0)); g = lambda x, y, z: (x, y + .42, z)          # turns about the head tube
for s in (1, -1): tube(s_, g(s * .045, -.465, .66), g(s * .05, FY, R), .014, RED); tube(s_, g(0, -.375, 1.0), g(s * .20, -.40, 1.05), .012, CHR); tube(s_, g(s * .20, -.40, 1.05), g(s * .29, -.27, 1.04), .012, CHR); tube(s_, g(s * .265, -.305, 1.04), g(s * .30, -.18, 1.035), .018, RUB); tube(s_, g(s * .20, -.44, 1.03), g(s * .27, -.33, 1.005), .006, CHR)
tube(s_, g(0, -.40, .88), g(0, -.375, 1.0), .016, CHR); s_.box(B, -.06, -.465 + .42 - .02, .655, .06, -.465 + .42 + .02, .69, RED); arcstrip(s_, FY + .42, R, R + .035, 20, 150, .042, RED)
s_.quad(B, g(-.05, -.60, .90), g(.05, -.60, .90), g(.05, -.60, .98), g(-.05, -.60, .98), LAMP) if 0 else None; X0, X1, Y0, Y1, Z0, Z1 = -.17, .17, -.72, -.47, .76, .97
s_.quad(B, g(X0, Y0, Z0), g(X1, Y0, Z0), g(X1, Y1, Z0), g(X0, Y1, Z0), BLK); [s_.quad(CB, g(*a, Z0), g(*b, Z0), g(b[0] * 1.12, b[1] + (.02 if b[1] > -.6 else -.03), Z1), g(a[0] * 1.12, a[1] + (.02 if a[1] > -.6 else -.03), Z1), (0, 0, 3, 2)) for a, b in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)))]
s_.box(B, -.11, Y0 + .42 - .035, .82, .11, Y0 + .42 - .022, .93, LOGO, BLK, BLK); s_.box(B, -.045, Y0 + .42 - .03, .70, .045, Y0 + .42 + .03, .755, LAMP, BLK, BLK)
k = Mesh('bike_crank'); tube(k, (-.09, 0, 0), (.09, 0, 0), .02, CHR)
for s in (1, -1): tube(k, (s * .085, 0, 0), (s * .095, 0, s * .165), .012, CHR); k.box(B, min(s * .10, s * .19), -.045, s * .165 - .012, max(s * .10, s * .19), .045, s * .165 + .012, RUB, RUB, RUB)
for a in range(12): t0, t1 = a * math.pi / 6, (a + 1) * math.pi / 6; k.poly(B, [(.055, 0, 0), (.055, .09 * math.cos(t0), .09 * math.sin(t0)), (.055, .09 * math.cos(t1), .09 * math.sin(t1))], [(CHR[0], CHR[1])] * 3)
o = [m.build() for m in (f, w, s_, k)]
for x in o: a = x.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); [setattr(d, 'color', (0, 0, 0, 1)) for d in a.data]
export(o, os.path.normpath(HERE + '/../..') + '/assets/vehicles/bike.glb')
