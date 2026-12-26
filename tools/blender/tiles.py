"""Second pass, after city.py has made some blocks: lights every 512 m tile with all the lamps round it (also those in the next block), adds its bit of the traffic network, and packs it.
python tiles.py [i,j ...]   only the tiles that touch these blocks (no names: all of them). Writes assets/london/t/a_b.bin and assets/london/world.json, far.bin, map.webp, sheets.glb"""
import cv2, glob, gzip, hashlib, json, math, os, pickle, struct, sys, time, zlib, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); O = HERE + '/../osm/blocks/'; A = HERE + '/../../assets/london/'; sys.path.insert(0, HERE + '/../osm'); from grid import rect, W, H
TL, MG = 512, 40; cv2.setNumThreads(1); _G = {}
def G(t):
    if t not in _G:
        if len(_G) > 5: _G.pop(next(iter(_G)))
        _G[t] = pickle.load(open(O + f'g_{t}.pkl', 'rb')) if os.path.exists(O + f'g_{t}.pkl') else None
    return _G[t]
def around(x0, z0, x1, z1):
    for i in range(math.floor(x0 / W + .5), math.floor(x1 / W + .5) + 1):
        for j in range(math.floor(z0 / H + .5), math.floor(z1 / H + .5) + 1):
            g = G(f'{i}_{j}')
            if g: yield g
def ground(x0, z0, n, px):                                 # what is on the ground there, from every block that reaches it
    C = np.zeros((n * px, n * px), np.uint8)
    for g in around(x0, z0, x0 + n, z0 + n):
        X0, Z0, *_ = g['ext']; c = g['CLS']; h, w = c.shape; j = np.floor((x0 + (np.arange(n * px) + .5) / px - X0) * 2).astype(int); i = np.floor((z0 + (np.arange(n * px) + .5) / px - Z0) * 2).astype(int); i[i == h] = h - 1; j[j == w] = w - 1; a, b = np.where((i >= 0) & (i < h))[0], np.where((j >= 0) & (j < w))[0]
        if len(a) and len(b): C[np.ix_(a, b)] = c[np.ix_(i[a], j[b])]
    return C
def light(x0, z0):                                         # lamp light on the ground, 1 px a metre, blocked by buildings
    n = TL + 2 * MG; X0, Z0 = x0 - MG, z0 - MG; C = ground(X0, Z0, n, 2); solid = cv2.resize((C == 3).astype(np.float32), (n, n), interpolation=cv2.INTER_AREA) > .55; M = np.zeros((n, n, 3), np.float32); TS = np.linspace(.08, .94, 22)[:, None, None]; k = 0
    for g in around(X0, Z0, X0 + n, Z0 + n):
        L = g['LIGHTS']; L = L[(L[:, 0] > X0 - 34) & (L[:, 0] < X0 + n + 34) & (L[:, 1] > Z0 - 34) & (L[:, 1] < Z0 + n + 34)]
        for x, z, h, wt, cr, cg, cb, rg in L.astype(float):
            i0, i1, j0, j1 = max(0, int(z - Z0 - rg)), min(n, int(z - Z0 + rg) + 1), max(0, int(x - X0 - rg)), min(n, int(x - X0 + rg) + 1)
            if i1 <= i0 or j1 <= j0: continue
            k += 1; zz, xx = np.mgrid[i0:i1, j0:j1] + .5; lx, lz = x - X0, z - Z0; dx, dz = xx - lx, zz - lz; r2 = dx * dx + dz * dz; e = wt / 39.5 * h / (r2 + h * h) ** 1.5 * np.clip(1.25 - np.sqrt(r2) / rg * 1.25, 0, 1)
            a = np.clip((lz + dz * TS).astype(int), 0, n - 1); b = np.clip((lx + dx * TS).astype(int), 0, n - 1); e = e * ~solid[a, b].any(0); M[i0:i1, j0:j1] += e[..., None] * np.array((cr, cg, cb))
    f = (~solid).astype(np.float32); bl = cv2.GaussianBlur(M, (0, 0), .8); wt_ = cv2.GaussianBlur(f, (0, 0), .8)[..., None]; M = np.where(solid[..., None], cv2.blur(M * f[..., None], (5, 5)) / np.maximum(cv2.blur(f, (5, 5))[..., None], .15), bl / np.maximum(wt_, .3))
    return C[MG * 2:-MG * 2, MG * 2:-MG * 2], (np.sqrt(np.clip(M[MG:-MG, MG:-MG] / 1.6, 0, 1)) * 255 + .5).astype(np.uint8)
