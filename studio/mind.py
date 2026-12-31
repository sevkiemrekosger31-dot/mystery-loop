"""Shared pieces for this channel: smooth outlines, light along an edge, plain people, the gloved hand, the cut-open head.

Use them as raw material. The head with the hollow and the gloved hand belong to a few videos only (see GUIDE.md).
"""
import functools
import math

import numpy as np

from .cut import C, Art, mix

ICE, BLOOD, BONE = '#8fd8ff', '#e0263c', '#ead9c2'


def curve(pts, n=14, close=True):
    """A smooth line through the points."""
    p = np.array(pts, float)
    k = len(p)
    out = []
    for i in range(k if close else k - 1):
        a, b, c, d = (p[(i + j) % k] if close else p[min(max(i + j, 0), k - 1)] for j in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out if close else out + [tuple(p[-1])]


def mix_hex(a, b, k):
    u, v = rgb(a), rgb(b)
    return tuple(mix(m, n, k) for m, n in zip(u, v))


FACE = [(24, -26), (21, -10), (27, -3), (36, -1.5), (42.5, 2), (44, 8), (40.6, 14.2), (41.4, 17.2), (45.2, 20.2), (42.2, 23.6), (46.8, 27.4), (43.8, 32.6), (49, 34.4),
        (55.4, 37.4), (54, 42), (48.4, 50), (42.6, 57.5), (45.2, 63.5), (45.4, 72), (41.5, 84), (31, 95), (13, 101.5), (-9, 102), (-31, 95), (-46, 80), (-51.5, 62), (-49, 45), (-41.5, 30), (-35, 16),
        (-33.5, 0), (-37, -18)]
HOLLOW = [(33.5, 67), (35.5, 76), (31, 86.6), (18, 94.4), (-3, 96.6), (-24, 92), (-39, 79), (-45, 62), (-43, 48), (-35, 39.4), (-14, 36.4), (10, 37), (23, 42), (29.5, 53)]


def bust():
    return curve(FACE, 12, False) + [(-44, -34), (-60, -60), (-60, -170), (60, -170), (40, -60)]


SWEATER = [(29, -31), (40, -40), (66, -47), (100, -56), (128, -74), (140, -110), (146, -175), (-140, -175), (-132, -84), (-112, -58), (-78, -45), (-54, -36), (-41, -24), (-20, -30), (6, -34)]


def rim(p, pts, colour, wide=24, k=1.):
    """Light along an edge, soft towards the inside. Use inside a clip."""
    for w in np.linspace(wide, 3, 14):
        p.line(pts, colour, w, .058 * k)
    p.line(pts, colour, 1.9, .95 * k)


@functools.lru_cache(None)
def head():
    def paint(p):
        b, w = bust(), curve(SWEATER, 10)
        p.poly(b, p.shade(-60, 60, 60, 10, [(0, '#2a2140'), (.55, '#46325f'), (1, '#74406a')]))
        with p.clip(b):
            rim(p, b[:250], '#ff5a6e')
            rim(p, b[250:len(b) - 5], '#5aa8ff', k=.8)
            for n in range(9):                                             # soft shadow under the jaw
                p.poly(curve([(-36 + n, 4 - 2.2 * n), (-14, -1 - 2.0 * n), (14, -5 - 1.8 * n), (30, -10 - n), (32, -60), (-50, -60)], 8), '#120a20', .10)
            p.line(curve([(-29, 25), (-21, 12), (-4, 3.2), (17, -1)], 10, False), '#1d1330', 1.8, .45)
        p.poly(w, p.shade(-120, -40, 120, -60, [(0, '#1d2244'), (.45, '#1a1530'), (1, '#3a1a3a')]))
        with p.clip(w):
            n = len(w)
            rim(p, w[:60], '#ff5a6e', 20, .8)
            rim(p, w[80:125], '#5aa8ff', 20, .7)
            for d in np.arange(3.2, 26, 5.2):                              # knitted collar
                p.line([(x, y - d) for x, y in w[118:n] + w[:3]], '#0d0a1c', .7, .6)
        p.line(w[118:n] + w[:3], '#0d0a1c', 1.4)
        p.poly(curve([(-20, 25), (-15, 30.4), (-8.4, 29), (-8, 21), (-13, 13.4), (-17, 16)], 8), '#5b4172', edge='#1d1330', ew=.8)
        p.line(curve([(-16.5, 25), (-13, 27), (-11, 22), (-14, 18)], 8, False), '#1d1330', 1.0, .8)
        p.line(curve([(36, 64.6), (40, 66.4), (43.8, 65)], 8, False), '#170e26', 1.9)                        # brow
        p.line(curve([(38.6, 22.6), (41, 23.3), (43.4, 23.6)], 6, False), '#170e26', 1.1)                     # mouth
        cut = curve(HOLLOW, 12)
        for e, c in ((9.4, '#7d2740'), (7.4, '#c2506a'), (5.2, BONE)):
            p.poly(cut, None, edge=c, ew=e)
        r = np.random.default_rng(3)
        for q in cut[::3]:                                                  # sponge of the bone
            p.disc(q[0] + r.normal() * .9, q[1] + r.normal() * .9, .25 + .3 * r.random(), '#b89a78')
        p.poly(cut, p.shade(0, 98, 0, 36, [(0, '#2a0f1c'), (1, '#0c0510')]))
    return Art(-142, -172, 152, 104, 9.5, paint, grain=.03)


def heart(p, x, y, r, colour=BLOOD, a=1., edge=None):
    pts = [(x + r * .0625 * 16 * math.sin(t) ** 3, y + r * .0625 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 40)]
    p.poly(pts, colour, a, edge=edge, ew=r * .1)


def flake(p, x, y, r, colour=ICE, a=1., w=.16):
    for k in range(6):
        t = math.pi * k / 3 + math.pi / 6
        u, v = math.cos(t), math.sin(t)
        p.line([(x, y), (x + r * u, y + r * v)], colour, r * w, a)
        for s in (.5, .76):
            for e in (-1, 1):
                t2 = t + e * .8
                p.line([(x + r * s * u, y + r * s * v), (x + r * (s * u + .30 * math.cos(t2)), y + r * (s * v + .30 * math.sin(t2)))], colour, r * w * .8, a)


def glove(p, x, y, turn=0., s=1., tone='#0a070f', arm=130.):
    """A gloved fist closed around something at (x, y); the arm leaves along the turned negative x axis."""
    rim = '#e0263c'
    with p.at(x, y, turn, s):
        p.line([(-9, -1), (-arm, -5)], tone, 17)
        p.line([(-22, 7.4), (-arm, 4.4)], rim, .8, .8)
        p.poly([(-25, -11.5), (-16, -10.8), (-16, 9.6), (-25, 10.6)], '#b3152c', edge='#5a0a18', ew=.6)     # cuff
        p.poly(curve([(-16, -9), (-4, -10.5), (5, -7), (6, 5), (-2, 9.8), (-16, 8)], 8), tone)
        for k in range(4):                                                 # fingers around it
            yy = 7.0 - k * 4.7
            p.line([(-3, yy), (6.4 - .5 * abs(k - 1), yy - .6), (7.6 - .7 * abs(k - 1), yy - 2.0)], '#1d1626', 4.5)
            p.line([(-1, yy + 1.4), (6 - .5 * abs(k - 1), yy + .9)], rim, .5, .55)
        p.line([(-9, 7.6), (-1, 11.0), (4.4, 9.4)], '#241b30', 4.6)        # thumb
        p.line([(-7, 9.8), (-1, 12.6), (4, 11.2)], rim, .55, .7)


def figure(p, x, y, h, top='#6f56a0', legs='#2b2440', skin='#d9b8a6', hair='#1c1230', face=1, lean=0., step=0., arms=((-82, -76), (-98, -104)),
           dress=False, sit=False, long_hair=False, coat=False, hat=None, a=1.):
    """A plain, faceless person of height h standing at (x, y). Angles in degrees: 0 forward, -90 down, 90 up; each arm is (upper, lower).

    step swings the legs (-1..1), sit bends them forward, coat lengthens the top, hat is a colour.
    """
    if h <= 0:
        return
    with p.at(x, y, lean * face, h, sx=h * face):
        hip = .30 if sit else .50
        up = hip - .50
        ray = lambda x0, y0, deg, n: (x0 + n * math.cos(math.radians(deg)), y0 + n * math.sin(math.radians(deg)))
        def arm(pair, w, tone):
            sx, sy = 0, .775 + up
            ex, ey = ray(sx, sy, pair[0], .165)
            wx, wy = ray(ex, ey, pair[1], .155)
            p.line([(sx, sy), (ex, ey), (wx, wy)], tuple(v * .62 for v in rgb(tone)), w + .014, a)
            p.line([(sx, sy), (ex, ey), (wx, wy)], tone, w, a)
            p.disc(*ray(wx, wy, pair[1], .02), .026, skin, a)
        arm(arms[1], .062, tuple(mix(v, 0, .28) for v in rgb(top)))
        for s_ in (-1, 1):
            tone = tuple(mix(v, 0, .25 if s_ < 0 else 0) for v in rgb(legs if not dress else skin))
            if sit:
                p.line([(0, hip), (.24, hip + .01), (.25, .03)], tone, .085, a)
                p.line([(.25, .02), (.32, .02)], '#120d1c', .05, a)
            else:
                k = s_ * (.035 + .17 * step)
                knee = (k * .55 + .02 * abs(step), .27)
                p.line([(s_ * .02, hip), knee, (k, .03)], tone, .085 if not dress else .055, a)
                p.line([(k, .022), (k + .06, .022)], '#120d1c', .045, a)
        body = [(-.085, .81 + up), (.085, .81 + up), (.105, .70 + up), (.075, .47 + up), (-.075, .47 + up), (-.105, .70 + up)]
        if dress or coat:
            body = [(-.08, .81 + up), (.08, .81 + up), (.085, .70 + up), (.066, .60 + up), (.145 if dress else .115, .28 + up * .4), (-.145 if dress else -.115, .28 + up * .4), (-.066, .60 + up), (-.085, .70 + up)]
        p.poly(curve(body, 6), top, a)
        p.line([(0, .80 + up), (0, .85 + up)], skin, .055, a)
        if long_hair:
            p.poly(curve([(-.085, .93 + up), (0, 1.0 + up), (.07, .95 + up), (.03, .86 + up), (-.03, .73 + up), (-.11, .74 + up)], 8), hair, a)
        p.disc(.006, .912 + up, .072, skin, a, squash=1.12)
        p.poly(curve([(-.082, .90 + up), (-.075, .97 + up), (0, 1.005 + up), (.07, .975 + up), (.066, .945 + up), (0, .955 + up), (-.045, .92 + up), (-.05, .87 + up)], 8), hair, a)
        if hat:
            p.poly(curve([(-.075, .955 + up), (-.06, 1.05 + up), (0, 1.035 + up), (.06, 1.05 + up), (.075, .955 + up)], 6), hat, a)
            p.line([(-.13, .957 + up), (.13, .957 + up)], hat, .03, a)
        arm(arms[0], .066, top)


def rgb(c):
    return tuple(int(c[k:k + 2], 16) / 255 for k in (1, 3, 5)) if isinstance(c, str) else c[:3]
