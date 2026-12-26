"""One face per person, shared by the model (cast.py) and the paint (castlib.py), so the two cannot drift apart. Numbers in mm unless said.
surface(t, z, F): where the skin is at angle t (degrees, 0 = front) and height z (metres), for numbers or arrays. fine=True adds what is too small to model: lids, nostrils, lip edges, folds."""
import numpy as np
EY, MO, NO = 120., 51., 76.                                    # heights above 1.53 m: eyes, mouth, under the nose
FRONT, WIDE = 95., .86                                         # the front +-95 degrees take 86 % of the head's strip
SKULL = np.array([(1.530, .016, -.030, .022), (1.538, .031, -.058, .044), (1.550, .043, -.0745, .060), (1.566, .0515, -.0775, .070), (1.580, .0565, -.079, .078), (1.600, .0625, -.081, .088), (1.625, .0675, -.082, .097), (1.650, .0705, -.083, .104), (1.670, .0720, -.087, .107), (1.692, .0728, -.0865, .108), (1.715, .0718, -.081, .106), (1.740, .0660, -.066, .097), (1.760, .0535, -.045, .080), (1.773, .0350, -.020, .057), (1.781, .0130, .008, .030)])
MAN = dict(jaw=1.0, nose=1.0, brow=1.0, lips=1.0, chin=1.0, one=1.0, gon=1.0, cheek=1.0, eyes=1.0, eyesz=1.0, nosew=1.0, mouthw=1.0, hook=0., smile=0., wide=1.0, beard=0., age=0., browz=0., tilt=0., line=.70, freck=0., glasses=0, hoops=0, tash=0.)
WOMAN = MAN | dict(jaw=.92, nose=.78, brow=.30, lips=1.25, chin=.75, gon=.25, cheek=.8, eyesz=1.10, nosew=.90, browz=1.5, tilt=.6, wide=.98)
_w = lambda **k: WOMAN | k
_m = lambda **k: MAN | k
FACE = dict(
    bomber=_m(line=.71, brow=1.25, nosew=1.05, gon=1.1), puffer=_m(line=.74, nose=1.0, nosew=1.28, lips=1.45, cheek=.7, wide=1.03, smile=.5), parka=_m(line=.70, nose=1.18, chin=1.25, beard=.75, eyes=.97, cheek=1.2), tracky=_m(line=.76, lips=1.25, nosew=1.15, jaw=.97, tash=.5),
    denim=_m(line=.68, beard=1., nose=1.12, hook=.8, brow=1.2), check=_m(line=.70, jaw=.98, nose=1.05, nosew=.92, freck=1., brow=.8, eyes=1.03, gon=.8), leather=_m(line=.69, brow=1.35, nose=1.22, hook=.9, age=.45, cheek=1.35), doorman=_m(line=.76, jaw=1.05, chin=1.3, nosew=1.25, gon=1.6, beard=.6, wide=1.04, brow=1.3, lips=1.2),
    hoodie=_m(line=.74, nosew=1.22, lips=1.35, cheek=1.2), polo=_m(line=.70, nose=.95, eyes=1.03, brow=.8, smile=.6, wide=1.02), wrap=_w(line=.71, cheek=1.1, lips=1.35), skirt=_w(line=.72, freck=.8, nose=.82, eyes=1.03, smile=.4),
    velour=_w(line=.70, lips=1.5, nosew=1.08, hoops=1, jaw=.95), mac=_w(line=.72, nose=.92, cheek=1.25, eyes=.98, jaw=.90), rider_a=_m(nosew=1.15, lips=.35), rider_b=_m(brow=1.2, lips=.35),
    navy=_m(line=.75, nosew=1.12, brow=1.15, tash=.7, gon=1.2), silver=_w(line=.71, tilt=1.2, lips=1.4), river=_m(line=.72, nose=1.05, nosew=1.25, beard=.8, lips=1.3), halter=_w(line=.72, smile=.6, jaw=.94, eyes=1.02), jacket=_m(line=.75, nosew=1.2, lips=1.3, glasses=1, jaw=.97),
    trackie=_m(line=.76, nosew=1.25, lips=1.4, wide=1.03, smile=.3), washed=_m(line=.75, nosew=1.15, lips=1.35, cheek=1.3, jaw=.96, beard=.45), boots=_w(line=.71, nose=.85, eyes=1.03, cheek=1.2, jaw=.89),
    suit_a=_m(line=.75, nosew=1.2, lips=1.3, smile=.8, wide=1.03, tash=.6), suit_b=_m(line=.69, glasses=1, nose=1.1, jaw=.96, gon=.8, smile=.3), suit_c=_m(line=.73, age=1., jaw=1.04, nose=1.18, nosew=1.1, hook=.5, wide=1.04, cheek=1.2), suit_d=_w(line=.72, nosew=1.1, lips=1.4, smile=.4))
