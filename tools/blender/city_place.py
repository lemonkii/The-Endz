# Part of city.py: every street object gets a last check with its real footprint. It must stand clear of the kerb, the walls, the water, shop doors and
# everything else, and leave room to walk past. If it does not, it is moved the shortest way to a spot that works; if there is none within reach, it goes.
SIZE_ = dict(cabinet=(1.1, .4), bin=(.54, .54), shelter=(3.6, 1.37), bench=(1.8, .75), postbox=(.58, .58), phonebox=(1.0, 1.0), wheelie=(.62, .78), wheelie2=(.62, .78), eurobin=(1.32, 1.08), bags=(1.1, .8), lamp_sod=(.3, .3), lamp_pale=(.3, .3), lamp_low=(.3, .3), lamp_globe=(.48, .48), belisha=(.2, .2), signal=(.36, .36), tree_a=(.4, .4), tree_b=(.4, .4), tree_c=(.4, .4), barrier=(2.06, .5))
TALL_ = dict(lamp_sod=7.6, lamp_pale=8.4, lamp_low=5.2, lamp_globe=3.7, tree_a=8.5, tree_b=6.6, tree_c=10.5, signal=3.4, belisha=3, shelter=2.6, phonebox=2.6); CROWN = dict(tree_a=3.1, tree_b=2.5, tree_c=3.6); BINS = ('wheelie', 'wheelie2', 'eurobin', 'bags')
#            kerb gap, wall gap, how far it may move
RULE = dict(cabinet=(.45, .04, 3.5), bin=(.45, .3, 2), shelter=(.45, .1, 3), bench=(.5, .1, 2), postbox=(.45, .15, 2), phonebox=(.45, .06, 2.5), lamp_sod=(.3, .12, 2), lamp_pale=(.3, .12, 2), lamp_low=(.3, .12, 2), lamp_globe=(.3, .1, 2), signal=(.25, .15, 2), belisha=(.25, .15, 2)); RULE.update({k: (.9, .02, 1.5) for k in BINS}); RULE.update({k: (.45, 1.7, 3) for k in CROWN})
def tree_of(L): L = [q for q in L if not q.is_empty]; return L, STRtree(L)
def rect_(x, z, w, d, a): c, s = math.cos(a), math.sin(a); return Polygon([(x + u * c + v * s, z - u * s + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
def by(T, g, r=0): L, t = T; return [L[i] for i in t.query(g.buffer(r) if r else g)]
_road = tree_of(list(chunks(road))); _wall = tree_of(parts_of(low_)); _wat = tree_of([q for w in parts_of(water.difference(deck).difference(F.PIER)) for q in chunks(w)]); _over = tree_of(parts_of(viaD)); _high = [b for b in SOL if b['mh'] >= 4 and b['mh'] < 11]; _hi = (_high, STRtree([b['q'] for b in _high]))
_key = lambda x, z: (round(x, 2), round(z, 2)); mine = {_key(x, z) for k, v in PROPS.items() if k in SIZE_ for x, y, z, a, s in v}
_sol = tree_of([rect_(c[0], c[1], c[2], c[3], c[4]) for c in COL if c[5] < 1.5 and c[6] > .3 and _key(c[0], c[1]) not in mine]); _door = tree_of([rect_(x + math.sin(q[2]) * .72, z + math.cos(q[2]) * .72, 1.5, 1.4, q[2]) for (x, z), q in zip(MOUTHS, ROOMS)])
LAND_ = []                                                 # where a crossing meets the footway: nothing to walk into but its own poles
for ci, s_, *_ in ZEB + MIDS:
    c = CHN[ci]; x, z, tx, tz = on(c, s_)
    for sd in (-1, 1):
        o = next((o for o in np.arange(c['w'] / 2 - .5, c['w'] / 2 + 6, .25) if at(x - tz * sd * o, z + tx * sd * o) != 1), None)
        if o: LAND_.append(rect_(x - tz * sd * (o + 1.1), z + tx * sd * (o + 1.1), 2.8, 2.4, math.atan2(-tz, tx)))
_land = tree_of(LAND_); _post = STRtree(_pp := [Point(q[0], q[2]) for k in ('lamp_sod', 'lamp_pale', 'lamp_low') for q in PROPS.get(k, [])]); KERB_ = dict(shelter=(3.5, 1.35), postbox=(4.5, .9))
_set = {}; REP = {}; MOVE = {}
def others(g, x, z): return any(g.intersects(o) for i in (-1, 0, 1) for j in (-1, 0, 1) for o in _set.get((int(x // 4) + i, int(z // 4) + j), ()))
def fits(k, x, z, a, near_):                                # near_ = kerbs, walls round about
    w, d = SIZE_[k]; g = rect_(x, z, w, d, a); kg, wg, _ = RULE[k]; R_, W_ = near_; dr = min((g.distance(q) for q in R_), default=99)
    if dr < kg: return None
    dw = min((g.distance(q) for q in W_), default=99)
    if dw < wg or k not in CROWN and not k.startswith(('lamp', 'sig', 'bel')) and max(dr, dw) < 1.0: return None      # room to get past on one side or the other
    if any(g.intersects(q) for T in (_wat, _sol, _door) for q in by(T, g)) or others(g.buffer(2.4 if k in CROWN else .12), x, z) or k not in ('signal', 'belisha') and by(_land, g) and any(g.intersects(q) for q in by(_land, g)): return None
    t = TALL_.get(k, 1.5)
    if t > 6 and any(g.buffer(1).intersects(q) for q in by(_over, g, 1)): return None
    if t > 4 and any(_hi[0][i]['mh'] < t and g.intersects(_hi[0][i]['q']) for i in _hi[1].query(g)): return None
    return g, dw
def to_kerb(x, z, R_, r=7):                                  # which way the road is
    P = Point(x, z); b = min(((P.distance(q), q) for q in R_), key=lambda t: t[0], default=None)
    if not b or b[0] > r or b[0] < .02: return None
    p = shapely.shortest_line(P, b[1]).coords[-1]; return math.atan2(p[0] - x, p[1] - z)
SPOTS = sorted(((r * math.cos(t * math.pi / 8), r * math.sin(t * math.pi / 8)) for r in np.arange(.2, 3.6, .2) for t in range(16)), key=lambda p: math.hypot(*p))
for k in ['signal', 'belisha', 'lamp_sod', 'lamp_pale', 'lamp_low', 'lamp_globe', 'shelter', 'phonebox', 'postbox', 'tree_a', 'tree_b', 'tree_c', 'bench', 'cabinet', 'bin', *BINS]:
    keep = []; rep = REP[k] = [0, 0, 0]
    for x, y, z, a, s in PROPS.get(k, []):
        x_, z_ = x, z
        if k in KERB_:                                       # a stop or a post box in the middle of a square goes to the edge of the road
            P = Point(x, z); q_ = min(((P.distance(q), q) for q in by(_road, P, 16)), key=lambda t: t[0], default=None)
            if q_ and q_[0] > KERB_[k][0]: p_ = shapely.shortest_line(P, q_[1]).coords[-1]; t_ = KERB_[k][1] / q_[0]; x, z = p_[0] + (x - p_[0]) * t_, p_[1] + (z - p_[1]) * t_
        P = Point(x, z); near_ = by(_road, P, 9), by(_wall, P, 9); turn = k in ('cabinet', 'bin', 'shelter', 'postbox', 'phonebox', 'bench'); hit = None
        for dx, dz in [(0, 0)] + [q for q in SPOTS if math.hypot(*q) <= RULE[k][2]]:
            X, Z = x + dx, z + dz; A = a
            if turn: t = to_kerb(X, Z, near_[0]); A = a if t is None else t
            hit = fits(k, X, Z, A, near_)
            if hit and k in CROWN:                          # leaves stop short of the wall and of any lamp instead of growing through them
                i_ = _post.query_nearest(Point(X, Z), max_distance=5, return_distance=True, all_matches=False); s2 = min(s, (hit[1] - .1) / (CROWN[k] * .95), (i_[1][0] - .2) / CROWN[k] if len(i_[1]) else 9); hit = hit if s2 > .5 else None
            if hit: break
        if hit and k in CROWN: s = s2
        if not hit: rep[2] += 1; MOVE[k, _key(x_, z_)] = None; continue
        dx, dz = X - x_, Z - z_; rep[0 if math.hypot(dx, dz) < .001 else 1] += 1; MOVE[k, _key(x_, z_)] = (dx, dz, A); keep.append((X, y, Z, A, s)); _set.setdefault((int(X // 4), int(Z // 4)), []).append(hit[0])
    if k in PROPS: PROPS[k] = keep
keep = []; rep = REP['barrier'] = [0, 0, 0]
for x, y, z, a, s in PROPS.get('barrier', []):
    g = rect_(x, z, *SIZE_['barrier'], a)
    if others(g.buffer(-.03), x, z) or any(g.intersects(q) for q in by(_wall, g)): rep[2] += 1; MOVE['barrier', _key(x, z)] = None
    else: rep[0] += 1; keep.append((x, y, z, a, s)); _set.setdefault((int(x // 4), int(z // 4)), []).append(g)
PROPS['barrier'] = keep
# what you bump into goes with it, turned the same way
at_ = {}; [at_.setdefault(q, []).append(k) for k, q in MOVE]; out = []; HARD = dict(cabinet=1.3, bin=1.08, wheelie=1.1, wheelie2=1.1, eurobin=1.3, postbox=1.6, phonebox=2.5, shelter=2.6, bench=.5)
for c in COL:
    ks = [k for k in at_.get(_key(c[0], c[1]), ()) if k not in HARD]
    if at_.get(_key(c[0], c[1])) and not ks and c[6] < 3: continue                                        # made again below, from the real footprint
    if ks: m = MOVE[ks[0], _key(c[0], c[1])]; c = m and (c[0] + m[0], c[1] + m[1], *c[2:])
    if c: out.append(c)
COL[:] = out
for k, h in HARD.items(): [solid(x, z, *SIZE_[k], a, 0, h) for x, y, z, a, s in PROPS.get(k, [])]
# and so does its light
REACH = dict(lamp_sod=1.5, lamp_pale=1.7, lamp_globe=0, lamp_low=.9, signal=.16, belisha=0, shelter=0, phonebox=0); LK = {}
for (k, q), m in MOVE.items():
    if k in REACH: LK.setdefault((int(q[0] // 4), int(q[1] // 4)), []).append((k, q, m))
KIND = dict(avi=(), red=('signal',), green=('signal',), beacon=('belisha',), sod=('lamp_sod',), low=('lamp_low',), pale=('lamp_pale',), globe=('lamp_globe',))
def follow(x, z, ks):
    b = min(((abs(math.hypot(x - q[0], z - q[1]) - REACH[k]), math.hypot(x - q[0], z - q[1]), m) for i in (-1, 0, 1) for j in (-1, 0, 1) for k, q, m in LK.get((int(x // 4) + i, int(z // 4) + j), ()) if k in ks), key=lambda t: t[:2], default=None); return b[2] if b and b[0] < .03 else (0, 0, 0)
LAMPS[:] = [(l[0] + m[0], l[1], l[2] + m[1], l[3]) for l in LAMPS for m in [follow(l[0], l[2], KIND.get(l[3], ()))] if m]
LIGHTS[:] = [(l[0] + m[0], l[1] + m[1], *l[2:]) for l in LIGHTS for m in [follow(l[0], l[1], tuple(k for k in REACH if k not in ('signal', 'belisha')) if l[3] in (800, 430, 560, 210, 45, 14) else ())] if m]
_ac = tree_of([rect_(q[0] + q[3] / 2 * math.cos(q[2]), q[1] - q[3] / 2 * math.sin(q[2]), q[3], 1.2, q[2]) for q in ROOMS]); n_ = len(PROPS['ac'])
_out = lambda q, d: Point(q[0] + math.sin(q[3]) * d, q[2] + math.cos(q[3]) * d); PROPS['ac'] = [q for q in PROPS['ac'] if not any(o.intersects(_out(q, .4).buffer(.3)) for o in by(_wall, _out(q, .4), .3)) and not any(o.contains(Point(q[0], q[2])) for o in by(_ac, Point(q[0], q[2])))]; REP['ac'] = [len(PROPS['ac']), 0, n_ - len(PROPS['ac'])]      # not across a shop's name, nor where the next building stands against the wall
import pickle; pickle.dump(dict(road=_road[0], wall=_wall[0], water=_wat[0], col=list(COL)), open(HERE + '/place_geo.pkl', 'wb'))
log('street objects: fine, moved, removed', REP)