PLAN_ = json.loads(open(HERE + '/../../js/data/rooms.js', encoding='utf8').read().split('export default', 1)[1].strip().rstrip(';'))
def reach(R):                                              # a shop whose door has no room to stand at (a railway arch, a fence or the next house is in the way) stays shut: its front is there, its room is not
    if not R: return R, []
    q = np.array([r[:2] for r in R], float); x0, z0, x1, z1 = q[:, 0].min() - 9, q[:, 1].min() - 9, q[:, 0].max() + 9, q[:, 1].max() + 9; C = [g['COL'] for g in around(x0, z0, x1, z1)]; C = np.concatenate([np.asarray(c, float).reshape(-1, 7) for c in C]); C = C[(C[:, 6] > .5) & (C[:, 5] < 1.6)]; keep, shut = [], []
    h = np.hypot(C[:, 2], C[:, 3]) / 2; co, si = np.cos(C[:, 4]), np.sin(C[:, 4])
    for r in R:
        x, z, t, w, _, k = r[:6]; o = PLAN_[k]; u = (o['dx'] + o['dw'] / 2) * w / o['W']; c, n = math.cos(t), math.sin(t); m = np.hypot(C[:, 0] - x, C[:, 1] - z) < h + w + 3; D, cc, ss = C[m], co[m], si[m]
        def free(du, d): px, pz = x + (u + du) * c + d * n, z - (u + du) * n + d * c; X, Z = px - D[:, 0], pz - D[:, 1]; a, b = np.abs(X * cc - Z * ss) - D[:, 2] / 2, np.abs(X * ss + Z * cc) - D[:, 3] / 2; return not (np.hypot(np.maximum(a, 0), np.maximum(b, 0)) < .3).any()
        (keep if any(all(free(du, d) for d in (.62, .8, 1., 1.2)) for du in (-.3, -.15, 0, .15, .3)) else shut).append(r)
    return keep, shut
