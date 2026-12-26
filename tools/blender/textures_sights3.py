"""More landmark surfaces from real photos (CC0): the Abbey, St Paul's, the Palace, St Pancras, Battersea, the British Museum. python textures_sights3.py [name ...]"""
import textures_sights2 as t2
from textures_sights2 import *
GREY = (178, 170, 156); PORT = (196, 188, 170)
def tone(a, rgb, con=1., sat=1., p=66):                     # like t2.tone but set by the lighter stone, and bright spots are held back so they never burn out
    g = a.mean(2, keepdims=True); b = np.maximum(0, g + (a - g) * sat); m = np.maximum([np.percentile(b[..., i], p) for i in range(3)], .04); r = b / m; r = np.maximum(0, 1 + (r - 1) * con); r = np.where(r > 1, 1 + .30 * np.tanh((r - 1) / .45), r); return np.clip(np.array(rgb, np.float32) / 255 * r, 0, 1)
def lit(a, al, k, seed, rgb=(1, .74, .42), lo=.42, hi=.34): h, w = a.shape[:2]; a[k] = np.array(rgb) * (lo + hi * noise(h, w, 24, seed, 3))[k][:, None]; al[k] = 0
def abbey():                                               # 1024 x 1024: west front, both kinds of tower top; and lit_abbeyb, two bays of the nave side
    f = flat('abbey', [(505, 1225), (1655, 1468), (1728, 2600), (352, 2600)], 640, 680); f[355:680, 203:225] = f[355:680, 181:203][:, ::-1]; f[612:672, 84:164] = f[572:602, 4:84].repeat(2, 0); f[650:, :] = f[620:650, :]
    f[600:, 236:276] = f[470:550, 236:276]; f[470:, 452:] = f[470:, :188][:, ::-1]; f[600:, 392:436] = f[470:550, 392:436]; f[:, :8] = f[:, 8:16]; f[:, -8:] = f[:, -16:-8]; g0 = f.mean(2)
    f = soot(deep(tone(even(f, .45), GREY, 1.05, .8), .3, .4), 21, .16); al = np.ones(f.shape[:2], np.float32); k = np.zeros_like(g0, bool)
    for x0, y0, x1, y1 in ((238, 70, 372, 400), (86, 72, 146, 176), (470, 72, 528, 176)): k[y0:y1, x0:x1] = g0[y0:y1, x0:x1] < .20
    lit(f, al, k, 3, (1, .70, .40), .30, .34); d = np.zeros_like(k); d[568:680, 282:384] = g0[568:680, 282:384] < .14; f[d] = (.05, .04, .04)
    W = np.zeros((1024, 1024, 3), np.float32) + np.array(GREY) / 255; A = np.ones((1024, 1024), np.float32); W[:680, :640] = f; A[:680, :640] = al
    for i, c in enumerate(([(622, 440), (1003, 535), (968, 1262), (548, 1192)], [(1246, 625), (1582, 700), (1605, 1400), (1232, 1335)])):
        t = tone(even(flat('abbey', c, 192, 512), .4), GREY, 1.0, .8 if i else 1.); 
        for q in (0, 1): e = t[:, :5] if q == 0 else t[:, -5:]; e[e.mean(2) > .82] = np.array(GREY) / 255
        W[:512, 640 + i * 192:832 + i * 192] = t
    st = f[480:560, 4:80]; W[680:, :256] = cv2.resize(np.concatenate([st, st[:, ::-1]], 1), (256, 172)).repeat(2, 0)[:344]                    # plain blocks
    W[512:, 512:] = stone(512, 512, GREY, 23); W[680:1024, 256:512] = cv2.resize(f[10:250, 6:82], (256, 344)); save('lit_abbey', soot(W, 22, .10), A)
    b = cv2.resize(f[20:660, 80:204], (128, 512), interpolation=cv2.INTER_AREA); ab = cv2.resize(al[20:660, 80:204], (128, 512)); ab = np.where(ab < .5, 0, 1).astype(np.float32); dk = b.copy(); dk[ab < .5] = np.array((.07, .08, .11)); 
    q = np.zeros((512, 128), bool); g = b.mean(2); q[365:445, 25:60] = g[365:445, 25:60] < .2; b2 = b.copy(); a2 = np.ones_like(ab); lit(b2, a2, q, 9, (1, .72, .42), .4, .3); b2[ab < .5] = (.07, .08, .11)
    save('lit_abbeyb', np.concatenate([b, b2], 1), np.concatenate([ab, a2], 1))
