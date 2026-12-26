"""Shapes of the big sights from the map's own 3D pieces (building:part with heights and roof shapes). Writes sights_geo.json (walls and roofs for tools/blender/shot_x.py) and sights_zone.json (what the city leaves out, and what is solid). python sights_geo.py"""
import gzip, json, glob, math, sys, numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import STRtree
from shapely.geometry.polygon import orient
from grid import *
from sights_out import poly, pt
# key: names in the map, height where the map gives none, wall sheet (width, height of one repeat), plain sheet, roof sheet
MORE = {'parliament': {('way', 367642704), ('way', 367642699), ('way', 367642700), ('way', 367642724), ('way', 1425352825), ('relation', 5465171)}}          # pieces the map lists on their own: Westminster Hall, St Stephen's
S = {'cutty': (['Cutty Sark'], 0, None, 'river_bits', 'river_bits'), 'o2': (['The O2', 'The O2 Arena', 'O2 Arena'], 0, None, 'river_bits', 'river_bits'), 'kings': (["London King's Cross Railway Station"], 19, None, 'stock', 'slates'), 'palace': (['Buckingham Palace'], 21, ('lit_class', 10, 14), 'port_ashlar', 'felt'), 'gallery': (['National Gallery'], 14, ('lit_class', 10, 14), 'port_ashlar', 'dome_lead'), 'nelson': (["Nelson's Column"], 5, None, 'port_ashlar', 'port_ashlar'), 'btt': (['BT Tower'], 30, ('lit_pale', 24, 36), 'river_bits', 'felt'),
 'tate': (['Tate Modern'], 27, None, 'stock', 'felt'), 'globe': (["Shakespeare's Globe"], 10, None, 'port_ashlar', 'bark'), 'batt': (['Battersea Power Station'], 30, None, 'brick_brown', 'felt'), 'albert': (['Royal Albert Hall'], 25, ('lit_terra', 10, 14), 'brick_brown', 'dome_lead'), 'nhm': (['Natural History Museum'], 19, ('lit_perp', 10, 14), 'tb_stone', 'slates'),
 'panc': (['St Pancras Renaissance London Hotel'], 26, ('lit_terra', 10, 14), 'brick_brown', 'slates'), 'bm': (['British Museum'], 17, ('lit_class', 10, 14), 'port_ashlar', 'dome_lead'), 'abbey': (['Westminster Abbey'], 21, ('lit_perp', 10, 14), 'tb_stone', 'slates'), 'stpauls': (["St Paul's Cathedral"], 30, ('lit_class', 10, 14), 'port_ashlar', 'dome_lead'),
 'parliament': (['Palace of Westminster', 'Elizabeth Tower', 'Victoria Tower'], 20, ('lit_gothic', 20, 20), 'tb_stone', 'slates'), 'admiralty': (['Admiralty Arch'], 20, ('lit_class', 10, 14), 'port_ashlar', 'felt'), 'canada': (['One Canada Square'], 235, ('lit_ocs', 24, 24), 'steel_ocs', 'steel_ocs'), 'horse': (['Horse Guards'], 12, ('lit_class', 10, 14), 'port_ashlar', 'dome_lead'),
 'harrods': (['Harrods'], 26, ('lit_terra', 10, 14), 'brick_brown', 'felt'), 'cath': (['Westminster Cathedral'], 24, ('lit_terra', 10, 14), 'brick_brown', 'dome_lead'), 'marble': (['Marble Arch'], 0, None, 'port_ashlar', 'port_ashlar'), 'welling': (['Wellington Arch'], 0, None, 'port_ashlar', 'port_ashlar'), 'monument': (['The Monument to the Great Fire of London'], 0, None, 'port_ashlar', 'port_ashlar'),
 'victoria': (['Victoria Memorial'], 0, None, 'port_ashlar', 'port_ashlar'), 'eros': (['Shaftesbury Memorial Fountain'], 0, None, 'river_bits', 'river_bits'), 'albertm': (['The Albert Memorial'], 0, None, 'port_ashlar', 'port_ashlar')}