def tile(job):
    a, b, lanes, heads = job; x0, z0 = a * TL, b * TL; fr = [pickle.load(open(f, 'rb')) for f in sorted(glob.glob(O + f'frag/{a}_{b}__*.pkl'))]; blob = bytearray(); J = dict(a=a, b=b)
    def put(x): x = bytes(x) if isinstance(x, (bytes, bytearray)) else np.ascontiguousarray(x).tobytes(); o = len(blob); blob.extend(x); blob.extend(b'\0' * (-len(x) % 4)); return [o, len(x)]
    cls, L = light(x0, z0); big = ground(x0 - 256, z0 - 256, 1024, 1); wet = cv2.distanceTransform(((big != 2) & (big != 5)).astype(np.uint8), cv2.DIST_L2, 5)[256 + 8:768:16, 256 + 8:768:16]
    J['chunks'] = [{**{k: v for k, v in c.items() if k != 'data'}, 'd': put(c['data'])} for f in fr for c in f['chunks']]; cat = lambda k: [v for f in fr for v in f[k]]
    J['cls'] = put(np.diff(cls, axis=0, prepend=np.zeros((1, cls.shape[1]), np.uint8))); J['wet'] = put(np.minimum(wet, 255).astype(np.uint8)); J['col'] = put(np.concatenate([f['col'] for f in fr] or [np.zeros((0, 7), np.float32)]).astype(np.float32))
    ks = sorted({k for f in fr for k in f['props']}); J['props'] = {k: put(np.concatenate([f['props'][k] for f in fr if k in f['props']]).astype(np.float32)) for k in ks}
    li = [g['LIGHTS'][(np.floor(g['LIGHTS'][:, 0] / TL) == a) & (np.floor(g['LIGHTS'][:, 1] / TL) == b)] for g in around(x0, z0, x0 + TL, z0 + TL)]; li = np.concatenate(li) if li else np.zeros((0, 8), np.float32); J['lights'] = put(np.stack([li[:, 0], li[:, 2], li[:, 1], li[:, 3], li[:, 4], li[:, 5], li[:, 6], (li[:, 2] > 3).astype(np.float32)], 1).astype(np.float32))
    for k in ('lamps', 'rooms', 'walk', 'idle', 'names'): J[k] = cat(k)
    J['rooms'] = reach(J['rooms'])[0]
    J['lanes'] = lanes; J['heads'] = heads
    js = json.dumps(J, separators=(',', ':'), default=float).encode(); js += b' ' * (-len(js) % 4); co = zlib.compressobj(9, zlib.DEFLATED, 31); z = co.compress(struct.pack('<I', len(js)) + js + bytes(blob)) + co.flush(); ok, w = cv2.imencode('.webp', L[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 82]); w = w.tobytes(); d = struct.pack('<4sI', b'END1', len(z)) + z + w
    p = A + f't/{a}_{b}.bin'
    if not os.path.exists(p) or open(p, 'rb').read() != d: open(p, 'wb').write(d)
    return a, b, len(d), len(z), len(w), hashlib.md5(d).hexdigest()[:6], len(J['rooms'])
def skyline(g):                                            # one box for every building worth seeing from afar: x, z, width, depth, turn, foot, top, kind
    import shapely; from shapely.geometry import Polygon; out = []
    for q, h, mh, st, sh in g['SOLID']:
        if h < 7 or h - mh < 3: continue
        r = shapely.minimum_rotated_rectangle(Polygon(q)); c = list(r.exterior.coords) if r.geom_type == 'Polygon' else None
        if not c or r.area < 40: continue
        (ax, az), (bx, bz), (cx, cz) = c[:3]; w, d = math.dist((ax, az), (bx, bz)), math.dist((bx, bz), (cx, cz)); f = max(.5, Polygon(q).area / r.area) ** .5; k = {'lit_stuc': 2, 'lit_stuc_p': 2, 'lit_stuc_b': 2, 'lit_stuc_y': 2, 'lit_geo': 1, 'lit_mans': 0}.get(sh, 3 if st in ('office', 'modern', 'tower', 'onear') or str(sh).startswith('lit_o') else 2 if st in ('stone', 'castle') else 1)
        out.append(((ax + cx) / 2, (az + cz) / 2, w * f, d * f, math.atan2(-(bz - az), bx - ax), mh if mh > 2 else -.1, h, k))
    return out