def stpauls():                                             # 1024 x 512: upper storey bay, lower storey bay, dial, pediment carving, plain rustication
    W = np.zeros((512, 1024, 3), np.float32) + np.array(PORT) / 255; A = np.ones((512, 1024), np.float32); mono = lambda a, c=1.: tone(np.repeat(a.mean(2, keepdims=True), 3, 2) * .85 + a * .15, PORT, c, .5)
    Q = lambda *c: [(x / 1.3 + 450, y / 1.3 + 50) for x, y in c]
    u = flat('stpauls', Q((1150, 735), (1402, 755), (1417, 978), (1165, 968)), 256, 256); g = u.mean(2); u = mono(even(u, .3), .95); k = np.zeros_like(g, bool); k[88:215, 88:168] = g[88:215, 88:168] < .34; a = np.ones((256, 256), np.float32); u[k] = u[k] * .35 + np.array((.03, .035, .05)); W[:256, :256] = u; A[:256, :256] = a
    l = flat('stpauls', Q((1236, 1108), (1440, 1108), (1450, 1405), (1240, 1400)), 256, 256); W[:256, 256:512] = mono(even(np.clip(l ** .7, 0, 1), .6), .8)
    d = flat('stpauls', Q((1188, 497), (1326, 503), (1328, 645), (1190, 638)), 192, 192, 3); W[:192, 512:704] = mono(d, .95); p = flat('stpauls', Q((560, 528), (1010, 545), (1010, 658), (560, 634)), 512, 96, 3); W[256:352, :512] = mono(p, 1.0)
    W[192:256, 512:1024] = mono(flat('stpauls', Q((505, 655), (1060, 682), (1055, 722), (505, 696)), 512, 64), 1.); st = np.asarray(Image.open(OUT + 'port_ashlar.png').convert('RGB').resize((256, 256))).astype(np.float32) / 255
    W[256:512, 512:768] = tone(st, PORT, .8, .5); W[352:512, :512] = W[352:512, 512:768][:, np.arange(512) % 256]; al = np.asarray(Image.open(OUT + 'slates.png').convert('RGB').resize((256, 256))).astype(np.float32) / 255; W[256:512, 768:1024] = tone(al, (96, 104, 112), .6, .4); W[:192, 704:1024] = tone(st[:192, :].repeat(2, 1)[:, :320], PORT, .8, .5); save('lit_stp', soot(W, 31, .12), A)
