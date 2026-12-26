"""The grid of blocks that make up central London. Block (0,0) is the first map: 2009.4 x 2155.6 m. Same axes everywhere: x east, z south, metres from (51.50625, -0.0785)."""
import math
LAT0, LON0 = 51.50625, -0.0785; KX, KZ = 111320 * math.cos(math.radians(LAT0)), 110540; W, H = 2009.4, 2155.6
P = lambda la, lo: ((lo - LON0) * KX, (LAT0 - la) * KZ); LL = lambda x, z: (LAT0 - z / KZ, LON0 + x / KX)
# zone 2's outer edge, going round: (lat, lon) of stations on or just past it
EDGE = [(51.4925, -.2262), (51.5065, -.2262), (51.5190, -.2290), (51.5300, -.2255), (51.5405, -.2160), (51.5500, -.2050), (51.5590, -.1900), (51.5610, -.1720), (51.5655, -.1500), (51.5670, -.1340), (51.5670, -.1050), (51.5650, -.0800), (51.5620, -.0560), (51.5560, -.0300), (51.5450, .0020), (51.5300, .0060), (51.5050, .0110), (51.4950, .0110), (51.4830, .0040), (51.4740, -.0060), (51.4650, -.0240), (51.4590, -.0500), (51.4540, -.0800), (51.4520, -.1100), (51.4510, -.1450), (51.4530, -.1700), (51.4570, -.2050), (51.4660, -.2160), (51.4800, -.2230)]
def rect(i, j): return ((i - .5) * W, (j - .5) * H, (i + .5) * W, (j + .5) * H)
def cells():
    from shapely.geometry import Polygon, box
    z = Polygon([P(*p) for p in EDGE]); o = []
    for i in range(-6, 4):
        for j in range(-4, 4):
            a = box(*rect(i, j)).intersection(z).area / W / H
            if a > .12: o.append((i, j, round(a, 2)))
    return sorted(o, key=lambda c: math.hypot(c[0] * W + 1500, c[1] * H))
if __name__ == '__main__': c = cells(); print(len(c), c, round(sum(q[2] for q in c) * W * H / 1e6), 'km2')
