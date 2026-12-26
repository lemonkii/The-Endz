# Part of city.py: the big railway stations. Read once before the viaducts are worked out (stn_plan makes the shapes), then called three more times: stn_paint, stn_build, stn_people.
# Shapes come from tools/osm/stations.json (made by tools/osm/stations.py); the doors and halls below are laid out by hand. x east, z south, y up.
# A station with its tracks up on arches: B = track bed, PY = platforms and concourse, one stair behind each street door. One on the ground: B = PAVE, the concourse is at street level and the platforms are a step up.
STN = []; STN_KIOSK = {}; STN_DRY = []
STN_DOORS = dict(
    waterloo=dict(extra=[[(-2303, 298), (-2245, 375), (-2262, 393), (-2322, 313)], [(-2469.2, 263.1), (-2445.0, 274.4), (-2450, 285), (-2470, 275)]], doors=[
        dict(at=(-2452.6, 270.9), i=(-.424, .905), W=14.4, w=7.0, big=True),                                                      # the arch at the corner, facing the cab road
        dict(at=(-2274.0, 336.5), i=(-.799, .602), W=17., w=9.0, big=True, hall=(34., 11.), tube='WATERLOO', shops=('dots4', 'grocer2', 'books2'))]),         # Waterloo Road: a street-level hall with the way down to the Tube
    charing=dict(doors=[dict(at=(-3233.8, -225.4), i=(.752, .659), W=15., w=7.4, big=True)]),                                     # the forecourt on the Strand
    cannon=dict(doors=[dict(at=(-808.6, -577.1), i=(-.283, .959), W=15., w=7.4, big=True)]),
    fenchurch=dict(doors=[dict(at=(-49.3, -595.1), i=(.954, .3), W=14., w=6.8, big=True)]),                                       # Fenchurch Place
    euston=dict(stray=90, ext=13, doors=[dict(at=(-3785.6, -2383.6), i=(-.545, -.838), W=17., w=9., big=True), dict(at=(-3730.6, -2425.5), i=(-.559, -.829), W=13., w=6., big=True)]),
    paddington=dict(doors=[dict(at=(-6762.7, -1123.8), i=(-.663, -.749), W=15., w=7.4, big=True)]),
    liverpool=dict(reach=14, doors=[dict(at=(-259.4, -1264.2), i=(.316, -.949), W=15., w=7.4, big=True), dict(at=(-172.2, -1253.6), i=(-.947, -.321), W=13., w=6., big=True)]),
    victoria=dict(stray=90, skip=('1',), doors=[dict(at=(-4552.8, 1149.3), i=(-.375, .927), W=17., w=9., big=True), dict(at=(-4493.8, 1169.4), i=(-.387, .922), W=13., w=6., big=True)]),
    marylebone=dict(heads=('1', '3'), doors=[dict(at=(-5834.6, -1792.7), i=(-.308, -.951), W=15., w=7.4, big=True)]),
)
def st_unit(a, b): L = math.hypot(a, b) or 1; return a / L, b / L
def st_rect(P, u0, u1, v0, v1): return Polygon([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
def stn_frame(o, i):
    """u goes in through the door, v along the wall; a wall from v- to v+ faces the street"""
    i = st_unit(*i); t = (i[1], -i[0]); return (lambda u, v: (o[0] + i[0] * u + t[0] * v, o[1] + i[1] * u + t[1] * v)), math.atan2(-i[1], i[0]), math.atan2(-t[1], t[0])
def stn_plan():
    f = HERE + '/../osm/stations.json'; J_ = json.load(open(f)) if os.path.exists(f) else {}
    for key, q in J_.items():
        if tuple(q['b']) != BLOCK or key not in STN_DOORS: continue
        G = STN_DOORS[key]; up = q['up']; D['rail'] += [dict(p=[tuple(v) for v in p], v=0) for p in q.get('rail', [])]; d = st_unit(*q['d']); t = (d[1], -d[0]); al = lambda p, d=d: p[0] * d[0] + p[1] * d[1]; la = lambda p, t=t: p[0] * t[0] + p[1] * t[1]; back = lambda a, l, d=d, t=t: (d[0] * a + t[0] * l, d[1] * a + t[1] * l)
        out = shapely.union_all([Polygon(q['out']).buffer(0), *[Polygon(e).buffer(.3) for e in G.get('extra', [])]]).buffer(.4, join_style='mitre').buffer(-.4, join_style='mitre'); out = max(parts_of(out), key=lambda g: g.area); out = Polygon(out.exterior).simplify(.25); out = max(parts_of(out.intersection(shapely.box(*(lambda r: (r[0] + .6, r[1] + .6, r[2] - .6, r[3] - .6))(CLIP.bounds)))), key=lambda g: g.area)
        pl = [(n, max(parts_of(Polygon(p).buffer(0).buffer(-.05)), key=lambda g: g.area)) for n, p in q['plat']]; hd = []
        for n, p in pl: c = [v for v in p.exterior.coords if out.buffer(G.get('reach', 3)).contains(Point(v))] or list(p.exterior.coords); m = min(map(al, c)); e = [v for v in c if al(v) < m + 2.6]; hd.append((la(np.mean(e, 0)), al(np.mean(e, 0)), p, n))
        hd.sort(key=lambda h: h[0]); hd = [h for h in hd if h[3] in G.get('heads', (h[3],)) and h[3] not in G.get('skip', ())]; hd = [h for h in hd if not any(abs(h[0] - k[0]) < 2.6 and k[1] < h[1] - 3 for k in hd)]; md = np.polyfit([h[0] for h in hd], [h[1] for h in hd], 1); hd = [h for h in hd if abs(h[1] - np.polyval(md, h[0])) < G.get('stray', 22)]; md = np.polyfit([h[0] for h in hd], [h[1] for h in hd], 1)
        if 'ext' in G:                                    # platforms that start further back than their neighbours are run out to the same line
            rl = shapely.union_all([LineString(k['p']) for k in D['rail'] if len(k['p']) > 1 and LineString(k['p']).distance(out) < 5]).buffer(1.7); new = {}
            for h in hd:
                a = min(k[1] for k in hd if abs(k[0] - h[0]) <= G['ext'])
                if h[1] - a < 2: continue
                X = [la(v) for v in h[2].intersection(LineString([back(h[1] + 6, h[0] - 9), back(h[1] + 6, h[0] + 9)]).buffer(1)).bounds and [c for g in parts_of(h[2].intersection(LineString([back(h[1] + 6, h[0] - 9), back(h[1] + 6, h[0] + 9)]).buffer(1))) for c in g.exterior.coords]]; l0, l1 = (min(X), max(X)) if X else (h[0] - 2, h[0] + 2)
                q_ = max(parts_of(h[2].union(Polygon([back(a, l0), back(a, l1), back(h[1] + 6, l1), back(h[1] + 6, l0)]).difference(rl)).buffer(.1).buffer(-.1)), key=lambda g: g.area); new[id(h[2])] = (h[0], a, q_, h[3])
            pl = [(n, new[id(p)][2] if id(p) in new else p) for n, p in pl]; hd = [new.get(id(h[2]), h) for h in hd]; md = np.polyfit([h[0] for h in hd], [h[1] for h in hd], 1)
        H = [back(np.polyval(md, hd[0][0] - 90), hd[0][0] - 90), *[back(h[1], h[0]) for h in hd], back(np.polyval(md, hd[-1][0] + 90), hd[-1][0] + 90)]; conc = Polygon([*H, *[(p[0] - d[0] * 500, p[1] - d[1] * 500) for p in H[::-1]]]).buffer(0).intersection(out); conc = max(parts_of(conc), key=lambda g: g.area)
        via = shapely.union_all([poly(p) for p in D['viaMass']]); dk = shapely.union_all([poly(p) for p in D['viaDeck']]); PLU = shapely.union_all([p for n, p in pl])
        S = shapely.union_all([out, PLU.buffer(1.), PLU.buffer(7.).intersection(via.union(dk))]).buffer(.3, join_style='mitre').buffer(-.3, join_style='mitre') if up else out; S = max(parts_of(S), key=lambda g: g.area); S = max(parts_of(S.intersection(shapely.box(*CLIP.bounds))), key=lambda g: g.area); S = Polygon(S.exterior).simplify(.12)
        SB = shapely.union_all([dk, road.buffer(.6)]).intersection(S.difference(conc.buffer(8))) if up else Polygon(); SB = shapely.union_all([g for g in parts_of(SB) if g.area > 30]) if up else SB; SM = S.difference(SB)
        s_ = dict(key=key, n=q['n'], up=up, d=d, t=t, al=al, la=la, back=back, out=out, S=S, SB=SB, SM=SM, conc=conc, H=H, plat=pl, heads=hd, G=G, B=HV if up else PAVE, PY=HV + .7 if up else PAVE + .7, C=HV + .7 if up else PAVE + .012, EV=HV + 10. if up else 12.5, r=math.atan2(-d[1], d[0]), rt=math.atan2(-t[1], t[0])); s_['doors'] = []
        for g in G['doors']:
            P, ri, rt = stn_frame(g['at'], g['i']); e = dict(g, P=P, ri=ri, rt=rt); hh = g.get('hall')
            if up:
                n = math.ceil((s_['C'] - PAVE) / .17); run = n * .34; u0 = 12. if hh else 3.; vc = 5.6 if hh else 0.; e['stair'] = dict(n=n, u0=u0, u1=u0 + run, vc=vc, w=6.4 if hh else g['w'] - .6); v = e['stair']; e['void'] = st_rect(P, 7.4 if hh else .5, v['u1'], vc - v['w'] / 2 - .4, vc + v['w'] / 2 + .4); e['room'] = st_rect(P, -1.2, hh[0], -hh[1], hh[1]) if hh else st_rect(P, -1.2, v['u1'], vc - v['w'] / 2 - .4, vc + v['w'] / 2 + .4)
                if g.get('tube'): k = P(15., -5.6); STN_KIOSK[g['tube']] = (k[0], k[1], ri)
            else: e['void'] = Polygon(); e['room'] = st_rect(P, -1.2, 6, -g['w'] / 2, g['w'] / 2)
            s_['doors'].append(e)
        STN.append(s_); STN_DRY.append(dict(e=[round(float(v), 1) for p in conc.buffer(2.8).simplify(.5).exterior.coords[:-1] for v in p], n=q['n'].title().replace("'S", "'s"), y=round(s_['EV'] + 3, 1), c=round(s_['C'], 2), p=[round(float(v), 1) for p in out.simplify(1.2).exterior.coords[:-1] for v in p])); log('station', q['n'], 'body', round(S.area), 'concourse', round(conc.area), 'over roads', round(SB.area), 'platforms', len(pl), 'in line', len(hd))
def stn_over(S_):                                          # what the map has standing inside a station: roofs go, tall blocks are lifted on to its roof (Embankment Place, Cannon Place, Victoria Place), the rest is the station itself
    for s in STN:
        S, y, out, n = s['S'], s['EV'] + 2.85, [], 0
        for b in S_:
            if not b['q'].intersects(S): out.append(b); continue
            i = b['q'].intersection(S).area
            if i < .04 * b['q'].area or i < 8: out.append(b); continue
            if b['c'] == 'roof' and i > .4 * b['q'].area: continue
            if i < .96 * b['q'].area: out += [{**b, 'q': g} for g in parts_of(b['q'].difference(S)) if g.area > 12]
            if b['h'] > y + 4 and not b.get('x'): k = [{**b, 'q': g, 'mh': max(b['mh'], y), 'c': 'office' if b['c'] == 'roof' else b['c']} for g in parts_of(b['q'].intersection(S)) if g.area > 40]; out += k; n += len(k)
        S_ = out; log('lifted on to the roof of', s['n'], n)
    return S_
def stn_paint():                                           # the class map: solid, but for the halls you can walk into from the street
    for s in STN:
        paint(s['SM'] if s['up'] else s['S'], 3)
        for e in s['doors']: paint(e['room'].intersection(s['S'].buffer(2)), 0)
        if not s['up']: paint(s['conc'].buffer(-.4), 0)
# ---- little builders
BC = lambda i, a=0., b=0., c=1., d=1.: ((i % 4 + a) / 4 + .003, 1 - (i // 4 + d) / 4 + .003, (i % 4 + c) / 4 - .003, 1 - (i // 4 + b) / 4 - .003)          # a square of lit_stn_bits
SN = lambda i: (.004, 1 - (i + 1) / 16 + .004, .996, 1 - i / 16 - .004)
SNN = ['WATERLOO', 'CHARING CROSS', 'CANNON STREET', 'FENCHURCH STREET', 'EUSTON', 'PADDINGTON', 'LIVERPOOL STREET', 'VICTORIA', 'MARYLEBONE', "KING'S CROSS", 'BLACKFRIARS', 'WAY OUT', 'TRAINS', 'UNDERGROUND', 'PLATFORMS', 'COACHES']
SNO = lambda n: ((n - 1) % 8 / 8 + .004, 1 - ((n - 1) // 8 + 1) / 4 + .004, (n - 1) % 8 / 8 + .121, 1 - ((n - 1) // 8) / 4 - .004)
BRONZE, DARKM = sw('oak'), sw('char')
def st_tris(layer, T, y, up=True, flag=5, tint=128, warm=128, g='s'):
    """flat pieces lit by the hall they are in. flag 5 dim, 6 bright: both keep the ground's own scale"""
    for t in T:
        q = bucket(t[:, 0].mean(), t[:, 1].mean(), g); ar = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1]); o = (0, 1, 2) if (ar < 0) == up else (0, 2, 1); i = q.nv
        for j in o: q.p.append((t[j, 0], y, t[j, 1])); q.n.append((0, 1 if up else -1, 0)); q.uv.append((0, 0)); q.a.append((layer, tint, warm, flag))
        q.ix += (i, i + 1, i + 2); q.nv += 3
def st_slope(layer, T, yf, uvf, up=True, flag=0, tint=128, warm=128):          # the same on a slope: height and picture from functions of the place
    for t in T:
        q = bucket(t[:, 0].mean(), t[:, 1].mean(), 's'); ar = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1]); o = (0, 1, 2) if (ar < 0) == up else (0, 2, 1); v = [(t[j, 0], yf(*t[j]), t[j, 1]) for j in o]; a, b, c = (np.array(k) for k in v); n = np.cross(b - a, c - a); n = tuple(float(k) for k in n / (np.linalg.norm(n) or 1)); i = q.nv; U = [uvf(*t[j]) for j in o]; m = (math.floor(min(u[0] for u in U)), math.floor(min(u[1] for u in U)))
        for k in range(3): q.p.append(v[k]); q.n.append(n); q.uv.append((U[k][0] - m[0], U[k][1] - m[1])); q.a.append((layer, tint, warm, flag))
        q.ix += (i, i + 1, i + 2); q.nv += 3
def st_ring_edges(g):                                         # every outline as edges that face outwards
    for q in parts_of(g):
        for r in [orient(q, 1.).exterior, *orient(q, 1.).interiors]:
            c = list(r.coords)
            for a, b in zip(c, c[1:]):
                L = math.dist(a, b)
                if L > .04: yield a, b, L, (b[1] - a[1]) / L, -(b[0] - a[0]) / L
def st_cut_edge(a, b, L, n):                                  # an edge in n equal pieces
    P = lambda k: (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n); return [(P(k), P(k + 1)) for k in range(n)]
def st_cover(q, y0, y1, ang, tol=.3, long=36., over=True):
    """a flat shape as few boxes as will do: cut into lengths, each laid along its own direction. over = never leave a gap (may stick out by tol)"""
    for g in parts_of(q):
        c, s = math.cos(ang), math.sin(ang); f = lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c); X = [f(p)[0] for p in g.exterior.coords]; x0, x1 = min(X), max(X); n = max(1, round((x1 - x0) / long)); w = lambda x, z: (x * c + z * s, -x * s + z * c)
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; m = Polygon([w(a, -9e4), w(b, -9e4), w(b, 9e4), w(a, 9e4)])
            for h in parts_of(g.intersection(m)):
                if h.area < .3: continue
                r = list(h.minimum_rotated_rectangle.exterior.coords); e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(*e)); A = math.atan2(-(e[1][1] - e[0][1]), e[1][0] - e[0][0]); A = ang if h.area > .93 * (h.bounds[2] - h.bounds[0]) * (h.bounds[3] - h.bounds[1]) and h.area > 200 else A; st_sweep(h, y0, y1, A, tol, over)
