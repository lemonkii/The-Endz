"""Stretched, squashed or mirrored pictures:  python texaudit.py [city|shots|...]. City: every quad's picture scale against its sheet. Others: every triangle's scale against its picture's usual one"""
import json, struct, sys, os, gzip, math, collections, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/../../assets/'
def glb(f): b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def jac(p, uv):                                             # metres per picture unit in the two principal directions, and handedness against the outward normal
    e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; ok = np.abs(det) > 1e-9; det = np.where(ok, det, 1)
    U = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]; V = (-e1 * d2[:, :1] + e2 * d1[:, :1]) / det[:, None]; ar = np.linalg.norm(np.cross(e1, e2), axis=1) / 2; return np.linalg.norm(U, axis=1), np.linalg.norm(V, axis=1), (U * V).sum(1) / np.maximum(np.linalg.norm(U, axis=1) * np.linalg.norm(V, axis=1), 1e-9), det * ok, ar, ok
def city():
    J, body = glb(A + 'london/city.glb'); J = J.get('extras', J); raw = gzip.decompress(body[J['files']['gz'][0]:sum(J['files']['gz'])]); arr = lambda r, t: np.frombuffer(raw, t, r[1] // np.dtype(t).itemsize, r[0]); SH = J['sheets']; R = collections.defaultdict(list)
    src = open(HERE + '/city.py', encoding='utf8').read(); ns = {}; exec(src[src.index("SH = {}; ORDER = []"):src.index("L_ = lambda n")], ns); SK = ('river_bits', 'roofbits', 'paint_hs', 'lit_props_l', 'street_a', 'glow_globe', 'foliage', 'cut_tree', 'cut_autumn'); tot = collections.Counter()
    for c in J['chunks']:
        P = arr(c['P'], np.int16).reshape(-1, 4)[:, :3] * c['s'] + (c['o'][0], 0, c['o'][1]); U = arr(c['U'], np.int16).reshape(-1, 2) * c['us']; Q = arr(c['A'], np.uint8).reshape(-1, 4); I = arr(c['I'], np.uint32 if c['n'] > 65535 else np.uint16).reshape(-1, 3); F = Q[I[:, 0], 3]; N = arr(c['N'], np.int8).reshape(-1, 4)[I[:, 0], :3]
        u, v, sh, det, ar, ok = jac(P[I], U[I])
        for l in np.unique(Q[I[:, 0], 0]):
            n = SH[l][0]
            if n in SK or n.startswith('car_'): continue
            S = ns['SH'][n]; m = (Q[I[:, 0], 0] == l) & ok & (ar > .25) & ((P[I][:, :, 1].max(1) - P[I][:, :, 1].min(1)) > .33) & (np.abs(P[I[:, 0], 0]) < 1000) & (np.abs(P[I[:, 0], 2]) < 1070) & (np.abs(N[:, 1]) < 60); tot[n] += int(m.sum()); ru, rv = u[m] / S['w'], v[m] / S['h']; C = P[I[m]].mean(1); lit = n.startswith('lit_')
            for a, b, a_, p in zip(ru, rv, ar[m], C):
                if not .62 < a < 1.6 or not .62 < b < 1.6 or not .6 < a / b < 1.67: R[n].append((round(float(a_), 1), round(float(a), 2), round(float(b), 2), *[round(float(q), 1) for q in p]))
    for n, L in sorted(R.items(), key=lambda t: -sum(q[0] for q in t[1])): L.sort(reverse=True); print(f'{n:16s} {len(L):5d} of {tot[n]:6d}, {sum(q[0] for q in L):8.0f} m2; largest [m2, across, up, x y z]', L[:3])
    json.dump(R, open(HERE + '/texaudit.json', 'w'))
def scene(f):
    J, body = glb(A + f); acc = lambda i: (lambda a: (lambda bv, t, k: np.lib.stride_tricks.as_strided(np.frombuffer(body, t, offset=bv.get('byteOffset', 0) + a.get('byteOffset', 0), count=1), (a['count'], k), (bv.get('byteStride', np.dtype(t).itemsize * k), np.dtype(t).itemsize)))(J['bufferViews'][a['bufferView']], {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}[a['componentType']], {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]))(J['accessors'][i]); D = collections.defaultdict(list)
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            if 'TEXCOORD_0' not in pr['attributes']: continue
            I = acc(pr['indices']).reshape(-1, 3).astype(int); P = acc(pr['attributes']['POSITION']).astype(float) * nd.get('scale', [1, 1, 1]); T = acc(pr['attributes']['TEXCOORD_0']).astype(float); m = J['materials'][pr['material']]['name'] if 'material' in pr else '-'; u, v, sh, det, ar, ok = jac(P[I], T[I]); k = ar > .15; tr = nd.get('translation', [0, 0, 0])
            for a, b, a_, o, p, s in zip(u[k], v[k], ar[k], ok[k], P[I[k]].mean(1), sh[k]): D[m].append((a_, a, b, o, nd.get('name'), *(p + tr), s))
    print('==', f)
    for m, L in sorted(D.items()):
        ok = [q for q in L if q[3]]; flat = [q for q in L if not q[3]]
        if m.startswith(('glow', 'lit_props', 'river_bits', 'roofbits')) or not ok: continue
        r = np.array([q[1] / max(q[2], 1e-9) for q in ok]); w = np.array([q[0] for q in ok]); o = np.argsort(r); md = r[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)]; dn = np.array([math.sqrt(q[1] * q[2]) for q in ok]); o = np.argsort(dn); dm = dn[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)]
        bad = [q for q, a, d in zip(ok, r, dn) if not 1 / 2.2 < a / md < 2.2 or not 1 / 3 < d / dm < 3]
        if sum(q[0] for q in bad) > 1.5 or sum(q[0] for q in flat) > 1.5: bad.sort(key=lambda q: -q[0]); print(f'{m:16s} odd scale {len(bad)} ({sum(q[0] for q in bad):.0f} m2 of {w.sum():.0f}), one flat colour {len(flat)} ({sum(q[0] for q in flat):.0f} m2)', [(round(float(q[0]), 1), round(float(q[1]), 2), round(float(q[2]), 2), q[4], *[round(float(v), 1) for v in q[5:8]]) for q in bad[:3]])
for a in sys.argv[1:] or ['city']: city() if a == 'city' else scene(a)
