"""New face and hand painter for the cast. Same sheet layout as peoplelib.py, but the face gets two thirds of the head's strip, so it is drawn at about a pixel per millimetre."""
import peoplelib, os, hashlib; from peoplelib import *
_folds = peoplelib.folds
def folds(*a, **k):                           # the creases in the clothes are slow to draw and rarely change: keep them
    d = HERE + '/cache/'; os.makedirs(d, exist_ok=True); f = d + 'fold_' + hashlib.md5(repr((a, sorted(k.items()))).encode()).hexdigest()[:16] + '.npy'
    if os.path.exists(f): return np.load(f)
    q = _folds(*a, **k); np.save(f + str(os.getpid()) + '.npy', q); 
    try: os.replace(f + str(os.getpid()) + '.npy', f)
    except OSError: os.remove(f + str(os.getpid()) + '.npy')      # another worker got there first
    return q
peoplelib.folds = folds
ONLY = [n for n in os.environ.get('ONLY', '').split(',') if n]; PART = [int(v) for v in os.environ.get('PART', '0/1').split('/')]; COUNT = [0]
SK.update(brown=(134, 88, 60), dark=(100, 66, 48), olive=(170, 122, 88))
from faces import *
import faces
Z0, ZH = 1.53, .26                            # the strip runs from the chin's underside to the crown
def g(t): t = abs(t); return WIDE * t / FRONT if t < FRONT else WIDE + (1 - WIDE) * (t - FRONT) / (180 - FRONT)
def ginv(u): u = np.abs(u); return np.where(u < WIDE, u / WIDE * FRONT, FRONT + (u - WIDE) / (1 - WIDE) * (180 - FRONT))
def light(T, Zm, F, hair_=0):
    """soft light from above and in front, worked out from the sculpted face itself, plus the shade that gathers in hollows. 1 = no change. Same left and right, because people turn round"""
    def nrm(fine, face):
        e = .35; f = lambda dt, dz: np.stack(surface(T + dt, Z0 + (Zm + dz) / 1000, F, face=face, fine=fine), -1) * 1000
        a, b = f(e, 0) - f(-e, 0), f(0, .5) - f(0, -.5); n = np.cross(a, b); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)
    r = np.radians(np.clip(T, -100, 100)); L = np.stack([np.sin(r) * .62, -np.cos(r) * .62, np.full_like(r, .78)], -1)
    n, b = nrm(True, True), nrm(False, False); sd = np.abs(np.sin(r)); k = 1 + .62 * ((n * L).sum(-1) - (b * L).sum(-1) * .85 - .10); k = k - .16 * np.clip(np.abs(n[..., 0]) - sd, 0, 1)                 # side planes of the nose, eye sockets
    d = relief(71 * np.sin(np.radians(np.clip(T, -90, 90))), Zm, T, F, True).astype(np.float32); w = lambda s: cv2.GaussianBlur(d, (0, 0), s * T.shape[0] / 260.); return np.clip(k + np.clip((d - w(9)) * .020, -.16, .09) + np.clip((d - w(2.6)) * .075, -.22, .08), .25, 1.45).astype(np.float32)
def strands(w, h, rgb, seed, wob=5., k=1.):
    """hair that hangs down the picture: fine strands gathered in clumps, lit on their ridges"""
    rg = np.random.default_rng(seed); y, x = np.mgrid[:h, :w].astype(np.float32); x = x + wob * np.sin(y / h * 5 + rg.uniform(0, 6)) * np.sin(x / w * 25.1); L = np.zeros((h, w), np.float32)
    for cell, a in ((3, .42), (7, .40), (17, .18)):
        m = int(w / cell) + 1; v = rg.random((5, m)).astype(np.float32); q = cv2.resize(v, (w, h), interpolation=cv2.INTER_CUBIC); L += a * cv2.remap(q, np.mod(x, w).astype(np.float32), y, cv2.INTER_LINEAR)
    L = np.clip((L - .5) * 2.1 * k + .5, 0, 1); c = np.maximum(np.array(rgb, np.float32), (27, 23, 22)) / 255; lit = np.clip(c * (1.75 - .75 * c.max()) + .035, 0, 1); return (c * .66 * (1 - L[..., None]) + lit * L[..., None]).astype(np.float32)