smooth = lambda v, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((v - a) / (b - a), 0, 1))
def seg(X, Z, a, b):
    """distance to a line, on both sides of the face"""
    ax, az = a; bx, bz = b; vx, vz = bx - ax, bz - az; h = np.clip(((np.abs(X) - ax) * vx + (Z - az) * vz) / (vx * vx + vz * vz), 0, 1); return np.hypot(np.abs(X) - ax - vx * h, Z - az - vz * h)
def beardmask(X, Z, T, F):
    """1 where a beard grows: jaw, chin, upper lip, up to the ears"""
    aX, aT = np.abs(X), np.abs(T); top = np.interp(aX, (0, 14, 26, 40, 56, 71), (NO - 9, NO - 9, MO + 6, MO + 7, MO + 26, MO + 62)); m = smooth(top - Z, -7, 10) * smooth(104 - aT, 0, 24) * smooth(Z, 0, 6); lip = np.exp(-(((aX / (23 * F['mouthw'])) ** 4) + ((Z - MO) / 9.) ** 4)); return m * (1 - .97 * lip)
def relief(X, Z, T, F, fine=False):
    """how far the skin stands forward of the bare egg"""
    aX = np.abs(X); G = lambda cx, cz, sx, sz: np.exp(-(((aX - cx) / sx) ** 2 + ((Z - cz) / sz) ** 2)); nw, mw = F['nosew'], F['mouthw']; xe = 31 * F['eyes']; Zm = Z - F['smile'] * 3.0 * (np.minimum(aX, 30) / 24.) ** 2
    ridge = np.where(Z > 78, np.clip((126 - Z) / 46, 0, 1), np.clip((Z - 71) / 7, 0, 1))
    d = F['nose'] * (21.5 * ridge * np.exp(-(X / (nw * (5.6 + 5.0 * ridge))) ** 2) + 8.5 * G(13.5 * nw, 79, 6.0, 7) + 1.8 * F['hook'] * G(0, 104, 5, 9))
    d = d + F['brow'] * (5.6 * G(24, 139, 18, 6.5) + 2.0 * G(0, 137, 12, 8)) - 7.5 * G(28, 122, 13, 9) - 4.0 * G(14, 122, 6, 9) + 3.6 * G(xe, 118.5, 10, 6.5)          # brow, socket, inner corner, eyeball
    d = d + 5.2 * F['cheek'] * G(45, 97, 14, 11) - 3.6 * F['cheek'] * G(49, 62, 13, 17) + 1.5 * F['smile'] * G(33, 82, 11, 10)
    d = d + F['lips'] * (4.8 * np.exp(-((aX / (17 * mw)) ** 2 + ((Zm - 56) / 4.2) ** 2)) + 5.4 * np.exp(-((aX / (15 * mw)) ** 2 + ((Zm - 43.8) / 5) ** 2))) - 2.6 * np.exp(-((aX / (22 * mw)) ** 6 + ((Zm - 50.6) / 2.2) ** 2)) - 3.0 * G(0, 34, 17, 5) + F['chin'] * 6.5 * G(0, 20, 15, 9)
    if F['beard']: d = d + 4.2 * F['beard'] * beardmask(X, Z, T, F)
    if fine:
        d = d - 1.1 * np.exp(-((Z - (EY + 8.6 - .018 * (aX - xe) ** 2)) / 1.5) ** 2) * (np.abs(aX - xe) < 17) + .5 * np.exp(-((Z - (EY + 5.4 - .02 * (aX - xe) ** 2)) / 1.8) ** 2) * (np.abs(aX - xe) < 17)          # crease of the lid, edge of the lid
        d = d - (.7 + 1.0 * F['age']) * np.exp(-((Z - (EY - 10 + .012 * (aX - xe + 3) ** 2)) / 2.0) ** 2) * G(xe - 3, EY - 10, 14, 8)                                                                                   # under the eye
        d = d - (.7 + 1.1 * F['age'] + .9 * F['smile']) * np.exp(-(seg(X, Z, (17.5 * nw, 82), (29 * mw, 50)) / 2.4) ** 2)                                                                                                  # nose to mouth
        d = d - 3.4 * G(8.2 * nw, 73.2, 3.6, 2.1) - 1.7 * np.exp(-(seg(X, Z, (15.5 * nw, 86), (18.5 * nw, 77)) / 1.7) ** 2) - 1.0 * G(0, 65, 2.4, 6) + .6 * G(4.6, 65, 1.8, 6) + .7 * np.exp(-((Zm - (60.2 - .012 * aX ** 2)) / 1.0) ** 2) * (aX < 20)
        d = d - 1.2 * G(27.5 * mw, MO + 1 + 3 * F['smile'], 3, 4) + F['age'] * (-.55 * (np.sin(Z / 2.0) > .55) * G(0, 156, 34, 11) - .8 * np.exp(-(seg(X, Z, (45, 122), (54, 126)) / 1.4) ** 2) - .8 * np.exp(-(seg(X, Z, (45, 117), (54, 113)) / 1.4) ** 2) - .8 * G(5, 138, 1.3, 6))
        d = d + .9 * F['chin'] * (np.exp(-((aX - 6) / 6.) ** 2) - np.exp(-(aX / 2.4) ** 2)) * np.exp(-((Z - 20) / 7.) ** 2) * (F['jaw'] >= .96)
    return d
