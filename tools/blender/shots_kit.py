"""Cuts the pieces each video shot needs out of the finished places (streets.glb, river.glb) and puts them at their map positions
in one file, assets/london/shots.glb. Pieces are merged by plot and by sheet, so each plot costs few draw calls. Run: python shots_kit.py"""
import json, struct, re, os, math, numpy as np
import shots_fit as F
R_ = os.path.dirname(os.path.abspath(__file__)) + '/../../assets/'
class Kit:
    def __init__(k, f):
        b = open(R_ + f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; k.J = json.loads(b[20:20 + n]); k.B = b[28 + n:]; k.parts = {}
        def walk(i, o, root):
            N = k.J['nodes'][i]; t = np.array(N.get('translation', [0, 0, 0]), float) + o; assert 'rotation' not in N and 'scale' not in N and 'matrix' not in N, N; root = root or N['name']
            if 'mesh' in N: [k.parts.setdefault(root, []).append((p, t)) for p in k.J['meshes'][N['mesh']]['primitives']]
            for c in N.get('children', []): walk(c, t, root)
        for i in k.J['scenes'][0]['nodes']: walk(i, np.zeros(3), None)
    def acc(k, i):
        a = k.J['accessors'][i]; v = k.J['bufferViews'][a['bufferView']]; T = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or w * np.dtype(T).itemsize
        return np.lib.stride_tricks.as_strided(np.frombuffer(k.B, np.uint8, offset=o).view() if 0 else np.frombuffer(k.B[o:o + st * (a['count'] - 1) + w * np.dtype(T).itemsize], T), (a['count'], w), (st, np.dtype(T).itemsize)).copy()
    def tris(k, name):                                     # (material, triangles x 3 x [x y z(blender) nx ny nz u v r g b a])
        for p, t in k.parts[name]:
            A = p['attributes']; P = k.acc(A['POSITION']).astype(float) + t; N = k.acc(A['NORMAL']); U = k.acc(A['TEXCOORD_0']); C = k.acc(A['COLOR_0']).astype(float) if 'COLOR_0' in A else np.tile([0., 0, 0, 65535], (len(P), 1)); I = k.acc(p['indices']).reshape(-1)
            yield k.J['materials'][p['material']], np.hstack([P[:, :1], -P[:, 2:3], P[:, 1:2], N[:, :1], -N[:, 2:3], N[:, 1:2], U, C])[I].reshape(-1, 3, 12)
    def image(k, m): i = k.J['images'][k.J['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; v = k.J['bufferViews'][i['bufferView']]; o = v.get('byteOffset', 0); return k.B[o:o + v['byteLength']], i['mimeType']
def clip(T, planes):                                       # keep the part of every triangle where a*x + b*y <= c
    for a, b, c in planes:
        d = T[:, :, 0] * a + T[:, :, 1] * b - c; ins = d <= 1e-6; n = ins.sum(1); out = [T[n == 3]]
        for t, q, m in zip(T[(n > 0) & (n < 3)], d[(n > 0) & (n < 3)], ins[(n > 0) & (n < 3)]):
            pts = []
            for i in range(3):
                j = (i + 1) % 3
                if m[i]: pts.append(t[i])
                if m[i] != m[j]: pts.append(t[i] + (t[j] - t[i]) * (q[i] / (q[i] - q[j])))
            out += [np.array([[pts[0], pts[i], pts[i + 1]]]) for i in range(1, len(pts) - 1)]
        T = np.concatenate(out)
    return T
def doorway(T, y0, y1, z0, z1):                            # the same triangles with an upright opening cut out of them (y across, z up)
    def side(T, k, sg, c):
        d = (T[:, :, k] - c) * sg; ins = d <= 1e-6; n = ins.sum(1); out = [T[n == 3]]
        for t, q, m in zip(T[(n > 0) & (n < 3)], d[(n > 0) & (n < 3)], ins[(n > 0) & (n < 3)]):
            pts = []
            for i in range(3):
                j = (i + 1) % 3
                if m[i]: pts.append(t[i])
                if m[i] != m[j]: pts.append(t[i] + (t[j] - t[i]) * (q[i] / (q[i] - q[j])))
            out += [np.array([[pts[0], pts[i], pts[i + 1]]]) for i in range(1, len(pts) - 1)]
        return np.concatenate(out)
    mid = side(side(T, 1, -1, y0), 1, 1, y1); return np.concatenate([side(T, 1, 1, y0), side(T, 1, -1, y1), side(mid, 2, 1, z0), side(mid, 2, -1, z1)])
CD = (F.CLUBDOOR[1] - .54, F.CLUBDOOR[1] + .54, .05, 2.42)     # the club's way in
def clubcut(name, nm, T):
    if name == 'hs_east_m' and nm == 'lit_club': k = np.abs(T[:, :, 0] - 10).max(1) < .4; return np.concatenate([T[~k], doorway(T[k], *CD)])
    if name == 'prop_club' and nm == 'clubred': c = T.mean(1); return T[~((np.abs(c[:, 0] - 9.93) < .008) & (c[:, 1] > CD[0]) & (c[:, 1] < CD[1]) & (c[:, 2] < CD[3]))]      # the painted-shut door
    return T
box = lambda x0, y0, x1, y1: [(-1, 0, -x0), (1, 0, x1), (0, -1, -y0), (0, 1, y1)]
ST, RV = Kit('streets/streets.glb'), Kit('river/river.glb'); OUT = {}; IMG = {}; MATS = {}
FLAT = re.compile(r'^(ground|pave|decal_lines|paint|p_cobbles|o_yard|q_walk|n_deck)')
def take(ins, kit, want, planes=None, ren={}, cen=None, group=None, every=False):
    """planes clip the flat pieces; cen(x, y) picks whole triangles of everything else by their middle"""
    f = F.W(ins); c, s = math.cos(math.radians(F.PL[ins][4])), math.sin(math.radians(F.PL[ins][4])); got = []
    for name in kit.parts:
        if not re.match(want, name): continue
        got.append(name); flat = bool(FLAT.match(name)); g = group or ('decal' if name.startswith('decal') else 'ground' if flat else 'tree' if name.startswith('tree') else 'solid')
        for m, T in kit.tris(name):
            if planes and (flat or every): T = np.concatenate([clip(T, p) for p in planes])
            elif cen: ce = T[:, :, :2].mean(1); T = T[np.array([bool(cen(x, y)) for x, y in ce], bool)] if len(T) else T
            if ins == 'M' and len(T): T = clubcut(name, m['name'], T)
            if not len(T): continue
            nm = ren.get(m['name'], m['name']); T = T.copy(); x, y = T[..., 0].copy(), T[..., 1].copy(); T[..., 0], z = f(x, y); T[..., 1] = -z; nx, ny = T[..., 3].copy(), T[..., 4].copy(); T[..., 3] = nx * c + ny * s; T[..., 4] = -(nx * s - ny * c)
            OUT.setdefault(f'{ins}_{g}', {}).setdefault(nm, []).append(T)
            if nm not in MATS: MATS[nm] = {**m, 'name': nm}; IMG[nm] = kit.image(m)
    print(ins, group or '', len(got), 'pieces:', ' '.join(got)[:420])
S_ = {'cut_tree': 'cut_tree_s'}; D_ = {'cut_tree': 'cut_tree_d', 'road_hs': 'road_hs_d'}
# the high street and the club: buildings, pavements and road paint; the carriageway itself belongs to the city
take('K', ST, r'(hs_east_k|hs_west_k|hs_west_k2|prop_pub|wall_gap14)$'); take('K', ST, r'pave_e_k$', [box(6, -14.2, 10.1, 71)]); take('K', ST, r'pave_w_k$', [box(-5, -14.2, 0, 76.1)]); take('K', ST, r'prop_lamps$', cen=lambda x, y: -2 < x < 9 and -13 < y < 76); take('K', ST, r'decal_lines$', [box(-1, -14, 8, 76.1)])
take('M', ST, r'(hs_east_m2|hs_east_m|hs_west_m|prop_club)$'); take('M', ST, r'pave_e_m$', [box(7, 94.6, 10.1, 213.2)]); take('M', ST, r'pave_w_k$', [box(-5, 92.1, 0, 160.4)]); take('M', ST, r'prop_lamps$', cen=lambda x, y: -2 < x < 9 and (92 < y < 160 or x > 5 and 92 < y < 213)); take('M', ST, r'decal_lines$', [box(-1, 92.1, 8, 160.4), box(1.5, 160.4, 8, 213.2)])
# the terraces under the viaduct
R4 = [[*box(49.4, 24, 188.2, 80.3), (-.476, .88, 34.2)], box(69.6, -4.5, 105.5, 24), box(105.5, -1.5, 188.2, 24), box(155.8, -18.7, 181.7, -1.5)]
take('JI', ST, r'(row_j[124567]|row_i\d|row_arch\d|roof_\w+|wall_gap([3-9]|13|16|15)|wall_f_side|wall_i_fence|wall_j_\w+|tree_y[0-3])$', ren=S_); take('JI', ST, r'(ground_ter|pave_(arch_\w+|f_[ew]|i_\w+|jl|jr\d))$', R4); take('JI', ST, r'prop_lamps$', cen=lambda x, y: x > 49.8 and -20 < y < 80 and .88 * y - .476 * x < 34); take('JI', ST, r'prop_barriers$', cen=lambda x, y: x > 49.8 and -20 < y < 80 and .88 * y - .476 * x < 34)
# the rooftop with its yard and stairs
take('O', RV, r'(o_(roof|parapet|stack|birds|stairs)|wall_yard_s)$'); take('O', RV, r'o_yard$', [box(-563.5, 207, -558, 247.3)]); take('O', RV, r'prop_lamps$', cen=lambda x, y: -564 < x < -557 and 230 < y < 245)
take('OR', RV, r'row_t1$', group='solid'); take('J3', ST, r'row_j3$')
def put(kit, name, node, frm, to, phi=0., s=(1, 1, 1), dz=0., want=lambda nm, T: np.ones(len(T), bool)):        # one piece (or part of it) moved, scaled and turned to a map position
    t = math.radians(phi); c, sn = math.cos(t), math.sin(t)
    for m, T in kit.tris(name):
        T = T[want(m['name'], T)]
        if not len(T): continue
        T = T.copy(); x, y = (T[..., 0] - frm[0]) * s[0], (T[..., 1] - frm[1]) * s[1]; T[..., 0] = to[0] + x * c + y * sn; T[..., 1] = -(to[1] + x * sn - y * c); T[..., 2] = T[..., 2] * s[2] + dz; nx, ny = T[..., 3].copy(), T[..., 4].copy(); T[..., 3] = nx * c + ny * sn; T[..., 4] = -(nx * sn - ny * c)
        OUT.setdefault(node, {}).setdefault(m['name'], []).append(T); MATS.setdefault(m['name'], m); IMG.setdefault(m['name'], kit.image(m))
def mid(kit, name, want): P = np.concatenate([T[want(m['name'], T)].reshape(-1, 12) for m, T in kit.tris(name)]); return (P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 1].min() + P[:, 1].max()) / 2
isst = lambda nm, T: np.full(len(T), nm == 'stock' or 0, bool); istk = lambda nm, T: ~isst(nm, T)
# shot O: the water tank on a warehouse roof and a works chimney in the yard before it
put(RV, 'far_tank', 'OT_solid', mid(RV, 'far_tank', istk), F.TANK, F.PL['OT'][4], want=istk); put(RV, 'far_tank', 'OT_solid', mid(RV, 'far_tank', isst), F.STACK, 0, (.74, .74, .72), want=isst)
# gantries over the tracks by the terraces: outer post north of all lines, inner post in the gap south of the train's own line
g1 = lambda nm, T: np.abs(T[:, :, 0].mean(1) + 80) < 1.; u_ = (math.cos(math.radians(39.6)), math.sin(math.radians(39.6)))
for k_ in range(-2, 8):                                    # a second portal spans the lines on the near side, whose edge the terraces look at
    for off, wide in ((-1.9, 1.40), (19.6, 1.30)): d_ = k_ * 27. + (off > 0) * 4; put(ST, 'viaduct_gantry', 'G_solid', (-80., 85.), (-192.3 + u_[0] * d_ - off * u_[1], 384.6 + u_[1] * d_ + off * u_[0]), 39.6, (1.7, wide, 1.), -1.6, g1)
take('P', RV, r'p_(cobbles|end|lamp|left|pipes|right)$', [[(1, 0, -531.6)]], every=True)
def endwall(x, y0, y1, h, top, wall, gable):                # closes the street end of the alley's two buildings: rear wall with windows, brick gable
    f = F.W('P'); c, s = math.cos(math.radians(F.PL['P'][4])), math.sin(math.radians(F.PL['P'][4])); ref = np.concatenate([T for m, T in RV.tris('p_left') if m['name'] == wall]).reshape(-1, 12)[:, 8:].mean(0)
    v = lambda y, z, u, w: [f(x, y)[0], -f(x, y)[1], z, c, -s, 0, u, w, *ref]; a, b, d, e = v(y0, 0, 0, 1), v(y1, 0, (y1 - y0) / 8.75, 1), v(y1, h, (y1 - y0) / 8.75, 0), v(y0, h, 0, 0); g = [v(y0, h, 0, 0), v(y1, h, (y1 - y0) / 3, 0), v((y0 + y1) / 2, top, (y1 - y0) / 6, -(top - h) / 3)]
    OUT['P_solid'].setdefault(wall, []).append(np.array([[a, b, d], [a, d, e]], float)); OUT['P_solid'].setdefault(gable, []).append(np.array([g], float))
endwall(-531.6, 239.4, 247.1, 8.1, 10.2, 'lit_rear', 'brick_alley'); endwall(-531.6, 250.6, 258.4, 9.4, 11.4, 'lit_rear', 'brick_alley')
def face(a, b, h, wall, plot='P'):                          # a plain upright wall face from a to b (own metres), seen from its left
    f = F.W(plot); t = math.radians(F.PL[plot][4]); L = math.dist(a, b); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; ref = np.concatenate([T for m, T in RV.tris('p_end') if m['name'] == wall]).reshape(-1, 12)[:, 8:].mean(0)
    v = lambda p, z, u, w: [f(*p)[0], -f(*p)[1], z, nx * math.cos(t) + ny * math.sin(t), -nx * math.sin(t) + ny * math.cos(t), 0, u, w, *ref]; q = [v(b, 0, 0, h / 3), v(a, 0, L / 3, h / 3), v(a, h, L / 3, 0), v(b, h, 0, 0)]
    OUT[plot + '_solid'].setdefault(wall, []).append(np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], float))
