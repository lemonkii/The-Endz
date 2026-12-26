"""Sheets for the Thames bridges, drawn over photographed metal and stone and from CC0 photos of the real ones (src_textures/sights/br_*.jpg).  python textures_bridges.py [names]
cut_brg railings, cut_brs what fills the arches (8 rows of 64 px each, they repeat sideways), sight_brg riveted plates (8 rows), sight_brt stone, gilding, bronze."""
import sys, os; from textures_sights4 import *
rng = np.random.default_rng(12); yy, xx = np.mgrid[:64, :512]; M_ = np.asarray(Image.open('src_textures/rusty_painted_metal.jpg').convert('RGB').resize((512, 512), Image.LANCZOS)).astype(np.float32).mean(2) / 255; M_ = cv2.GaussianBlur(M_, (0, 0), .7); M_ = M_ / np.median(M_)
P_ = np.asarray(Image.open('src_textures/concrete_wall_007.jpg').convert('RGB').resize((512, 512), Image.LANCZOS)).astype(np.float32).mean(2) / 255; P_ = P_ / np.median(P_)
C = dict(red=(134, 34, 32), white=(206, 202, 190), amber=(178, 116, 46), green=(58, 88, 70), pink=(206, 150, 156), mint=(150, 184, 170), blue=(62, 98, 134), sage=(96, 120, 114), dark=(48, 50, 50), steel=(150, 154, 156), brown=(92, 66, 46), gold=(206, 158, 60), crimson=(118, 30, 34), navy=(34, 48, 82))
C = {k: np.array(v, np.float32) / 255 for k, v in C.items()}
def paint(rgb, i): return np.clip(C[rgb] * (1 + (np.roll(M_, i * 61, 0)[:64, :, None] - 1) * .55) * (1 + (np.roll(P_, i * 37, 0)[:64, :, None] - 1) * .4), 0, 1)
def rows(L, name, cols=256):                               # each row: picture, mask of what is solid
    W = np.concatenate([a for a, _ in L]); A = np.concatenate([m.astype(np.float32) for _, m in L]); W = np.where(A[..., None] > 0, W, cv2.GaussianBlur(W * A[..., None], (0, 0), 3) / np.maximum(cv2.GaussianBlur(A, (0, 0), 3)[..., None], .02) * .8); g = A * 255; save(name, soot(np.clip(W, 0, 1), 41, .13), A if name.startswith('cut') else None, cols)
