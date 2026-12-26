"""quick offline check of which roads the plots take out of the driving network (a second, instead of a full city build)"""
import math
from fit_shots import D
import shots_fit as F
from shapely.geometry import LineString
src=open('city_routes.py',encoding='utf8').read(); X0,Z0,X1,Z1=-1004.7,-1077.8,1004.7,1077.8
exec(src[:src.index('SBQ = ')]); k=lambda e:tuple(round(v) for p in (e['p'][0],e['p'][-1]) for v in p)
D2=[(402,-961,353,-1041),(281,-68,235,38),(199,124,157,225),(-678,-33,-666,-84)]
s=[e for e in ED if LineString(e['p']).intersection(F.SOLIDREG).length>=.5]; print('solid',[ (k(e),e['k'],round(LineString(e['p']).intersection(F.SOLIDREG).length,1)) for e in s])
edge_ = lambda p: min(abs(p[0] - X0), abs(p[0] - X1), abs(p[1] - Z0), abs(p[1] - Z1)) < 1.5
def prune(ED):
    while True:
        outd, ind = {}, {}
        for e in ED:
            a, b = key(e['p'][0]), key(e['p'][-1]); outd[a] = outd.get(a, 0) + 1; ind[b] = ind.get(b, 0) + 1
            if not e['o']: outd[b] = outd.get(b, 0) + 1; ind[a] = ind.get(a, 0) + 1
        def ok(e):
            a, b = key(e['p'][0]), key(e['p'][-1])
            if e['o']: return (edge_(b) or outd.get(b, 0) > 0) and (edge_(a) or ind.get(a, 0) > 0)
            return (edge_(b) or outd.get(b, 0) > 1) and (edge_(a) or outd.get(a, 0) > 1)
        n=[e for e in ED if ok(e)]
        if len(n)==len(ED): return {k(e) for e in n}
        ED=n
A=[e for e in ED if k(e) not in D2]; full=prune(A); print('with every road',len(full),'| with the plots',len(prune([e for e in A if e not in s])))
for t in s: print('  only without',k(t),len(full)-len(prune([e for e in A if e is not t])),'lost')