def stone(w, h, rgb, seed=1, k=1.): a = np.asarray(Image.open(OUT + 'port_ashlar.png').convert('RGB').resize((256, 256))).astype(np.float32) / 255; a = np.tile(a, (h // 256 + 1, w // 256 + 1, 1))[:h, :w]; return soot(tone(a, rgb, .8 * k, .4), seed, .16)
def darkwin(a, al, x0, y0, x1, y1, th, on, seed, rgb=(1, .76, .46)):          # window glass: lit or left dark
    r = a[y0:y1, x0:x1]; k = r.mean(2) < th
    if on: q = np.zeros(a.shape[:2], bool); q[y0:y1, x0:x1] = k; lit(a, al, q, seed, rgb, .46, .34)
    else: r[k] = r[k] * .5 + np.array((.03, .04, .06))
def port():                                                # Buckingham Palace's front, four bays (17 m) by 24 m, balustrade to street
    u = flat('palace', [(419, 343), (650, 347), (650, 572), (419, 568)], 512, 390, 3); u = tone(even(u, .3), PORT, 1.15, .6); al = np.ones((512, 512), np.float32); st = stone(512, 122, PORT, 41); jy = np.arange(122) % 24
    st[jy < 2] *= .62; st[jy == 2] *= 1.08; W = np.concatenate([u, st]); base = W.copy(); g = u.mean(2)
    for b in range(4):
        cx = int((456 - 419 + b * 57.4) * 512 / 231) - 8; W[418:492, cx - 26:cx + 30] = cv2.resize(base[300:352, cx - 26:cx + 30], (56, 74)); W[414:419, cx - 32:cx + 36] *= .7
        for f, (y0, y1) in enumerate(((172, 246), (284, 362), (418, 492))): darkwin(W, al, cx - 24, y0, cx + 28, y1, .50, (b, f) in ((0, 1), (2, 0), (3, 2), (1, 2)), b * 5 + f)
    save('lit_port', soot(W, 42, .14), al)
def albert():                                              # the Hall: two bays of wall, the frieze of figures, the drum
    W = np.zeros((512, 512, 3), np.float32); A = np.ones((512, 512), np.float32); w = flat('albert', [(805, 540), (1105, 541), (1105, 1195), (805, 1195)], 256, 512); w = np.clip(even(w, .25) * 1.02, 0, 1); a = np.ones((512, 256), np.float32)
    w[486:, :] = w[468:486, :].repeat(2, 0)[:26]
    for i, cx in enumerate((63, 192)): darkwin(w, a, cx - 20, 92, cx + 20, 176, 2, i == 0, 3 + i) if 0 else None
    g = w.mean(2); sat = w.max(2) - w.min(2)
    for i, cx in enumerate((63, 192)):
        for f, (y0, y1, dx) in enumerate(((100, 178, 17), (276, 348, 17))):
            r = np.zeros_like(g, bool); r[y0:y1, cx - dx:cx + dx] = sat[y0:y1, cx - dx:cx + dx] < .16; 
            if (i + f) % 2 == 0: lit(w, a, r, 7 + i, (1, .76, .46), .5, .3)
            else: w[r] = w[r] * .32
    for x0, x1 in ((0, 38), (232, 256)): w[446:486, x0:x1] = w[446:486, 88:92].mean(1, keepdims=True)
    W[:, :256] = w; A[:, :256] = a; f = np.concatenate([flat('albert', [(700, 384), (900, 366), (900, 432), (700, 452)], 256, 80), flat('albert', [(900, 366), (1100, 366), (1100, 432), (900, 432)], 256, 80)], 1)[:, 0:512]
    W[:120, 256:512] = cv2.resize(f[:, :256], (256, 120)); W[120:240, 256:512] = cv2.resize(f[:, 256:], (256, 120)); W[240:300, 256:512] = flat('albert', [(805, 430), (1105, 430), (1105, 470), (805, 470)], 256, 60); br = flat('albert', [(905, 474), (975, 474), (975, 500), (905, 500)], 128, 106)
    W[300:406, 256:384] = br; W[300:406, 384:512] = br[:, ::-1]; W[406:512, 256:512] = flat('albert', [(805, 328), (1105, 328), (1105, 368), (805, 368)], 256, 106); save('lit_albert', soot(W, 51, .10), A)
def batt():                                                # Battersea: fluted corner tower, the window wall, plain brick
    T_ = flat('battersea', [(1112, 775), (1322, 772), (1322, 1285), (1112, 1285)], 128, 512); T_ = np.concatenate([T_[:, 64:], T_[:, 64:][:, ::-1]], 1); T_ = cv2.resize(T_, (256, 512)); C = flat('battersea', [(1335, 805), (1500, 805), (1500, 1212), (1335, 1212)], 256, 512)
    f = np.concatenate([T_, C], 1); f = tone(even(f, .25), (146, 106, 86), 1.5, .72); al = np.ones((512, 512), np.float32); g = C.mean(2); k = np.zeros((512, 512), bool); k[125:505, 256 + 100:256 + 175] = g[125:505, 100:175] > .62; lit(f, al, k, 5, (1, .82, .55), .5, .4); save('lit_batt', soot(f, 61, .16), al)
def museum():                                              # the British Museum's pediment figures and fluted columns; Corinthian and Ionic heads
    W = np.zeros((512, 512, 3), np.float32) + np.array((184, 176, 160)) / 255; s_ = np.float32([(37, 500), (1770, 655), (990, 385)]); M_ = cv2.getAffineTransform(s_, np.float32([(0, 128), (512, 128), (256, 0)])); p = cv2.warpAffine(cv2.GaussianBlur(im_('museum'), (0, 0), 1.6), M_, (512, 128), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    sk = p[..., 2] > p[..., 0] * 1.12; p[sk] = np.array((.55, .52, .47)); W[:128] = tone(p, (184, 176, 160), 1.3, .5)
    X = lambda px, py: (px * 1.85, (py - 900) * 1.85 + 340); c = flat('museum', [X(300, 1125), X(352, 1125), X(340, 1405), X(284, 1405)], 128, 384); W[128:512, :128] = tone(even(c, .6), (190, 182, 166), 1.1, .5)
    W[128:192, 128:256] = tone(flat('museum', [X(296, 1086), X(362, 1088), X(362, 1126), X(296, 1124)], 128, 64), (190, 182, 166), 1, .5); Y = lambda px, py: ((px - 1000) * 1.47 + 450, (py - 900) * 1.47 + 180); W[192:256, 128:256] = tone(flat('gallery', [Y(1922, 1112), Y(1966, 1112), Y(1964, 1150), Y(1924, 1150)], 128, 64), (190, 184, 170), 1, .5)
    W[256:512, 128:384] = stone(256, 256, (184, 176, 160), 71); W[128:256, 256:512] = tone(flat('museum', [X(120, 985), X(560, 1025), X(560, 1062), X(120, 1025)], 256, 128), (184, 176, 160), 1.1, .5); W[256:384, 384:512] = tone(flat('gallery', [Y(1285, 985), Y(1365, 985), Y(1372, 1035), Y(1280, 1035)], 128, 128), (110, 112, 112), 1.1, .4)
    W[384:512, 384:512] = (.05, .045, .04); d = np.zeros((128, 64, 3), np.float32) + np.array((70, 48, 34)) / 255; d *= (.75 + .5 * noise(128, 64, 9, 5, 3, (3., .6)))[..., None]          # a panelled oak door leaf pair; the other half stays black: deep shade
    for x0 in (4, 35):
        for y0, y1 in ((6, 40), (46, 84), (90, 122)): d[y0:y1, x0:x0 + 25] *= .68; d[y1 - 2:y1, x0:x0 + 25] *= 1.9; d[y0:y1, x0 + 23:x0 + 25] *= 1.6
    d[:, 31:33] *= .3; W[384:512, 384:448] = d; save('sight_cols', W)
def gallery():                                             # the National Gallery's wings, three bays, balustrade to street
    a = flat('gallery', [(1281, 486), (1700, 342), (1700, 900), (1281, 915)], 512, 512); a = tone(even(a, .3), PORT, 1.15, .5); a[430:, 40:512] = np.where(a[430:, 40:512].mean(2, keepdims=True) < .35, np.array(PORT) / 255 * .8, a[430:, 40:512]); a[470:, 430:] = a[470:, 380:410].mean(1, keepdims=True); save('lit_gall', soot(a, 81, .12), np.ones((512, 512), np.float32))
def nhm():                                                 # the Natural History Museum: the entrance with its towers, one bay of the wings, a dormer. 1024 x 768
    N = lambda *c: [(x * 2.64 + 1200, y * 2.64 + 300) for x, y in c]; TC = (186, 156, 118); W = np.zeros((768, 1024, 3), np.float32) + np.array(TC) / 255; A = np.ones((768, 1024), np.float32)
    f = flat('nhm', N((72, 165), (489, 160), (541, 604), (24, 604)), 640, 768); g = f.mean(2); sky = (f[..., 2] > .62) & (f[..., 2] > f[..., 0] * .97); f = tone(even(f, .3), TC, 1.15, .95); f[sky] = np.array((40, 42, 52)) / 255
    a = np.ones((768, 640), np.float32); k = np.zeros((768, 640), bool); k[610:760, 285:362] = g[610:760, 285:362] < .16; f[720:768, :] = np.where((f[720:768].max(2) - f[720:768].min(2) > .35)[..., None], np.array(TC) / 255 * .5, f[720:768]); lit(f, a, k, 3, (1, .70, .36), .45, .3); f[690:, 180:275] = f[600:678, 180:275]; f[690:, 375:455] = f[600:678, 375:455]; f[690:, :180] = f[640:690, :180].repeat(2, 0)[:78] * .95; f[690:, 455:] = f[640:690, 455:].repeat(2, 0)[:78] * .95; dd = f[700:768, 276:374]; dd[:] = np.array((62, 42, 30)) / 255; dd[:, ::16] *= .5; dd[:, 48:51] *= .3; a[690:, :] = 1; a[700:712, 280:370] = 0; f[700:712, 280:370] = (.62, .42, .22); W[:, :640] = f; A[:, :640] = a
    b = flat('nhm', N((717, 406), (803, 406), (897, 584), (795, 584)), 256, 384); g = b.mean(2); b = tone(even(b, .3), TC, 1.15, .95); W[:384, 640:896] = b; a = np.ones((384, 256), np.float32); q = W[:384, 640:896]; k = np.zeros((384, 256), bool); k[70:190] = g[70:190] < .17; lit(q, a, k, 8, (1, .74, .42), .40, .3); A[:384, 640:896] = a
    W[384:576, 640:832] = tone(flat('nhm', N((662, 345), (712, 345), (722, 405), (672, 405)), 192, 192), TC, 1.1, .9); s_ = flat('nhm', N((205, 372), (355, 372), (355, 380), (205, 380)), 384, 64); W[576:640, 640:1024] = tone(s_, TC, 1., .9)
    p = tone(flat('nhm', N((130, 440), (160, 440), (160, 500), (130, 500)), 128, 256), TC, 1.1, .9); W[:384, 896:1024] = np.concatenate([p, p[:128]], 0); W[384:576, 832:1024] = np.asarray(Image.open(OUT + 'slates.png').convert('RGB').resize((192, 192))).astype(np.float32) / 255; W[640:768, 640:1024] = np.tile(p[:128], (1, 3, 1)); save('lit_nhm', soot(W, 91, .12), A)
def kings():                                               # King's Cross: the clock turret's face, its stock brick, the bracketed eaves. 512 x 512
    W = np.zeros((512, 512, 3), np.float32); A = np.ones((512, 512), np.float32); f = flat('kings', [(778, 1330), (1425, 1345), (1430, 1915), (778, 1915)], 256, 256, 3); g = f.mean(2); a = np.ones((256, 256), np.float32); yy, xx = np.mgrid[:256, :256]; r = np.hypot(xx - 131, (yy - 127) * 1.0); k = (r < 84) & (g > .5); f = np.clip(f * 1.12, 0, 1); f[k] = np.clip(f[k] * (1.02, 1.0, .92), 0, 1); a[k] = 0
    W[:256, :256] = f; A[:256, :256] = a; br = flat('kings', [(790, 1245), (1010, 1255), (1010, 1330), (790, 1322)], 256, 96, 2); br = cv2.resize(br, (256, 256)) if 0 else np.concatenate([br, br[::-1], br[:64]], 0); br = tone(cv2.resize(np.asarray(Image.open(OUT + 'stock.png').convert('RGB')), (256, 256)).astype(np.float32) / 255, (158, 132, 94), 1.15, .7); W[:256, 256:] = br; W[256:, :256] = np.concatenate([br[:, ::-1]], 0); W[256:352, 256:] = flat('kings', [(790, 1010), (1500, 1075), (1500, 1190), (790, 1165)], 256, 96)
    W[352:, 256:] = tone(br[:160], (74, 72, 74), .7, .2); save('lit_kings', soot(W, 95, .14), A)
WINX = ()          # middles of the hotel's small windows that are lit: none, they read better dark
def panc():                                                # St Pancras: clock stage and shaft of the tower, two bays of the hotel, roof, brick. 768 x 1024
    W = np.zeros((1024, 768, 3), np.float32); A = np.ones((1024, 768), np.float32); c = flat('pancras_tower', [(690, 1700), (1255, 1700), (1262, 2085), (680, 2085)], 384, 262, 3); g = c.mean(2); a = np.ones((262, 384), np.float32); yy, xx = np.mgrid[:262, :384]; k = (np.hypot((xx - 187) / 74, (yy - 108) / 78) < 1) & (g > .55); a[k] = 0; W[:262, :384] = c * 1.1; A[:262, :384] = a
    l = flat('pancras_tower', [(712, 2130), (1238, 2130), (1250, 2900), (700, 2900)], 384, 560); l[250:, :100] = l[250:, 284:384][:, ::-1]; g = l.mean(2); a = np.ones((560, 384), np.float32); k = np.zeros((560, 384), bool); k[230:520, 110:280] = (l[230:520, 110:280, 2] > l[230:520, 110:280, 0] * 1.25); lit(l, a, k, 4, (1, .74, .42), .45, .3); W[262:822, :384] = l * 1.1; A[262:822, :384] = a
    h = flat('pancras_wing', [(895, 1005), (1075, 1022), (1075, 1550), (895, 1530)], 384, 700); h = tone(even(h, .5), (134, 80, 62), 1.25, .55); g = h.mean(2); a = np.ones((700, 384), np.float32); k = np.zeros((700, 384), bool); yy, xx = np.mgrid[:700, :384]; [k.__setitem__((slice(None), slice(None)), k | ((abs(xx - cx) < 13) & (yy > 176) & (yy < 252) & (np.hypot(xx - cx, np.minimum(yy - 189, 0)) < 13))) for cx in WINX]; lit(h, a, k, 6, (1, .74, .42), .45, .3); W[:700, 384:] = h; A[:700, 384:] = a
    W[822:1024, :192] = cv2.resize(flat('pancras_tower', [(900, 1080), (1010, 1080), (1030, 1380), (880, 1380)], 192, 202), (192, 202)); W[822:1024, 192:384] = tone(flat('pancras_tower', [(760, 2160), (860, 2160), (860, 2260), (760, 2260)], 192, 202), (138, 74, 54), 1.1, .8); W[700:828, 384:768] = tone(flat('pancras_tower', [(690, 2030), (1260, 2030), (1260, 2130), (690, 2130)], 384, 128), (168, 120, 84), 1, .9)
    W[828:1024, 384:576] = flat('pancras_roof', [(1395, 330), (1440, 280), (1440, 440), (1395, 480)], 192, 196) if 0 else W[822:1018, 192:384]; W[828:1024, 576:768] = flat('pancras_tower', [(728, 1330), (746, 1330), (762, 1490), (708, 1490)], 192, 196); save('lit_panc', soot(W, 97, .12), A)
ALL = dict(abbey=abbey, stpauls=stpauls, port=port, albert=albert, batt=batt, museum=museum, gallery=gallery, nhm=nhm, kings=kings, panc=panc)
if __name__ == '__main__': [ALL[n]() for n in (sys.argv[1:] or ALL)]