rail = lambda a, m, y0, y1, c, i=0: (a.__setitem__(slice(y0, y1), paint(c, i)[y0:y1]), a.__setitem__(slice(y0, y0 + 2), a[y0:y0 + 2] * 1.3), a.__setitem__(slice(y1 - 2, y1), a[y1 - 2:y1] * .55), m.__setitem__(slice(y0, y1), True))
def cut_brg():
    L = []
    def new(c, i): a = paint(c, i).copy(); return a, np.zeros((64, 512), bool)
    # 0 Blackfriars: white cast-iron colonnade of small round arches between red rails
    a, m = new('white', 0); x = xx % 16 - 7.5; k = (abs(x) > 5.5) | (np.hypot(x, yy - 24) > 6.5) & (yy < 24); m |= k; a[(abs(x) > 5.5) & (abs(x) < 6.5)] *= .7; a[(yy > 16) & (yy < 19) & k] *= .7; rail(a, m, 0, 10, 'red'); rail(a, m, 54, 64, 'red', 1); L.append((a, m))
    # 1 Lambeth: crimson rails, plain uprights with a ring in every panel
    a, m = new('crimson', 1); x = xx % 64; m |= (x < 6) | (xx % 8 < 2) | (abs(np.hypot(x - 35, yy - 32) - 13) < 2.2); a[(x == 6) | (xx % 8 == 1)] *= .6; rail(a, m, 0, 8, 'crimson'); rail(a, m, 55, 64, 'crimson', 1); L.append((a, m))
    # 2 Vauxhall: red rails and posts, white line, close bars
    a, m = new('red', 2); x = xx % 64; m |= (x < 7) | (xx % 6 < 2); rail(a, m, 0, 9, 'red'); a[9:12] = paint('white', 2)[9:12]; m[9:12] = True; rail(a, m, 52, 64, 'red', 1); L.append((a, m))
    # 3 Battersea: brown iron arcade of slim pointed openings, panel posts (as in the photo)
    a, m = new('brown', 3); x = xx % 12 - 5.5; k = ~((abs(x) < 3.2) & (yy > 20) & (yy < 52) | (np.hypot(x, yy - 20) < 3.4)); m |= k | (xx % 96 < 10); a[xx % 96 < 10] *= 1.12; a[xx % 96 == 9] *= .5; rail(a, m, 0, 12, 'brown'); rail(a, m, 54, 64, 'brown', 1); a[12:14] *= .5; L.append((a, m))
    # 4 Southwark: green, square bars, yellow beads
    a, m = new('green', 4); x = xx % 48; m |= (x < 6) | (xx % 8 < 3); k = np.hypot(x - 27, yy - 32) < 8; m |= k; a[k] = C['gold']; a[np.hypot(x - 27, yy - 32) < 5] = C['green']; rail(a, m, 0, 9, 'green'); a[9:11] = C['gold']; m[9:11] = True; rail(a, m, 54, 64, 'green', 1); L.append((a, m))
    # 5 Albert: white diagonal lattice, pink rails
    a, m = new('white', 5); m |= ((xx + yy) % 16 < 3) | ((xx - yy) % 16 < 3) | (xx % 64 < 6); a[xx % 64 < 6] = paint('pink', 5)[xx % 64 < 6]; rail(a, m, 0, 9, 'pink'); rail(a, m, 53, 64, 'pink', 1); L.append((a, m))
    # 6 Hammersmith: olive-green riveted lattice under a timber handrail (photo)
    a, m = new('green', 6); a = a * (1.5, 1.35, 1.0); m |= ((xx + yy * .6).astype(int) % 16 < 4) | ((xx - yy * .6).astype(int) % 16 < 4); a[(xx % 8 == 1) & (yy % 13 == 6)] *= 1.6; rail(a, m, 0, 8, 'brown'); rail(a, m, 57, 64, 'green', 1); L.append((a, m))
    # 7 plain steel: posts and level rails (London, Waterloo, Wandsworth, the footbridges)
    a, m = new('steel', 7); m |= (xx % 64 < 4) | (yy % 10 < 3); a[(yy % 10 == 2)] *= .55; a[xx % 64 == 3] *= .5; rail(a, m, 0, 7, 'steel'); L.append((a, m)); rows(L, 'cut_brg')
def cut_brs():
    L = []; D = lambda c, i, k=.3: paint(c, i) * k; F = np.ones((64, 512), bool)
    # 0 Blackfriars: white iron lattice    1 Southwark: green uprights on dark    2 Lambeth: crimson uprights, crossed    3 Vauxhall: white struts, open behind
    m = ((xx + yy) % 20 < 6) | ((xx - yy) % 20 < 6) | (xx % 160 < 10); a = paint('white', 0).copy(); a[((xx + yy) % 20 == 5) | ((xx - yy) % 20 == 5)] *= .6; L.append((a, m))
    a = D('green', 1, .28); k = xx % 26 < 9; a[k] = paint('green', 1)[k] * 1.05; a[xx % 26 == 0] *= 1.4; a[xx % 26 == 9] *= .4; k = (yy < 5); a[k] = (C['gold'] * (.8 + .2 * M_[:64, :, None]))[k]; L.append((a, F))
    a = D('crimson', 2, .3); k = (xx % 32 < 7) | (abs((xx % 32) - yy / 2) < 2) | (abs((xx % 32) - 32 + yy / 2) < 2); a[k] = paint('crimson', 2)[k] * 1.1; a[xx % 32 == 7] *= .4; L.append((a, F))
    a = paint('white', 3).copy(); m = (xx % 28 < 8); a[xx % 28 > 5] *= .55; rail(a, m, 0, 6, 'navy'); L.append((a, m))
    # 4 Grosvenor: slim white posts, open    5 Blackfriars railway: black panels, amber frames (photo)    6 cross-braced grey-green lattice (Hungerford, photo)    7 fine pale lattice (Fulham, Battersea railway)
    a = paint('white', 4).copy(); m = xx % 85 < 6; a[xx % 85 > 3] *= .6; rail(a, m, 0, 5, 'dark'); L.append((a, m))
    a = np.zeros((64, 512, 3), np.float32) + (.045, .043, .04); k = (xx % 32 < 4) | (yy % 21 < 3); a[k] = paint('amber', 5)[k] * (.62, .62, .6); k = (xx % 32 == 4) | (yy % 21 == 3); a[k] *= .3; L.append((a, F))
    x = xx % 128; a = paint('sage', 6).copy(); d1, d2 = abs(x - 8 - yy * 1.75), abs(120 - x - yy * 1.75); m = (x < 10) | (x > 122) | (d1 < 8) | (d2 < 8); a[(x == 9) | (abs(d1 - 7) < 1) | (abs(d2 - 7) < 1)] *= .6; a[np.hypot(x - 64, yy - 32) < 5] *= 1.25; rail(a, m, 0, 11, 'sage'); rail(a, m, 51, 64, 'sage', 1); a[(yy == 5) & (xx % 6 < 2)] *= 1.5; a[(yy == 57) & (xx % 6 < 2)] *= 1.5; L.append((a, m))
    a = paint('steel', 7).copy(); m = ((xx + yy) % 32 < 7) | ((xx - yy) % 32 < 7) | (xx % 128 < 8); a[((xx + yy) % 32 == 6) | ((xx - yy) % 32 == 6)] *= .55; rail(a, m, 0, 9, 'steel'); rail(a, m, 54, 64, 'steel', 1); L.append((a, m)); rows(L, 'cut_brs')
