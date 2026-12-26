"""dev: checks moorings and loops in London against the water map (water_mask.npy, 2 px a metre): clearance of each hull to anything that is not water"""
import numpy as np, cv2, math, json
M = np.load('water_mask.npy'); DT = cv2.distanceTransform(M, cv2.DIST_L2, 5) / 2; X0, Z0 = -1004.7, -1077.8
SIZE = dict(boat=(9.4, 2.8), riverbus=(25, 7.2), tug=(16, 5.3), bargeA=(24, 6.7), bargeB=(24, 6.7), narrowA=(17, 2.3), narrowB=(17, 2.3), houseboat=(22, 5.2), launch=(9, 2.9), pontoon=(14, 3.4), buoy=(2, 2), belfast=(187, 19.4))
def rim(L, W): n = max(3, int(L / 2)); k = max(3, int(W)); return np.array([(x, s * W / 2) for x in np.linspace(-L / 2, L / 2, n) for s in (-1, 1)] + [(s * L / 2, y) for y in np.linspace(-W / 2, W / 2, k) for s in (-1, 1)])
def pts(n, x, z, d): a = math.radians(d); p = rim(*SIZE[n]); return np.c_[x + p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), z + p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)]
def clear(n, x, z, d): p = pts(n, x, z, d); i = ((p - (X0, Z0)) * 2).astype(int); ok = (i[:, 0] >= 0) & (i[:, 0] < M.shape[1]) & (i[:, 1] >= 0) & (i[:, 1] < M.shape[0]); return float(DT[i[ok, 1], i[ok, 0]].min()) if ok.any() else 99.
if __name__ == '__main__':
    best = sorted(((abs(clear('belfast', x, z, d) - 9) + abs(x + 165) * .02, x, z, d, clear('belfast', x, z, d)) for x in range(-230, -100, 5) for z in range(-40, 40, 4) for d in range(10, 30, 2)))[:4]; print(best)
    # quays where a narrowboat can lie 1.2 m off, in the docks and along the river
    from collections import defaultdict
    for nm, box in (('docks', (340, -230, 700, -25)), ('south', (560, 380, 800, 540)), ('upper south', (-560, -80, -300, 10))):
        out = []
        for x in range(box[0], box[2], 6):
            for z in range(box[1], box[3], 3):
                for d in range(0, 180, 6):
                    c = clear('narrowA', x, z, d)
                    if .8 < c < 2.2:
                        p = pts('narrowA', x, z, d); i = ((p - (X0, Z0)) * 2).astype(int); q = DT[i[:, 1], i[:, 0]]; side = [q[0:2 * 8:2].mean(), q[1:2 * 8:2].mean()]
                        if min(side) < 2.4: out.append((round(min(side), 1), x, z, d, round(c, 1)))
        out.sort(); keep = []
        for o in out:
            if all(math.hypot(o[1] - k[1], o[2] - k[2]) > 22 for k in keep): keep.append(o)
        print(nm, keep[:14])
