"""Can you walk from the road to every Tube entrance? python tubereach.py : reads each block's saved plan, grows out from the roads through gaps 1 m wide"""
import json, pickle, os, math, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
def one(a):
    b, S = a; p = f'plan_dump.pkl' if b == (0, 0) else f'../osm/blocks/plan_{b[0]}_{b[1]}.pkl'
    if not os.path.exists(p): return [('no plan', b)]
    d = pickle.load(open(p, 'rb')); C, P = d['CLS'], d['PX']; f = cv2.distanceTransform((~np.isin(C, (2, 3))).astype(np.uint8), cv2.DIST_L2, 5) / P > .45; k, L = cv2.connectedComponents(f.astype(np.uint8)); n = np.bincount(L[(C == 1) & (L > 0)], minlength=k) / P / P; out = []
    for q in S:
        x, z = q[2] - 1.8 * math.cos(q[4]), q[3] + 1.8 * math.sin(q[4]); i, j = int((z - d['Z0']) * P), int((x - d['X0']) * P); l = L[i, j]; out.append((q[1], b, int(n[l]) if l else -1))
    return out
if __name__ == '__main__':
    w = json.load(open('../../assets/london/world.json'))['tube']; B = {}
    for q in w: B.setdefault((round(q[2] / 2009.4), round(q[3] / 2155.6)), []).append(q)
    with ProcessPoolExecutor(5) as ex: R = [r for l in ex.map(one, B.items()) for r in l]
    print(len(R), 'worst', sorted(R, key=lambda r: r[-1] if isinstance(r[-1], int) else -9)[:14])