def sight_brg():                                           # plates: a flange above and below, rivets, a joint every 1.2 m
    L = []
    for i, c in enumerate(('red', 'white', 'amber', 'green', 'pink', 'mint', 'blue', 'sage')):
        a = paint(c, i).copy(); a[:7] *= 1.22; a[7:9] *= .5; a[55:57] *= 1.25; a[57:] *= .82; a[xx % 64 < 2] *= .6; a[xx % 64 == 2] *= 1.2; r = ((xx % 8 == 3) & ((yy == 3) | (yy == 60))) | ((yy % 8 == 4) & ((xx % 64 == 6) | (xx % 64 == 60))); a[r] = np.clip(a[r] * 1.55, 0, 1); a[np.roll(r, 1, 0)] *= .6; L.append((a, np.ones((64, 512), bool)))
    rows(L, 'sight_brg')
def sight_brt():                                           # 512 x 512
    W = np.zeros((512, 512, 3), np.float32); W[:256, :256] = tone(tx('port_ashlar', 256, 256), (184, 178, 162), 1.1, .5); W[:256, 256:] = tone(np.roll(tx('port_ashlar', 256, 256)[::-1], 70, 1), (126, 122, 114), 1.35, .3)
    g = flat('br_batt', [(1301, 658), (1660, 658), (1660, 762), (1301, 762)], 256, 128); br = tone(g[4:20, 20:200], (96, 70, 50), 1, .8).mean((0, 1)); W[256:384, :256] = np.clip(g * 1.05, 0, 1); b = flat('br_batt', [(1300, 616), (1500, 616), (1500, 650), (1300, 650)], 128, 128); W[256:384, 256:384] = tone(b, (98, 72, 52), 1.1, .8)
    W[256:384, 384:] = tone(flat('br_bfcap', [(120, 560), (720, 560), (720, 960), (120, 960)], 128, 128), (170, 164, 150), 1.1, .5); r = tone(tx('port_ashlar', 256, 256)[:128, :128], (122, 66, 58), .8, .5); W[384:, :128] = np.clip(r + rng.normal(0, .035, (128, 128, 1)), 0, 1)
    W[384:, 128:256] = tone(np.asarray(Image.open('src_textures/concrete_wall_007.jpg').convert('RGB').resize((128, 128), Image.LANCZOS)).astype(np.float32) / 255, (158, 156, 150), 1, .4); s = np.zeros((128, 128, 3), np.float32) + (.05, .07, .13); Y, X = np.mgrid[:128, :128]; s[(X % 32 < 2) | (Y % 32 < 2)] = (.42, .44, .46); s[(X % 8 == 5) & (X % 32 > 2)] *= 1.5; W[384:, 256:384] = s
    W[384:, 384:] = tone(tx('dome_lead', 128, 128), (74, 92, 82), 1.2, .8); save('sight_brt', soot(W, 43, .16))
AB = dict(cut_brg=cut_brg, cut_brs=cut_brs, sight_brg=sight_brg, sight_brt=sight_brt)
if __name__ == '__main__': [AB[n]() for n in (sys.argv[1:] or AB)]
