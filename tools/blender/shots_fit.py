"""Where the video shots stand in the real London map. One rule for all: a local point (Blender X, Y of the finished place) -> map (x east, z south).
place(name) = (x0, y0 local anchor, X, Z map anchor, phi = clockwise angle of local +X on the map, degrees)
K, M  high street and club: Tower Bridge Road.   J, I, O  terraces and rooftop: against the viaduct by Crucifix Lane.
P  cathedral alley: College Hill, facing St Paul's.   N, Q, T  roof bar, river walk, foot tunnel: Chambers Wharf.   L  docks: past the east edge, where Canary Wharf is."""
import math, json, os
from shapely.geometry import Polygon, box as sbox
from shapely import union_all
H_ = os.path.dirname(os.path.abspath(__file__))
def _js(f): s = open(H_ + '/../../js/data/' + f, encoding='utf8').read(); return json.loads(s[s.index('{'):s.rindex('}') + 1])
ST, RV = _js('streets-map.js'), _js('river-map.js'); A = RV['pos']; QH = A['ang']['QH']
KY = 697.                                                   # map z where the high street starts
PL = {'K': (2.6, -14., -8.3 - (KY - 672.8) * .2871, KY, 195.98), 'JI': (120., 80.2, -109., 499., 39.7), 'P': (-531.6, 249., -960.3, -555., 16.8), 'N': (-240.5, 188.5, 961.5, 548.3, 18.4), 'T': (-318., 195.4, 906., 539., 18.4), 'Q': (*A['Q'], 979., 588., -1.75), 'L': (0., 0., 1330., 909., 0.)}
PL['M'] = (2.6, 2., *PL['K'][2:])                          # the club end is moved 16 m up the street: there is no railway bridge between the two halves here
FUEL = json.load(open(H_ + '/fuel_plan.json')); PL['F'] = (0., 0., *FUEL['place'])      # the petrol station (build_fuel.py), on a corner of Abbey Street
def W(n):
    x0, y0, X, Z, p = PL[n]; c, s = math.cos(math.radians(p)), math.sin(math.radians(p)); return lambda x, y: (X + (x - x0) * c + (y - y0) * s, Z + (x - x0) * s - (y - y0) * c)
def yawmap(n, a): return -math.radians(PL[n][4]) + a       # a turn about the up axis in the game, local -> map
# the rooftop (shot O) is turned a quarter against the terraces: its yard opens off the end of Tanyard Road
_ji = W('JI'); _o = _ji(247. - 143., -4.6); PL['O'] = (-563.4, 247., *_o, PL['JI'][4] + 90)
PL['OR'] = (*PL['O'][:2], PL['O'][2] + 3.5 * .755, PL['O'][3] - 3.5 * .656, PL['O'][4]); PL['J3'] = (PL['JI'][0], PL['JI'][1], PL['JI'][2] - 2., PL['JI'][3] + 1.6, PL['JI'][4]); PL['OT'] = (*PL['O'][:2], PL['O'][2] + 1, PL['O'][3] + 14, PL['O'][4])      # the terrace row it looks over, and the water tank on a roof behind that: a few metres aside, clear of the streets
qw = lambda s, t: (A['Q'][0] + s * math.cos(math.radians(QH)) + t * math.sin(math.radians(QH)), A['Q'][1] + s * math.sin(math.radians(QH)) - t * math.cos(math.radians(QH)))
Q0, Q1, QL, QR = -36., 22., -9.5, 2.                       # the river walk: along, and left/right edge
rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# local outlines that replace the city's own buildings and paving
LOCAL = {'K': [rect(6.2, -14.2, 19.8, 66.4), rect(6.2, 66.4, 10, 71), rect(-14.6, -14.2, -1, 76.1)], 'M': [rect(7.7, 94.6, 19.8, 213.2), rect(-14.6, 92.1, -1, 160.4)],
  'JI': [[(76.6, 80.3), (49.4, 65.6), (49.4, 24), (69.6, 24), (69.6, -4.5), (61.7, -4.5), (61.7, -32.4), (96.6, -32.4), (96.6, -9.8), (105.5, -9.8), (105.5, -1.5), (155.8, -1.5), (155.8, -18.7), (181.7, -18.7), (181.7, -5.3), (188.2, -5.3), (188.2, 80.3)]],
  'J3': [[(40.3, 27.4), (46.8, 63.05), (39.1, 64.45), (32.6, 28.8)]],
  'OR': [[(-590.7, 182.3), (-545.4, 175.9), (-546.6, 167.2), (-591.8, 173.5)]],
  'P': [rect(-564.1, 239.3, -531.6, 258.5)], 'N': [[(-279.15, 158.15), (-262.4, 158.15), (-259.2, 169.0), (-243.45, 172.0), (-243.45, 185.12), (-279.15, 185.12)]], 'T': [rect(-321.6, 191.8, -314.4, 199.)], 'Q': [[qw(Q0, QL), qw(Q1, QL), qw(Q1, QR), qw(Q0, QR)]]}