ALSO = {'parliament': [(-3226, 598, -3180, 676)], 'horse': [(-3347, 144, -3336, 168), (-3398, 139, -3392, 144), (-3388, 187, -3383, 191)], 'globe': [(-1282, -221, -1273, -211)], 'o2': [(5502, 272, 5520, 290), (5483, 394, 5502, 413), (5535, 230, 5554, 248)], 'kings': [(-3137, -2696, -3109, -2667), (-3154, -2730, -3139, -2718), (-3077, -2726, -3069, -2721)]}          # small buildings beside a sight that the city would otherwise put in front of it
CUT = {'admiralty': [((-3457.3, -58.1), (-3482.5, -40.3), 5.6), ((-3461.9, -62.9), (-3486.9, -46.1), 5.6), ((-3465.8, -68.4), (-3492.4, -51.3), 5.6)]}          # ways through at street level: (from, to, width)
num = lambda v, d=None: d if v is None else (lambda s: d if not s else float(s.group()))(__import__('re').search(r'-?\d+(\.\d+)?', str(v)))
def tris(q):
    q = shapely.set_precision(q, .01); return [np.array(t.exterior.coords)[:3] for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > .02 for t in shapely.constrained_delaunay_triangles(g).geoms]
def rect(q):                                              # middle, long side, short side and the turn (Blender's way) of the box that fits round a shape
    m = shapely.minimum_rotated_rectangle(q); c = list(m.exterior.coords); a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2]); u = (c[1][0] - c[0][0], c[1][1] - c[0][1]) if a > b else (c[2][0] - c[1][0], c[2][1] - c[1][1]); return [round(m.centroid.x, 2), round(m.centroid.y, 2), round(max(a, b), 2), round(min(a, b), 2), round(math.atan2(-u[1], u[0]), 4)]