face((-563.72, 239), (-563.72, 249), 6.6, 'brick_alley'); face((-563.35, 239), (-563.72, 239), 6.6, 'brick_alley'); take('P', RV, r'dome_all$', group='dome')
take('N', RV, r'n_(canopy|deck|frame|glass|lobby|props|walls)$'); take('N', RV, r'n_quay$'); take('T', RV, r'p_tunnel0$')
qh = math.radians(F.QH); qc = lambda x, y: (x - F.A['Q'][0]) * math.cos(qh) + (y - F.A['Q'][1]) * math.sin(qh); lim = (math.cos(qh), math.sin(qh), F.Q1 + F.A['Q'][0] * math.cos(qh) + F.A['Q'][1] * math.sin(qh)); lo_ = (-math.cos(qh), -math.sin(qh), -(F.Q0 + F.A['Q'][0] * math.cos(qh) + F.A['Q'][1] * math.sin(qh)))
take('Q', RV, r'(q_(bench|lamps|ledge|rail)|tree_p\d|tree_q)$', cen=lambda x, y: F.Q0 - .5 < qc(x, y) < F.Q1); take('Q', RV, r'q_walk$', [[lim, lo_]])
# the docks across the water
take('L', RV, r'(dk_\w+|dk_b-52|p_tunnel1|prop_(bridge|farq|penq)|quay_(basin_\w|pen|dock_river)|rail_dockr|wall_(dk|farq|pen)_\w+|ground_road|paint_docks|pave_(dk|far_q|pen)\w*)$', ren=D_); take('L', RV, r'tree_d\d$', ren=D_); take('L', RV, r'prop_lamps$', cen=lambda x, y: x > -10)
take('L', RV, r'(far_(towers|podiums|sign)|far_dk-?\d+)$', group='far'); take('L', RV, r'far_low$', cen=lambda x, y: x > 6 and y < 580, group='far'); take('L', RV, r'ground_far_docks$', [box(-6.2, -260, 420, 594)]); take('L', RV, r'ground_far_ring$', [box(6, -258, 1200, 594)])
# the docks' river wall carries on down to the Thames, which lies lower here than in the place the docks were built for
_L = []
for i in range(36):
    z0, z1 = 289 + i * 24.45, 289 + (i + 1) * 24.45; q = [(1324.03, -z1, -6, 0, 0), (1324.03, -z0, -6, 12, 0), (1324.03, -z0, -2.1, 12, 1.95), (1324.03, -z1, -2.1, 0, 1.95)]
    v = [[x, y, z, -1, 0, 0, u, -w, 1500, 1200, 900, 45000] for x, y, z, u, w in q]; _L += [[v[1], v[0], v[3]], [v[1], v[3], v[2]]]
