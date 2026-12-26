"""Joins the streets of every block into one road network for the traffic, drops dead ends, and finds the railway runs. python nets.py -> ../osm/blocks/net_raw.json, col_all.bin
Then tools/blender/netready.html works out, with the game's own code, which turnings fit a car or a bus (net_ready.json)."""
import json, math, os, pickle, glob, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'osm')); import flyovers as FL
HERE = os.path.dirname(os.path.abspath(__file__)); O = HERE + '/../osm/blocks/'; SPD = {'trunk': 9.5, 'primary': 9, 'secondary': 8.5, 'tertiary': 8, 'unclassified': 7, 'residential': 6.5}
def main():
    G = [pickle.load(open(f, 'rb')) for f in sorted(glob.glob(O + 'g_*.pkl'))]; ED = [dict(e, B=g['block']) for g in G for e in g['ROUTE']]; ids = {}; pos = []; cell = {}
    def node(p, B):                                        # one number for each junction; the two ends of a street cut by a seam get the same one
        k = (round(p[0], 1), round(p[1], 1))
        if k in ids: return ids[k]
        c = (int(p[0] // 2), int(p[1] // 2))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for n, q, C in cell.get((c[0] + a, c[1] + b), ()):
                    if C != B and math.dist(p, q) < .9: ids[k] = n; return n
        n = ids[k] = len(pos); pos.append(p); cell.setdefault(c, []).append((n, p, B)); return n
    for e in ED: e['a'], e['b'] = node(e['p'][0], e['B']), node(e['p'][-1], e['B']); e['p'] = [pos[e['a']], *e['p'][1:-1], pos[e['b']]]
    for q in FL.net():                                     # the flyovers, in pieces of about 150 m, each with its heights. Every one is one-way, and starts and ends on a street's own junction
        S, P, H = q['s'], q['p'], q['h']; m = max(1, round(S[-1] / 150)); at = sorted({0, len(S) - 1, *(min(range(len(S)), key=lambda i: abs(S[i] - S[-1] * k / m)) for k in range(1, m))})
        for i, j in zip(at, at[1:]): e = dict(p=[tuple(p) for p in P[i:j + 1]], h=[float(v) for v in H[i:j + 1]], w=q['w'][(i + j) // 2], o=1, k='trunk', s=0, n='', B='fly'); e['a'], e['b'] = node(e['p'][0], 'fly'), node(e['p'][-1], 'fly'); e['p'] = [pos[e['a']], *e['p'][1:-1], pos[e['b']]]; ED.append(e)
    # where both halves of a main road stop (the mouth of a tunnel, the edge of the map) the traffic turns round; without that the pruning below eats the whole road, flyovers and all
    ind, out = {}, {}
    for e in ED:
        out.setdefault(e['a'], []).append(e); ind.setdefault(e['b'], []).append(e)
        if not e['o']: out.setdefault(e['b'], []).append(e); ind.setdefault(e['a'], []).append(e)
    big = lambda L: any(e['o'] and e['k'] in ('trunk', 'primary', 'secondary') for e in L); X = [n for n in ind if n not in out and big(ind[n])]; Y = [n for n in out if n not in ind and big(out[n])]; _tb = 0
    dir_ = lambda e, end: (lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0]))(*(e['p'][-2:] if end else e['p'][:2]))
    for d, x, y in sorted((math.dist(pos[x], pos[y]), x, y) for x in X for y in Y if math.dist(pos[x], pos[y]) < 32):
        if x not in X or y not in Y or d < 4 or math.cos(dir_(ind[x][0], 1) - dir_(out[y][0], 0)) > -.5: continue
        X.remove(x); Y.remove(y); _tb += 1; ED.append(dict(p=[pos[x], pos[y]], a=x, b=y, w=3.5, o=1, k='primary', s=0, n='', B='turn'))
    print('turned round at tunnels and the map edge', _tb, 'still open', len(X), len(Y))
    n0 = len(ED)
    while True:                                            # dead ends go, again and again
        od, id_ = {}, {}
        for e in ED:
            od[e['a']] = od.get(e['a'], 0) + 1; id_[e['b']] = id_.get(e['b'], 0) + 1
            if not e['o']: od[e['b']] = od.get(e['b'], 0) + 1; id_[e['a']] = id_.get(e['a'], 0) + 1
        ok = lambda e: od.get(e['b'], 0) > 0 and id_.get(e['a'], 0) > 0 if e['o'] else od.get(e['b'], 0) > 1 and od.get(e['a'], 0) > 1
        n = len(ED); ED = [e for e in ED if e['a'] != e['b'] and ok(e)]
        if len(ED) == n: break
    R = [[e['a'], e['b'], e['w'], 1 if e['o'] else 0, 1 if e['k'] in ('trunk', 'primary', 'secondary') else 0, SPD[e['k']], e['s'], [round(v, 1) for p in e['p'] for v in p], *([[round(v, 2) for v in e['h']]] if 'h' in e else [])] for e in ED]
    RL = [r for g in G for r in g['RAILV']]; K = lambda p: (round(p[0], 1), round(p[1], 1)); EN = {}; [EN.setdefault(K(p[e]), []).append((i, e)) for i, p in enumerate(RL) for e in (0, -1)]; runs = []; got = set()
    def go(s0, e0):
        path = RL[s0][::-1] if e0 else list(RL[s0]); used = {s0}
        while True:
            a, b = path[-2], path[-1]; d0 = math.atan2(b[1] - a[1], b[0] - a[0]); c = []
            for i, e in EN.get(K(b), []):
                if i in used: continue
                q = RL[i] if e == 0 else RL[i][::-1]; t = abs((math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]) - d0 + math.pi) % (2 * math.pi) - math.pi)
                if t < .4: c.append((t, i, q))
            if not c: return path, used
            t, i, q = min(c, key=lambda v: v[0]); used.add(i); path += q[1:]
    L = sorted(((sum(math.dist(a, b) for a, b in zip(p, p[1:])), p, u) for s in range(len(RL)) for e in (0, 1) for p, u in [go(s, e)]), key=lambda v: -v[0])
    for l, p, u in L:                                      # the longest first, then any other that hardly shares track with one already taken
        if l < 700: break
        if len(u & got) > .3 * len(u): continue
        got |= u; runs.append([round(v, 1) for q in p for v in q])
    _bk = {}; [_bk.setdefault(n, set()).add(e['B']) for e in ED for n in (e['a'], e['b'])]; _sj = sum(len(v) > 1 for v in _bk.values())
    json.dump(dict(roads=R, sig=[round(float(v), 3) for g in G for v in g['SIG'].reshape(-1)], trains=runs), open(O + 'net_raw.json', 'w'), separators=(',', ':'))
    np.concatenate([g['COL'] for g in G]).tofile(O + 'col_all.bin'); print('flyover pieces kept', sum('h' in e for e in ED), 'roads', n0, '->', len(R), 'nodes', len(pos), 'seam joins', _sj, 'train runs', [round(len(r) / 2) for r in runs], 'signals', sum(len(g['SIG']) for g in G), 'colliders', sum(len(g['COL']) for g in G))
if __name__ == '__main__': main()