def surface(t, z, F, out=0., face=True, fine=False):
    t, z = np.broadcast_arrays(np.asarray(t, float), np.asarray(z, float)); rx, yf, yb = (np.interp(z, SKULL[:, 0], SKULL[:, i]) for i in (1, 2, 3)); a = np.radians(t); sn, cs = np.sin(a), np.cos(a); yc = .014
    jaw = np.clip((1.625 - z) / .07, 0, 1); rx = rx * (1 - jaw * (1 - F['jaw'])) * F['wide']; k = 1 + .07 * (2 * sn * cs) ** 2; x = rx * sn * k; y = yc - np.where(cs > 0, cs * (yc - yf) * k, cs * (yb - yc)); Z = (z - 1.53) * 1000
    g = .0046 * F['gon'] * np.exp(-((np.abs(t) - 70) / 21) ** 2 - ((Z - 42) / 15) ** 2) - .0022 * np.exp(-((np.abs(t) - 44) / 15) ** 2 - ((Z - 34) / 14) ** 2); x = x + sn * g; y = y - cs * g        # the corner of the jaw, and the flat between it and the chin
    if face: y = y - relief(x * 1000, Z, t, F, fine) * smooth(cs, .02, .30) / 1000
    return x + sn * out, y - cs * out, z + 0.
def hairz(t, line):
    """height of the hairline: forehead, temple, in front of the ear, nape"""
    f = 1.722 + (line - .70) * .14; return np.interp(np.abs(t), (0, 31, 42, 56, 74, 94, 116, 138, 180), (f, f - .001, f - .008, 1.690, 1.648, 1.652, 1.612, 1.578, 1.564))
def topline(t, line):
    """where the longer hair on top of a fade starts; below it the hair is only paint"""
    f = 1.722 + (line - .70) * .14; return np.interp(np.abs(t), (0, 31, 44, 58, 80, 110, 140, 180), (f, f - .001, f - .003, 1.713, 1.708, 1.706, 1.698, 1.692))
_r = np.random.default_rng(7).normal(size=64)
def jag(t, seed=0): i = np.asarray(np.round((np.asarray(t, float) + 180) / 5.5), int); return _r[(i * 7 + seed * 13) % 64]