def sheets(ORDER):                                         # every texture sheet in one picture, colour and glow mask apart
    N = len(ORDER); COLS = 8; ROWS = math.ceil(N / COLS); sig = hashlib.md5(json.dumps([[n[0], hashlib.md5(open(f'{HERE}/tex/{n[0]}.png', 'rb').read()).hexdigest()] for n in ORDER]).encode()).hexdigest(); s = O + 'sheets.sig'
    if os.path.exists(s) and open(s).read() == sig and os.path.exists(A + 'sheets.glb'): return COLS, ROWS
    C = np.zeros((ROWS * 512, COLS * 512, 3), np.uint8); M = np.full((ROWS * 512, COLS * 512), 255, np.uint8)
    for i, (n, *_) in enumerate(ORDER):
        im = cv2.imread(f'{HERE}/tex/{n}.png', -1); a = np.full(im.shape[:2], 255, np.uint8); im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR) if im.ndim == 2 else im; a = im[..., 3] if im.shape[2] == 4 else a
        a = a * 0 if n.startswith('glow_') else a; a = a if n.startswith(('lit_', 'glow_', 'cut_', 'foliage')) else a * 0 + 255; c = im[..., :3]; up = c.shape[0] < 512 or c.shape[1] < 512; c = cv2.resize(c, (512, 512), interpolation=cv2.INTER_NEAREST if up else cv2.INTER_AREA); a = cv2.resize(a, (512, 512), interpolation=cv2.INTER_NEAREST); r, q = divmod(i, COLS); C[r * 512:r * 512 + 512, q * 512:q * 512 + 512] = c[::-1]; M[r * 512:r * 512 + 512, q * 512:q * 512 + 512] = a[::-1]
    p = [cv2.imencode('.png', x, [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tobytes() for x in (C, M)]; T = json.dumps(dict(asset=dict(version='2.0', generator='tiles.py'), extras=dict(files=dict(atlas=[0, len(p[0])], mask=[len(p[0]), len(p[1])])))).encode(); T += b' ' * (-len(T) % 4); b = p[0] + p[1]; b += b'\0' * (-len(b) % 4)
    open(A + 'sheets.glb', 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(T) + len(b), len(T), 0x4E4F534A) + T + struct.pack('<II', len(b), 0x004E4942) + b); open(s, 'w').write(sig); return COLS, ROWS
def trains_(T, H):                                         # the lines trains run on stop at the buffers of the big stations, not in the ticket hall
    from shapely.geometry import LineString, Polygon
    P = [Polygon(list(zip(h['e'][::2], h['e'][1::2]))).buffer(0) for h in H if h.get('e')]; o = []
    for t in T:
        l = LineString(list(zip(t[::2], t[1::2])))
        for p in P:
            if l.intersects(p): l = l.difference(p); l = max(getattr(l, 'geoms', [l]), key=lambda g: g.length)
        if l.length > 200: o.append([round(v, 1) for c in l.coords for v in c])
    return o
def main():
    t = time.time(); os.makedirs(A + 't', exist_ok=True); names = [os.path.basename(f)[2:-4] for f in glob.glob(O + 'g_*.pkl')]; only = [tuple(int(v) for v in a.split(',')) for a in sys.argv[1:]]; every = sorted({tuple(int(v) for v in os.path.basename(f).split('__')[0].split('_')) for f in glob.glob(O + 'frag/*.pkl')})
    touch = lambda a, b: not only or any(a * TL < r[2] + 40 and (a + 1) * TL > r[0] - 40 and b * TL < r[3] + 40 and (b + 1) * TL > r[1] - 40 for r in (rect(*o) for o in only)); L, S = {}, {}
    if os.path.exists(O + 'net_ready.json'):
        N = json.load(open(O + 'net_ready.json')); [L.setdefault((math.floor(l[-1][0] / TL), math.floor(l[-1][1] / TL)), []).append(l) for l in N['lanes']]; [S.setdefault((math.floor(h[0] / TL), math.floor(h[2] / TL)), []).append(h) for h in N['heads']]
    jobs = sorted(((a, b, L.get((a, b), []), S.get((a, b), [])) for a, b in every if touch(a, b)), key=lambda j: (j[1], j[0])); idx = json.load(open(A + 'world.json'))['tiles'] if only and os.path.exists(A + 'world.json') else {}
    with Pool(5) as p: R = p.map(tile, jobs, chunksize=3)
    for a, b, n, *_, sig, rooms in R: idx[f'{a}_{b}'] = [sig, n]
    print(len(R), 'tiles', round(sum(r[2] for r in R) / 1e6, 1), 'MB, geometry', round(sum(r[3] for r in R) / 1e6, 1), 'light', round(sum(r[4] for r in R) / 1e6, 1), 'biggest', max(r[2] for r in R) // 1000, 'KB', round(time.time() - t, 1), 's', flush=True)
    G_ = [pickle.load(open(O + f'g_{n}.pkl', 'rb')) for n in names]; home = next(g for g in G_ if g['HOME']); ORD = max((g['ORDER'] for g in G_), key=len); assert all(ORD[:len(g['ORDER'])] == g['ORDER'] for g in G_), 'a block was made with its sheets in another order'; COLS, ROWS = sheets(ORD); blk = [list(g['block']) for g in G_]
    wt = np.concatenate([g['WATER'] for g in G_]); sky = np.array([v for g in G_ for v in skyline(g)], np.float32); far = gzip.compress(struct.pack('<II', len(wt), len(sky)) + wt.astype(np.float32).tobytes() + sky.tobytes(), 9); open(A + 'far.bin', 'wb').write(far)
    # the overview map: one point for every 4 metres
    x0, z0, x1, z1 = min(g['ext'][0] for g in G_), min(g['ext'][1] for g in G_), max(g['ext'][2] for g in G_), max(g['ext'][3] for g in G_); PX = 4; mw, mh = math.ceil((x1 - x0) / PX), math.ceil((z1 - z0) / PX); im = np.zeros((mh, mw, 3), np.float32) + (28, 48, 38); C = np.array([[0x5a, 0x53, 0x55], [0x3a, 0x33, 0x34], [0x4e, 0x30, 0x16], [0x58, 0x6a, 0x7a], [0x2a, 0x44, 0x2c], [0x4e, 0x30, 0x16]], np.float32)
    for g in G_:
        q = cv2.resize(C[g['CLS']], None, fx=.5 / PX, fy=.5 / PX, interpolation=cv2.INTER_AREA); i, j = round((g['ext'][1] - z0) / PX), round((g['ext'][0] - x0) / PX); q = q[:mh - i, :mw - j]; im[i:i + q.shape[0], j:j + q.shape[1]] = q
    cv2.imwrite(A + 'map.webp', im.round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 80])
    net = json.load(open(O + 'net_raw.json')) if os.path.exists(O + 'net_raw.json') else {}; seen, P = set(), []
    for g in G_:
        for p in g['PLACES']:
            if p['n'] not in seen: seen.add(p['n']); P.append(dict(n=p['n'], x=p['x'], z=p['z']))
    D = home['HOME']['dock']; D = dict(col=[[round(float(v), 3) for v in c[:7]] for c in D['col']], lamps=[[*map(float, l[:3]), l[3]] for l in D['lamps']], lights=[[float(l[0]), float(l[2]), float(l[1]), *map(float, l[3:7]), 1 if l[2] > 3 else 0] for l in D['lights']], props={k: [float(u) for q in v for u in q] for k, v in D['props'].items() if v})
    json.dump(dict(tile=TL, block=[W, H], blocks=blk, tiles=idx, far=[len(far), hashlib.md5(far).hexdigest()[:6]], map=[x0, z0, PX, mw, mh], sheets=ORD, cols=COLS, rows=ROWS, estate=home['HOME']['estate'], hall=home['HOME']['hall'], dock=D, tube=[x for g in G_ for x in g['TUBES']], stations=[s for g in G_ for s in g['STATIONS'] if s['k'] == 'station'], trains=trains_(net.get('trains', []), [h for g in G_ for h in g.get('STN', [])]), halls=[{k: v for k, v in h.items() if k != 'e'} for g in G_ for h in g.get('STN', [])], trainY=home['HV'] + .15, sights={**json.load(open(HERE + '/../osm/sights_at.json')), **json.load(open(HERE + '/west_at.json'))}, places=sorted((p for p in P if p.get('k') != 'city'), key=lambda p: dict(suburb=0, quarter=1, town=1, village=2, neighbourhood=3, square=4).get(p.get('k'), 5))), open(A + 'world.json', 'w'), separators=(',', ':'), default=float)
    print('world', len(G_), 'blocks, water', len(wt) // 3, 'skyline', len(sky), 'far', len(far) // 1000, 'KB, map', mw, 'x', mh, os.path.getsize(A + 'map.webp') // 1000, 'KB, places', len(P), round(time.time() - t, 1), 's')
if __name__ == '__main__': main()