def make(k, cx, cz, base, parts):
    N, H, wall, plain, roof = S[k]; F = []; L = lambda x, y, z: [round(x - cx, 2), round(-(z - cz), 2), round(y, 2)]           # to Blender's axes, round the middle
    tr = STRtree([p['q'] for p in parts]) if parts else None
    def side(a, b, y0, ya, yb, me):                        # one wall from a to b; hidden ones are left out
        d = math.dist(a, b)
        if d < .06 or max(ya, yb) - y0 < .05: return
        nx, nz = (b[1] - a[1]) / d, -(b[0] - a[0]) / d; m = Point((a[0] + b[0]) / 2 + nx * .25, (a[1] + b[1]) / 2 + nz * .25)
        for i in tr.query(m, predicate='within'):
            o = parts[i]
            if o is not me and o['mh'] <= y0 + .3 and o['h'] - o['rh'] >= max(ya, yb) - .3: return
            if o is not me and o['mh'] <= y0 + .3 and o['h'] - o['rh'] > y0 + .5: y0 = o['h'] - o['rh'] - .05
        h = max(ya, yb) - y0
        if h < .05: return
        if wall and d > wall[1] * .38 and h > wall[2] * .42: W_, H_ = wall[1:]; u = max(.5, round(d / W_ * 2) / 2); v = max(1, round(h / H_)) if h < H_ * 2.5 else h / H_; mt = wall[0]
        else: mt = 'port_ashlar' if k == 'batt' and me['h'] > 100 else plain; u, v = d / 4, h / 4
        F.append([mt, [L(a[0], y0, a[1]), L(b[0], y0, b[1]), L(b[0], yb, b[1]), L(a[0], ya, a[1])], [[0, 0], [u, 0], [u, v * (yb - y0) / h], [0, v * (ya - y0) / h]], round(y0, 1)])
    def cap(q, f, mt): [F.append([mt, [L(p[0], f(*p), p[1]) for p in (t if (t[1][0] - t[0][0]) * -(t[2][1] - t[0][1]) + (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0 else t[::-1])], [[p[0] / 4, p[1] / 4] for p in (t if (t[1][0] - t[0][0]) * -(t[2][1] - t[0][1]) + (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0 else t[::-1])], 99]) for t in tris(q)]
    plain0, roof0 = plain, roof
    for p in parts:
        plain = 'port_ashlar' if k == 'batt' and p['h'] > 100 else plain0; roof = 'glow_pyramid' if k == 'canada' and p['sh'] == 'pyramidal' else roof0; q, mh, h, sh, rh = p['q'], p['mh'], p['h'], p['sh'], p['rh']; e = h - rh; fl = lambda *a: e; c = q.centroid; rf = roof if sh != 'flat' or q.area > 60 else plain; ring = [list(r.coords) for r in (orient(q, -1.).exterior, *orient(q, -1.).interiors)]          # clockwise on the map = anticlockwise once z is turned over
        top = fl
        if sh in ('gabled', 'hipped', 'half-hipped', 'gambrel', 'mansard', 'saltbox', 'round') and rh > .3:
            m = shapely.minimum_rotated_rectangle(q); cs = list(m.exterior.coords); a, b, d = map(np.array, cs[:3]); u = (b - a) if math.dist(a, b) > math.dist(b, d) else (d - b); w = min(math.dist(a, b), math.dist(b, d)) / 2; u = u / np.linalg.norm(u); u = np.array((-u[1], u[0])) if p['across'] else u; w = max(math.dist(a, b), math.dist(b, d)) / 2 if p['across'] else w; mid = np.array((m.centroid.x, m.centroid.y)); n = np.array((-u[1], u[0]))
            off = lambda x, z: abs((x - mid[0]) * n[0] + (z - mid[1]) * n[1]); top = (lambda x, z: e + rh * math.sqrt(max(0, 1 - min(1, off(x, z) / w) ** 2))) if sh == 'round' else (lambda x, z: e + rh * max(0, 1 - off(x, z) / w)); K = [mid + n * w * t for t in ((-.8, -.5, 0, .5, .8) if sh == 'round' else (0,))]; pcs = [q]
            for o in K:
                l = LineString([o - u * 500, o + u * 500]); pcs = [g for s in pcs for g in split(s, l).geoms]
            for s in pcs: cap(s, top, roof)
            for r in ring:
                r2 = []
                for a, b in zip(r, r[1:]):
                    s = LineString([a, b]); r2.append(a); ts = sorted(s.project(g) for o in K for g in [s.intersection(LineString([o - u * 500, o + u * 500]))] if g.geom_type == 'Point'); r2 += [s.interpolate(t).coords[0] for t in ts if .05 < t < s.length - .05]
                r2.append(r[-1]); [side(a, b, mh, top(*a), top(*b), p) for a, b in zip(r2, r2[1:])]
            continue
        if sh in ('pyramidal', 'cone', 'spire', 'multi', 'many') and rh > .3:
            for a, b in zip(ring[0], ring[0][1:]): side(a, b, mh, e, e, p); math.dist(a, b) > .05 and F.append([roof, [L(a[0], e, a[1]), L(b[0], e, b[1]), L(c.x, h, c.y)], [[0, 0], [math.dist(a, b) / 4, 0], [math.dist(a, b) / 8, rh / 4]], 99])
            continue
        if sh in ('dome', 'onion') and rh > .3:
            [side(a, b, mh, e, e, p) for a, b in zip(ring[0], ring[0][1:])]; R = [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)]; r = ring[0]; per = np.cumsum([0, *[math.dist(a, b) for a, b in zip(r, r[1:])]]); at = lambda v, s: L(c.x + (v[0] - c.x) * s, 0, c.y + (v[1] - c.y) * s)[:2]
            for (s0, y0), (s1, y1) in zip(R, R[1:]):
                for i, (a, b) in enumerate(zip(r, r[1:])): f = [[*at(a, s0), e + rh * y0], [*at(b, s0), e + rh * y0], [*at(b, s1), e + rh * y1], [*at(a, s1), e + rh * y1]]; f = f if s1 > .02 else f[:3]; F.append([roof, [[round(v, 2) for v in w] for w in f], [[per[i] / 3, y0 * 2], [per[i + 1] / 3, y0 * 2], [per[i + 1] / 3, y1 * 2], [per[i] / 3, y1 * 2]][:len(f)], 99])
            continue
        if sh == 'skillion' and rh > .3 and p['dir'] is not None:
            t = math.radians(p['dir']); d = np.array((math.sin(t), -math.cos(t))); v = [x * d[0] + z * d[1] for x, z in ring[0]]; lo, hi = min(v), max(v); top = lambda x, z: h - rh * (x * d[0] + z * d[1] - lo) / max(.01, hi - lo)
        elif sh == 'skillion': top = lambda *a: h
        [side(a, b, mh, top(*a), top(*b), p) for r in ring for a, b in zip(r, r[1:])]; cap(q, top, rf)
        if mh > 1.8: F.extend([[plain, [[x, y, round(mh, 2)] for x, y, _ in f[1][::-1]], f[2][::-1], 0] for f in F[-len(tris(q)):]])          # its underside
    return F
if __name__ == '__main__':
    U = {}; [U.setdefault((e['type'], e['id']), e) for f in glob.glob('raw/b_*.json.gz') for e in json.load(gzip.open(f, 'rt', encoding='utf8'))['elements'] if e['type'] != 'node' and 'tags' in e and e.get('bounds')]
    mid = {i: P((e['bounds']['minlat'] + e['bounds']['maxlat']) / 2, (e['bounds']['minlon'] + e['bounds']['maxlon']) / 2) for i, e in U.items()}; PT = [i for i, e in U.items() if e['tags'].get('building:part', 'no') != 'no']; OUT, Z = {}, {}
    for k, (N, H, wall, plain, roof) in S.items():
        G = [g for i, e in U.items() if (e['tags'].get('name') in N or i in MORE.get(k, ())) and not e['tags'].get('highway') and (g := poly(e)) is not None and (len(N) > 1 or k != 'gallery' or g.area > 5000)]; base = unary_union(G)
        if base.is_empty: print(k, 'NOT FOUND'); continue
        big = max(getattr(base, 'geoms', [base]), key=lambda q: q.area); base = base if len(N) > 1 else big; cx, cz = round(big.centroid.x, 1), round(big.centroid.y, 1); parts = []; near = base.buffer(2)
        for i in PT:
            if not (abs(mid[i][0] - cx) < 320 and abs(mid[i][1] - cz) < 320): continue
            q = poly(U[i])
            if q is None or not near.contains(q.representative_point()): continue
            t = U[i]['tags']
            for q in getattr(q, 'geoms', [q]):
                q = q.simplify(.12)
                if q.area < .15 or q.geom_type != 'Polygon': continue
                h = num(t.get('height')); h = h if h is not None else (num(t.get('building:levels')) or 0) * 3.3 or H; mh = num(t.get('min_height'), (num(t.get('building:min_level')) or 0) * 3.3); sh = t.get('roof:shape', 'flat'); w = min(math.dist(a, b) for a, b in zip(*[iter(list(shapely.minimum_rotated_rectangle(q).exterior.coords)[:4])] * 2)) if q.area > .5 else 1; cs = list(shapely.minimum_rotated_rectangle(q).exterior.coords); w = min(math.dist(cs[0], cs[1]), math.dist(cs[1], cs[2]))
                rh = num(t.get('roof:height'), (num(t.get('roof:levels')) or 0) * 3) or (0 if sh == 'flat' else w * (.5 if sh in ('dome', 'round', 'onion') else .45)); rh = 0 if sh == 'flat' else min(rh, h - mh)
                if h - mh > .1: parts.append(dict(q=q, h=h, mh=mh, sh=sh, rh=rh, dir=num(t.get('roof:direction')), across=t.get('roof:orientation') == 'across'))
        if H and k != 'nelson':
            rest = base.buffer(-.4).difference(unary_union([p['q'].buffer(.6) for p in parts if p['mh'] < 2])).buffer(-1).buffer(1) if parts else base          # what no piece covers gets the usual height
            for q in getattr(rest, 'geoms', [rest]):
                if q.geom_type == 'Polygon' and q.area > 12: parts.append(dict(q=q.simplify(.2), h=H, mh=0, sh='flat', rh=0, dir=None, across=False))
        F = make(k, cx, cz, base, parts); low = [p for p in parts if p['mh'] < 2.2 and p['h'] > .35]; sol = []
        for h0, h1 in ((.35, 1.6), (1.6, 999)):
            u = unary_union([p['q'].buffer(.02) for p in low if h0 < p['h'] <= h1]); u = u.difference(unary_union([LineString([p_, q_]).buffer(w_ / 2, cap_style='flat') for p_, q_, w_ in CUT.get(k, ())])); sol += [[[[round(v, 2) for v in c] for c in r.coords] for r in (q.simplify(.15).exterior, *q.simplify(.15).interiors)] + [1.6 if h1 < 2 else 40] for q in getattr(u, 'geoms', [u]) if q.geom_type == 'Polygon' and q.area > .3]
        if k in ('cutty', 'o2'): F = []; parts = [dict(h={'cutty': 47, 'o2': 100}[k])]; sol = [[[[round(v, 2) for v in c] for c in big.simplify(.4).exterior.coords], 40]]          # drawn by hand in shot_x.py
        MK = dict(rect=rect(big))
        if k == 'parliament': MK['clock'] = rect(next(g for g in G if abs(g.centroid.y - 613) < 12 and g.area < 400)); MK['vic'] = rect(next(g for g in G if abs(g.centroid.y - 876) < 14 and g.area < 900))
        if k in ('palace', 'panc', 'nhm', 'harrods'):
            to = Point({'palace': (-4302, 487.5), 'panc': (-3180, -2480), 'nhm': (-6770, 1300), 'harrods': (-5848, 640)}[k]); r_ = list(orient(big.simplify(1.5), -1.).exterior.coords); MK['walls'] = sorted(([round(math.dist(a, b), 1), a, b] for a, b in zip(r_, r_[1:]) if (b[1] - a[1]) * (to.x - (a[0] + b[0]) / 2) - (b[0] - a[0]) * (to.y - (a[1] + b[1]) / 2) > .35 * math.dist(a, b) * math.hypot(to.x - (a[0] + b[0]) / 2, to.y - (a[1] + b[1]) / 2)), key=lambda v: -v[0])[:12]
        OUT[k] = dict(c=[cx, cz], mk=MK, f=F, base=[[round(v, 2) for v in c] for c in big.simplify(.3).exterior.coords], top=max([p['h'] for p in parts], default=0)); zn = base.buffer(16 if k == 'victoria' else 1.2).simplify(.3); zn = unary_union([zn, *[box(*b) for b in ALSO.get(k, ())]]); Z[k] = dict(c=[cx, cz], zone=[[[round(v, 1) for v in c] for c in q.exterior.coords] for q in getattr(zn, 'geoms', [zn])], solid=sol)
        m = {}; [m.__setitem__(f[0], m.get(f[0], 0) + 1) for f in F]; print(k, (cx, cz), 'parts', len(parts), 'faces', len(F), 'top', OUT[k]['top'], m, 'solid', len(sol))
    json.dump(OUT, open('sights_geo.json', 'w'), separators=(',', ':')); json.dump(Z, open('sights_zone.json', 'w'), separators=(',', ':'))
    e = [e for e in U.values() if e['tags'].get('name') == 'Piccadilly Lights']; print('lights', [[round(v, 1) for v in p] for p in pt(e[0]['geometry'])] if e else None)
