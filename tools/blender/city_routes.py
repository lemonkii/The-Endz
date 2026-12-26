# Part of city.py: where people walk, where cars drive, and the longest run of viaduct for the train.
SPD = {'trunk': 9.5, 'primary': 9, 'secondary': 8.5, 'tertiary': 8, 'unclassified': 7, 'residential': 6.5}; key = lambda p: (round(p[0], 1), round(p[1], 1)); 
_pb = lambda p: [p[0], 856.6] if abs(p[0] + 45.2) < .3 and abs(p[1] - 854.6) < .3 else p                                    # the mouth of Purbrook Street is pinched by the shop on the corner: one car at a time, down the middle of what is left
use = [{**r, 'p': [_pb(p) for p in r['p']], 'w': 3.9 if r['p'][0][0] < -50 else r['w'], 'park': 0} if r['n'] == 'Purbrook Street' else r for r in D['roads'] if r['k'] in SPD and (r['w'] > 5.15 or r['o'] and (r['w'] > 3.4 or r['k'] in ('trunk', 'primary', 'secondary') and r['w0'] > 5.15 and LineString(r['p']).length < 45) or r['n'] == 'Purbrook Street' or r['w0'] > 5.15 and r['w'] > 4.2 and any(min(abs(p[0] - X0), abs(p[0] - X1), abs(p[1] - Z0), abs(p[1] - Z1)) < 1.5 for p in (r['p'][0], r['p'][-1])))]
_tb = [r for r in use if r['n'] == 'Tower Bridge']; _te = [(p, r) for r in _tb for p in (r['p'][0], r['p'][-1])]      # the map leaves the road out where it runs under the two towers
use += [{**r, 'p': [p, q], 'park': 0} for i, (p, r) in enumerate(_te) for q, t in _te[i + 1:] if r is not t and 1 < math.dist(p, q) < 14]
_c = {}; [_c.__setitem__(key(p), _c.get(key(p), 0) + 1) for r in use for p in r['p']]                                        # and hairline gaps in a street that carries on
_e = [(p, math.atan2(p[1] - q[1], p[0] - q[0]), r, k) for r in use for p, q, k in ((r['p'][0], r['p'][1], 0), (r['p'][-1], r['p'][-2], 1)) if _c[key(p)] == 1]; _g = 0
for i, (p, a, r, k) in enumerate(_e):
    for q, b, t, m in _e[i + 1:]:
        d = math.dist(p, q)
        if .15 < d < 2.5 and r['n'] and r['n'] == t['n'] and math.cos(b - a) < -.8 and not (r['o'] and t['o'] and k == m): use.append({**r, 'o': r['o'] and t['o'], 'p': [p, q] if k else [q, p], 'park': 0}); _g += 1; print('  joined', r['n'], round(d, 1))
cnt = {}
for r in use:
    for i, p in enumerate(r['p']): cnt[key(p)] = cnt.get(key(p), 0) + (1 if 0 < i < len(r['p']) - 1 else 1)
ED = []          # (a one-way street needs room for one lane only: asking for two cut Kingsway, London Wall and most flyovers off at one narrow link)
for r in use:
    cur = [r['p'][0]]
    for i, p in enumerate(r['p'][1:], 1):
        cur.append(p)
        if cnt[key(p)] > 1 or i == len(r['p']) - 1:
            if sum(math.dist(a, b) for a, b in zip(cur, cur[1:])) > .3: ED.append(dict(p=cur, w=max(r['w'], 3.5) if r['o'] else r['w'], o=r['o'], k=r['k'], s=-r.get('park', 0), n=r['n']))
            cur = [p]
SBQ = [b['q'] for b in SOL if b['mh'] < 3.5]; SBT = STRtree(SBQ); _n = len(ED)
ED = [e for e in ED if LineString(e['p']).intersection(F.SOLIDREG.union(F.ADDREG)).length < .5]
_kc = LineString([F.W('K')(2.6, y) for y in (-15, 198)]); _kb = _kc.buffer(5.5, cap_style='flat')
for e in ED:                                               # Tower Bridge Road keeps to the shots' own narrower lanes between the two rows
    if LineString(e['p']).intersection(_kb).length > .6 * LineString(e['p']).length and abs(np.dot(np.subtract(e['p'][-1], e['p'][0]), np.subtract(_kc.coords[1], _kc.coords[0]))) > .9 * math.dist(e['p'][0], e['p'][-1]) * _kc.length: e['w'], e['s'] = 7.2, 0; print('  high street route', [round(v) for p_ in (e['p'][0], e['p'][-1]) for v in p_])
