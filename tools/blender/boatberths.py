"""dev: settles each moored boat of London against the quay nearest its rough spot, 0.9 - 1.8 m off, and prints BERTHS"""
from boatplan import *
R = [('belfast', -165, 16, 12)]
W = [('narrowA', 460, -182, 24), ('narrowB', 406, -206, 24), ('narrowB', 574, -178, 168), ('narrowA', 496, -95, 6), ('houseboat', 613, -40, 156), ('houseboat', 370, -70, 12), ('houseboat', 648, 474, 12), ('narrowB', 712, 506, 30), ('houseboat', 588, 458, 12), ('launch', -392, -26, 12), ('narrowA', -546, -41, 12)]
for n, x0, z0, d0 in W:
    b = None
    for d in range(d0 - 10, d0 + 11, 2):
        for x in np.arange(x0 - 8, x0 + 8.1, 1.):
            for z in np.arange(z0 - 9, z0 + 9.1, .5):
                c = clear(n, x, z, d)
                if not .8 <= c <= 1.8: continue
                p = pts(n, x, z, d); i = ((p - (X0, Z0)) * 2).astype(int); q = DT[i[:, 1], i[:, 0]]; k = 2 * max(3, int(SIZE[n][0] / 2)); s = min(q[0:k:2].mean(), q[1:k:2].mean()) + .02 * math.hypot(x - x0, z - z0)
                if b is None or s < b[0]: b = (s, float(x), float(z), d, c)
    if b: R.append((n, *b[1:4])); print(n, [round(v, 1) for v in b])
    else: print('NO', n, x0, z0)
R += [('bargeA', 752, 474, 24), ('bargeB', 779, 486, 24), ('buoy', 736, 466, 0), ('buoy', 797, 494, 0)]
for r in R[-4:]: print(r, round(clear(*r), 1))
print('\nBERTHS', json.dumps(R)); s = open('../../js/london.js', encoding='utf8').read(); import re
if 'const BERTHS' in s: s = re.sub(r'const BERTHS = .*?;\n', lambda m: 'const BERTHS = ' + json.dumps(R, separators=(',', ':')) + ';\n', s)
else: s = s.replace("const P = Math.PI, WATER = -4.2;", "const P = Math.PI, WATER = -4.2;\n// moored boats: name, x, z, heading (tools/blender/boatberths.py lays them against the quays)\nconst BERTHS = " + json.dumps(R, separators=(',', ':')) + ";", 1)
open('../../js/london.js', 'w', encoding='utf8', newline='\n').write(s); cv2.imwrite('water_mask.png', M * 255)