LOCAL['F'] = [rect(*FUEL['plot'])] + [rect(*q) for q in FUEL['drops']]
REG = {n: union_all([Polygon([W(n)(*p) for p in q]) for q in v]) for n, v in LOCAL.items()}
ROADKM = union_all([Polygon([W('K')(*p) for p in rect(-1, -15.4, 6.2, 71.05)]), Polygon([W('K')(*p) for p in rect(-1, 71, 7.7, 199)])])      # the carriageway between the two rows; the city lays it, the shots paint it
CORR = union_all([Polygon([W('K')(*p) for p in rect(-14.6, -14.2, 19.8, 144.4)]), Polygon([W('K')(*p) for p in rect(-.9, 144, 19.8, 197.2)])])
PIER = REG['Q']; SREG = union_all(list(REG.values()))
CLUBDOOR = (10., 206.84); CLUBPIT = Polygon([W('M')(*p) for p in rect(10.12, 206.04, 18.7, 207.64)])      # the club's stairs go down through the ground here (build_club.py)
SOLIDREG = union_all([REG[n] for n in ('JI', 'J3', 'OR', 'P', 'N', 'T', 'Q', 'F')])     # no through roads here
fpoly = lambda q: Polygon([W('F')(*p) for p in rect(*q)]); DROPS = union_all([fpoly(q) for q in FUEL['drops']]); DROPEDGE = union_all([fpoly((q[0] + .1, q[1] - .15, q[2] - .1, q[1] + .15)) for q in FUEL['drops']]); FBLOCK = [fpoly(q) for q in FUEL['block']]      # where the pavement dips for cars, the edge of that along the road, and the solid part of the building
def snap(p):                                               # the shots' high street is dead straight: road points along it move onto its middle line
    x0, y0, X, Z, a = PL['K']; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = p[0] - X, p[1] - Z; x, y = x0 + u * c + v * s, y0 + u * s - v * c
    k = 1 if -14 < y < 197 else 0 if y < -34 or y > 217 else (y + 34) / 20 if y < 0 else (217 - y) / 20
    return list(W('K')(x + (2.6 - x) * k, y)) if k and abs(x - 2.6) < 6 else list(p)