for e in ED:
    _l = LineString(e['p']); _x = [(i, round(SBQ[i].intersection(_l).length, 1)) for i in SBT.query(_l) if SBQ[i].intersection(_l).length > .3]
    if sum(v for _, v in _x) >= 1.5 and e['n'] != 'Tower Bridge': print('  DROP', [round(v) for p_ in (e['p'][0], e['p'][-1]) for v in p_], [(v, [round(c) for c in SBQ[i].bounds]) for i, v in _x])
ED = [e for e in ED if e['n'] == 'Tower Bridge' or sum(SBQ[i].intersection(LineString(e['p'])).length for i in SBT.query(LineString(e['p']))) < 1.5]; say(f'routes through buildings dropped: {_n - len(ED)}') if 'say' in globals() else print('  routes through buildings dropped:', _n - len(ED))
ROUTE = [dict(p=[tuple(q) for q in e['p']], w=e['w'], o=e['o'], k=e['k'], s=e['s'], n=e['n']) for e in ED]; J = {}          # joined up with the neighbours' and pruned by nets.py
WALK = []
def okw(x, z): return at(x, z) in (0,) and all(at(x + a, z + b) not in (2, 3) for a, b in ((.7, 0), (-.7, 0), (0, .7), (0, -.7))) and all(at(x + a, z + b) != 1 for a, b in ((.6, 0), (-.6, 0), (0, .6), (0, -.6))) and inb(x, z, -.5) and (not EREG.contains(Point(x, z)) or F.DROPS.contains(Point(x, z)))
CB = STRtree([Point(c[0], c[1]).buffer(max(c[2], c[3]) / 2 + .35) for c in COL if c[6] > .6 and max(c[2], c[3]) < 6]); big = [LineString([(c[0] - c[2] / 2 * math.cos(c[4]), c[1] + c[2] / 2 * math.sin(c[4])), (c[0] + c[2] / 2 * math.cos(c[4]), c[1] - c[2] / 2 * math.sin(c[4]))]).buffer(c[3] / 2 + .4) for c in COL if c[6] > .6 and max(c[2], c[3]) >= 6 and c[5] < 1.7]; BT = STRtree(big)
for r in D['roads']:
    if r['k'] == 'service': continue
    L = LineString(r['p']).length
    if L < 14: continue
    for sd in (-1, 1):
        for off in ((1.7, 2.3, 1.3, 3.1) if not r['b'] else (1.4, 1.1)):
            ln = LineString(r['p']).offset_curve(sd * (r['w'] / 2 + off)); ln = max(ln.geoms, key=lambda g: g.length) if ln.geom_type == 'MultiLineString' else ln
            if ln.length < 14: continue
            P_ = [ln.interpolate(t) for t in np.arange(0, ln.length, 1.5)]; xy = [(p.x, p.y) for p in P_]; bad = np.array([not okw(*p) for p in xy]); bad[CB.query(np.array(P_, dtype=object), predicate='intersects')[0]] = True; bad[BT.query(np.array(P_, dtype=object), predicate='intersects')[0]] = True; i = 0; got = 0
            while i < len(xy):
                if bad[i]: i += 1; continue
                j = i
                while j < len(xy) and not bad[j]: j += 1
                if (j - i) * 1.5 > 20: WALK.append([round(float(v), 1) for p in LineString(xy[i:j]).simplify(.15).coords for v in p]); got += j - i
                i = j
            if got * 1.5 > ln.length * .5: break
if HOME: WALK.append([round(v, 1) for z in (-37, 37) for v in EW(1.7, z)]); WALK.append([round(v, 1) for p in ((-10.9, -40), (-11.2, 8), (-11.4, 16), (-9.7, 26.5), (-9.7, 42)) for v in EW(*p)]); J['walk'] = WALK; J['estate'] = [*EP, ER]; J['ereg'] = [[round(v, 2) for v in p] for q in parts_of(ESTR) for p in q.exterior.coords]
IDLE = []                                                  # people standing about outside shops, at bus stops
for x, z, h, wt, *_ in LIGHTS:
    if h == 2.3 and wt >= 35 and okw(x, z) and FR.random() < .35: q = road_at(x, z, 14); IDLE.append([round(x, 1), round(z, 1), round(math.atan2(q[1] - x, q[2] - z) if q else 0, 2)])
J['idle'] = IDLE
RAILV = [r['p'] for r in D['rail'] if r['v']]
log('routes', len(ROUTE), 'walk', len(WALK), 'idle', len(IDLE))