OUT['L_solid'].setdefault('river_stone', []).append(np.array(_L, float)); assert 'river_stone' in MATS, sorted(MATS)
def write(fn, nodes):                                        # each file keeps under the 32 MB one upload may have
    J = dict(asset=dict(version='2.0', generator='shots_kit.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9728, minFilter=9984)], accessors=[], bufferViews=[]); blob = bytearray(); MI = {}; SAME = {}
    def view(b, tgt=None): o = len(blob); blob.extend(b); blob.extend(b'\0' * (-len(b) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=o, byteLength=len(b), **({'target': tgt} if tgt else {}))); return len(J['bufferViews']) - 1
    def acc(a, ct, ty, tgt, **k): J['accessors'].append(dict(bufferView=view(a.tobytes(), tgt), componentType=ct, count=len(a), type=ty, **k)); return len(J['accessors']) - 1
    TR = 0
    for node, ms in ((n, OUT[n]) for n in nodes):
        prims = []
        for nm, L in ms.items():
            if nm not in MI: by, mt = IMG[nm]; same = SAME.get(bytes(by)); src = len(J['images']) if same is None else same; J['images'].append(dict(bufferView=view(by), mimeType=mt, name=nm)) if same is None else None; SAME[bytes(by)] = src; J['textures'].append(dict(sampler=0, source=src)); m = json.loads(json.dumps(MATS[nm])); m['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(J['textures']) - 1); MI[nm] = len(J['materials']); J['materials'].append(m)
            V = np.concatenate(L).reshape(-1, 12); q = np.round(V * np.array([1000] * 3 + [500] * 3 + [8192] * 2 + [1] * 4)).astype(np.int64); _, fi, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); V = V[fi]; TR += len(inv) // 3
            P = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype(np.float32); N = np.stack([V[:, 3], V[:, 5], -V[:, 4]], 1).astype(np.float32); prims.append(dict(attributes=dict(POSITION=acc(P, 5126, 'VEC3', 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=acc(N, 5126, 'VEC3', 34962), TEXCOORD_0=acc(V[:, 6:8].astype(np.float32), 5126, 'VEC2', 34962), COLOR_0=acc(np.clip(np.round(V[:, 8:]), 0, 65535).astype(np.uint16), 5123, 'VEC4', 34962, normalized=True)), indices=acc(inv.reshape(-1).astype(np.uint32), 5125, 'SCALAR', 34963), material=MI[nm]))
        J['meshes'].append(dict(name=node, primitives=prims)); J['nodes'].append(dict(name=node, mesh=len(J['meshes']) - 1)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    J['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); blob += b'\0' * (-len(blob) % 4)
    open(R_ + 'london/' + fn, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(js) + len(blob), len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob)
    print(fn, len(nodes), 'nodes', TR, 'triangles', len(MI), 'sheets', round(os.path.getsize(R_ + 'london/' + fn) / 1e6, 1), 'MB')
DK = [n for n in OUT if n.startswith('L_')]; write('shots.glb', [n for n in OUT if n not in DK]); write('docks.glb', DK)
