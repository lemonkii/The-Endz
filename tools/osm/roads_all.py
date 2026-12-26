"""The carriageway of all London in one go, then cut into blocks, so kerbs run straight through every seam. python roads_all.py -> blocks/road_i_j.wkb"""
import numpy as np, json, os, sys, glob, time, math, shapely; from shapely.geometry import Polygon, box as sbox; from grid import *; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../blender'); import city_kerbs, shots_fit as F, bridges as BR
def main():
    t = time.time(); R, B, seen = [], [], set(); have = [tuple(int(v) for v in os.path.basename(f)[2:-5].split('_')) for f in glob.glob(HERE + '/blocks/D_*.json')]
    for i, j in have:
        D = json.load(open(f'{HERE}/blocks/D_{i}_{j}.json', encoding='utf8')); BR.through(D)
        for r in D['roads']:
            p = [F.snap(q) for q in r['p']]; k = (tuple(map(tuple, p)), r['k'], r['n'])
            if k not in seen: seen.add(k); R.append({**r, 'p': [tuple(q) for q in p]})
        for b in D['buildings'] + D['parts']:
            if b.get('mh', 0) < 4 and b['c'] != 'roof' and len(b['p'][0]) > 2: q = Polygon(b['p'][0], b['p'][1:]); q = q if q.is_valid else q.buffer(0); q.area > 4 and B.append(q)
        for v in D['viaMass']: q = Polygon(v[0], v[1:]).buffer(0); q.area > 2 and B.append(q)
    B = [q for g in B for q in (g.geoms if g.geom_type == 'MultiPolygon' else [g])]; ALL = shapely.union_all([sbox(*rect(*h)) for h in have]); print(len(have), 'blocks', len(R), 'roads', len(B), 'buildings', round(time.time() - t, 1), 's', flush=True)
    S, J = city_kerbs.strips(R, B); S = S[~shapely.is_empty(S)]; print('strips', len(S), round(time.time() - t, 1), 's', flush=True); TS, TB = shapely.STRtree(S), shapely.STRtree(B); BA = np.array(B, dtype=object)
    jobs = [(h, shapely.to_wkb(S[TS.query(sbox(*rect(*h)).buffer(26))]), J, shapely.to_wkb(BA[TB.query(sbox(*rect(*h)))])) for h in have]
    from multiprocessing import Pool
    with Pool(8) as p: a = sum(p.imap_unordered(one, jobs))
    print('cut', round(time.time() - t, 1), 's', round(a / 1e6, 2), 'km2 of road')
def one(a):
    h, S, J, near = a; q = city_kerbs.shape(shapely.from_wkb(S), J, sbox(*rect(*h))); q = q.difference(shapely.union_all(shapely.from_wkb(near)).buffer(.3)) if len(near) else q; open(f'{HERE}/blocks/road_{h[0]}_{h[1]}.wkb', 'wb').write(shapely.to_wkb(q)); return q.area
if __name__ == '__main__': main()