BENDX = 1326.; BEND = lambda z0, z1: Polygon([(1000, z0), (BENDX, z0), (BENDX, 1165), (1900, 1165), (1900, 1410), (1072, 1410), (1072, 800), (1040, 690), (1004.9, z1), (1000, z1)])      # below the wharf the Thames turns south, with the docks across the water
def _wedge(c, a, r0, r1, h=.36): a = math.radians(a); return Polygon([(c[0] + r * math.cos(a + d), c[1] - r * math.sin(a + d)) for r, D_ in ((r0, (-h, 0, h)), (r1, (h, h / 2, 0, -h / 2, -h))) for d in D_])
CAPS = [(sbox(-243, 533, -208, 551), 5.8, None), (sbox(-250, 507, -226, 531), 7.4, None), (_wedge(W('O')(*A['O'][:2]), 226.2 - PL['O'][4], 1, 52, .75), 6.4, 'terrace'), (_wedge(W('O')(*A['O'][:2]), 226.2 - PL['O'][4], 50, 150, .5), 7.4, 'terrace'), (_wedge(W('JI')(105, 7.5), 135.49 - PL['JI'][4], 40, 230, .42), 8.6, None), (_wedge(W('O')(*A['O'][:2]), 226.2 - PL['O'][4], 150, 330, .42), 12.5, None)]     # what shots O and J look over
# blocks the video shows that the map lacks: the slab behind the second terrace (J), two point blocks across the tracks (I). (outline, height, kind, sheet)
def _rc(x, z, w, d, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return Polygon([(x + u * c - v * s, z + u * s + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
ADD = [(Polygon([(-199.9, 471.9), (-187.6, 461.6), (-192.9, 455.3), (-197.3, 459.0)]), 38.1, 'tower', 'lit_council_w', dict(tint=94, warm=176, deck=False)), (_rc(-104, 400, 16, 15, 20), 27.3, 'tower', 'lit_council_w', dict(tint=124, warm=140, deck=False)), (_rc(-69, 402, 16, 15, 20), 27.3, 'tower', 'lit_council_w', dict(tint=124, warm=140, deck=False))]
ADDREG = union_all([a[0] for a in ADD]); TANK = (-214.6, 456.9); STACK = (-211.4, 478.6)          # the water tank's roof and the works chimney in shot O
DOME = W('P')(-652.8, 245.)
OPEN = union_all([Polygon([W('JI')(*p) for p in rect(187.8, -6, 201, 11)]), sbox(-221, 506, -207, 524), _rc(-195, 465, 34, 20, -40)])     # small buildings cleared so Saddler Street meets Brunswick Court
def cols():                                                # collision boxes in map axes, for whatever stands on a plot
    out = []
    for n, src in (('K', ST), ('M', ST), ('JI', ST), ('J3', ST), ('O', RV), ('OR', RV), ('P', RV), ('N', RV), ('T', RV), ('Q', RV), ('L', RV)):
        w = W(n); g = [Polygon(q).buffer(1.2) for q in LOCAL.get(n, [])]
        for x, y, a, b, r, z0, z1 in src['col']:
            if n == 'L': ok = x > -6.5
            elif n == 'O': ok = -564 < x < -535 and 206 < y < 239.5
            elif n == 'P': ok = -564.5 < x < -527 and 239 < y < 259 and not (y < 239.4 and a * b < 60)
            else: ok = any(q.contains(Polygon(rect(x - .01, y - .01, x + .01, y + .01))) for q in g)
            if n == 'JI' and (abs(x - 187.95) < .6 and y > 63 or 96 < x < 107 and -1 < y < 7 and min(a, b) < .6 or 180 < x < 189 and -6 < y < 11 and min(a, b) < .6): continue      # the test place's end walls: these streets now run on
            if n == 'K' and y < -12 and min(a, b) < .6: continue                                                       # its works barriers were not brought along
            if n == 'O' and a < 1 and b > 50: continue                                                                 # the old back wall of the yard: the terrace moved, the wall was never drawn here
            if n == 'P' and x > -528.3 and min(a, b) < .6: continue
            if n == 'P' and a > 30: a, x = a - 4, x - 2         # the alley is 4 m shorter here
            if ok: out.append((*w(x, y), a, b, r - math.radians(PL[n][4]), z0, z1, n))
    out.append((*W('P')(-563.55, 244), .4, 10, -math.radians(PL['P'][4]), 0, 7, 'P')); out.append((*W('OR')(-568.6, 174.8), 45.4, 8.6, math.radians(-8) - math.radians(PL['OR'][4]), 0, 9, 'OR')); out.append((*STACK, 1.7, 1.7, 0, 0, 17, 'O')); out += [(*W('F')(x, y), a, b, r - math.radians(PL['F'][4]), z0, z1, 'F') for x, y, a, b, r, z0, z1 in FUEL['col']]; return out
def lamps():
    out = []
    for n, src in (('K', ST), ('M', ST), ('JI', ST), ('O', RV), ('P', RV), ('N', RV), ('T', RV), ('Q', RV), ('L', RV)):
        w = W(n)
        for x, y, h, k in src['lamps']:
            ok = {'K': -5 < x < 10 and -14 < y < 76, 'M': -5 < x < 10 and 92 < y < 213, 'JI': 49 < x < 189 and -20 < y < 80 and .88 * y - .476 * x < 34, 'O': -564 < x < -535 and 205 < y < 239.4, 'P': -564.5 < x < -527 and 239.4 <= y < 259, 'N': -280 < x < -243 and 158 < y < 187, 'T': 0, 'Q': Polygon(LOCAL['Q'][0]).buffer(1).contains(Polygon(rect(x, y, x + .01, y + .01))), 'L': x > -6.5}[n]
            if ok: out.append((*w(x, y), h, k, n))
    out += [(*W('F')(x, y), h, k, 'F') for x, y, h, k in FUEL['heads']]; return out
if __name__ == '__main__':
    from collections import Counter
    print(Counter(c[-1] for c in cols()), Counter((l[-1], l[-2]) for l in lamps())); print({n: [round(v, 1) for v in W(n)(*p)] for n, p in dict(K=(0, 0), M=(7.03, 213), JI=(105, 7.5), O=A['O'][:2], P=A['P'], N=A['N'][:2], Q=A['Q'], L=(0, 0)).items()})
    json.dump({'PL': PL, 'N': [list(p) for p in LOCAL['N'][0]]}, f := open(H_ + '/../../js/data/shots-map.js.tmp', 'w')); f.close()
    t = open(f.name).read(); os.remove(f.name); open(f.name[:-4], 'w', encoding='utf8').write('// where the video shots stand in London; written by tools/blender/shots_fit.py\nexport default ' + t + ';\n')