BR = dict(black=(26, 20, 18), brown=(50, 34, 24), ginger=(118, 62, 32), blonde=(116, 86, 52), grey=(84, 80, 76))
def head(sk, hair, seed, fem=False, stub=0., hairline=None, fade=0., lips=None, brow=None, age=0., liner=0., eye=None, mask=None, who=None, **k_):
    F = FACE.get(who, WOMAN if fem else MAN); n = 1024; c = np.array(SK[sk], np.float32); rg = np.random.default_rng(seed); y, x = np.mgrid[:n, :n].astype(np.float32); u = (x + .5) / n * 2 - 1; T = ginv(u) * np.sign(u); aT = np.abs(T)
    X = 71 * np.sin(np.radians(np.clip(T, -90, 90))); X = np.where(aT > 90, np.sign(T) * (71 + (aT - 90) * 1.2), X); aX = np.abs(X); Z = (1 - (y + .5) / n) * ZH * 1000
    G = lambda cx, cz, sx, sz: np.exp(-(((X - cx) / sx) ** 2 + ((Z - cz) / sz) ** 2)); G2 = lambda cx, cz, sx, sz: G(cx, cz, sx, sz) + G(-cx, cz, sx, sz); up = lambda a: cv2.resize(a.astype(np.float32), (n, n), interpolation=cv2.INTER_LINEAR); lite = sk in ('pale', 'tan', 'olive'); mw, nw = F['mouthw'], F['nosew']; xe = 31 * F['eyes']
    # skin: never one flat colour. Warm where the blood is near, yellower on the forehead, uneven all over
    q = np.broadcast_to(c / 255 * np.array((1.05, 1.0, .95)), (n, n, 3)).astype(np.float32).copy(); tone = lambda m, col, a: q * (1 + (np.array(col, np.float32) - 1) * np.clip(m * a, 0, 1)[..., None])
    q = tone(G2(42, 88, 25, 19) + .9 * G(0, NO + 6, 16, 11) + .6 * G(0, 20, 18, 11), (1.08, .90, .87), (.75 if sk == 'pale' else .6) if lite else .4); q = tone(G(0, 162, 52, 22), (1.04, 1.01, .92), .8); q = tone(G2(xe, EY - 8, 15, 7) + G2(15, EY, 6, 9), (.86, .80, .84), .55 if lite else .4)
    m = noise(n, n, 210, seed + 1, 3) - .5; m2_ = noise(n, n, 46, seed + 2, 3) - .5; q = q * (1 + .20 * m + .13 * m2_)[..., None] * (1 + np.stack([m2_ * .10, m * .02, -m2_ * .10], -1)); q = q * (1 + (up(rg.random((256, 256))) - .5) * .10)[..., None]
    if F['freck']: f = up((rg.random((300, 300)) > .955)) * np.clip(G2(28, 96, 26, 15) + G(0, 98, 24, 12) + .4 * G(0, 160, 45, 20), 0, 1); q = q * (1 - f[..., None] * np.array((.22, .36, .44)) * F['freck'])
    hc = np.array(HA[hair], np.float32) / 255; bc = np.array(BR[hair], np.float32) / 255
    # beard: a shadow where he shaves, stubble, or a full one with its own strands
    if not fem:
        bm = beardmask(X, Z, T, F); q = q * (1 - bm[..., None] * np.array((.17, .12, .08), np.float32) * (.3 + min(1, stub * 1.4))); grain = up(rg.random((256, 256))); lo = noise(n, n, 60, seed + 4, 3)
        a = bm * np.clip(stub * (.35 + .8 * grain) * (.5 + 1.0 * lo), 0, .8); q = over(q, np.broadcast_to(bc, q.shape), a)
        if F['tash'] or F['beard']: q = over(q, np.broadcast_to(bc, q.shape), np.clip(G(0, MO + 15, 19 * mw, 4.6) * smooth(NO - 3 - Z, 0, 3) * max(F['tash'], .8 * F['beard']) * (.75 + .5 * grain) * (1 - .5 * G(0, MO + 15, 2.2, 9)), 0, .92))
        if F['beard']: g4 = up(cv2.GaussianBlur(rg.random((256, 256)).astype(np.float32), (0, 0), sigmaX=.6, sigmaY=1.3)); st = bc * (.75 + 1.5 * np.clip((g4 - .5) * 2.2 + .35 * (lo - .5) + .2, -.3, 1))[..., None]; q = over(q, st, np.clip(bm * (.55 + .45 * F['beard']) * smooth(bm + (grain - .5) * .7 + (lo - .5) * .5, .25, .95), 0, .92))
    k = cv2.resize(light(T[::2, ::2], Z[::2, ::2], F), (n, n), interpolation=cv2.INTER_LINEAR); q = q * k[..., None]; q = np.clip(q, 0, 1); q = q * (1 + .06 * (1 - k[..., None]) * np.array((1, -.4, -1)))                                                        # shade on skin is warm, not grey
    # eyes: narrow, set under the lid, whites that are not white
    s_ = F['eyesz']; ex = aX - xe; op = ex / (13.2 * s_); tl = F['tilt'] * op * 1.1; ez = Z - EY - .2; hi = s_ * 4.6 * (1 - np.clip(np.abs(op + .10), 0, 1) ** 2.3) - 1.2 + tl; lo_ = -s_ * 4.4 * (1 - np.clip(np.abs(op - .08), 0, 1) ** 2.6) - .6 + tl; ins = np.abs(op) < 1; dU, dL = hi - ez, ez - lo_
    e = np.where(ins, smooth(np.minimum(dU, dL), -.5, .7), 0); white = np.array((168, 152, 140) if lite else (150, 132, 120), np.float32) / 255 * (1 - .52 * np.exp(-np.clip(dU, 0, 9) / 1.9) - .30 * np.abs(op) ** 2)[..., None]; q = over(q, white.astype(np.float32), e)
    er = np.hypot(aX - xe - .2, ez + .1); ic = np.array(eye or {'blonde': (84, 100, 108), 'ginger': (84, 96, 78), 'grey': (86, 96, 100)}.get(hair, (66, 42, 28) if sk in ('tan', 'olive', 'pale') else (44, 28, 20)), np.float32) / 255; ir = e * smooth(5.9 - er, 0, 1.0); q = over(q, np.broadcast_to(ic, q.shape) * (.55 + .6 * smooth(-ez, -2, 4))[..., None], ir); q = over(q, np.full_like(q, .035), e * np.maximum(smooth(2.7 - er, 0, .8), .75 * smooth(er, 4.7, 5.6) * smooth(6.1 - er, 0, .6))); gl = e * smooth(1.25 - np.hypot(X - np.sign(X) * xe + 1.6, ez - 1.6), 0, .8); q = over(q, np.full_like(q, .52), gl)
    lash = np.where(np.abs(op) < 1.10, np.exp(-((ez - hi - .35) / ((1.5 if fem else 1.0) * (1 + .35 * fem * np.clip(op, 0, 1)))) ** 2), 0) * smooth(1.10 - np.abs(op), 0, .25); q = over(q, np.broadcast_to(np.array((.075, .05, .045)), q.shape), np.clip(lash * (.95 if fem else .78), 0, 1)); q = q * (1 - .34 * np.where(ins, np.exp(-((ez - lo_ + .4) / .9) ** 2), 0) * smooth(op, -.9, .1))[..., None]; q = tone(np.exp(-(((ex + 13.4 * s_) / 1.8) ** 2 + ((ez + 1.4) / 1.6) ** 2)), (1.0, .66, .62), .8)
    if fem: q = tone(np.where(np.abs(op) < 1.2, smooth(ez - hi, 0, 1.5) * smooth(8 - (ez - hi), 0, 6), 0), (.72, .62, .64), .75)
    # brows: a soft shadow, then hairs laid outwards
    BZ = EY + 14.5 + F['browz']; bz = lambda a: BZ + np.interp(a, (0, .30, .68, 1), (0, 3.0, 4.6 + F['browz'] * .5, 0.)); X0, X1 = 13.5 + 2 * fem, 47; PX = lambda mm: n * (.5 + .5 * math.copysign(g(math.degrees(math.asin(min(1, abs(mm) / 71)))), mm)); PY = lambda mm: n * (1 - mm / 1000 / ZH); im = np.zeros((n, n), np.float32); th = 1.7 if fem else 2.8 * (.8 + .25 * F['brow'])
    for s in (-1, 1):
        for a in np.linspace(0, 1, 60 if fem else 92):
            w = th * np.interp(a, (0, .12, .6, 1), (.8, 1.05, .85, .25)); o = rg.uniform(-w, w); ln = rg.uniform(3.5, 6.5) * (1 - .3 * a); sl = 1.0 - 1.35 * a + rg.uniform(-.2, .2); xa = X0 + (X1 - X0) * a; za = float(bz(a)) + o; cv2.line(im, (int(PX(s * xa) * 8), int(PY(za) * 8)), (int(PX(s * (xa + ln * .8)) * 8), int(PY(za + sl * ln * .55) * 8)), float(rg.uniform(.45, .95)), 3, cv2.LINE_AA, 3)
    a_ = np.clip((aX - X0) / (X1 - X0), 0, 1); soft = np.exp(-((Z - bz(a_)) / (th * 1.05)) ** 2) * smooth(aX, X0 - 3, X0 + 5) * smooth(X1 + 2 - aX, 0, 9); q = over(q, np.broadcast_to(bc * .9, q.shape), np.clip(.50 * soft + .75 * cv2.GaussianBlur(im, (0, 0), .8), 0, .93))
    # mouth: the lips are skin with more blood in it; the line between them is a shadow, not a stroke
    sm = F['smile'] * 3.0 * (np.minimum(aX, 30) / 24.) ** 2; Zl = Z - sm; W_ = (23.5 + 2 * F['smile']) * mw; t_ = np.clip(aX / W_, 0, 1); f_ = F['lips'] ** .7; tu = MO + 7.2 * f_ * (1 - t_ ** 1.7) - 1.5 * np.exp(-(aX / 3.2) ** 2); tb = MO - 9.0 * f_ * np.sqrt(np.clip(1 - t_ ** 2.2, 0, 1)); lm = smooth(np.minimum(tu - Zl, Zl - tb), -1.0, 1.4) * (aX < W_); lc = np.array(lips, np.float32) / 255 if lips else c / 255 * np.array((.86, .62, .60) if lite else (.80, .62, .60)); a = .68 if lips else .62
    lum = np.clip(q.mean(2, keepdims=True) / (c.mean() / 255), .45, 1.35); q = over(q, np.clip(lc * lum * np.where(Zl > MO, .80, 1.06)[..., None], 0, 1).astype(np.float32), lm * a); ml = np.exp(-((Zl - MO - .5 * np.cos(aX / 4.2)) / (1.0 + .5 * np.exp(-(aX / 9) ** 2))) ** 2) * smooth(W_ + 2.5 - aX, 0, 4); q = q * (1 - .74 * ml)[..., None]; q = q * (1 + .16 * lm * np.exp(-((Zl - MO + 5.2) / 1.7) ** 2) * np.exp(-(aX / 10) ** 2))[..., None]
    for s in (-1, 1): q = q * (1 - .62 * np.exp(-(((X - s * 7.8 * nw) / 3.5) ** 2 + ((Z - NO + 1.6 - .10 * (aX - 7)) / 1.9) ** 2)))[..., None]
    # hair: painted a little past where the modelled hair ends, in uneven strands, so its edge is never a ruled line
    line = 1000 * (hairz(T[0], F['line']) - Z0); jg = cv2.GaussianBlur(rg.normal(size=(1, n)).astype(np.float32), (0, 0), 5)[0]; jg = jg / jg.std(); jf = cv2.GaussianBlur(rg.normal(size=(1, n)).astype(np.float32), (0, 0), 1.6)[0]; jf = jf / jf.std(); edge = line - 3.5 + 1.7 * jg + 1.5 * jf; m = smooth(Z, edge[None] - 1.5, edge[None] + 6)
    if fade:                                                             # clipped short at the sides: skin shows through, more of it lower down
        top = 1000 * (topline(T[0], F['line']) - Z0); dens = .34 + .60 * smooth(Z, 92, 166); gr = up(rg.random((256, 256))); gr = gr + (.5 - gr) * smooth(aT, 88, 100); short = np.clip(dens * (.72 + .5 * gr), 0, 1); lon = smooth(Z, top[None] - 4 + 1.5 * jf[None], top[None] + 3); m = m * (short * (1 - lon) + lon)
    q = over(q, strands(n, n, HA[hair], seed + 6, 8), np.clip(m, 0, 1))
    if mask:                                                             # knitted mask: cloth everywhere but a slot for the eyes
        rgb, pat = mask; k2 = ph('Fabric030', n, n, rgb, 1.2, .3) * (1 - .10 * (np.sin(np.arange(n) * .55)[None, :, None] > .5)); k2 = k2 * (1 - .18 * smooth(np.abs(T), 60, 150))[..., None] * (1 + .16 * G(0, NO + 5, 9, 12) - .20 * G(0, NO - 8, 24, 5) - .14 * G(0, MO, 26, 5))[..., None]
        if pat: k2 = pat(k2, T, Z, n)
        a = ((np.abs(X) / 57) ** 4 + ((Z - EY - 2) / 13.5) ** 4) * (np.abs(T) < 80) + 9. * (np.abs(T) >= 80); k2 = k2 * (1 - .5 * np.exp(-((a - 1.15) / .3) ** 2))[..., None]; q = over(q * .96, k2, smooth(a, .92, 1.05))
    q = cv2.resize(np.clip(q, 0, 1).astype(np.float32), (512, 512), interpolation=cv2.INTER_AREA); return np.clip(q + (q - cv2.GaussianBlur(q, (0, 0), 1.6)) * .35, 0, 1).astype(np.float32)
