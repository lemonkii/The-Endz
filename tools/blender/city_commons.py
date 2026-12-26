# Part of city.py: squares, estate yards and the ground under decks and canopies. The map has no lamps, benches or parked cars there, so they came out bare and black.
# Runs before city_place.py, which gives everything here the same clearance checks as the street furniture. Own random numbers, so nothing else in the city moves.
QR_ = random.Random(2412); _cv = shapely.union_all([viaA, *[q for q, H in POSTED], *[b['q'] for b in SOL if b['mh'] >= 2.3 and b['mh'] < 12]]); COVER = np.zeros((RH, RW), np.uint8); paint(_cv.intersection(CLIP), 1, COVER)
_dz = np.zeros((RH, RW), np.uint8); [paint(q.intersection(CLIP).buffer(1), 1, _dz) for q in DZ]; TAR = np.zeros((RH, RW), np.uint8); paint(yard, 1, TAR); GRS = (CLS == 4)
_far = lambda m: cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) / PX
dB, dR = _far(CLS == 3), _far((CLS == 1) | (CLS == 2)); OPEN = (CLS == 0) & (_dz == 0); OPEN[:8] = OPEN[-8:] = False; OPEN[:, :8] = OPEN[:, -8:] = False
_n, _lab, _st, _ = cv2.connectedComponentsWithStats((OPEN & (dR > 1)).astype(np.uint8)); BIGQ = _st[_lab, cv2.CC_STAT_AREA] / PX / PX > 150; BIGQ &= _lab > 0
XY = lambda i, j: (X0 + (j + .5) / PX, Z0 + (i + .5) / PX); IJ = lambda x, z: (int((z - Z0) * PX), int((x - X0) * PX)); MZ = [(x + math.sin(q[2]) * .8, z + math.cos(q[2]) * .8) for (x, z), q in zip(MOUTHS, ROOMS)]
_mm = np.zeros((RH, RW), np.uint8); [cv2.circle(_mm, IJ(x, z)[::-1], int(2.6 * PX), 1, -1) for x, z in MZ + [(d[0], d[1]) for d in DOORS]]
nl = [0, 0, 0]
# lamps: first along the walls, as they would be fixed out of the way, then across the middle of what is left
C_ = np.argwhere(OPEN & BIGQ & (COVER == 0) & (_mm == 0) & (dB >= 1.4) & (dR >= 1.6)); C_ = C_[(C_[:, 0] % 3 == 0) & (C_[:, 1] % 3 == 0)]
key = dB[C_[:, 0], C_[:, 1]]; key = np.where(key < 2.4, 0, key); C_ = C_[np.lexsort((C_[:, 1] // 24 * 7 + C_[:, 0], C_[:, 0] // 24, np.minimum(key, 9) // 3))]
for i, j in C_:
    x, z = XY(i, j); far_ = dB[i, j]; city = isCity(x, z)
    if near(x, z, 18 if far_ < 6 else 20): continue
    gx, gz = (dB[i, min(RW - 1, j + 3)] - dB[i, max(0, j - 3)], dB[min(RH - 1, i + 3), j] - dB[max(0, i - 3), j]); g = math.hypot(gx, gz) or 1; k = ('pale' if city else 'sod') if far_ > 6.5 else 'globe' if city else 'low'
    lamp(x, z, gx / g, gz / g, k) if k != 'globe' or not near(x, z, 14) else None; nl[0] += 1
# under railway decks and canopies: fittings on the ceiling, no posts to walk into
def tube(x, z, y, r):
    box(L_('wall_grey'), x, y - .10, z, 1.5, .10, .26, r, (0, 0, .4, .05), tint=70); box(L_('glow_globe'), x, y - .16, z, 1.36, .06, .14, r, (.45, .45, .55, .55), skip='t'); LAMPS.append((x, y - .2, z, 'tube')); LIGHTS.append((x, z, min(y, 5.4), 330, 1, .93, .74, 17)); LG.setdefault((int(x // 32), int(z // 32)), []).append((x, z))
_cl = [(q, HV - 1.2) for p in D['viaDeck'] for q in parts_of(poly(p))] + [(q, H - .35) for q, H in POSTED]
for q, y in _cl:
    if q.area < 40 or y < 2.6: continue
    r_ = q.minimum_rotated_rectangle; c = list(r_.exterior.coords) if r_.geom_type == 'Polygon' else None
    if not c: continue
    a, b, d = c[0], c[1], c[3]; Lu, Lv = math.dist(a, b), math.dist(a, d); nu, nv = max(1, round(Lu / 12)), max(1, round(Lv / 12)); ang = math.atan2(-(b[1] - a[1]), b[0] - a[0]) if Lu > Lv else math.atan2(-(d[1] - a[1]), d[0] - a[0])
    for u in range(nu):
        for v in range(nv):
            x, z = (a[t] + (b[t] - a[t]) * (u + .5) / nu + (d[t] - a[t]) * (v + .5) / nv for t in (0, 1)); P = Point(x, z)
            if not (X0 + 3 < x < X1 - 3 and Z0 + 3 < z < Z1 - 3) or at(x, z) not in (0, 1, 4) or q.exterior.distance(P) < 1 or not q.contains(P) or clear(x, z) or near(x, z, 9) or viaA.contains(P) and y > HV: continue
            if any(_ST[k].contains(P) for k in _SQ.query(P)): continue
            tube(x, z, y, ang); nl[1] += 1
# somewhere to sit in the squares, somewhere to park behind the flats
USED_ = np.zeros((RH, RW), np.uint8); _rc = lambda x, z, w, d, a: np.round((np.array([(x + u * math.cos(a) + v * math.sin(a), z - u * math.sin(a) + v * math.cos(a)) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]) - (X0, Z0)) * PX).astype(np.int32)
for k in ('tree_a', 'tree_b', 'tree_c', 'bench', 'bin', 'shelter', 'phonebox', 'postbox', 'cabinet', 'eurobin', 'wheelie', 'wheelie2', 'bags', 'lamp_low', 'lamp_pale', 'lamp_globe', 'lamp_sod'):
    for q in PROPS.get(k, []): cv2.circle(USED_, IJ(q[0], q[2])[::-1], int((2 if k.startswith('tree') else 1.2) * PX), 1, -1)
OKP = OPEN & BIGQ & (COVER == 0) & (_mm == 0)
def room(x, z, w, d, a, OKP=OKP):
    m = np.zeros((1, 1)); r = _rc(x, z, w, d, a); x0, y0 = r.min(0); x1, y1 = r.max(0) + 1
    if x0 < 0 or y0 < 0 or x1 >= RW or y1 >= RH: return False
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [r - (x0, y0)], 1); m = m > 0; return OKP[y0:y1, x0:x1][m].all() and not USED_[y0:y1, x0:x1][m].any()
def take(x, z, w, d, a): cv2.fillPoly(USED_, [_rc(x, z, w, d, a)], 1)
ncar_ = nbay = nsit = 0; CARS_ = ['car_hatch', 'car_saloon00', 'car_hatch', 'car_saloon80', 'car_saloon00', 'car_saloon80b']; _bl = LineString; _seat = []
OKB = OKP & ACC & (TAR > 0) & (_far(CLS == 2) > 14); C_ = np.argwhere(OKB & (dB >= 4.4) & (dB < 5.4)); C_ = C_[(C_[:, 0] + C_[:, 1]) % 3 == 0]; QR_.shuffle(o_ := list(range(len(C_)))); _rows = []
for t in o_[:60000]:                                       # rows nose-in to the wall, 1.5 m off it, with white lines between
    i, j = C_[t]; x, z = XY(i, j)
    if any(math.hypot(x - a, z - b) < 26 for a, b in _rows) or not (6 <= i < RH - 6 and 6 <= j < RW - 6): continue
    gx, gz = dB[i, j + 5] - dB[i, j - 5], dB[i + 5, j] - dB[i - 5, j]; g = math.hypot(gx, gz)
    if g < .1: continue
    nx, nz = gx / g, gz / g; yaw = math.atan2(nx, nz); tx, tz = nz, -nx; n = next((n for n in (7, 6, 5, 4, 3) if room(x, z, n * 2.7 + 1.6, 6.4, yaw) and room(x + nx * 5, z + nz * 5, n * 2.7, 4.5, yaw, OKB)), 0)
    if not n: continue
    _rows.append((x, z)); take(x, z, n * 2.7 + 1.6, 6.4, yaw); take(x + nx * 5, z + nz * 5, n * 2.7, 4.5, yaw); nbay += n
    for e in range(n + 1): o = (e - n / 2) * 2.7; a_, b_ = [(x + tx * o + nx * s, z + tz * o + nz * s) for s in (-2.5, 2.3)]; quad(L_('paint_hs'), (a_[0] - tx * .05, PAVE + .009, a_[1] - tz * .05), (b_[0] - tx * .05, PAVE + .009, b_[1] - tz * .05), (b_[0] + tx * .05, PAVE + .009, b_[1] + tz * .05), (a_[0] + tx * .05, PAVE + .009, a_[1] + tz * .05), WHI, g='p')
    for e in range(n):
        if QR_.random() < .62: o = (e + .5 - n / 2) * 2.7 + QR_.uniform(-.12, .12); s = QR_.uniform(-.15, .15); X, Z = x + tx * o + nx * s, z + tz * o + nz * s; ya = yaw + (math.pi if QR_.random() < .7 else 0) + QR_.uniform(-.03, .03); prop(QR_.choice(CARS_), X, PAVE, Z, ya); solid(X, Z, 1.75, 4.4, ya, 0, 1.4); ncar_ += 1
_tr = np.zeros((RH, RW), bool); _ti = [IJ(q[0], q[2]) for k in ('tree_a', 'tree_b', 'tree_c') for q in PROPS.get(k, [])]
for i, j in _ti: _tr[min(RH - 1, max(0, i)), min(RW - 1, max(0, j))] = True
dT = _far(_tr); C_ = np.argwhere(OKP & (dB >= 6) & (dR >= 4.5) & (dT > 7)); C_ = C_[(C_[:, 0] % 4 == 0) & (C_[:, 1] % 4 == 0)]; o_ = list(range(len(C_))); QR_.shuffle(o_)
for t in o_:                                               # a tree with a bench either side of it and a bin
    i, j = C_[t]; x, z = XY(i, j)
    if any(math.hypot(x - a, z - b) < (27 if TAR[i, j] == 0 else 44) for a, b in _seat): continue
    gx, gz = dB[i, min(RW - 1, j + 5)] - dB[i, max(0, j - 5)], dB[min(RH - 1, i + 5), j] - dB[max(0, i - 5), j]; a = round(math.atan2(gx, gz) / (math.pi / 4)) * math.pi / 4
    if not room(x, z, 7, 7, a): continue
    if MKT(x, z) or HOME and min(math.dist((x, z), TBP(q_, 0)) for q_ in (-41, 41)) < 46: continue          # nor on the piers of Tower Bridge
    _seat.append((x, z)); take(x, z, 7, 7, a); nx, nz = math.sin(a), math.cos(a); prop(QR_.choice(['tree_a', 'tree_b', 'tree_b', 'tree_c']), x, PAVE, z, QR_.random() * 6.28, QR_.uniform(.7, 1.)); solid(x, z, .35, .35, 0, 0, 5); nsit += 1
    for s in (-1, 1):
        if QR_.random() < .85: X, Z = x + nx * s * 1.7, z + nz * s * 1.7; A = a if s > 0 else a + math.pi; prop('bench', X, PAVE, Z, A); solid(X, Z, 1.8, .6, A, 0, .5)
    if QR_.random() < .6: X, Z = x + nx * 1.7 + nz * 1.7, z + nz * 1.7 - nx * 1.7; prop('bin', X, PAVE, Z, a); solid(X, Z, .5, .5, a, 0, 1.)
log('squares and yards: lamps', nl[0], 'ceiling lights', nl[1], '| bays', nbay, 'cars', ncar_, '| seats round trees', nsit)