def st_sweep(h, y0, y1, A, tol, over):
    c, s = math.cos(A), math.sin(A); f = lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c); w = lambda x, z: (x * c + z * s, -x * s + z * c); g = Polygon([f(p) for p in h.exterior.coords], [[f(p) for p in r.coords] for r in h.interiors]).buffer(0); x0, z0, x1, z1 = g.bounds; st = .25; n = max(2, math.ceil((x1 - x0) / st)); st = (x1 - x0) / n; run = []
    for i in range(n + 1):
        iv = []
        if i < n:
            for l in ([k] if (k := g.intersection(LineString([(x0 + (i + .5) * st, z0 - 1), (x0 + (i + .5) * st, z1 + 1)]))).geom_type == 'LineString' else getattr(k, 'geoms', [])):
                if l.geom_type == 'LineString' and l.length > .2: iv.append((l.bounds[1], l.bounds[3]))
        keep = []
        for i0, a0, a1, b0, b1 in run:                     # a0..a1 = how far the near edge has wandered, b0..b1 the far one
            m = next((v for v in iv if max(a1, v[0]) - min(a0, v[0]) < tol and max(b1, v[1]) - min(b0, v[1]) < tol), None)
            if m: iv.remove(m); keep.append((i0, min(a0, m[0]), max(a1, m[0]), min(b0, m[1]), max(b1, m[1])))
            else:
                u0, u1 = x0 + i0 * st, x0 + i * st; lo, hi = (a0, b1) if over else ((a0 + a1) / 2, (b0 + b1) / 2); solid(*w((u0 + u1) / 2, (lo + hi) / 2), u1 - u0 + .04, hi - lo, A, y0, y1)
        run = keep + [(i, v[0], v[0], v[1], v[1]) for v in iv]
