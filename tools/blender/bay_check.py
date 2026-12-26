"""quick look at the planned parking bays without the full build: python bay_check.py"""
src = open('city.py', encoding='utf8').read().split('\n'); n = [k for k, l in enumerate(src) if "'/city_roads.py'" in l][0]; __file__ = 'city.py'
exec('\n'.join(src[:n + 1]))
bay = [flank(CHN[a], s0, s1, sd, 0, 1.95) for a, s0, s1, sd in BAYS]; T = STRtree(bay); bad = {}
for i, (a, s0, s1, sd) in enumerate(BAYS):
    c = CHN[a]; x, z, *_ = on(c, (s0 + s1) / 2); ang = [math.atan2(*on(c, s)[2:]) for s in np.arange(s0, s1, 1.)]; turn = max((abs((q - p + math.pi) % (2 * math.pi) - math.pi) for p, q in zip(ang, ang[3:])), default=0)
    out = bay[i].difference(road).area; o = lambda s: (lambda x, z, tx, tz: Point(x - tz * sd * c['w'] / 2, z + tx * sd * c['w'] / 2))(*on(c, s)); gap = max(o(s).distance(_edge) for s in np.linspace(s0, s1, 8)); ov = max((bay[i].intersection(bay[j]).area for j in T.query(bay[i]) if j != i), default=0)
    w = [n for n, t in (('outside road %.1f' % out, out > .5), ('off the kerb %.2f' % gap, gap > .35), ('bends %.0f' % math.degrees(turn), turn > .3), ('overlaps %.1f' % ov, ov > .1)) if t]
    if w: bad[i] = (round(x), round(z), round(s1 - s0, 1), c['n'], w)
print(len(BAYS), 'bays', len(bad), 'faulty'); [print(' ', v) for v in list(bad.values())[:40]]; print('near 264,952:', [(round(s0, 1), round(s1, 1), sd, CHN[a]['n'], [round(v) for v in on(CHN[a], s0)[:2]], [round(v) for v in on(CHN[a], s1)[:2]]) for i, (a, s0, s1, sd) in enumerate(BAYS) if bay[i].distance(Point(264, 952)) < 12])
