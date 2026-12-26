"""Which kit ground pieces lie over ground the city draws itself (outside the plots)?"""
import numpy as np, shapely, shots_fit as F, sys
from shapely.geometry import Polygon
src = open('shots_kit.py', encoding='utf8').read()
G = {'__file__': __import__('os').path.abspath('shots_kit.py'), '__name__': 'k'}; exec(compile(src.replace("if __name__", "if 0 and __name__"), 'k', 'exec'), G); OUT = G['OUT']
own = shapely.union_all([F.SREG, F.ROADKM, F.PIER]).buffer(.03)
for g, ms in OUT.items():
    for m, L in ms.items():
        T = np.concatenate([np.asarray(t, float).reshape(-1, 3, np.asarray(t).shape[-1]) for t in L]); z = T[:, :, 2]; f = T[(np.ptp(z, axis=1) < .02) & (z.mean(1) > -.3) & (z.mean(1) < .3)]
        if not len(f): continue
        q = [Polygon([(p[0], -p[1]) for p in t[:, :2]]) for t in f]; q = [a for a in q if a.area > 1e-4]; u = shapely.union_all(q).difference(own)
        if u.area > .3: print(g, m, 'height', sorted(set(np.round(f[:, :, 2].mean(1), 2).tolist()))[:4], 'outside m2', round(u.area, 1), [[round(v, 1) for v in p.bounds] for p in sorted(getattr(u, 'geoms', [u]), key=lambda p: -p.area)[:4]])
