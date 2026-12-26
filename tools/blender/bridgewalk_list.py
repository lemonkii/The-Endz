"""Lists the lines to walk for bridgewalk.js: both pavements and the road of every bridge in London -> cap/bridgewalk.json"""
import json, glob, os, sys, math; sys.path.insert(0, '../osm'); import bridges as BR; from shapely.geometry import LineString, Polygon; import shapely
G = json.load(open('../osm/bridges_geo.json')); out = []
def line(l, o, n, k): q = l.offset_curve(-o) if o else l; c = [[round(a, 1), round(b, 1)] for a, b in q.simplify(.1).coords]; out.append([n, k, c])
for n, g in G.items():
    if g.get('rail'): continue
    l = LineString(g['l']); w = (g['cw'] / 2 + g['h']) / 2
    for o, k in (((-w, 'left'), (w, 'right')) if g['cw'] < 2 * g['h'] - 1 else ((0, 'mid'),)): line(l, o, n, k)
    if g['cw'] < 2 * g['h'] - 1: line(l, 2, n, 'road')
seen = set()
for f in sorted(glob.glob('../osm/built/D_*.json')):
    D = json.load(open(f, encoding='utf8')); i, j = D['block'] if 'block' in D else (0, 0); C = shapely.box((i - .5) * 2009.4, (j - .5) * 2155.6, (i + .5) * 2009.4, (j + .5) * 2155.6); Z = BR.zone(C.buffer(200))
    for r in D['roads']:
        if not r['b'] or r['w'] <= 5 or len(r['p']) < 2: continue
        l = LineString(BR.longer(r['p'], 7)); m = l.interpolate(.5, normalized=True); k = (round(m.x), round(m.y))
        if k in seen or not C.contains(m) or Z.buffer(3).contains(m): continue
        seen.add(k); [line(l, o, r['n'] or 'no name', t) for o, t in ((-(r['w'] / 2 + 1.1), 'left'), (r['w'] / 2 + 1.1, 'right'), (1, 'road'))]
json.dump(out, open('cap/bridgewalk.json', 'w'), separators=(',', ':')); print(len(out), 'walks', round(sum(LineString(c).length for _, _, c in out)), 'm')
