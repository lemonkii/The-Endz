"""camera spots looking at a sample of each kind of street object -> objviews.json"""
import json, struct, gzip, math, random, numpy as np, sys
b = open('../../assets/london/city.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); J = J.get('extras', J); q = J['files']['gz']; raw = gzip.decompress(b[28 + n + q[0]:28 + n + q[0] + q[1]])
R = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 3); V = {}
for k, r in J['props'].items():
    P = np.frombuffer(raw, np.float32, count=r[0][1] // 4, offset=r[0][0]).reshape(-1, 5).tolist(); L = R.sample(P, min(6, len(P)))
    if k == 'cabinet': L = sorted(P, key=lambda p: math.hypot(p[0] - 271, p[2] - 484))[:1] + L
    V[k] = []
    for x, y, z, a, s in L:
        d = 9 if k.startswith('tree') else 5 if k in ('shelter',) or k.startswith('car') else 7 if k.startswith('lamp') or k == 'signal' else 4 if k != 'ac' else 6; t = a + .6; cx, cz = x + math.sin(t) * d, z + math.cos(t) * d; V[k].append([k, cx, 1.7, cz, math.atan2(cx - x, cz - z), -.12 if d < 6 else .1 if k[0] == 'l' else .2 if k[0] == 't' else .3 if k == 'ac' else 0])
json.dump(V, open('objviews.json', 'w'))