def st_bar(a, b, y0, y1, th, layer, uv, flag=7, g='d', tint=128, **k):       # an upright slab from a to b
    L = math.dist(a, b); box(layer, (a[0] + b[0]) / 2, y0, (a[1] + b[1]) / 2, L, y1 - y0, th, math.atan2(-(b[1] - a[1]), b[0] - a[0]), uv, g=g, flag=flag, tint=tint, **k)
def st_rail(a, b, y, solid_=True):                           # a balustrade: iron uprights, a bronze hand rail, dark glass
    L = math.dist(a, b); r = math.atan2(-(b[1] - a[1]), b[0] - a[0]); n = max(1, round(L / 2.)); B_ = L_('lit_stn_bits')
    st_bar(a, b, y + 1.0, y + 1.08, .09, L_('river_bits'), BRONZE); st_bar(a, b, y, y + .16, .12, B_, BC(6))
    for i in range(n * 5 + 1): x, z = a[0] + (b[0] - a[0]) * i / (n * 5), a[1] + (b[1] - a[1]) * i / (n * 5); w = .07 if i % 5 == 0 else .03; box(L_('river_bits'), x, y + .16, z, w, .86, w, r, DARKM, g='d', skip='tb', flag=7)
    if solid_: solid((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, L + .1, .14, r, y - .5, y + 1.25)
def st_sign(P0, r, y, w, uv, layer, two=True, hang=0., flag=7, h=None, th=.12):       # a board: middle, the way it runs, foot, width
    h = h or w / 16; x, z = P0; c, s_ = math.cos(r), math.sin(r); a, b = (x - c * w / 2, z + s_ * w / 2), (x + c * w / 2, z - s_ * w / 2); nx, nz = (b[1] - a[1]) / w, -(b[0] - a[0]) / w; o = th / 2 + .012; st_bar(a, b, y - .05, y + h + .05, th, L_('lit_stn_bits'), BC(6), flag=flag)
    wall(layer, (a[0] + nx * o, a[1] + nz * o), (b[0] + nx * o, b[1] + nz * o), y, y + h, uv, lap=False, g='d', flag=flag)
    if two: wall(layer, (b[0] - nx * o, b[1] - nz * o), (a[0] - nx * o, a[1] - nz * o), y, y + h, uv, lap=False, g='d', flag=flag)
    if hang: [box(L_('river_bits'), x + c * k * w * .38, y + h, z - s_ * k * w * .38, .05, hang, .05, r, DARKM, g='d', skip='tb', flag=7) for k in (-1, 1)]
def st_column(x, z, y0, y1, r, brk=True, rad=.26):            # cast iron: base, shaft of eight sides, four brackets at the head
    B_ = L_('lit_stn_bits'); n = 8; pt = lambda R_, k: (x + math.cos(k * math.pi / 4 + .39) * R_, z + math.sin(k * math.pi / 4 + .39) * R_); box(B_, x, y0, z, .78, .5, .78, r, BC(6), g='s', skip='b', flag=7)
    for k in range(n): a, b = pt(rad, k), pt(rad, k + 1); quad(B_, (b[0], y0 + .5, b[1]), (a[0], y0 + .5, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), BC(7, k / 8, .02, k / 8 + .12, .98), g='s', flag=7, tint=106)
    box(B_, x, y1 - 1.9, z, .74, .16, .74, r, BC(7), g='s', flag=7, tint=96)
    if brk:
        for k in range(4):
            c, s_ = math.cos(r + k * math.pi / 2), math.sin(r + k * math.pi / 2); nx, nz = s_ * .05, c * .05; A = lambda u, y, sd: (x + c * u + nx * sd, y, z - s_ * u + nz * sd)
            for sd in (1, -1): q_ = [A(.24, y1 - 1.75, sd), A(1.9, y1 - .1, sd), A(1.9, y1, sd), A(.24, y1, sd)]; quad(B_, *(q_ if sd > 0 else q_[::-1]), BC(6), g='d', flag=7, tint=150)
    solid(x, z, .62, .62, r, y0, y1)
def st_train(tr, s0, n, y, red):                              # a train standing on a line of points, from s0 on, n carriages
    T_ = L_('lit_stn_train'); W_, H_, C_ = 1.4, 3.58, 19.6; v0 = .25 if red else .625; oth = 0
    for i in range(n):
        a, b = tr.interpolate(s0 + i * 20.), tr.interpolate(s0 + i * 20. + C_); a, b = (a.x, a.y), (b.x, b.y); L = math.dist(a, b); c, s_ = (b[0] - a[0]) / L, (b[1] - a[1]) / L; r = math.atan2(-s_, c); P = lambda u, v: (a[0] + c * u - s_ * v, a[1] + s_ * u + c * v); mx, mz = P(L / 2, 0)
        for p_, q_ in ((P(0, W_), P(L, W_)), (P(L, -W_), P(0, -W_))):
            nx, nz = (q_[1] - p_[1]) / L, -(q_[0] - p_[0]) / L; p_, q_ = (p_, q_) if (nx * (p_[0] - mx) + nz * (p_[1] - mz)) > 0 else (q_, p_); wall(T_, p_, q_, y, y + H_, (.004, v0 + .004, .996, v0 + .371), lap=False, flag=7)
        box(T_, mx, y + H_ - .02, mz, L, .12, 1.9, r, (.52, .14, .98, .23), g='s', skip='b', flag=7, tint=100)
        for u in (0, L):
            if (u == 0 and i == 0) or (u and i == n - 1): p_, q_ = (P(u, W_), P(u, -W_)) if u == 0 else (P(u, -W_), P(u, W_)); nx, nz = (q_[1] - p_[1]), -(q_[0] - p_[0]); e = 1 if u else -1; p_, q_ = (p_, q_) if (nx * c + nz * s_) * e > 0 else (q_, p_); wall(T_, p_, q_, y + .3, y + H_, (.252 if red else .002, .004, .498 if red else .248, .246), lap=False, flag=7)
            else: p_, q_ = P(u, W_ - .3), P(u, -W_ + .3); e = 1 if u else -1; nx, nz = (q_[1] - p_[1]), -(q_[0] - p_[0]); p_, q_ = (p_, q_) if (nx * c + nz * s_) * e > 0 else (q_, p_); wall(T_, p_, q_, y + .3, y + H_ - .2, (.52, .02, .98, .23), lap=False, flag=7, tint=70)
        solid(mx, mz, L + .4, 2.8, r, y - .1, y + H_)
def st_archway(e, y1, foot, name, clock):                     # a stone gateway standing out from the wall: piers, arch, name, clock, pediment
    P, w, W, rt = e['P'], e['w'] / 2, e['W'] / 2, e['rt']; T_ = L_('tb_stone'); k = dict(flag=2, tint=134, lap=False); ts = 4.; sp = min(foot + 5.4, 5.4); R_ = w; F_ = -1.15; bk = .45; N = 12; top = y1
    def fc(v0, v1, a, b, u=F_, **o): wall(T_, P(u, v0), P(u, v1), a, b, (v0 / ts + 9, a / ts, v1 / ts + 9, b / ts)[0:4], **{**k, **o})
    fc(-W, -w, ROAD, top); fc(w, W, ROAD, top)
    for i in range(N):                                      # the arch: strips above the curve, and its underside
        a0, a1 = math.pi * i / N, math.pi * (i + 1) / N; v0, v1 = -R_ * math.cos(a0), -R_ * math.cos(a1); h0, h1 = sp + R_ * math.sin(a0) * .92, sp + R_ * math.sin(a1) * .92
        p0, p1 = P(F_, v0), P(F_, v1); quad(T_, (p1[0], h1, p1[1]), (p0[0], h0, p0[1]), (p0[0], top, p0[1]), (p1[0], top, p1[1]), (v1 / ts + 9, h1 / ts, v0 / ts + 9, top / ts), flag=2, tint=134)
        q0, q1 = P(bk, v0), P(bk, v1); quad(T_, (p0[0], h0, p0[1]), (p1[0], h1, p1[1]), (q1[0], h1, q1[1]), (q0[0], h0, q0[1]), (0, 0, .4, .4), flag=8, tint=112)
        quad(T_, (q0[0], h0, q0[1]), (q1[0], h1, q1[1]), (q1[0], top, q1[1]), (q0[0], top, q0[1]), (0, h0 / ts, .3, top / ts), flag=7, tint=112)          # the inside face
        b0, b1 = P(F_ - .16, v0 * 1.09), P(F_ - .16, v1 * 1.09); H0, H1 = sp + R_ * math.sin(a0) * 1.01, sp + R_ * math.sin(a1) * 1.01; c0, c1 = P(F_ - .16, v0), P(F_ - .16, v1); quad(T_, (c1[0], h1, c1[1]), (c0[0], h0, c0[1]), (b0[0], H0, b0[1]), (b1[0], H1, b1[1]), (.1, .1, .3, .24), flag=2, tint=164)      # a raised ring of stones round it
    for sd in (-1, 1):
        a, b = (P(bk, sd * w), P(F_, sd * w)); a, b = (b, a) if sd > 0 else (a, b); wall(T_, a, b, ROAD, sp, (0, 0, .4, sp / ts), lap=False, flag=8, tint=118); a, b = (P(F_, sd * W), P(bk, sd * W)); a, b = (a, b) if sd > 0 else (b, a); wall(T_, a, b, ROAD, top, (0, 0, .4, top / ts), lap=False, flag=2, tint=118)
        a, b = P(bk, sd * w), P(bk, sd * W); a, b = (b, a) if sd > 0 else (a, b); wall(T_, a, b, ROAD, top, (0, 0, (W - w) / ts, top / ts), lap=False, flag=7, tint=112); c_ = P((F_ + bk) / 2, sd * (w + W) / 2); solid(*c_, W - w, bk - F_, rt, -1, top)
        for o in (.55, W - w - .55): x, z = P(F_ - .28, sd * (w + o)); box(T_, x, ROAD, z, .9, 1.3, .62, rt, (0, 0, .3, .32), g='s', skip='b', flag=2, tint=140); box(L_('pier_stone'), x, 1.2, z, .62, sp + R_ * .92 + .5 - 1.2, .4, rt, (0, 0, .24, 3.4), g='s', skip='tb', flag=2, tint=168); box(T_, x, sp + R_ * .92 + .5, z, .95, .5, .7, rt, (0, 0, .3, .12), g='s', flag=2, tint=150)
    yc = sp + R_ * .92 + 1.0; x, z = P(F_ - .3, 0); box(T_, x, yc, z, 2 * W + .8, .55, 1.0, rt, (0, 0, W / 2, .14), g='s', flag=2, tint=156); wn = 2 * W - 1.6; st_sign(P(F_ - .32, 0), rt, yc + .75, wn, SN(SNN.index(name)), L_('lit_stn_names'), two=False, flag=2, th=.3); yb = yc + .75 + wn / 16 + .2; box(T_, x, yb, z, 2 * W + .8, .4, 1.0, rt, (0, 0, W / 2, .1), g='s', flag=2, tint=150)
    if clock and top - yb > 2.6: q = P(F_ - .14, 0); box(T_, *(q[0], yb + .4, q[1]), 3.0, 2.7, .24, rt, (0, 0, .75, .66), g='s', skip='b', flag=2, tint=146); a, b = P(F_ - .29, -1.05), P(F_ - .29, 1.05); wall(L_('lit_stn_bits'), a, b, yb + .7, yb + 2.8, BC(0), lap=False, flag=2)
    a, b, m = P(F_ - .3, -W - .4), P(F_ - .3, W + .4), P(F_ - .3, 0); hp = 2.6; a2, b2, m2 = P(bk, -W - .4), P(bk, W + .4), P(bk, 0); quad(T_, (b[0], top, b[1]), (a[0], top, a[1]), (m[0], top + hp, m[1]), (m[0], top + hp, m[1]), (0, 0, W / 2, .7, 'gable'), flag=2, tint=138); quad(T_, (a2[0], top, a2[1]), (b2[0], top, b2[1]), (m2[0], top + hp, m2[1]), (m2[0], top + hp, m2[1]), (0, 0, W / 2, .7, 'gable'), tint=110)
    quad(T_, (a[0], top, a[1]), (a2[0], top, a2[1]), (m2[0], top + hp, m2[1]), (m[0], top + hp, m[1]), (0, 0, .5, W / 4), flag=2, tint=120); quad(T_, (m[0], top + hp, m[1]), (m2[0], top + hp, m2[1]), (b2[0], top, b2[1]), (b[0], top, b[1]), (0, 0, .5, W / 4), flag=2, tint=120); quad(T_, (a[0], top, a[1]), (b[0], top, b[1]), (b2[0], top, b2[1]), (a2[0], top, a2[1]), (0, 0, W / 2, .4), flag=2, tint=90)
    for sd in (-1, 1): x, z = P(F_ - .75, sd * (w + .55)); box(L_('river_bits'), x, 3.4, z, .1, .9, .1, rt, DARKM, g='d', skip='b', flag=7); box(L_('glow_globe'), x, 3.05, z, .42, .5, .42, rt, g='d'); LIGHTS.append((*P(F_ - 1.4, sd * (w + .55)), 3.3, 260, 1, .80, .52, 18))
    LIGHTS.append((*P(3.4, 0), 4.6, 380, 1, .86, .62, 20))
def st_stairs(P, ri, rt, st, y0, y1):                         # one broad flight, with a rail down the middle
    n, u0, u1, vc, w = st['n'], st['u0'], st['u1'], st['vc'], st['w']; h = (y1 - y0) / n; g = (u1 - u0) / n; F_ = L_('stn_floor'); B_ = L_('lit_stn_bits')
    for i in range(n):
        u = u0 + i * g; y = y0 + (i + 1) * h; a, b = P(u, vc - w / 2), P(u, vc + w / 2); c, d_ = P(u + g, vc - w / 2), P(u + g, vc + w / 2); wall(F_, a, b, y - h, y, (0, .02, w / 4, .06), lap=False, flag=8, tint=92); quad(F_, (b[0], y, b[1]), (a[0], y, a[1]), (c[0], y, c[1]), (d_[0], y, d_[1]), (0, .1, w / 4, .185), flag=8, tint=134); e0, e1 = P(u + .05, vc - w / 2), P(u + .05, vc + w / 2); quad(L_('river_bits'), (e1[0], y + .004, e1[1]), (P(u, vc - w / 2)[0], y + .004, P(u, vc - w / 2)[1]), (e0[0], y + .004, e0[1]), (e1[0], y + .004, e1[1]), sw('straw'), flag=8, g='d') if 0 else None
        solid(*P(u + g / 2 + .05, vc), g + .1, w, ri, -1 if y0 < 1 else y0 - .3, y)
    for sd in (-1, 1):                                      # closed in underneath, one piece a side: a triangle of brick
        a, b = P(u0, vc + sd * w / 2), P(u1, vc + sd * w / 2); lo, hi = (a[0], y0, a[1]), (b[0], y0, b[1]); tp = (b[0], y1 - .01, b[1]); q = (lo, hi, tp, tp) if sd > 0 else (hi, lo, tp, tp); q = q[::-1] if 0 else q; W_ = L_('stock'); uv = (0, 0, (u1 - u0) / 4, (y1 - y0) / 4)
        t3 = [lo, hi, tp]; k = bucket(b[0], b[1], 's'); i0 = k.nv; nn = P(0, sd); n0 = P(0, 0); nv = (nn[0] - n0[0], 0, nn[1] - n0[1]); A_, B__, C__ = (np.array(v) for v in t3); o = (0, 1, 2) if float(np.dot(np.cross(B__ - A_, C__ - A_), nv)) > 0 else (0, 2, 1); U = [(0, 0), (uv[2], 0), (uv[2], uv[3])]
        for j in o: k.p.append(t3[j]); k.n.append(nv); k.uv.append(U[j]); k.a.append((W_, 116, 128, 7))
        k.ix += (i0, i0 + 1, i0 + 2); k.nv += 3
    for v in (vc - w / 2 + .12, vc, vc + w / 2 - .12):      # hand rails, sloping
        a, b = P(u0 + .2, v), P(u1 + .1, v)
        for dy, hh in ((.92, .07),):
            for sd in (-1, 1): q0, q1 = P(u0 + .2, v + sd * .035), P(u1 + .1, v + sd * .035); c = [(q0[0], y0 + dy, q0[1]), (q1[0], y1 + dy, q1[1]), (q1[0], y1 + dy + hh, q1[1]), (q0[0], y0 + dy + hh, q0[1])]; quad(L_('river_bits'), *(c if sd > 0 else (c[1], c[0], c[3], c[2])), BRONZE, g='d', flag=8)
            t0, t1, t2, t3_ = P(u0 + .2, v + .035), P(u1 + .1, v + .035), P(u1 + .1, v - .035), P(u0 + .2, v - .035); quad(L_('river_bits'), (t0[0], y0 + dy + hh, t0[1]), (t1[0], y1 + dy + hh, t1[1]), (t2[0], y1 + dy + hh, t2[1]), (t3_[0], y0 + dy + hh, t3_[1]), BRONZE, g='d', flag=8)
        m = max(3, round((u1 - u0) / 2.2)); [box(L_('river_bits'), P(u0 + .2 + (u1 - u0 - .1) * i / m, v)[0], y0 + (y1 - y0) * i / m, P(u0 + .2 + (u1 - u0 - .1) * i / m, v)[1], .05, .94, .05, ri, DARKM, g='d', skip='tb', flag=7) for i in range(m + 1)]
exec(open(HERE + '/city_station2.py', encoding='utf8').read())
