# Part of city.py: everything this block made, filed in pieces for tiles.py, which lights it together with its neighbours and packs the 512 m tiles the game loads.
tube_clear(); TL = 512; tk = lambda x, z: (int(math.floor(x / TL)), int(math.floor(z / TL)))
if HOME: json.dump(dict(edges=STEDGE, tubes=TUBES, hall=HALL_, hw=15, HV=HV, arches=ARCHSHOP, offices=OFFSHOP), open(HERE + '/station_plan.json', 'w'))
def mine(x, z, m=90):                                      # inside this block, or beyond an edge where no other block carries on
    if inb(x, z): return True
    if not inb(x, z, m): return False
    i, j = BLOCK[0] + (x >= X1) - (x < X0), BLOCK[1] + (z >= Z1) - (z < Z0); return (i, j) not in NEXT
def planes(a, w):                                          # numbers as steps from the one before, low bytes and high bytes apart: packs to under half
    a = np.asarray(a).astype(np.int64); d = np.diff(a, axis=0, prepend=np.zeros((1, a.shape[1]), np.int64)).T.reshape(-1); d &= (1 << 8 * w) - 1; return b''.join(((d >> 8 * k) & 255).astype(np.uint8).tobytes() for k in range(w))
if (CLS == 2).any() and not pond.is_empty: _pm = np.zeros((RH, RW), np.uint8); paint(pond.buffer(.3), 1, _pm); CLS[(CLS == 2) & (_pm > 0)] = 5          # 5 = shallow water: a lake or a canal
FR_ = {}; frag = lambda x, z: FR_.setdefault(tk(x, z), dict(chunks=[], col=[], props={}, lamps=[], rooms=[], walk=[], idle=[], names=[])); TR = 0
for (i, j, g), b in sorted(BK.items()):
    if not b.nv: continue
    ox, oz = X0 + i * CH + CH / 2, Z0 + j * CH + CH / 2; p = np.array(b.p, np.float64); p[:, 0] -= ox; p[:, 2] -= oz; uv_ = np.array(b.uv); n_ = np.round(np.array(b.n) * 127); a_ = np.array(b.a, np.uint8); ix = np.array(b.ix)
    hi = np.abs(p).max(0); sc = 100. if hi.max() < 320 else 50.; sc = 32700 / hi.max() if hi.max() * sc > 32700 else sc; us = 1024. if np.abs(uv_).max() < 31.9 else 256.
    lo_, hi_ = p.min(0), p.max(0); TR += len(ix) // 3; W_ = 2 if len(p) < 65536 else 4
    frag(ox, oz)['chunks'].append(dict(g=g, o=[round(ox, 3), round(oz, 3)], s=1 / sc, us=1 / us, n=len(p), i=len(ix), w=W_, lo=[round(float(v), 2) for v in lo_], hi=[round(float(v), 2) for v in hi_], data=planes(np.round(p * sc), 2) + planes(n_, 1) + planes(np.clip(np.round(uv_ * us), -32767, 32767), 2) + planes(a_, 1) + planes(ix[:, None], W_)))
COL_ = [c for c in COL if mine(c[0], c[1])]
for c in COL_: frag(c[0], c[1])['col'].append(c)
for k, v in PROPS.items():
    for p in v:
        if mine(p[0], p[2]): frag(p[0], p[2])['props'].setdefault(k, []).append(p)
for l in LAMPS:
    if mine(l[0], l[2]): frag(l[0], l[2])['lamps'].append([round(float(l[0]), 2), round(float(l[1]), 2), round(float(l[2]), 2), l[3]])
for r in ROOMS:
    if min(r[0] - X0, X1 - r[0], r[1] - Z0, Z1 - r[1]) > (0 if NEXT else 9): frag(r[0], r[1])['rooms'].append([*[round(float(v), 3) for v in r[:5]], r[5]])
for w in WALK:
    if len(w) % 2: frag(w[1], w[2])['walk'].append(w); continue          # up on a station: its height, then the points
    q = [w[k:k + 2] for k in range(0, len(w), 2)]; cur = [q[0]]                      # a path is cut where it passes from one tile to the next
    for a, b in zip(q, q[1:]):
        cur.append(b)
        if tk(*b) != tk(*cur[0]) or b is q[-1]:
            if len(cur) > 1 and sum(math.dist(u, v) for u, v in zip(cur, cur[1:])) > 9: frag(*cur[0])['walk'].append([v for p in cur for v in p])
            cur = [b]
for q in IDLE: frag(q[0], q[1])['idle'].append(q)
for r in D['roads']:
    if r['n']:
        m = r['p'][len(r['p']) // 2]; frag(*m)['names'].append([r['n'], [round(v, 1) for p in r['p'] for v in p]])
os.makedirs(OUTB + 'frag', exist_ok=True); from glob import glob as _gl
for f in _gl(OUTB + f'frag/*__{TAG}.pkl'): os.remove(f)
for (a, b), f in FR_.items(): f['col'] = np.array(f['col'], np.float32).reshape(-1, 7); f['props'] = {k: np.array(v, np.float32) for k, v in f['props'].items()}; pickle.dump(f, open(OUTB + f'frag/{a}_{b}__{TAG}.pkl', 'wb'), 4)
far_ = lambda x: x > 1150                                  # the docks of the video, which stand by themselves
DOCK = dict(col=[c for c in COL if far_(c[0])], lamps=[l for l in LAMPS if far_(l[0])], lights=[l for l in LIGHTS if far_(l[0])], props={k: [p for p in v if far_(p[0])] for k, v in PROPS.items()}) if HOME else None
G_ = dict(block=BLOCK, ext=(X0, Z0, X1, Z1), LIGHTS=np.array([l for l in LIGHTS if mine(l[0], l[1])], np.float32), CLS=CLS, WATER=np.array([t for q in chunks(water.intersection(CLIP)) for t in tri(q)], np.float32).reshape(-1, 2), COL=np.array([c for c in COL_ if c[5] < 1.2 and c[6] > .5], np.float32),
    SIG=np.array([p for p in PROPS.get('signal', []) if mine(p[0], p[2])], np.float32).reshape(-1, 5), TUBES=[[t[0], t[1], *[float(v) for v in t[2:5]], *t[5:]] for t in TUBES], ROUTE=ROUTE, RAILV=RAILV, HV=HV, PLACES=D['places'], STATIONS=D.get('stations', []), STN=STN_DRY, SOLID=[(np.round(np.array(b['q'].exterior.coords), 1), b['h'], b['mh'], b['style'][0], b['style'][1]) for b in SOL if b['c'] != 'roof' and not b['x']],
    ORDER=[(n, SH[n]['w'], SH[n]['gain'], int(n.startswith(('cut_', 'foliage')))) for n in ORDER], HOME=dict(hall=[*HALL_, 15], estate=[*EP, ER], dock=DOCK) if HOME else None)
pickle.dump(G_, open(OUTB + f'g_{TAG}.pkl', 'wb'), 4); log('FILED', TAG, 'quads', TR // 2, 'rooms', len(ROOMS), 'tubes', len(TUBES), 'tiles', len(FR_), 'lights', len(G_['LIGHTS']))