def ear(sk, seed=0):
    """64 px: the outside of an ear, front edge on the left"""
    y, x = np.mgrid[:64, :64] / 63.; c = np.array(SK[sk], np.float32) / 255 * np.array((1.02, .95, .92)); r = np.hypot((x - .46) / .46, (y - .42) / .44); k = 1 - .42 * np.exp(-((r - .74) / .10) ** 2) * (y < .8) + .12 * np.exp(-((r - .94) / .09) ** 2) - .55 * np.exp(-(((x - .30) / .13) ** 2 + ((y - .50) / .15) ** 2)) - .22 * np.exp(-(((x - .5) / .2) ** 2 + ((y - .28) / .10) ** 2)); q = c * k[..., None] * (1.05 - .15 * y[..., None])
    q[:8, 60:] = .05; return np.clip(q, 0, 1).astype(np.float32)
def hands(sk, seed=0, glove=None):
    """64 px. Rows 0-32: the palm piece, wrist at the top. Rows 33-63: one finger from knuckle to tip. Across: .25 is the back of the hand, .75 the palm, 0 and .5 the sides"""
    c = np.array(SK[sk] if glove is None else glove, np.float32); q = ph('cotton_jersey', 64, 64, tuple(c * .97), .35, .1) if glove is None else ph('fabric_leather_01', 64, 64, glove, 1., .2); y, x = np.mgrid[:64, :64]; u = (x + .5) / 64; G = lambda a, b, sx, sy: np.exp(-((u - a) / sx) ** 2 - ((y - b) / sy) ** 2)
    k = 1 - .10 * np.cos(u * 4 * np.pi) * (y >= 33) - .07 * np.cos(u * 4 * np.pi) * (y < 33)                                     # sides of a finger a little darker, so neighbours part softly
    for b in (43, 52): k -= .05 * G(.25, b, .13, 1.2) + .07 * G(.75, b, .15, 1.2)                                               # joints
    k -= .05 * G(.25, 30, .2, 2)                              # knuckles
    k -= .10 * G(.75, 19, .14, 1.2) + .08 * G(.70, 12, .05, 5)                                                             # lines in the palm
    q = q * k[..., None]
    if glove is None:
        q = q * (1 + (np.array((1.06, .97, .95)) - 1) * (np.clip(G(.75, 24, .2, 22) + .7 * G(.5, 60, .6, 5), 0, 1))[..., None]); lt = np.array(SK[sk]) / 255 * .55 + np.array((.90, .74, .68)) * .45; q = over(q, lt, np.clip(1.5 - 1.5 * (((u - .25) / .085) ** 4 + ((y - 57.5) / 3.4) ** 4), 0, 1) * .6)
    return np.clip(q, 0, 1).astype(np.float32)
peoplelib.head = head; _person = peoplelib.person
def person(name, sk, hair, seed, top, arms, legs, **k):
    COUNT[0] += 1
    if ONLY and name not in ONLY or COUNT[0] % PART[1] != PART[0]: return
    k['who'] = name; k['ears'] = ear(sk, seed); k['locks'] = strands(256, 160, HA[hair], seed + 6, 1.6, .95) * np.linspace(1.12, .82, 160, dtype=np.float32)[:, None, None]
    if k.get('hands') is None: k['hands'] = hands(sk, seed, k.pop('glove', None))
    k.pop('glove', None); return _person(name, sk, hair, seed, top, arms, legs, **k)
