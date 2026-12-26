"""dev helper: finds the real street that suits the finished estate best (88 m straight, 57 m deep on one side)"""
import json, math, numpy as np, os
s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../js/data/london-se1.js', encoding='utf8').read(); D = json.loads(s[s.index('{'):].rstrip().rstrip(';'))
from shapely.geometry import Polygon, LineString
from shapely import STRtree
def P(p): q = Polygon(p[0], p[1:]); return q if q.is_valid else q.buffer(0)
B = [(b, P(b['p'])) for b in D['buildings']]; T = STRtree([q for _, q in B]); RL = [LineString(r['p']) for r in D['roads']]; RT = STRtree(RL); W = [P(p) for p in D['water']]; V = [P(p) for p in D['viaMass'] + D['viaDeck']]; out = []
for r in D['roads']:
    if not 5.5 < r['w'] < 8.5 or r['k'] in ('service', 'trunk', 'primary') or r['b'] or r['p'][0][1] < 150: continue
    ln = LineString(r['p'])
    for t in np.arange(0, max(1, ln.length - 88), 12):
        a, b = ln.interpolate(t), ln.interpolate(t + 88)
        if a.distance(b) < 87 or max(ln.interpolate(t + k).distance(LineString([a, b])) for k in range(0, 89, 8)) > .8: continue
        dx, dz = (b.x - a.x) / 88, (b.y - a.y) / 88
        for sd in (-1, 1):
            nx, nz = -dz * sd, dx * sd; q = Polygon([(a.x + nx * 4.2, a.y + nz * 4.2), (b.x + nx * 4.2, b.y + nz * 4.2), (b.x + nx * 57, b.y + nz * 57), (a.x + nx * 57, a.y + nz * 57)])
            if any(q.intersects(w) for w in W + V): continue
            hit = [(B[i][0], B[i][1].intersection(q).area, B[i][1].area) for i in T.query(q) if B[i][1].intersects(q)]; cut = sum(1 for _, i, ar in hit if .03 < i / ar < .97); tall = max([o['h'] for o, _, _ in hit] + [0]); cls = {}
            for o, i, _ in hit: cls[o['c']] = cls.get(o['c'], 0) + round(i)
            rl = sum(RL[i].intersection(q).length for i in RT.query(q) if D['roads'][i]['k'] != 'service'); out.append((round(rl * 2 + cut * 12 + max(0, tall - 25) * 3 - cls.get('lowrise', 0) * .03), r['n'], r['w'], r['k'], sd, [round(v, 1) for v in (a.x, a.y, b.x, b.y)], round(rl), cut, tall, cls, r['o']))
out.sort(key=lambda o: o[0]); [print(o) for o in out[:12]]
