"""D.B. Cooper, 1971. The legend, taken apart line by line. Units are feet: the cabin floor is y = 0, the hinge of the back stairs x = 0, nose to the left.

Boeing 727-100: 133 ft 2 in long, 34 ft high, 108 ft across, cabin floor 9 ft 1 in above the ground with the wheels down.
"""
import functools
import math

import cv2
import numpy as np

from studio.beam import beam, clue, cone, ink, merged, paper, tube
from studio.cut import CHALK, CLUE, H, INK, W, Art, cl, cloud_plate, col, eo, mix, ss
from studio.mind import curve, mix_hex

ID = 'the-stairs-behind-the-plane'
TOPIC = 'D.B. Cooper'
KIND = 'air'
OBJECT = 'a Boeing 727 with stairs under its tail'
STATE = 'open'
STORY = 'legend taken apart'
TITLE = "D.B. Cooper Jumped With a Parachute That Couldn't Open"
ABOUT = ('On November 24, 1971, a man hijacked Northwest Orient Flight 305, collected $200,000 and four parachutes in Seattle, and left the Boeing 727 by its back stairs. '
         'The FBI says that one of the two parachutes he took was a training one, sewn shut; another account says that he left it on board. '
         'The name D.B. was a mistake, and $5,800 of the money turned up in 1980. Who he was is not known. The drawings are simplified.')
TAGS = ['DB Cooper', 'Flight 305', 'Boeing 727', 'History Mystery', 'FBI']
SOURCES = [
    ('Two of four parachutes taken, the reserve only for training and sewn shut, a cord cut to tie the money bag, wind and rain, pitch-black night, $5,800 found in 1980', 'https://archives.fbi.gov/archives/news/stories/2007/december/dbcooper_123107'),
    ('November 24, 1971, the name Dan Cooper, the case with wires and red sticks, $200,000 in twenties, D.B. a myth of the press', 'https://archives.fbi.gov/archives/news/stories/2006/november/dbcooper_112406'),
    ('A cockpit light showed the back stairs down at 7:42 p.m., not above 10,000 feet, a reporter misunderstood the name; this account says the dummy stayed on board', 'https://www.historylink.org/file/1997'),
    ('About 8:12 p.m. the crew felt a little bump; the parachute he took was a dummy, sewn shut, meant for demonstrations', 'https://www.spokesman.com/stories/1996/nov/25/an-american-legend-db-coopers-parachute-jump-25/'),
    ('Boeing 727-51, flaps and landing gear down, stairs dragging on landing in Reno, jump at about 20:13', 'https://cdn.aviation-safety.net/wikibase/330673'),
    ('Seat 18E, 36 passengers, dark rain, 21 pounds of money, found February 10, 1980 in river sand', 'https://www.historynet.com/legend-of-d-b-cooper-what-happened-to-historys-most-famous-hijacker.htm'),
    ('727-100: length 133 ft 2 in, span 108 ft, height 34 ft', 'https://airvectors.net/avb727.html'),
    ('Cabin floor 9 ft 1 in above the ground, stairs at the aft end', 'https://www.boeing.com/resources/boeingdotcom/commercial/airports/arff/arff727.pdf'),
]
LINES = [
    ('This man stepped off an airliner|at *ten thousand feet.*', 'This man stepped off an airliner, at ten thousand feet.', .30),
    ("It's 1971. He shows a stewardess|a briefcase full of *wires.*", "It's nineteen seventy-one. He shows a stewardess a briefcase full of wires.", .26),
    ('He wants *$200,000*|and *four* parachutes.', 'He wants two hundred thousand dollars, and four parachutes.', .26),
    ('In Seattle he gets them,|and lets the *passengers* go.', None, .26),
    ('Back in the air, a light|comes on in the cockpit.|The *back stairs* are down.', None, .26),
    ('At 8:12, the crew feels a *bump.*|He is *gone.*', 'At eight twelve, the crew feels a bump. He is gone.', .34),
    ('The legend says: D.B. Cooper,|*master criminal.*', 'The legend says: D. B. Cooper, master criminal.', .26),
    ("But his ticket said *Dan.*|D.B. was a reporter's *mistake.*", "But his ticket said Dan. D. B. was a reporter's mistake.", .26),
    ('In 1980, a boy found *$5,800* of it,|*rotting* by a river.', 'In nineteen eighty, a boy found fifty-eight hundred dollars of it, rotting by a river.', .26),
    ('And the expert *jumper?*|Look at the pack on his *chest.*', None, .55),
    ('His spare parachute was made|for *training.*', None, .22),
    ("It couldn't open. The FBI says|it was *sewn shut.*", "It couldn't open. The F. B. I. says it was sewn shut.", .30),
    ('He jumped into rain and darkness|with only *one* real parachute.', None, .28),
    ('Nobody has ever proved|who he was, or if he *lived.*', None, .28),
    ('All we know *for sure...*', None, .10),
]

STORM = [(-40, '#6d6779'), (-12, '#8f8797'), (6, '#c9bdb9'), (22, '#8d8696'), (44, '#544f64')]
WHITE, METAL, NAVY, RED = '#e4dfdd', '#a9a5af', '#2f3a5c', '#a5302c'
AMBER, CANVAS, WEB = '#f2b45a', '#6f7050', '#e9e2cc'
AN = -34.6                                                                      # the angle of the lowered stairs


def lay(p, pts, stops, box, ew=.1, edge=INK, a=1.):
    p.poly(pts, p.shade(*box, stops), a)
    if ew:
        ink(p, pts, ew, colour=edge)


def limb(p, way, widths, light, dark, w=.05, fine=60):
    q = merged(tube(curve(way, 7, False) if len(way) > 2 else way, widths), fine)
    ys = [y for _, y in way]
    lay(p, q, [(0, light), (1, dark)], (0, max(ys) + .1, 0, min(ys) - .1), w)


def streaks(f, n, turn, size, colour='#f3eef0', a=.5, speed=2600, seed=1, w=2.6, box=None):
    """Rain as short lines on the screen, falling towards `turn` degrees (0 is right, 90 is down)."""
    r, c = np.random.default_rng(seed), f.s.c
    dx, dy = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    x0, y0, x1, y1 = box or (0, 0, W, 1920)
    span = (x1 - x0) + (y1 - y0) + 500
    c.set_line_cap(1)
    for u, v, s in r.random((n, 3)):
        d = (u * span + f.t * speed * (.7 + .5 * s)) % span - 250
        e = (v - .5) * span
        x, y = (x0 + x1) / 2 + dx * (d - span / 2 + 250) - dy * e, (y0 + y1) / 2 + dy * (d - span / 2 + 250) + dx * e
        if x0 - 80 < x < x1 + 80 and y0 - 80 < y < y1 + 80:
            c.set_source_rgba(*mix_hex(colour, colour, 0), a * (.35 + .65 * s))
            c.set_line_width(w * (.5 + .7 * s))
            c.move_to(x, y)
            c.line_to(x - dx * size * (.5 + s), y - dy * size * (.5 + s))
            c.stroke()


@functools.lru_cache(8)
def _plate(seed, size):
    n = cloud_plate(seed, size)
    return np.hstack([n, n[:, ::-1]])


def mist(f, colour='#e6ebe4', a=.5, top=0., bottom=1., seed=3, drift=14., size=4):
    """Like studio.beam.mist, but the cloud is mirrored, so it can drift for ever without a seam."""
    f._bake()
    n = np.roll(_plate(seed, size), int(f.t * drift * (1 if seed % 2 else -1)) % (2 * W), axis=1)[:, :W]
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    band = np.clip((y - top) / .12, 0, 1) * np.clip((bottom - y) / .16, 0, 1)
    k = cv2.merge([(np.clip(n * 1.5 - .2, 0, 1) * band * a * 255).astype(np.uint8)] * 3)
    f.img = cv2.add(cv2.multiply(f.img, 255 - k, scale=1 / 255), cv2.multiply(np.full_like(f.img, [int(c * 255) for c in col(colour)[2::-1]]), k, scale=1 / 255))


def storm(f, stops=STORM, glow=(0, 6, 46), k=.5):
    f.sky(stops)
    with f.world() as p:
        p.lamp(glow[0], glow[1], glow[2], '#fbe9d2', k)
    mist(f, '#b9b0bd', .55, -.1, .7, seed=7, drift=60)
    mist(f, '#5d586c', .42, .0, .42, seed=4, drift=40, size=3)


def roll(f, turn, zoom=1.17):
    """Tip the finished picture: the airplane climbs. Draw it `zoom` times smaller first."""
    f._bake()
    f.img = cv2.warpAffine(f.img, cv2.getRotationMatrix2D((W / 2, f.mid), turn, zoom), (W, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def bank(f, y, colour, shade, seed=1, size=9., drift=0., rim='#efe4e2', depth=30.):
    """The top of a cloud layer as one flat shape with a lit edge."""
    r = np.random.default_rng(seed)
    n = 9
    xs = np.arange(n) * size * 1.15
    w = n * size * 1.15
    with f.world() as p:
        shapes = []
        for x, u, v in zip(xs, r.random(n), r.random(n)):
            q = (x + f.t * drift) % w - w / 2
            shapes.append((f.cx + q, y + (u - .5) * size * .5, size * (.62 + .4 * v)))
        for x, h, q in shapes:
            p.disc(x, h, q + .22, rim, .8, squash=.62)
        for x, h, q in shapes:
            p.disc(x, h, q, colour, squash=.62)
        for x, h, q in shapes:
            p.disc(x + q * .1, h - q * .24, q * .86, shade, .35, squash=.55)
        p.box(f.cx - 80, y - depth, f.cx + 80, y - size * .1, p.shade(0, y, 0, y - depth, [(0, colour), (1, shade)]))


def below(f, y=-15):
    """The clouds under the airplane, in three depths."""
    bank(f, y + 3.5, '#a79fae', '#8f8799', 3, 6.5, 2.2)
    mist(f, '#cfc6cb', .5, .55, .9, seed=5, drift=60)
    bank(f, y - 2.5, '#89819a', '#6d667d', 8, 8.5, 5.)
    mist(f, '#a49cab', .4, .66, 1.05, seed=8, drift=110)
    bank(f, y - 10.5, '#645d75', '#474254', 12, 11.5, 10.)


def word(f, i, text, x, y, size, colour=INK, align='c', delay=.1, until=None, fit=None):
    if f.clean:
        return
    j = i if until is None else until
    end = f.q[j + 1][0] - .05 if j + 1 < len(f.q) else f.total
    a = ss((f.t - f.q[i][0] - delay) / .13) * (1 - ss((f.t - end + .15) / .15))
    if a > 0:
        f.s.text(text, x, y, size, mix_hex(colour, colour, 0) if isinstance(colour, str) else colour, a, align=align, outline=.09, fit=fit or 960)


# --- the airplane from the side -------------------------------------------------------
CROWN = [(-95.2, .4), (-94.4, 1.9), (-92, 3.3), (-89.6, 4.3), (-86.6, 7.1), (-83, 8.1), (-79, 8.36), (-74, 8.4), (-68, 8.4), (-18, 8.4), (-10, 8.4), (-2, 8.4), (6, 8.3), (14, 7.6), (21.2, 6.7)]
BELLY = [(21.2, 3.2), (13, 1.0), (6, -1.4), (0, -3.2), (-6, -4.5), (-13, -5.0), (-20, -5.1), (-68, -5.1), (-76, -5.08), (-82, -4.9), (-87, -4.2), (-92, -2.4), (-94.8, -.5)]
BODY = curve(CROWN, 6, False) + curve(BELLY, 6, False)
FIN = [(-4.6, 12.9), (3, 17.4), (13.6, 24.6), (25.4, 24.7), (21.6, 16.6), (18.2, 8.2), (6, 8.3)]
HUMP = curve([(-15.2, 12.7), (-10, 13.2), (-3, 13.1), (6, 12.0), (14, 9.9), (21.2, 6.8)], 6, False) + [(16, 7), (-13, 8.2), (-14.8, 8.8)]


def windows(p, xs, glass='#ffd998', dark=()):
    for n, x in enumerate(xs):
        p.box(x - .52, 2.45, x + .52, 3.95, '#c9c4c9', edge=INK, ew=.07, r=.38)
        if n in dark:
            p.box(x - .40, 2.58, x + .40, 3.82, '#e9e1d2', r=.3)
        else:
            p.box(x - .40, 2.58, x + .40, 3.82, p.shade(0, 3.9, 0, 2.5, [(0, '#fff0c4'), (1, glass)]), r=.3)


def engine(p, x0=-15.6, x1=2.6, y=3.7, r=2.35):
    q = curve([(x0, y + r * .86), (x0 + 2.6, y + r), (x0 + 9, y + r * .98), (x1 - 3.4, y + r * .84), (x1, y + r * .62), (x1, y - r * .62), (x1 - 3.4, y - r * .84), (x0 + 9, y - r * .98), (x0 + 2.6, y - r), (x0, y - r * .86)], 6)
    lay(p, q, [(0, '#f1edec'), (.35, '#c3bec6'), (1, '#6b6678')], (0, y + r, 0, y - r), .17)
    with p.clip(q):
        for x in (x0 + 1.4, x0 + 5.0, x0 + 10.2, x1 - 3.6):
            p.line([(x, y - r), (x, y + r)], '#5d586a', .09)
        p.line([(x0 + 5, y - .5), (x1 - 3.6, y - .4)], '#5d586a', .07)
        for x in np.arange(x0 + 1.8, x1 - 4, .55):
            p.disc(x, y - .28, .05, '#4d4859')
            p.disc(x, y + r * .8, .05, '#8b8694')
    p.poly(curve([(x0 - .28, y + r * .80), (x0 + .25, y + r * .9), (x0 + .25, y - r * .9), (x0 - .28, y - r * .80)], 5), '#f4efe9', edge=INK, ew=.12)
    p.box(x1 - .1, y - r * .6, x1 + .7, y + r * .6, '#4a4450', edge=INK, ew=.12)


def tailplane(p):
    lay(p, curve([(12.6, 24.9), (14.4, 25.7), (22, 25.7), (28.6, 24.9), (22, 24.3), (14.4, 24.3)], 6), [(0, '#efe9e4'), (1, '#8d8794')], (0, 25.8, 0, 24.2), .14)
    lay(p, [(15.4, 25.0), (25.8, 24.7), (36.8, 21.9), (31.6, 21.7)], [(0, '#d9d3d2'), (1, '#8a8494')], (15, 25, 36, 21), .15)
    p.line([(23.2, 24.5), (35.2, 21.8)], '#5d586a', .1)


def skin_paint(p, stairs=True, gear=True):
    if gear:
        for x in (-83.5,):
            p.line([(x, -4), (x, -8)], INK, .6)
            p.line([(x, -4), (x, -8)], '#b9b4bd', .36)
            p.disc(x, -7.9, 1.25, '#2b2832', edge=INK, ew=.14)
            p.disc(x, -7.9, .55, '#a9a5af')
        p.line([(-31.5, -4), (-30.4, -7.4)], INK, .9)
        p.line([(-31.5, -4), (-30.4, -7.4)], '#b9b4bd', .6)
        p.disc(-30.4, -7.15, 2.0, '#2b2832', edge=INK, ew=.18)
        p.disc(-30.4, -7.15, .9, '#a9a5af', edge=INK, ew=.1)
    lay(p, FIN, [(0, '#c23d34'), (.6, RED), (1, '#6d2028')], (2, 24, 18, 9), .2)
    with p.clip(FIN):
        p.line([(16.2, 25), (11.4, 8)], '#5b1a22', .14)
        for y in (12, 15.4, 18.8, 22):
            p.line([(0, y), (26, y)], '#5b1a22', .07, .8)
            for x in np.arange(-4, 26, .62):
                p.disc(x, y + .16, .045, '#e07a68', .7)
        p.poly([(-4.6, 12.9), (3, 17.4), (13.6, 24.6), (14.6, 24.6), (4, 17.2), (-2.6, 12.9)], '#e8dfd8', .75)
    lay(p, HUMP, [(0, '#efe9e4'), (1, '#a39dab')], (0, 13, 0, 7), .18)
    p.line(curve([(-14, 9.2), (-3, 9.0), (12, 8.0)], 6, False), '#8b8594', .08)
    p.poly(curve([(-15.7, 11.9), (-14.7, 12.9), (-14.3, 10.8), (-14.9, 8.7), (-15.8, 9.5)], 6), '#f4efe9', edge=INK, ew=.13)
    p.poly(curve([(-15.4, 11.6), (-14.95, 12.2), (-14.85, 10.8), (-15.1, 9.2), (-15.5, 9.9)], 6), '#1d1a25')
    tailplane(p)
    lay(p, BODY, [(0, '#f3eeea'), (.42, '#dcd6d6'), (.6, '#b2adb8'), (1, '#676274')], (0, 8.4, 0, -5.1), .22)
    with p.clip(BODY):
        p.box(-96, 1.75, 24, 4.65, NAVY)
        p.box(-96, 1.30, 24, 1.55, RED)
        p.box(-96, -6, 24, 1.05, p.shade(0, 1, 0, -5, [(0, '#c4bfc6'), (1, '#6f6a7b')]))
        p.poly([(-96, .2), (-89.8, 4.6), (-86, 7.6), (-96, 9)], '#4b4756', .0)
        for x in np.arange(-86, 20, 5.55):                                       # skin joints and rivets
            p.line([(x, -5.2), (x, 8.5)], '#4d4859', .06, .6)
        for y in (6.6, .3, -2.4):
            p.line([(-92, y), (20, y)], '#4d4859', .055, .55)
            for x in np.arange(-88, 19, .5):
                p.disc(x, y + .15, .035, '#4d4859', .6)
        p.line(curve([(-92, 3.6), (-60, 7.6), (6, 7.7)], 5, False), '#ffffff', .22, .5)
    for x0, x1, y0, y1 in ((-83.6, -80.9, 0, 6.1),):                               # front door
        p.box(x0, y0, x1, y1, None, edge='#3b3646', ew=.12, r=.4)
    windows(p, np.arange(-77, -18.5, 1.67), dark=(3, 9, 10, 17, 24, 31))
    for q in ([(-91.0, 4.0), (-89.4, 4.5), (-88.0, 5.9), (-89.4, 5.9)], [(-89.1, 4.5), (-87.3, 4.5), (-86.6, 6.2), (-87.8, 6.2)], [(-87.0, 4.5), (-85.7, 4.6), (-85.4, 6.0), (-86.3, 6.2)]):
        p.poly(q, '#ffd998', edge=INK, ew=.13)
    # the near wing, a little from below, with its flaps down
    lay(p, [(-57, -3.0), (-29, -3.9), (-17.5, -7.3), (-22.6, -7.9)], [(0, '#cfcad0'), (1, '#77728a')], (-50, -3, -12, -8), .2)
    lay(p, [(-33, -3.7), (-29, -3.9), (-18.2, -7.2), (-16.4, -8.3), (-28.6, -6.1)], [(0, '#aaa5b0'), (1, '#5d586e')], (0, -4, 0, -8), .15)
    for u in (.2, .5, .8):
        x, y = mix(-31, -18, u), mix(-3.9, -7.2, u)
        p.poly([(x - 2.4, y), (x + 1.4, y - .6), (x + 2.0, y - 1.7), (x, y - 1.2)], '#d3ced3', edge=INK, ew=.1)
    engine(p)
    p.box(20.9, 3.3, 22.1, 6.6, '#4a4450', edge=INK, ew=.14)
    if stairs:
        p.line(curve([(.4, -3.1), (6, -1.4), (12.6, .9)], 5, False), '#ffdf9c', .22)


@functools.lru_cache(None)
def skin():
    return Art(-34, -9.6, 38, 27, 34, skin_paint, grain=.05)


@functools.lru_cache(None)
def whole():
    return Art(-97, -9.6, 38, 27, 15, lambda p: skin_paint(p, stairs=False), grain=.05)


SEATS = ('#c8622f', '#b04a2c')


def seat(p, x, y=0, s=1., tone=SEATS, face=-1):
    """One seat from the side, looking towards the nose."""
    with p.at(x, y, 0, s, sx=s * -face):
        p.line([(.2, 0), (.35, 1.2)], INK, .16)
        p.line([(1.2, 0), (1.1, 1.2)], INK, .16)
        lay(p, curve([(1.15, 1.35), (1.75, 1.4), (2.25, 3.9), (2.05, 4.35), (1.62, 4.2), (1.25, 2.4)], 6), [(0, tone[0]), (1, tone[1])], (0, 4, 0, 1), .08)
        lay(p, curve([(-.25, 1.2), (1.5, 1.1), (1.5, 1.65), (-.2, 1.75)], 6), [(0, tone[0]), (1, tone[1])], (0, 2, 0, 1), .08)
        p.poly(curve([(1.98, 3.75), (2.32, 3.85), (2.18, 4.42), (1.9, 4.35)], 5), '#f4ead6', edge=INK, ew=.05)
        p.line([(-.05, 2.3), (1.35, 2.35)], INK, .2)
        p.line([(-.05, 2.3), (1.35, 2.35)], '#8d8794', .11)


def cabin_paint(p, x0=-90, x1=14):
    """What the beam finds behind the skin."""
    p.poly(BODY, '#4c3a34')
    with p.clip(BODY):
        p.box(x0, -5.2, -.6, -.35, p.shade(0, 0, 0, -5, [(0, '#54403a'), (1, '#2a2024')]))      # hold
        for x in np.arange(-88, 0, 1.67):
            p.line([(x, -5.2), (x, -.4)], '#7b6152', .12)
        for x, w, c in ((-24, 3, '#8a5a34'), (-20.4, 2.4, '#5b6a78'), (-17.4, 2.8, '#a8402f'), (-13.8, 2.2, '#6b7a5a'), (-11, 2.6, '#8a5a34')):
            p.box(x, -4.4, x + w, -2.4, c, edge=INK, ew=.09, r=.2)
            p.line([(x + w * .35, -2.4), (x + w * .35, -2.15), (x + w * .65, -2.15), (x + w * .65, -2.4)], INK, .1)
        p.box(x0, 0, -.6, 8.3, p.shade(0, 8, 0, 0, [(0, '#ffe6ae'), (.5, '#f4c583'), (1, '#c98a54')]))
        p.box(x0, 6.9, -.6, 8.3, '#d9a468')
        for x in np.arange(-88, -2, 1.67):                                         # far wall and its windows
            p.line([(x, 0), (x, 5.6)], '#d99d62', .06)
            if x < -18:
                p.box(x + .5, 2.5, x + 1.2, 3.8, '#6d6779', edge='#a8703c', ew=.08, r=.25)
        p.box(x0, 5.55, -2.4, 6.85, p.shade(0, 6.8, 0, 5.5, [(0, '#f9ecd0'), (1, '#c79a6a')]), edge=INK, ew=.09)     # hat rack
        for x in np.arange(-87, -3, 2.8):
            p.line([(x, 5.6), (x, 6.8)], '#a87f56', .07)
            p.disc(x + 1.3, 7.2, .26, '#fffbe6')
    p.poly([(-2.4, 0), (-.6, 0), (-.6, 7.0), (-2.4, 7.0)], '#a8653c', edge=INK, ew=.1)      # galley wall at the back
    p.box(-2.1, .2, -.9, 6.2, '#7e4a2e', edge=INK, ew=.08)


@functools.lru_cache(None)
def cabin():
    def paint(p):
        cabin_paint(p)
        for x in np.arange(-72, -4.4, 2.83):
            seat(p, x)
        # duct of the middle engine, S-shaped, and the engine itself
        s = tube(curve([(-14.6, 10.8), (-8, 10.7), (-1, 9.6), (5, 6.6), (9.6, 5.0)], 8, False), [4.0, 3.9, 3.6, 3.4, 3.3])
        q = merged(s, 14)
        lay(p, q, [(0, '#8d8794'), (1, '#4d4859')], (0, 13, 0, 4), .16)
        lay(p, [(9.2, 3.3), (9.2, 6.7), (20.6, 6.5), (20.6, 3.5)], [(0, '#d8a860'), (.5, '#a06a3a'), (1, '#5a3a2a')], (0, 6.8, 0, 3.3), .16)
        for x in np.arange(10, 20.4, .9):
            p.line([(x, 3.4), (x, 6.6)], '#5a3a2a', .16)
        # the stair well
        lay(p, [(-.6, 0), (-.6, 6.9), (2.2, 6.4), (8.6, 3.2), (13, 1.2), (6, -1.4), (0, -3.2)], [(0, '#ffe0a0'), (1, '#c07a44')], (0, 6, 6, -2), .12)
        for x in (1.0, 2.9, 4.8, 6.8, 8.8):
            p.line([(x, 6.7 - x * .42), (x, -2.9 + x * .34)], '#a8653c', .1)
        # cut faces
        for q in (curve(CROWN, 6, False)[30:], curve(BELLY, 6, False)):
            p.line(q, INK, .62)
            p.line(q, CHALK, .13)
        p.box(-90, -.38, -.4, 0, INK)
        p.line([(-90, -.02), (-.4, -.02)], CHALK, .08)
        p.box(-.72, 0, -.32, 1.0, INK)
        p.box(-.72, 6.7, -.32, 8.3, INK)
    return Art(-91, -5.6, 23, 13.4, 34, paint, grain=.03)


@functools.lru_cache(None)
def stairs():
    """Lying flat: hinge at (0, 0), foot at (15.4, 0). Turned by AN when it hangs."""
    def paint(p):
        lay(p, [(0, -.75), (15.2, -.95), (15.8, -.6), (15.4, .12), (0, .12)], [(0, '#e9e4e2'), (1, '#7d788a')], (0, .1, 0, -.95), .12)
        p.line([(.4, -.35), (15, -.45)], '#5d586a', .06)
        for x in np.arange(.8, 15, .5):
            p.disc(x, -.18, .04, '#5d586a')
        for y0, tone in ((3.1, '#a49fae'), (3.0, '#f6f1ea')):                       # handrails: the far one, the near one
            o = .35 if y0 > 3.05 else 0
            q = curve([(.4 + o, .2), (1.3 + o, y0 - .3), (2.2 + o, y0), (13.2 + o, y0), (14.2 + o, y0 - .5), (14.7 + o, .2)], 6, False)
            p.line(q, INK, .27)
            p.line(q, tone, .14)
            for x in (3.4, 6.2, 9, 11.8):
                p.line([(x + o - .9, .1), (x + o, y0)], INK, .18)
                p.line([(x + o - .9, .1), (x + o, y0)], tone, .08)
    return Art(-.5, -1.4, 16.4, 3.6, 60, paint, grain=.03)


def hang(f, turn=AN, lit=True):
    """The stairs under the tail, with treads that stay level."""
    r = math.radians(turn)
    with f.world() as p:
        for k in range(14):
            u = 1.0 + k * 1.02
            x, y = u * math.cos(r), -.3 + u * math.sin(r)
            q = [(x - .55, y + .12), (x + .5, y + .12), (x + .5, y - .5), (x + .34, y - .62), (x - .55, y - .05)]
            p.poly(q, p.shade(0, y + .1, 0, y - .5, [(0, '#ffe9b4' if lit else '#cfcad0'), (1, '#8b6a52' if lit else '#6b6678')]), edge=INK, ew=.07)
    f.art(stairs(), 0, -.3, turn)


# --- the man --------------------------------------------------------------------------
SUIT, COAT, SKIN = ('#4b4558', '#25222e'), ('#8f8272', '#544a45'), ('#e2b088', '#b07a58')


def pack(p, x0, y0, x1, y1, thread=WEB, k=0.):
    """The chest pack from the side, sewn along its flap."""
    q = curve([(x0, y0 + .08), (x0 + .1, y0), (x1 - .14, y0 + .02), (x1, y0 + .2), (x1 + .03, (y0 + y1) / 2), (x1, y1 - .2), (x1 - .14, y1 - .02), (x0 + .1, y1), (x0, y1 - .08)], 5)
    lay(p, q, [(0, '#9c9a6e'), (1, '#55563c')], (0, y1, 0, y0), .045)
    p.line([(x0 + .18, y0 + .04), (x0 + .18, y1 - .04)], '#3c3d2b', .03)
    m = (x0 + x1) / 2 + .1
    p.line([(m, y0 + .03), (m, y1 - .03)], '#3c3d2b', .035)
    for n in range(9):
        y = y0 + .1 + n * (y1 - y0 - .2) / 8
        if k > 0:
            p.line([(m - .11, y - .035), (m + .11, y + .035)], INK, .085)
        p.line([(m - .11, y - .035), (m + .11, y + .035)], thread if k <= 0 else mix_hex(thread, '#%02x%02x%02x' % tuple(int(v * 255) for v in CLUE), k), .042)


@functools.lru_cache(None)
def man(green=False):
    """In profile, facing right, feet at (0, 0), 5 ft 11 tall."""
    def paint(p):
        limb(p, [(.05, 2.95), (.42, 1.62), (.46, .28)], [.62, .46, .30], '#38333f', '#1d1a24', .045)
        p.poly(curve([(.26, .3), (.62, .32), (1.02, .1), (1.0, 0), (.24, 0)], 5), '#3a2620', edge=INK, ew=.04)
        # coat blown forward by the slipstream
        lay(p, curve([(-.42, 4.4), (-.52, 3.2), (-.62, 1.9), (-.5, 1.12), (.0, 1.25), (.55, 1.05), (1.25, 1.42), (1.9, 1.3), (1.55, 1.85), (1.2, 2.5), (.62, 3.0), (.45, 3.9), (.32, 4.7), (-.1, 4.95)], 8),
            [(0, '#a3937f'), (1, COAT[1])], (-.4, 4.6, .9, 1.1), .05)
        for q in ([(-.2, 3.0), (-.28, 2.0), (-.18, 1.25)], [(.2, 2.9), (.45, 2.1), (.95, 1.5)], [(.4, 2.8), (.85, 2.15), (1.5, 1.6)]):
            p.line(curve(q, 6, False), '#4a403c', .035)
        limb(p, [(-.1, 2.4), (.12, 1.5), (-.12, .3)], [.5, .46, .32], *SUIT, .045)
        p.poly(curve([(-.34, .32), (.04, .34), (.46, .12), (.44, 0), (-.36, 0)], 5), '#5a382a', edge=INK, ew=.04)
        p.poly(curve([(.2, 4.98), (.40, 4.7), (.44, 4.35), (.3, 4.3), (.1, 4.8)], 5), '#f4efe6', edge=INK, ew=.03)         # shirt, no tie: he left it on the seat
        # main parachute on the back
        lay(p, curve([(-.42, 4.75), (-.82, 4.72), (-1.02, 4.3), (-1.02, 3.2), (-.86, 2.82), (-.46, 2.85), (-.38, 3.6)], 7), [(0, '#7f8a62'), (1, '#3f4630')], (0, 4.8, 0, 2.8), .05)
        for y in (3.2, 3.75, 4.3):
            p.line([(-1.0, y), (-.44, y + .03)], '#2d3322', .035)
        p.line([(-.74, 2.9), (-.74, 4.7)], '#2d3322', .03)
        # harness
        for q in ([(-.42, 4.6), (-.1, 4.95), (.26, 4.7), (.42, 4.1), (.40, 3.4)], [(-.42, 3.3), (0, 3.16), (.42, 3.3)], [(.36, 3.3), (.1, 2.75), (-.3, 2.55), (-.44, 2.95)]):
            q = curve(q, 6, False)
            p.line(q, INK, .165)
            p.line(q, WEB, .10)
        p.box(.30, 4.02, .48, 4.24, '#c9c4c9', edge=INK, ew=.03, r=.04)
        pack(p, .44, 3.36, 1.14, 4.42, k=1. if green else 0.)
        # the money, tied on with a cord cut from another parachute
        lay(p, curve([(-.36, 2.98), (.0, 3.12), (.34, 2.94), (.44, 2.45), (.3, 2.05), (-.05, 1.95), (-.4, 2.08), (-.5, 2.5)], 7), [(0, '#f0e2bd'), (1, '#a88d62')], (0, 3.1, 0, 2.0), .05)
        for q in ([(-.48, 2.62), (0, 2.46), (.43, 2.6)], [(-.04, 3.1), (-.1, 2.5), (.02, 1.96)]):
            p.line(curve(q, 6, False), '#6e4f34', .05)
        # arm
        limb(p, [(-.08, 4.62), (-.34, 3.86), (-.02, 3.22)], [.44, .38, .28], '#b3a28c', '#5b504a', .045)
        p.disc(.06, 3.10, .13, SKIN[0], edge=INK, ew=.035)
        # head, half turned away
        p.poly([(-.08, 5.0), (.24, 4.96), (.26, 5.3), (-.08, 5.3)], SKIN[1], edge=INK, ew=.03)
        lay(p, curve([(-.22, 5.62), (-.16, 5.22), (.06, 5.08), (.32, 5.06), (.42, 5.2), (.42, 5.32), (.50, 5.40), (.42, 5.52), (.42, 5.72), (.28, 5.9), (.0, 5.92)], 6), [(0, SKIN[0]), (1, SKIN[1])], (.3, 5.8, -.1, 5.1), .04)
        p.poly(curve([(-.24, 5.72), (-.28, 5.45), (-.18, 5.2), (-.04, 5.22), (.0, 5.5), (.1, 5.66), (.38, 5.74), (.36, 5.92), (.14, 6.03), (-.1, 5.98)], 6), '#2a2228', edge=INK, ew=.035)
        p.disc(.02, 5.42, .075, SKIN[0], edge=INK, ew=.025)
        p.poly(curve([(.26, 5.56), (.46, 5.55), (.45, 5.42), (.28, 5.41)], 4), '#17141c')
        p.line([(.04, 5.52), (.3, 5.52)], '#17141c', .03)
        p.poly([(-.14, 5.06), (.2, 4.92), (.3, 4.72), (-.02, 4.66), (-.3, 4.82)], '#a3937f', edge=INK, ew=.035)
    return Art(-1.3, -.1, 2.2, 6.2, 190, paint, grain=.03)


FOOT = (11.7 * math.cos(math.radians(AN)), -.18 + 11.7 * math.sin(math.radians(AN)))


def lightcone(f, x=-11.6, y=7.4, turn=-35, reach=62, spread=33, sway=1.):
    return cone(x, y, turn + sway * .8 * math.sin(f.t * 2.3), reach, spread)


def tail(f, green=False, tilt=0., gone=False, turn=AN):
    """The first picture: the tail, the stairs, and the light that falls out."""
    f.art(skin())
    hang(f, turn, lit=False)
    if not gone:
        f.art(man(green), *FOOT)
    with beam(f, lightcone(f), warm='#ffd89a', glow=.30):
        with f.world() as p:
            p.poly([(-60, -60), (60, -60), (60, 60), (-60, 60)], p.shade(0, 0, 38, -26, [(0, '#ffdf9e', .95), (.5, '#e9b47e', .72), (1, '#c99a86', .25)]))
        f.art(cabin())
        hang(f, turn)
        if not gone:
            f.art(man(green), *FOOT, flash=.12)
        streaks(f, 90, 24, 70, '#fff6d8', .9, 2900, seed=9, w=3.4)


def scene_tail(f, i):
    t, last = f.t, i == 14
    f.view(4.6, 3.4, (29 + (.7 * cl(t / 2.5) if not last else 0)) / 1.17)
    f.shake(1.5)
    storm(f, glow=(2, 7, 34), k=.6)
    below(f)
    streaks(f, 70, 24, 60, a=.4, seed=2)
    tail(f, green=last)
    if last:
        clue(f, FOOT[0] + .8, FOOT[1] + 3.9, 2.2, 1.)
    mist(f, '#cfc7cf', .42, .68, 1.1, seed=5, drift=90)
    streaks(f, 60, 24, 110, a=.6, speed=3600, seed=3, w=3.6)
    roll(f, -6)
    paper(f)
    if not last:
        word(f, 0, 'HE GOT', 60, 330, 150, align='l', delay=-.6)
        word(f, 0, 'OFF.', 60, 480, 150, align='l', delay=-.6)



# --- line 2: the case -------------------------------------------------------------------
@functools.lru_cache(None)
def side():
    """The skin around the last rows, close enough to count the rivets."""
    def paint(p):
        q = [(-30, 8.4), (-8, 8.4), (-8, -5.05), (-30, -5.05)]
        lay(p, q, [(0, '#f6f1ec'), (.42, '#dcd6d6'), (.6, '#b2adb8'), (1, '#5f5a6d')], (0, 8.4, 0, -5.1), 0)
        p.box(-30, 1.75, -8, 4.65, p.shade(0, 4.6, 0, 1.7, [(0, '#3b4870'), (1, '#28314f')]))
        p.box(-30, 1.28, -8, 1.55, RED)
        for x in np.arange(-29.4, -8, 3.34):
            p.line([(x, -5.1), (x, 8.5)], '#4d4859', .035, .8)
            for y in np.arange(-5, 8.4, .21):
                for o in (-.1, .1):
                    p.disc(x + o, y, .022, '#4d4859', .8)
        for y in (6.6, .3, -2.4):
            p.line([(-30, y), (-8, y)], '#4d4859', .035, .8)
            for x in np.arange(-30, -8, .21):
                p.disc(x, y + .1, .022, '#4d4859', .8)
        for n, x in enumerate(np.arange(-28.7, -8, 1.67)):
            p.box(x - .56, 2.42, x + .56, 3.98, '#d9d4d6', edge=INK, ew=.05, r=.42)
            p.box(x - .44, 2.55, x + .44, 3.85, p.shade(0, 3.85, 0, 2.55, [(0, '#ffe9b4'), (1, '#f0b364')]), edge='#8b8594', ew=.04, r=.33)
            if n in (0, 7, 9):
                p.box(x - .42, 2.95, x + .42, 3.84, '#efe6d6', r=.3)
                p.line([(x - .38, 2.96), (x + .38, 2.96)], '#a89f98', .03)
        p.line([(-30, 8.42), (-8, 8.42)], INK, .12)
        p.line([(-30, -5.05), (-8, -5.05)], INK, .16)
    return Art(-29.8, -5.3, -8.2, 8.6, 105, paint, grain=.05)


def twenty(p, x, y, w=.51, h=.13, dirt=0., turn=0.):
    """A bundle of bills from the side of its long edge, with a paper strap."""
    with p.at(x, y, turn):
        q = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
        p.poly(q, mix_hex('#cfd0ae', '#6f6a58', dirt), edge=INK, ew=.02)
        for k in range(1, 6):
            p.line([(-w / 2 + .01, h * k / 6), (w / 2 - .01, h * k / 6)], mix_hex('#7f8468', '#3f3b34', dirt), .008)
        p.box(-.06, -.004, .06, h + .004, mix_hex('#f4ead6', '#9a8a70', dirt), edge=INK, ew=.014)


def case(p, k=1.):
    """The open attache case, its inside towards us. Hinge at (0, 0), 1.6 ft wide."""
    lay(p, [(-.80, .02), (.80, .02), (.78, 1.02), (-.78, 1.02)], [(0, '#6a4632'), (1, '#4a2f24')], (0, 1, 0, 0), .035)
    p.box(-.71, .09, .71, .95, p.shade(0, .95, 0, .1, [(0, '#c99a72'), (1, '#8f6448')]), edge=INK, ew=.015)
    for x in (-.45, 0, .45):
        p.box(x - .19, .1, x + .19, .42, '#a87a58', edge='#5a3a2a', ew=.012)
    lay(p, [(-.80, 0), (.80, 0), (.90, -.52), (-.90, -.52)], [(0, '#3a2620'), (1, '#2a1b18')], (0, 0, 0, -.5), .035)
    lay(p, [(-.90, -.52), (.90, -.52), (.90, -.70), (-.90, -.70)], [(0, '#7d5440'), (1, '#4a2f24')], (0, -.5, 0, -.7), .035)
    p.box(-.13, -.68, .13, -.62, '#e0b45a', edge=INK, ew=.012)
    for x in (-.6, .6):
        p.box(x - .07, -.60, x + .07, -.52, '#e0b45a', edge=INK, ew=.012)
    for row, y in enumerate((-.10, -.24)):                                      # eight red sticks
        for n in range(4):
            x = -.62 + n * .20 - row * .02
            lay(p, [(x - .085, y - .13), (x + .085, y - .13), (x + .08, y + .17), (x - .08, y + .17)], [(0, '#f07a5a'), (.5, '#cf3f30'), (1, '#8a2024')], (x - .08, 0, x + .08, 0), .02)
            p.disc(x, y + .17, .08, '#f3c9a8', edge=INK, ew=.014, squash=.35)
    p.line([(-.74, -.20), (.12, -.20)], '#e9e2cc', .035)
    lay(p, [(.30, -.42), (.68, -.42), (.66, -.06), (.31, -.06)], [(0, '#5f7f9a'), (1, '#2f465c')], (0, 0, 0, -.4), .02)          # battery
    p.disc(.40, -.05, .035, '#e0b45a', edge=INK, ew=.012)
    p.disc(.57, -.05, .035, '#d9d4d6', edge=INK, ew=.012)
    for q, c in (([(-.62, .07), (-.55, .32), (-.1, .2), (.12, .42), (.40, -.03)], '#e8b23a'), ([(-.42, .07), (-.3, .22), (.1, .36), (.44, .3), (.57, -.03)], '#3f7fae'),
                 ([(-.22, .07), (-.1, .30), (.2, .1), (.32, .22), (.40, -.03)], '#d9d4d6'), ([(-.02, .07), (.1, .2), (.3, .32), (.6, .2), (.57, -.03)], '#cf3f30')):
        q = curve(q, 9, False)
        p.line(q, INK, .046)
        p.line(q, c, .026)


def sitting(p, x):
    """The man in the last row, looking towards the nose. x is his back."""
    limb(p, [(x - .5, 1.75), (x - 1.75, 1.85), (x - 1.95, .25)], [.62, .5, .34], *SUIT, .04)
    p.poly(curve([(x - 1.75, .26), (x - 2.1, .26), (x - 2.55, .08), (x - 2.5, 0), (x - 1.72, 0)], 5), '#5a382a', edge=INK, ew=.035)
    lay(p, curve([(x - .02, 1.6), (x + .02, 3.2), (x - .1, 4.05), (x - .45, 4.3), (x - .78, 4.05), (x - .92, 3.2), (x - .86, 1.6)], 7), [(0, SUIT[0]), (1, SUIT[1])], (0, 4.2, 0, 1.6), .045)
    p.poly(curve([(x - .5, 4.28), (x - .78, 4.05), (x - .9, 3.3), (x - .72, 3.35), (x - .58, 3.9)], 5), '#f4efe6', edge=INK, ew=.03)
    p.poly([(x - .74, 4.1), (x - .82, 4.02), (x - .93, 3.1), (x - .84, 3.0), (x - .76, 3.15)], '#1d1a24', edge=INK, ew=.02)          # the clip-on tie
    p.disc(x - .87, 3.5, .03, '#f1efe6')
    p.poly([(x - .3, 4.2), (x - .62, 4.16), (x - .62, 4.55), (x - .3, 4.55)], SKIN[1], edge=INK, ew=.025)
    head = [(.22, 5.0), (.16, 4.55), (-.06, 4.4), (-.32, 4.38), (-.42, 4.52), (-.42, 4.62), (-.50, 4.70), (-.42, 4.84), (-.42, 5.05), (-.28, 5.24), (0, 5.26)]
    lay(p, curve([(x - .42 + u, v) for u, v in head], 6), [(0, SKIN[0]), (1, SKIN[1])], (x - .8, 5, x, 4.5), .035)
    p.poly(curve([(x - .42 + u, v) for u, v in ((.24, 5.05), (.28, 4.78), (.18, 4.52), (.05, 4.54), (0, 4.82), (-.1, 4.98), (-.38, 5.08), (-.36, 5.26), (-.14, 5.37), (.1, 5.32))], 6), '#2a2228', edge=INK, ew=.03)
    p.disc(x - .43, 4.74, .07, SKIN[0], edge=INK, ew=.022)
    p.poly(curve([(x - .68, 4.89), (x - .88, 4.88), (x - .87, 4.75), (x - .70, 4.74)], 4), '#17141c')
    p.line([(x - .46, 4.85), (x - .7, 4.85)], '#17141c', .025)


def scene_case(f, i):
    half = .52 * (f.q[1][1] - f.q[1][0])
    go = f.k(1, half - .25, .75)
    x = -17.6
    f.view(mix(-19.4, -19.3, go), mix(3.3, 2.62, go), math.exp(mix(math.log(132), math.log(500), go)))
    storm(f, glow=(-20, 9, 9), k=.7)
    f.art(side())
    with f.world() as p:                                                     # she is behind the next window
        with p.clip([(-22.86 + .44 * u, 3.2 + .65 * v) for u, v in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))]):
            p.disc(-22.84, 3.1, .27, '#6d4a3a')
            p.box(-23.2, 2.2, -22.5, 2.8, '#6d4a3a', r=.2)
            p.poly(curve([(-23.1, 3.25), (-22.6, 3.25), (-22.64, 3.52), (-23.0, 3.5)], 5), '#8a2a2a')
    reach = mix(9.5, 9.5, go)
    with beam(f, cone(-19.0, mix(8.1, 6.4, go), -92 + 1.2 * math.sin(f.t * 1.7), reach, mix(50, 74, go)), warm='#ffd89a', glow=.2):
        with f.world() as p:
            p.box(-30, 0, -8, 8.4, p.shade(0, 8, 0, 0, [(0, '#ffe3a6'), (.5, '#f0bd7a'), (1, '#c4824e')]))
            for u in np.arange(-29.4, -8, 1.67):
                p.line([(u, 0), (u, 5.6)], '#cf935a', .04)
                p.box(u + .42, 2.45, u + 1.25, 3.85, '#5b5668', edge='#a8703c', ew=.05, r=.3)
                p.line([(u + .55, 3.3), (u + 1.1, 3.6)], '#8d8797', .04)
            p.box(-30, 5.6, -8, 6.9, p.shade(0, 6.9, 0, 5.6, [(0, '#fbf0d6'), (1, '#c79a6a')]), edge=INK, ew=.05)
            for u in np.arange(-28, -8, 2.83):
                p.line([(u, 5.6), (u, 6.9)], '#a87f56', .05)
                p.disc(u + 1.2, 5.6, .13, '#fffbe6', edge=INK, ew=.03)
            p.box(-30, -.4, -8, 0, INK)
            p.line([(-30, -.02), (-8, -.02)], CHALK, .04)
            p.box(-30, -5, -8, -.4, p.shade(0, 0, 0, -5, [(0, '#54403a'), (1, '#2a2024')]))
            for u in np.arange(-29, -8, 1.67):
                p.line([(u, -5.1), (u, -.4)], '#7b6152', .1)
            for u, w, h, c in ((-24.6, 2.2, 1.7, '#8a5a34'), (-22.2, 1.7, 2.2, '#5b6a78'), (-20.3, 2.4, 1.5, '#a8402f'), (-17.7, 1.9, 2.0, '#6d6a4a'), (-15.6, 2.2, 1.6, '#8a5a34')):
                p.box(u, -4.7, u + w, -4.7 + h, c, edge=INK, ew=.05, r=.14)
                p.line([(u + w * .35, -4.7 + h), (u + w * .35, -4.5 + h), (u + w * .65, -4.5 + h), (u + w * .65, -4.7 + h)], INK, .06)
            p.box(-30, -4.9, -8, -4.7, INK)
        with f.world() as p:
            seat(p, x - 5.0, 0, 1.)
            seat(p, x - 1.35, 0, 1.)
            sitting(p, x + .1)
            with p.at(x - 1.62, 2.55, -2):
                case(p)
            for s_ in (-1, 1):                                                # his hands on the rim
                p.poly(curve([(x - 1.62 + s_ * .86, 2.72), (x - 1.62 + s_ * .99, 2.62), (x - 1.62 + s_ * .97, 2.40), (x - 1.62 + s_ * .84, 2.38)], 5), SKIN[0], edge=INK, ew=.025)
                for n in range(3):
                    p.line([(x - 1.62 + s_ * .86, 2.64 - n * .08), (x - 1.62 + s_ * .94, 2.63 - n * .08)], INK, .012)
            limb(p, [(x - .30, 3.95), (x - .28, 3.0), (x - .62, 2.58)], [.44, .36, .24], *SUIT, .04)
    streaks(f, 80, 16, 90, a=.5, speed=3800, seed=3, w=3)
    paper(f)
    if f.since(1) < half - .2:
        word(f, 1, '1971', 540, 330, 190)


# --- line 3: what he wants ----------------------------------------------------------------
def reserve(p, k=0., pull=0.):
    """The chest pack from the front, in inches: 15.5 wide, 9.4 high, middle at (0, 0). k: how green the thread is. pull strains the flap."""
    q = curve([(-7.4, -4.6), (-7.8, -3.6), (-7.8, 3.6), (-7.3, 4.5), (7.3, 4.5), (7.8, 3.6), (7.8, -3.6), (7.4, -4.6), (0, -4.8)], 6)
    lay(p, q, [(0, '#a3a176'), (.5, '#82845c'), (1, '#4d5036')], (-4, 5, 5, -5), .24)
    with p.clip(q):
        for a in np.arange(-8, 8, .42):                                        # weave of the canvas
            p.line([(a, -5), (a, 5)], '#5b5d40', .035, .45)
        for a in np.arange(-5, 5, .42):
            p.line([(-8, a), (8, a)], '#b5b38a', .03, .35)
        for x in (-5.9, 5.9):
            p.line([(x, -5), (x, 5)], '#3c3d2b', .13)
            p.line([(x + .28, -5), (x + .28, 5)], '#d9d3b2', .06, .8)
    for x in (-3.6, 3.4):                                                      # carrying straps
        p.box(x - .55, 4.1, x + .55, 5.4, '#6d6f4c', edge=INK, ew=.14, r=.2)
        p.disc(x, 5.55, .62, None, edge='#d9d4d6', ew=.3)
        p.disc(x, 5.55, .8, None, edge=INK, ew=.08)
    lift = .22 * pull
    flap = curve([(-5.6, 1.7 + lift), (0, 2.0 + 2 * lift), (5.6, 1.7 + lift), (5.7, -1.5), (0, -1.75), (-5.7, -1.5)], 7)      # the flap that must fly open
    lay(p, flap, [(0, '#b3b084'), (1, '#6d6f4a')], (0, 2, 0, -1.8), .18)
    p.line(curve([(-5.2, 1.35 + lift), (0, 1.62 + 2 * lift), (5.2, 1.35 + lift)], 7, False), '#d9d3b2', .07, .8)
    for x in (-4.1, -1.35, 1.35, 4.1):
        p.disc(x, .1, .42, '#d9d4d6', edge=INK, ew=.1)
        p.disc(x, .1, .16, INK)
    for n in range(24):                                                       # stitches right across the edge of the flap
        x = -5.35 + n * .465
        y = -1.62 - .12 * (1 - (x / 5.6) ** 2)
        a, b = (x - .17, y + .5), (x + .17, y - .5)
        c, d = (x + .17, y + .5), (x - .17, y - .5)
        for u, v in ((a, b), (c, d)):
            if k > 0:
                p.line([u, v], INK, .26)
            p.line([u, v], WEB if k <= 0 else mix_hex(WEB, '#%02x%02x%02x' % tuple(int(w * 255) for w in CLUE), k), .13)


def handle(p, x=6.9, y=.4, turn=0.):
    """The steel ripcord handle, in inches."""
    with p.at(x, y, turn):
        q = curve([(0, 1.5), (2.5, 1.7), (3.1, .9), (3.1, -.9), (2.5, -1.7), (0, -1.5)], 6)
        p.poly(q, None, edge=INK, ew=.92)
        p.poly(q, None, edge='#e4dfdd', ew=.58)
        p.poly(q, None, edge='#a9a5af', ew=.16)


def backpack(p, x, y):
    """A main parachute standing up, 1.35 ft wide."""
    lay(p, curve([(x - .62, y), (x - .68, y + 1.6), (x - .5, y + 1.95), (x + .5, y + 1.95), (x + .68, y + 1.6), (x + .62, y)], 6), [(0, '#8f9a70'), (1, '#454c34')], (x - .5, y + 2, x + .4, y), .04)
    for v in (.45, .95, 1.45):
        p.line([(x - .66, y + v), (x + .66, y + v)], '#2d3322', .03)
        for u in (-.4, 0, .4):
            p.disc(x + u, y + v, .045, '#d9d4d6', edge=INK, ew=.014)
    for s_ in (-1, 1):
        q = curve([(x + s_ * .3, y + 1.9), (x + s_ * .42, y + 2.25), (x + s_ * .78, y + 1.9), (x + s_ * .8, y + .9), (x + s_ * .6, y + .3)], 7, False)
        p.line(q, INK, .16)
        p.line(q, WEB, .10)
        p.box(x + s_ * .78 - .1, y + 1.0, x + s_ * .78 + .1, y + 1.24, '#d9d4d6', edge=INK, ew=.025)


def ground(f, y=0., tone=('#a9a0aa', '#5f586b')):
    """Wet concrete with long reflections."""
    with f.world() as p:
        a = 1920 / f.z
        p.box(f.cx - 90, y - a, f.cx + 90, y, p.shade(0, y, 0, y - .8 * a, [(0, tone[0]), (1, tone[1])]))


def scene_wants(f, i):
    t = f.t
    two = f.k(2, .5 * (f.q[2][1] - f.q[2][0]), .6)
    f.view(mix(-.05, 0, two), mix(1.35, 1.25, two), mix(260, 176, two))
    f.sky([(-6, '#5f586b'), (.8, '#b9afb6'), (3.4, '#c9bfbf'), (8, '#6d6679')])
    with f.world() as p:
        p.lamp(0, 2.4, 6, '#fbe9d2', .5)
        for x in (-3.2, -1.9, 2.3, 3.4):                                        # lamps of the apron
            p.line([(x, .7), (x, 4.0)], '#8b8394', .05)
            p.lamp(x, 4.05, .8, '#fff2cc', .8)
            p.disc(x, 4.05, .07, '#fffbe6')
    f.art(whole(), 3.9, 1.95, scale=.088, tone=(.95, .93, .98))
    mist(f, '#cfc7cb', .75, .28, .72, seed=5, drift=30)
    ground(f, .62)
    with f.world() as p:
        for x in (-3.2, -1.9, 2.3, 3.4):
            p.poly([(x - .1, .62), (x + .1, .62), (x + .25, -2.4), (x - .25, -2.4)], p.shade(0, .6, 0, -2.4, [(0, '#fff2cc', .4), (1, '#fff2cc', 0)]))
        for k in range(16):                                                    # rain rings on the concrete
            u = (t * 1.5 + k * .37) % 1
            x, y = -3 + (k * 1.31) % 6, .3 - (k * .77) % 3.4
            p.disc(x, y, .05 + .28 * u, None, edge='#efe6e2', ew=.014, a=.6 * (1 - u), squash=.3)
        p.disc(0, -.35, 3.0, '#3a3546', .45, squash=.1)
        # the cart
        for x in (-2.1, 2.1):
            p.disc(x, -.35, .42, '#2b2832', edge=INK, ew=.05)
            p.disc(x, -.35, .17, '#d9a83e', edge=INK, ew=.03)
        lay(p, [(-3.1, 0), (3.1, 0), (3.1, -.26), (-3.1, -.26)], [(0, '#e8b23a'), (1, '#a8701f')], (0, 0, 0, -.26), .05)
        for x in np.arange(-2.9, 3.1, .5):
            p.disc(x, -.13, .03, '#6d4714')
        backpack(p, -1.72, 0)
        backpack(p, 1.72, 0)
        with p.at(-1.42, .36, 4, 1 / 12):
            reserve(p)
            handle(p)
        # the bag, still closed
        sack(p)
        with p.at(1.36, .36, -5, 1 / 12):
            reserve(p)
            handle(p)
    on = f.k(2, .15, .35)
    with beam(f, cone(-3.4, 3.7, -40 + 1. * math.sin(t * 2), 24 * on + .01, 25), warm='#ffd89a', glow=.24):
        with f.world() as p:
            p.box(-4, -.0, 4, 4, p.shade(-3, 3, 1.4, 0, [(0, '#ffe3a6'), (1, '#e2a766')]))
            p.box(-4, -4, 4, 0, '#a87a5c')
            backpack(p, -1.72, 0)
            with p.at(-1.42, .36, 4, 1 / 12):
                reserve(p)
                handle(p)
            sack(p, True)
            lay(p, [(-3.1, 0), (3.1, 0), (3.1, -.26), (-3.1, -.26)], [(0, '#ffd35a'), (1, '#c98a2a')], (0, 0, 0, -.26), .05)
            with p.at(1.36, .36, -5, 1 / 12):
                reserve(p)
                handle(p)
    streaks(f, 70, 100, 80, a=.5, speed=2400, seed=3, w=3)
    paper(f)
    word(f, 2, '$200,000', 540, 350, 170, until=None) if two < .5 else word(f, 2, '4 PARACHUTES', 540, 350, 130, delay=.5 * (f.q[2][1] - f.q[2][0]) + .2)


def sack(p, open_=False):
    """A canvas bank bag, 1.4 ft wide: 10,000 bills weigh 21 pounds."""
    q = curve([(-.62, 0), (-.74, .5), (-.62, .98), (-.2, 1.16), (-.16, 1.3), (-.34, 1.55), (0, 1.5), (.34, 1.56), (.16, 1.3), (.2, 1.16), (.62, .98), (.74, .5), (.62, 0)], 7)
    if not open_:
        lay(p, q, [(0, '#f0e2bd'), (.5, '#d4bd8c'), (1, '#94784f')], (-.5, 1.3, .5, 0), .05)
        for a in ([(-.4, .95), (-.5, .5), (-.42, .12)], [(.05, 1.05), (.12, .6), (.02, .15)], [(.45, .9), (.52, .5), (.4, .1)]):
            p.line(curve(a, 6, False), '#94784f', .03)
    else:
        p.poly(q, '#6d4a32')
        with p.clip(q):
            for r_ in range(8):
                for c in range(3):
                    twenty(p, -.5 + c * .52 + (.2 if r_ % 2 else -.06), .03 + r_ * .135, turn=(c * 7 + r_ * 5) % 5 - 2)
        ink(p, q, .075)
        p.poly(q, None, edge=CHALK, ew=.018)
    for y in (1.18, 1.24):
        p.line(curve([(-.2, y), (0, y - .05), (.2, y)], 6, False), INK, .07)
        p.line(curve([(-.2, y), (0, y - .05), (.2, y)], 6, False), '#8a5a34', .04)


# --- line 4: Seattle ------------------------------------------------------------------------
def walker(p, x, y, h, tone, t, umbrella=None, seed=0):
    """Somebody from behind, walking away, 1 unit = h."""
    b = .012 * abs(math.sin(t * 6 + seed))
    with p.at(x, y + b * h, 0, h):
        for s_ in (-1, 1):
            u = .02 * math.sin(t * 6 + seed) * s_
            p.line([(s_ * .055, .34), (s_ * .05, .03 + max(0, u))], INK, .085)
            p.line([(s_ * .055, .34), (s_ * .05, .03 + max(0, u))], '#3a3546', .062)
        q = curve([(-.10, .82), (-.17, .74), (-.19, .5), (-.18, .24), (.18, .24), (.19, .5), (.17, .74), (.10, .82)], 6)
        lay(p, q, [(0, mix_hex(tone, '#ffffff', .18)), (1, mix_hex(tone, '#1d1a24', .4))], (-.1, .8, .1, .24), .014)
        p.line([(0, .74), (0, .26)], mix_hex(tone, '#1d1a24', .5), .007)
        p.disc(0, .895, .07, ('#4a3324', '#2a2228', '#8a6242', '#b9afb6')[seed % 4], edge=INK, ew=.013)
        if umbrella:
            p.line([(.14, .6), (.14, 1.12)], INK, .016)
            q = curve([(-.26, .98), (-.1, 1.12), (.14, 1.17), (.38, 1.12), (.54, .98), (.4, 1.0), (.28, .97), (.14, 1.0), (.0, .97), (-.12, 1.0)], 5)
            lay(p, q, [(0, mix_hex(umbrella, '#ffffff', .2)), (1, umbrella)], (0, 1.2, 0, .95), .014)
            for x0 in (-.12, .14, .4):
                p.line([(.14, 1.17), (x0, .99)], INK, .006, .7)


def scene_leave(f, i):
    t, u = f.t, f.since(3)
    f.view(-46.5 + .5 * u, -3.4, 12.2, 860)
    f.sky([(-60, '#5f586b'), (-9, '#b9afb6'), (16, '#d3c9c6'), (60, '#6d6679')])
    with f.world() as p:
        p.lamp(-40, 12, 60, '#fbe9d2', .5)
        for x, h, w in ((-92, 22, 26), (-66, 16, 30), (-18, 20, 22), (-2, 14, 20)):            # the terminal
            p.box(x, -9, x + w, h, '#a69dab')
            for y in np.arange(h - 5, -4, -5):
                for a in np.arange(x + 2, x + w - 2, 3.2):
                    p.box(a, y, a + 1.9, y + 2.2, '#f4dfae', .55)
        p.box(-52, 0, -46, 40, '#9a91a2')
        p.poly([(-56, 40), (-42, 40), (-44, 48), (-54, 48)], '#9a91a2')
        p.box(-55, 41.6, -43, 46, '#f4dfae', .7)
    mist(f, '#cfc7cb', .8, .02, .6, seed=5, drift=22)
    ground(f, -9.1)
    with f.world() as p:
        p.disc(-34, -9.6, 60, '#3a3546', .4, squash=.05)
    f.art(whole())
    with beam(f, cone(-90, 44, -50 + 1.1 * math.sin(t * 1.4), 190, 38), warm='#ffd89a', glow=.22):
        with f.world() as p:
            p.box(-100, -70, 40, 60, p.shade(-88, 46, -30, -10, [(0, '#fff3cf', .85), (1, '#f0c38a', .35)]))
        f.art(whole(), flash=.1)
        f.art(cabin())
        with f.world() as p:
            for k in range(9):                                                  # the last ones in the aisle
                x = -30 - ((k * 6.1 + u * 5.2) % 52)
                p.person(x, 0, 5.6, ('#3f3a4c', '#7a3a34', '#4f5f78', '#6d6a4a')[k % 4], step=.7 * math.sin(t * 7 + k), face=-1)
            p.person(-17.0, 1.05, 4.6, '#1d1a24', face=-1)
    with f.world() as p:                                                       # front stairs on a truck
        p.poly([(-83.6, -.1), (-80.6, -.1), (-94.5, -9.0), (-97.8, -9.0)], '#d9a83e', edge=INK, ew=.22)
        for k in range(10):
            p.line([(-83.4 - 1.42 * k, -.5 - .9 * k), (-80.9 - 1.42 * k, -.5 - .9 * k)], INK, .12)
        for k in range(5):
            w = (k / 5 + u * .16) % 1
            walker(p, mix(-82.4, -96, w), mix(-.2, -9, w), 5.7, ('#7a3a34', '#4f5f78', '#8a7a5a', '#5b5668', '#a8653c')[k], t, None, k)
    mist(f, '#d9d1d2', .5, .5, .8, seed=8, drift=50)
    with f.world() as p:                                                       # people close to us, walking away from the airplane's door
        for k, (x, h, tone, umb) in enumerate(((-74, 31, '#5b5668', '#a5302c'), (-55.5, 36, '#8a6a4a', None), (-38.0, 33, '#3f4f6a', '#2f3a5c'), (-19, 37, '#7a3a34', '#d9a83e'))):
            walker(p, -46 + (x + 46) * 1.08 - .9 * u, -84 - .5 * u, h * 1.62, tone, t, umb, k + 2)
    streaks(f, 90, 100, 90, a=.5, speed=2600, seed=3, w=3)
    paper(f)
    word(f, 3, 'SEATTLE', 540, 300, 150)


# --- line 5: the cockpit ---------------------------------------------------------------------
@functools.lru_cache(None)
def nose():
    return Art(-96.5, -9.6, -75, 9, 66, lambda p: skin_paint(p, False), grain=.05)


def pilot(p, x, y, tone='#e9e4dc', cap=True, reach_=0.):
    """Side view, looking left, seen a little from behind; hip at (x, y)."""
    p.poly(curve([(x + .2, y - .6), (x + .55, y + .2), (x + .75, y + 2.7), (x + .4, y + 2.8), (x + .1, y + .3), (x - 1.4, y), (x - 1.4, y - .5)], 6), '#4f5f78', edge=INK, ew=.07)
    limb(p, [(x, y + .2), (x - 1.5, y + .25), (x - 1.9, y - 1.2)], [.62, .5, .36], '#3a4562', '#232b40', .06)
    lay(p, curve([(x + .32, y), (x + .3, y + 1.5), (x + .1, y + 2.35), (x - .3, y + 2.4), (x - .6, y + 1.6), (x - .55, y)], 7), [(0, tone), (1, '#a89f98')], (0, y + 2.4, 0, y), .06)
    limb(p, [(x - .1, y + 2.1), (x - .55, y + 1.25), (x - 1.5, y + 1.45 + reach_)], [.44, .36, .26], tone, '#b9afa6', .05)
    p.box(x - .2, y + 2.12, x + .18, y + 2.26, '#2a2f44', edge=INK, ew=.03)
    p.disc(x - 1.62, y + 1.5 + reach_, .15, SKIN[0], edge=INK, ew=.04)
    lay(p, curve([(x + .22, y + 3.1), (x + .1, y + 2.55), (x - .25, y + 2.45), (x - .45, y + 2.62), (x - .52, y + 2.85), (x - .42, y + 3.3), (x - .1, y + 3.42)], 6), [(0, SKIN[0]), (1, SKIN[1])], (0, y + 3.4, 0, y + 2.4), .05)
    p.poly(curve([(x + .26, y + 3.2), (x + .2, y + 2.72), (x + .02, y + 2.75), (x - .08, y + 3.05), (x - .42, y + 3.2), (x - .3, y + 3.45), (x, y + 3.5)], 6), '#4a3324', edge=INK, ew=.04)
    p.line([(x + .02, y + 3.45), (x + .02, y + 2.9)], INK, .1)
    p.disc(x + .02, y + 2.86, .16, '#2b2832', edge=INK, ew=.03)


def scene_cockpit(f, i):
    t, n = f.t, f.q[4][1] - f.q[4][0]
    if f.since(4) < .56 * n:
        on = f.k(4, .55, .3)
        f.view(-88.4, 2.4, 62 + 4 * cl(f.since(4) / 2))
        f.shake(1.2)
        storm(f, glow=(-88, 6, 15), k=.6)
        below_near(f, -7)
        f.art(nose())
        if on > 0:
            with beam(f, cone(-79.6, 6.8, 206 + math.sin(t * 2.1), 60 * on, 56), warm='#ffd89a', glow=.24):
                with f.world() as p:
                    p.box(-120, -30, -70, 30, p.shade(-80, 6, -97, -2, [(0, '#ffe3a6', .9), (1, '#e9b47e', .5)]))
                    p.poly(BODY, '#a8653c')
                    with p.clip(BODY):
                        p.box(-96, .2, -78, 9, p.shade(-79, 7, -92, 1, [(0, '#ffd894'), (1, '#b9764a')]))
                        p.box(-96, -6, -78, .2, '#3a2a2c')
                        for x in np.arange(-94, -78, 1.4):
                            p.line([(x, -5), (x, .1)], '#7b6152', .12)
                        p.poly([(-90.2, 3.9), (-88.7, 4.2), (-88.4, .2), (-91.8, .2)], '#4a4654', edge=INK, ew=.1)       # instrument panel
                        for y in (3.4, 2.6, 1.8):
                            p.disc(-89.0 + .1 * (3.4 - y), y, .24, '#f4ead6', edge=INK, ew=.05)
                        p.box(-87.8, 7.0, -83.8, 7.9, '#4a4654', edge=INK, ew=.1, r=.2)
                        for k in range(9):
                            p.disc(-87.4 + k * .42, 7.2, .09, ('#ffcf5a', '#e2603c', '#f4ead6')[k % 3])
                        p.box(-82.4, .2, -78.6, 6.8, '#5b4a48', edge=INK, ew=.1)                                # the engineer's wall of dials
                        for r_ in range(5):
                            for c in range(4):
                                p.disc(-81.9 + c * .82, 6.1 - r_ * .85, .3, '#f4ead6', edge=INK, ew=.06)
                                a = 1.2 * r_ + c
                                p.line([(-81.9 + c * .82, 6.1 - r_ * .85), (-81.9 + c * .82 + .22 * math.cos(a), 6.1 - r_ * .85 + .22 * math.sin(a))], RED, .05)
                    pilot(p, -86.9, 1.5, '#cfc7bd')
                    pilot(p, -85.7, 1.3, reach_=.1)
                    p.line([(-88.0, .4), (-87.9, 2.4)], INK, .16)
                    p.line(curve([(-88.4, 3.0), (-87.7, 2.4), (-87.5, 3.1)], 6, False), INK, .2)
                    p.line([(-95, .2), (-78, .2)], INK, .3)
                    p.line([(-95, .34), (-78, .34)], CHALK, .06)
                    q = curve(CROWN, 6, False)[:36]
                    p.line(q, INK, .4)
                    p.line(q, CHALK, .08)
        with f.world() as p:                                                    # wipers
            for a, b in (((-89.4, 4.5), (-88.7 + .3 * math.sin(t * 9), 5.8)), ((-88.0, 4.5), (-87.4 + .3 * math.sin(t * 9), 6.0))):
                p.line([a, b], INK, .09)
        streaks(f, 110, 14, 100, a=.6, speed=3600, seed=3, w=3)
        paper(f)
        word(f, 4, '7:42 P.M.', 540, 330, 160)
        return
    # very close: the lamp
    u = f.since(4) - .56 * n
    f.view(.0, .4, 122 + 8 * cl(u / 1.5))
    f.sky([(-9, '#2f2a36'), (9, '#4a4452')])
    dials = [(-2.7, 4.0, 1.25), (0, 4.0, 1.25), (2.7, 4.0, 1.25), (-3.1, -3.6, .95), (3.1, -3.6, .95)]

    def board(p, lit):
        p.box(-5, -9, 5, 9, p.shade(0, 7, 0, -8, [(0, '#c08a5c'), (1, '#7a4c36')]) if lit else p.shade(0, 7, 0, -8, [(0, '#5d5768'), (1, '#37323f')]))
        for x, y in ((-4, 2.2), (4, 2.2), (-4, -1.9), (4, -1.9), (-4, 6), (4, 6), (-4, -6), (4, -6)):
            p.disc(x, y, .17, '#a9a5af', edge=INK, ew=.05)
            p.line([(x - .11, y - .07), (x + .11, y + .07)], INK, .05)
        for k, (x, y, r_) in enumerate(dials):
            p.disc(x, y, r_, '#2b2832', edge=INK, ew=.12)
            p.disc(x, y, r_ * .86, '#fbeed0' if lit else '#a89fa8', edge=INK, ew=.04)
            for a in np.linspace(-.8, 3.9, 13):
                p.line([(x + r_ * .66 * math.cos(a), y + r_ * .66 * math.sin(a)), (x + r_ * .8 * math.cos(a), y + r_ * .8 * math.sin(a))], INK, .05)
            a = 2.3 - k * .5 + .05 * math.sin(t * 7 + k)
            p.line([(x, y), (x + r_ * .68 * math.cos(a), y + r_ * .68 * math.sin(a))], RED, .1)
            p.disc(x, y, .13, INK)
        for x in (-1.1, 0, 1.1):                                                # switches
            p.box(x - .28, -4.5, x + .28, -3.3, '#8d8794', edge=INK, ew=.06, r=.12)
            p.line([(x, -3.9), (x, -3.2 if x else -4.5)], INK, .26)
            p.line([(x, -3.9), (x, -3.2 if x else -4.5)], '#e4dfdd', .16)
        p.box(-2.2, -1.95, 2.2, -.95, '#1d1a24', edge=INK, ew=.06, r=.1)
        p.disc(0, .55, 1.12, '#a9a5af' if not lit else '#d8b48a', edge=INK, ew=.1)
        p.disc(0, .55, .86, p.shade(-.4, 1.2, .5, -.2, [(0, '#fff6d8'), (.4, '#ffc24a'), (1, '#d9731f')]), edge=INK, ew=.07)
        for a in np.linspace(0, math.pi, 6, endpoint=False):
            p.line([(.8 * math.cos(a), .55 + .8 * math.sin(a)), (-.8 * math.cos(a), .55 - .8 * math.sin(a))], '#e08a2a', .035, .7)
    with f.world() as p:
        board(p, False)
    with beam(f, cone(0, 1.3, -90 + 1.5 * math.sin(t * 2), 12, 74), warm='#ffc870', glow=.36):
        with f.world() as p:
            board(p, True)
    with f.world() as p:
        p.lamp(0, .55, 3.6, '#ffc24a', .55 + .2 * math.sin(t * 9))
    if not f.clean:
        x, y = f.px(0, -1.64)
        f.s.text('AFT STAIRS', x, y, 66, mix_hex('#fff0c4', '#fff0c4', 0), outline=0, shadow=False)
    paper(f)


def below_near(f, y):
    bank(f, y, '#a79fae', '#8f8799', 3, 3.4, 5)
    mist(f, '#cfc6cb', .5, .6, .95, seed=5, drift=90)
    bank(f, y - 3.2, '#7d758e', '#5f586f', 8, 4.6, 9)


# --- line 6: from behind ------------------------------------------------------------------------
@functools.lru_cache(None)
def rear():
    """Seen from straight behind: the middle of the fuselage is (0, 0)."""
    def paint(p):
        for s_ in (-1, 1):                                                      # wings, flaps down, wheels
            lay(p, [(s_ * 4, -3.6), (s_ * 54, -.4), (s_ * 54, .1), (s_ * 4, -1.4)], [(0, '#cfcad0'), (1, '#77728a')], (0, -.5, 0, -3.8), .14)
            for a, b in ((6.4, 13), (14, 24), (25, 34)):
                y0, y1 = -3.4 + a * .062, -3.4 + b * .062
                lay(p, [(s_ * a, y0), (s_ * b, y1), (s_ * b, y1 - 1.5), (s_ * a, y0 - 1.9)], [(0, '#aaa5b0'), (1, '#5d586e')], (0, y1, 0, y0 - 1.9), .12)
            p.line([(s_ * 9.4, -3.4), (s_ * 9.4, -10)], INK, .95)
            p.line([(s_ * 9.4, -3.4), (s_ * 9.4, -10)], '#b9b4bd', .62)
            for o in (-.95, .95):
                p.box(s_ * 9.4 + o - .62, -11.4, s_ * 9.4 + o + .62, -7.4, '#2b2832', edge=INK, ew=.14, r=.45)
                p.line([(s_ * 9.4 + o, -11), (s_ * 9.4 + o, -7.8)], '#4a4654', .1)
            p.disc(s_ * 53.6, -.1, .5, '#e2603c' if s_ < 0 else '#7fb8a0')
        body = [(6.35 * math.cos(a), 6.65 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
        lay(p, body, [(0, '#f6f1ec'), (.5, '#cfcad0'), (1, '#676274')], (-3, 7, 2, -7), .2)
        with p.clip(body):
            p.box(-7, .2, 7, 2.0, NAVY)
            p.box(-7, -.25, 7, -.02, RED)
            for k in range(5):
                p.disc(0, .8, 5.6 - .95 * k, None, edge='#5d586a', ew=.05, a=.7)
            for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
                p.line([(1.8 * math.cos(a), .8 + 1.8 * math.sin(a)), (7 * math.cos(a), .8 + 7 * math.sin(a))], '#5d586a', .04, .6)
        for s_ in (-1, 1):                                                      # engines on both sides
            lay(p, [(s_ * 5.4, .2), (s_ * 7.6, .6), (s_ * 7.6, 1.9), (s_ * 5.2, 2.2)], [(0, '#d9d4d6'), (1, '#8d8794')], (0, 2, 0, 0), .12)
            x, y = s_ * 9.0, 1.1
            p.disc(x, y, 2.4, p.shade(x - 1, y + 2.4, x + 1, y - 2.4, [(0, '#f4efea'), (1, '#6b6678')]), edge=INK, ew=.2)
            for q in (2.05,):
                p.disc(x, y, q, None, edge='#5d586a', ew=.05)
            p.disc(x, y, 1.62, '#4a4450', edge=INK, ew=.14)
            p.disc(x, y, 1.2, '#1d1a25')
            p.disc(x, y, .55, '#6d6779', edge=INK, ew=.08)
            for a in np.linspace(0, 2 * math.pi, 10, endpoint=False):
                p.line([(x + .55 * math.cos(a), y + .55 * math.sin(a)), (x + 1.2 * math.cos(a), y + 1.2 * math.sin(a))], '#4a4654', .08)
        lay(p, curve([(-2.4, 5.8), (-2.2, 8.0), (-1.2, 9.4), (0, 9.8), (1.2, 9.4), (2.2, 8.0), (2.4, 5.8)], 6), [(0, '#f1ece8'), (1, '#a39dab')], (-2, 9, 2, 6), .16)
        lay(p, [(-.92, 7.2), (-.52, 21), (.52, 21), (.92, 7.2)], [(0, '#c94236'), (.5, RED), (1, '#6d2028')], (-.9, 0, .9, 0), .16)
        for y in (10, 13, 16, 19):
            p.line([(-.8, y), (.8, y)], '#5b1a22', .07)
        lay(p, [(-17.9, 20.3), (-.6, 21.5), (.6, 21.5), (17.9, 20.3), (17.9, 19.9), (.7, 20.4), (-.7, 20.4), (-17.9, 19.9)], [(0, '#efe9e4'), (1, '#77728a')], (0, 21.5, 0, 19.9), .15)
        for s_ in (-1, 1):
            for a, b in ((1.4, 8.6), (9.2, 17)):
                p.line([(s_ * a, 20.55 - a * .025), (s_ * b, 20.55 - b * .035)], '#5d586a', .1)
        p.disc(0, 21.0, .85, '#e4dfdd', edge=INK, ew=.14)
        p.disc(0, 2.6, 1.95, p.shade(-1, 4.5, 1, .6, [(0, '#e9e4e0'), (1, '#77728a')]), edge=INK, ew=.17)         # exhaust of the middle engine
        p.disc(0, 2.6, 1.55, '#4a4450', edge=INK, ew=.1)
        p.disc(0, 2.6, 1.15, '#1d1a25')
        p.disc(0, 2.6, .5, '#6d6779', edge=INK, ew=.07)
    return Art(-30, -12, 30, 23, 34, paint, grain=.05)


def ladder(p, drop):
    """The stairs from behind, coming towards us. drop 1 is down, 0 is shut."""
    y0, y1, w0, w1 = -1.4, mix(-3.2, -11.2, drop), 1.35, mix(1.5, 2.35, drop)
    at = lambda u: (mix(w0, w1, u), mix(y0, y1, u ** 1.25))
    p.poly([(-w0, y0), (w0, y0), (w1, y1), (-w1, y1)], p.shade(0, y0, 0, y1, [(0, '#ffe6ac'), (1, '#d99a5c')]), edge=INK, ew=.14)
    for k in range(12):
        w, y = at(k / 11.5)
        w2, y2 = at((k + .62) / 11.5)
        p.poly([(-w * .86, y), (w * .86, y), (w2 * .86, y2), (-w2 * .86, y2)], '#fff3cf', edge=INK, ew=.05 + .004 * k)
        p.poly([(-w2 * .86, y2), (w2 * .86, y2), (w2 * .86, y2 - .06 - .02 * k), (-w2 * .86, y2 - .06 - .02 * k)], '#7a4c36')
    for s_ in (-1, 1):
        rail = [(s_ * w0, y0 + 1.5), (s_ * w1 * 1.02, y1 + 3.4 * max(.3, drop)), (s_ * w1 * 1.06, y1 + .2)]
        for u in (.25, .5, .75, .98):
            w, y = at(u)
            p.line([(s_ * w, y), (s_ * mix(w0, w1 * 1.02, u), mix(y0 + 1.5, y1 + 3.4 * max(.3, drop), u))], INK, .13)
            p.line([(s_ * w, y), (s_ * mix(w0, w1 * 1.02, u), mix(y0 + 1.5, y1 + 3.4 * max(.3, drop), u))], '#f6f1ea', .06)
        p.line(rail, INK, .32)
        p.line(rail, '#f6f1ea', .18)


def scene_bump(f, i):
    t, u = f.t, f.since(5)
    n = f.q[5][1] - f.q[5][0]
    hit = u - .60 * n                                                            # the bump
    k = math.exp(-2.6 * hit) * math.cos(hit * 15) if hit > 0 else 0
    drop = 1 - .42 * max(0, k) - (.05 * math.sin(t * 6))
    f.view(0, 5.0 + .5 * k, 25.5 + .8 * cl(u / 2))
    f.shake(1.5 + 9 * abs(k))
    f.sky([(-36, '#5f5a6e'), (-10, '#8f8797'), (6, '#d3c8c3'), (26, '#8d8696'), (50, '#544f64')])
    with f.world() as p:
        p.lamp(0, 4, 34, '#fbe9d2', .7)
    mist(f, '#b9b0bd', .5, -.1, .7, seed=7, drift=40)
    bank(f, -13, '#89819a', '#6d667d', 8, 9.5, 1.5)
    mist(f, '#a49cab', .4, .62, 1.0, seed=8, drift=30)
    bank(f, -22, '#645d75', '#474254', 12, 12.5, 2.6)
    f.art(rear())
    sway = .8 * math.sin(t * 2.6)
    with beam(f, [(-1.5, -.9), (1.5, -.9), (12 + sway, -40), (-12 + sway, -40)], warm='#ffd89a', glow=.34):
        with f.world() as p:
            p.box(-40, -50, 40, 10, p.shade(0, -1, 0, -34, [(0, '#fff0c4', .98), (.35, '#f0c38a', .8), (1, '#c99a86', .25)]))
            p.poly([(-1.5, -.9), (1.5, -.9), (3.0, -5.4), (-3.0, -5.4)], p.shade(0, -.9, 0, -5.5, [(0, '#c4824e'), (1, '#ffe3a6', .0)]))
            for q in range(26):                                                  # rain that crosses the light
                a = (q * .137 + t * (1.1 + .3 * (q % 3))) % 1
                x = (-1 if q % 2 else 1) * ((q * 2.3) % 9 + .5)
                y = -2 - 34 * a
                p.line([(x * (.3 + a), y), (x * (.32 + a * 1.04), y - 1.6)], '#fffbe6', .1, .8)
            ladder(p, drop)
            if hit < 0:                                                          # his back, on the last steps
                w = mix(0, 1, cl((u + .2) / 1.2))
                y = mix(-6.6, -10.4, w)
                h = mix(6.0, 7.0, w)
                with p.at(.15 * math.sin(t * 5), y, 0, h / 6):
                    limb(p, [(-.32, 2.9), (-.34, .3)], [.62, .42], *SUIT, .06)
                    limb(p, [(.32, 2.9), (.34, .3)], [.62, .42], *SUIT, .06)
                    lay(p, curve([(-.45, 4.9), (-.95, 4.5), (-1.0, 3.2), (-1.2, 1.4), (0, 1.1), (1.2, 1.4), (1.0, 3.2), (.95, 4.5), (.45, 4.9)], 6), [(0, '#a3937f'), (1, COAT[1])], (0, 5, 0, 1), .07)
                    lay(p, curve([(-.66, 2.9), (-.7, 4.4), (-.5, 4.75), (.5, 4.75), (.7, 4.4), (.66, 2.9)], 6), [(0, '#8f9a70'), (1, '#454c34')], (0, 4.7, 0, 2.9), .07)
                    for v in (3.3, 3.8, 4.3):
                        p.line([(-.66, v), (.66, v)], '#2d3322', .05)
                    p.box(-.2, 4.8, .2, 5.2, SKIN[1], edge=INK, ew=.04)
                    p.disc(0, 5.5, .44, '#2a2228', edge=INK, ew=.05, squash=1.08)
            elif hit < 1.2:
                p.line(curve([(1.9, -9.6 + 3 * (1 - drop)), (2.6 + .4 * math.sin(t * 14), -11.5), (2.0 + .8 * math.sin(t * 11), -13.6)], 8, False), INK, .22)     # a strap in the wind
                p.line(curve([(1.9, -9.6 + 3 * (1 - drop)), (2.6 + .4 * math.sin(t * 14), -11.5), (2.0 + .8 * math.sin(t * 11), -13.6)], 8, False), WEB, .12)
    streaks(f, 110, 78, 90, a=.55, speed=2800, seed=3, w=3)
    paper(f)
    word(f, 5, '8:12 P.M.', 540, 250, 130) if hit < 0 else word(f, 5, 'GONE', 540, 270, 190, delay=.60 * n)


# --- lines 7 and 8: paper -----------------------------------------------------------------------
@functools.lru_cache(None)
def page():
    """A newspaper, in inches. No real paper: only the legend."""
    def paint(p):
        p.poly([(-7.7, -11.2), (7.6, -11.0), (7.7, 11.2), (-7.6, 11.0)], p.shade(-7, 11, 7, -11, [(0, '#efe7d6'), (1, '#cfc3ac')]), edge=INK, ew=.12)
        r = np.random.default_rng(4)
        p.line([(-6.9, 10.1), (6.9, 10.1)], INK, .06)
        p.line([(-6.9, 9.3), (6.9, 9.3)], INK, .03)
        for x in np.arange(-6.6, 6.4, 1.9):
            p.line([(x, 9.7), (x + 1.3, 9.7)], '#6d6458', .12)
        x0, y0, x1, y1 = -4.6, -5.4, 4.6, 3.6                                    # the picture: a man without a face
        p.box(x0, y0, x1, y1, '#b9ad98', edge=INK, ew=.08)
        for a in np.arange(x0 + .1, x1, .28):                                    # printed dots
            for b in np.arange(y0 + .1, y1, .28):
                p.disc(a, b, .045 + .05 * cl((b - y0) / 9), '#6d6458', .8)
        man_ = curve([(-3.9, -5.4), (-3.4, -2.8), (-1.2, -1.7), (-.8, -1.2), (-1.35, .2), (-1.4, 1.5), (-.7, 2.6), (.7, 2.6), (1.4, 1.5), (1.35, .2), (.8, -1.2), (1.2, -1.7), (3.4, -2.8), (3.9, -5.4)], 7)
        p.poly(man_, '#2b2622')
        p.poly([(-.7, -1.6), (0, -3.2), (.7, -1.6), (0, -2.0)], '#efe7d6')
        p.poly([(-.18, -2.1), (.18, -2.1), (.3, -4.6), (0, -5.2), (-.3, -4.6)], '#16110f')
        p.poly(curve([(-1.15, .75), (-.2, .8), (0, .62), (.2, .8), (1.15, .75), (1.0, .15), (.3, .12), (0, .45), (-.3, .12), (-1.0, .15)], 5), '#efe7d6')
        for col_ in range(5):                                                    # columns
            a = -6.9 + col_ * 2.85
            for n, y in enumerate(np.arange(-6.2, -10.6, -.3)):
                p.line([(a, y), (a + (2.45 if n % 6 != 5 else 1.1 + r.random()), y)], '#6d6458', .09, .85)
        for a in (-6.9, 5.1):
            for y in np.arange(3.4, -5.4, -.3):
                p.line([(a, y), (a + 1.8, y)], '#6d6458', .09, .85)
        p.line([(-7.6, .25), (7.6, .1)], '#a89b84', .07)                          # the fold
    return Art(-8, -11.6, 8, 11.6, 80, paint, grain=.05)


@functools.lru_cache(None)
def ticket():
    """The ticket: red carbon on pale paper, in inches, 7.6 wide."""
    def paint(p):
        p.box(-3.8, -1.75, 3.8, 1.75, p.shade(0, 1.75, 0, -1.75, [(0, '#fdf6e4'), (1, '#e9d9b4')]), edge=INK, ew=.05, r=.08)
        p.box(-3.8, 1.18, 3.8, 1.75, '#b8433a', edge=INK, ew=.05, r=.08)
        for x in np.arange(-3.5, 3.6, .22):
            p.disc(x, -1.55, .035, '#8a7a5a')
        for x0, x1, y0, y1 in ((-3.5, 1.2, .1, .95), (1.4, 3.5, .1, .95), (-3.5, -1.2, -1.25, -.12), (-1.0, 1.2, -1.25, -.12), (1.4, 3.5, -1.25, -.12)):
            p.box(x0, y0, x1, y1, '#fffdf4', edge='#b8433a', ew=.028, r=.05)
        for x, y, w in ((-3.4, .82, .7), (1.5, .82, .6), (-3.4, -.26, .5), (-.9, -.26, .6), (1.5, -.26, .8)):
            p.line([(x, y), (x + w, y)], '#b8433a', .035, .8)
    return Art(-3.9, -1.85, 3.9, 1.85, 230, paint, grain=.04)


def desk(f):
    f.sky([(-20, '#5f586b'), (20, '#8b8394')])
    with f.world() as p:
        for y in np.arange(-26, 26, 3.4):
            p.box(-30, y, 30, y + 3.4, ('#8d8191', '#847989')[int(y * 10) % 2], edge='#5d5566', ew=.05)
            for k in range(5):
                x = (k * 7.3 + y * 3) % 24 - 12
                p.line(curve([(x - 3, y + 1.6), (x, y + 1.9), (x + 3, y + 1.5)], 5, False), '#5d5566', .04, .6)


def print_(f, text, x, y, size, colour, turn=0., family=None, a=1.):
    """Lettering that belongs to a drawn thing: printed, without an outline."""
    if a <= 0:
        return
    c = f.s.c
    sx, sy = f.px(x, y)
    c.save()
    c.translate(sx, sy)
    c.rotate(math.radians(-turn))
    f.s.text(text, 0, 0, size * f.z, mix_hex(colour, colour, 0), a, family=family, outline=0, shadow=False)
    c.restore()


def scene_paper(f, i):
    t = f.t
    go = f.k(7, -.15, .7)
    drop = eo(cl((f.since(6) + .15) / .35))
    turn = mix(14, -3, drop) if i == 6 else -3
    f.view(0, mix(1.6, 7.0, go), mix(62 + 5 * cl(f.since(6) / 3), 118, go))
    desk(f)
    with f.world() as p:
        with p.at(.5 + 1.2 * (1 - drop), -.6 - 1.2 * (1 - drop), turn):
            p.box(-7.7, -11.2, 7.7, 11.2, '#3a3344', .45)
    f.art(page(), 0, 0, turn, scale=mix(1.35, 1, drop))
    s_ = mix(1.35, 1, drop)
    r = math.radians(turn)
    print_(f, 'D.B. COOPER', -math.sin(r) * 6.0 * s_, 6.0 * s_ - .15, 1.86 * s_, '#1d1814', turn)
    print_(f, 'MASTER CRIMINAL', -math.sin(r) * 4.4 * s_, 4.25 * s_ - .1, 1.1 * s_, RED, turn)
    on = f.k(6, 1.0, .35)
    if i == 6 and on > 0:                                                       # the lamp finds a plain man behind the print
        with beam(f, cone(9.6, 4.9, 221 + 1.5 * math.sin(t * 2), 40 * on, 50), warm='#ffd89a', glow=.24):
            with f.world() as p:
                p.box(-20, -20, 20, 20, p.shade(6, 8, -4, -8, [(0, '#ffe3a6'), (1, '#e0a468')]))
                for k in range(-4, 5):                                           # cabin wall and window behind him
                    p.line([(k * 3.2, -20), (k * 3.2, 20)], '#cf935a', .1)
                p.box(-6.6, -2, -3.6, 2.4, '#5b5668', edge='#a8703c', ew=.3, r=1.2)
                p.box(4.2, -2, 7.2, 2.4, '#5b5668', edge='#a8703c', ew=.3, r=1.2)
                lay(p, curve([(-4.4, -9), (-3.9, -3.0), (-1.4, -1.8), (1.4, -1.8), (3.9, -3.0), (4.4, -9)], 7), [(0, SUIT[0]), (1, SUIT[1])], (0, -2, 0, -8), .2)
                p.line([(0, -2), (0, -9)], '#1d1a24', .08)
                p.poly([(-1.0, -1.2), (1.0, -1.2), (1.3, -2.1), (0, -2.4), (-1.3, -2.1)], '#f4efe6', edge=INK, ew=.1)
                p.box(-.85, -1.6, .85, .2, SKIN[1], edge=INK, ew=.1)
                lay(p, curve([(-1.35, .0), (-1.5, 1.4), (-.8, 2.7), (.8, 2.7), (1.5, 1.4), (1.35, .0), (0, -.55)], 7), [(0, '#4a3f46'), (1, '#1d181e')], (-1, 2.6, 1, 0), .16)
                for k in range(6):
                    p.line(curve([(-.9 + .36 * k, 2.4), (-1.0 + .4 * k, 1.2), (-.8 + .32 * k, -.2)], 6, False), '#5d5058', .05)
                for a in (-1, 1):
                    p.disc(a * 1.48, .7, .27, SKIN[0], edge=INK, ew=.08, squash=1.5)
                    p.line([(a * 1.35, .95), (a * 1.62, .98)], '#17141c', .09)
    if i == 7:
        with beam(f, cone(-7.4, 15.4, -50 + 1.2 * math.sin(t * 2), 60, mix(4, 62, go)), warm='#ffd89a', glow=.24):
            with f.world() as p:
                p.box(-20, -20, 20, 30, p.shade(-6, 14, 5, 0, [(0, '#d99a5c'), (1, '#a8653c')]))
                for y in np.arange(-10, 20, 2.1):
                    p.line([(-12, y), (12, y + .5)], '#7a4630', .07, .8)
                p.box(-3.5, 4.0, 4.1, 7.5, '#5a3424', .5)
            f.art(ticket(), .1, 6.3, 5)
            print_(f, 'PASSENGER TICKET', -.05, 7.6, .36, '#fdf0d2', 5)
            print_(f, 'DAN COOPER', -.98, 6.52, .66, '#2f3a5c', 5, 'Special Elite')
            print_(f, 'PORTLAND', -2.05, 5.42, .30, '#2f3a5c', 5, 'Special Elite')
            print_(f, 'SEATTLE', .28, 5.62, .32, '#2f3a5c', 5, 'Special Elite')
            print_(f, 'ONE WAY', 2.62, 5.84, .32, '#2f3a5c', 5, 'Special Elite')
            print_(f, 'NOV 24', 2.50, 6.86, .34, '#2f3a5c', 5, 'Special Elite')
            with f.world() as p:
                k = f.k(7, .55, .35)
                if k > 0:
                    p.line(curve([(-2.9, 6.0), (-1.0, 6.12), (mix(-2.9, 1.0, k), 6.33)], 8, False) if k > .5 else [(-2.9, 6.0), (mix(-2.9, .9, k), 6.2)], RED, .09)
        strike = f.k(7, .5 * (f.q[7][1] - f.q[7][0]) + .1, .25)
        if strike > 0:                                                           # and the wrong name goes
            with f.world() as p:
                a, b = (-4.6, 11.05 - 7.35), (4.7, 11.05 - 7.0)
            k = strike
            word(f, 7, 'NOT D.B.', 540, 330, 170, delay=.5 * (f.q[7][1] - f.q[7][0]) + .1)
    paper(f)


# --- line 9: the river, in February daylight ------------------------------------------------------
def boy(p, x, y, t):
    """A child crouching in the sand, from behind. 1 unit = 1 ft."""
    dig = .10 * math.sin(t * 7)
    lay(p, curve([(x - .62, y + .05), (x - .72, y + .6), (x - .3, y + .95), (x + .35, y + .95), (x + .72, y + .6), (x + .6, y + .05)], 6), [(0, '#5f7f9a'), (1, '#33475a')], (0, y + 1, 0, y), .045)
    for s_ in (-1, 1):
        p.poly(curve([(x + s_ * .28, y + .02), (x + s_ * .3, y + .26), (x + s_ * .66, y + .26), (x + s_ * .82, y + .02)], 5), '#8a4a34', edge=INK, ew=.035)
        limb(p, [(x + s_ * .52, y + 1.95), (x + s_ * .92, y + 1.35), (x + s_ * .72, y + .55 + dig * s_)], [.42, .36, .24], '#e0733f', '#a8432c', .04)
        p.disc(x + s_ * .70, y + .42 + dig * s_, .14, SKIN[0], edge=INK, ew=.03)
    lay(p, curve([(x - .55, y + .75), (x - .7, y + 1.5), (x - .55, y + 2.1), (x, y + 2.25), (x + .55, y + 2.1), (x + .7, y + 1.5), (x + .55, y + .75)], 7), [(0, '#f08a4e'), (1, '#b84a30')], (0, y + 2.2, 0, y + .8), .05)
    p.line([(x - .6, y + 1.35), (x + .6, y + 1.35)], '#fbe9d2', .13)
    p.box(x - .16, y + 2.1, x + .16, y + 2.4, SKIN[1], edge=INK, ew=.03)
    lay(p, curve([(x - .42, y + 2.6), (x - .4, y + 3.02), (x, y + 3.25), (x + .4, y + 3.02), (x + .42, y + 2.6), (x + .2, y + 2.32), (x - .2, y + 2.32)], 7), [(0, '#c98a4a'), (1, '#7d4a2a')], (0, y + 3.2, 0, y + 2.4), .04)
    for k in range(5):
        p.line(curve([(x + .02, y + 3.18), (x - .3 + .15 * k, y + 2.85), (x - .28 + .14 * k, y + 2.42)], 5, False), '#7d4a2a', .018)


def scene_river(f, i):
    t, n = f.t, f.q[8][1] - f.q[8][0]
    go = f.k(8, .42 * n, .9)
    f.view(mix(.25, .05, go), mix(.9, -.62, go), math.exp(mix(math.log(176), math.log(420), go)))
    f.sky([(-4, '#8d9a9c'), (2.6, '#e3dccb'), (6, '#c6cbc8'), (12, '#9aa6aa')])
    with f.world() as p:
        p.lamp(1.6, 4.2, 5, '#fff3d2', .8)
        for y, h, c, sd in ((3.15, 1.1, '#aeb6b4', 3), (2.95, .75, '#8b9a96', 5)):          # the far shore: firs in mist
            r = np.random.default_rng(sd)
            for x in np.arange(-7, 7, .19):
                q = h * (.5 + .6 * r.random())
                p.poly([(x - .16, y - .3), (x, y + q), (x + .16, y - .3)], c)
            p.box(-7, y - .8, 7, y - .1, c)
        p.box(-8, .1, 8, 2.55, p.shade(0, 2.6, 0, .1, [(0, '#c6cfcb'), (1, '#7f9596')]))       # the Columbia River
        for k in range(26):
            y = .3 + (k * .377) % 2.1
            x = (k * 1.73 + t * (.12 + .04 * (k % 3))) % 9 - 4.5
            p.line([(x, y), (x + .3 + .35 * y, y)], '#f1efe6', .018 + .008 * (2.5 - y), .7)
    mist(f, '#e9e6da', .7, .18, .46, seed=5, drift=16)
    top_ = curve([(-8, .42), (-3, .35), (-1.2, .1), (.2, -.12), (1.4, .06), (3.2, .2), (8, .1)], 10, False)
    with f.world() as p:
        p.poly(top_ + [(8, -9), (-8, -9)], p.shade(0, .4, 0, -4, [(0, '#dcc69a'), (.4, '#bfa273'), (1, '#8d7350')]))
        ink(p, top_, .045, close=False)
        r = np.random.default_rng(6)
        for a, b, c in r.random((420, 3)):
            x, y = a * 9 - 4.5, -.25 - b * 5
            p.disc(x, y, .008 + .016 * c, '#7d6342', .7)
        for a, b in ((-2.7, .33), (-2.3, .3), (2.6, .18), (3.0, .2), (-3.3, .38)):                  # beach grass
            for q in range(5):
                p.line(curve([(a + q * .05, b - .05), (a + q * .08 - .1, b + .3), (a + q * .16 - .3 + .03 * math.sin(t * 2 + q), b + .5 + .05 * q)], 5, False), '#8d8a5a', .025)
        p.poly(curve([(1.9, -.02), (3.4, .3), (3.5, .42), (1.85, .12)], 5), '#a08a70', edge=INK, ew=.03)                      # driftwood
        boy(p, -.15 - .55 * go, -.05, t)
    on = f.k(8, .3, .35)
    if on > 0:
        with beam(f, cone(.55, .62, -97 + 1.2 * math.sin(t * 1.8), 7 * on, 62), warm='#fff0c4', glow=.2):
            with f.world() as p:
                p.poly(top_ + [(8, -9), (-8, -9)], '#e8c078')
                for y0, y1, c in ((-.12, -.32, '#f0cf8c'), (-.34, -.62, '#d9a45c'), (-.62, -.98, '#c9854a'), (-.98, -1.35, '#a8653c'), (-1.35, -9, '#7a4a34')):        # layers of river sand
                    q = [(x, y0 + .04 * math.sin(x * 3 + y0 * 9)) for x in np.linspace(-4, 4, 40)]
                    p.poly(q + [(4, -9), (-4, -9)], c)
                    p.line(q, '#7a4a34', .012, .7)
                r = np.random.default_rng(9)
                for a, b, c in r.random((260, 3)):
                    p.disc(a * 5 - 2.4, -.2 - b * 3, .008 + .02 * c * c, ('#fbe9c0', '#7a4a34', '#8d8794')[int(c * 3)], .9)
                for x, y, r_ in ((-.75, -1.2, .14), (.95, -1.3, .18), (.5, -1.75, .22), (-.3, -1.9, .16)):
                    p.disc(x, y, r_, p.shade(x, y + r_, x, y - r_, [(0, '#b9b0b6'), (1, '#6d6779')]), edge=INK, ew=.025, squash=.7)
                for k, (x, y, a) in enumerate(((-.28, -.92, 8), (.33, -.86, -7), (.06, -.66, 3))):       # three bundles, eaten at the edges
                    with p.at(x, y, a, 1.12):
                        r2 = np.random.default_rng(20 + k)
                        w, h = .52, .17
                        edge = [(-w / 2 + .05 * r2.random(), v) for v in np.linspace(0, h, 5)] + [(u, h - .035 * r2.random()) for u in np.linspace(-w / 2 + .05, w / 2 - .05, 12)] \
                            + [(w / 2 - .06 * r2.random(), v) for v in np.linspace(h, 0, 5)] + [(u, .02 * r2.random()) for u in np.linspace(w / 2 - .05, -w / 2 + .05, 10)]
                        p.poly(edge, '#a9a27c')
                        with p.clip(edge):
                            for v in np.linspace(.01, h, 9):
                                p.line([(-w / 2, v + .008 * math.sin(v * 90)), (w / 2, v)], '#5f5a44', .008)
                            for u, v, q in r2.random((9, 3)):
                                p.disc((u - .5) * w, v * h, .015 + .03 * q, '#4a3f34', .55)
                            for u in (-.13, .13):
                                p.box(u - .018, -.01, u + .018, h + .01, '#8a4a34')
                        ink(p, edge, .024)
    paper(f)
    word(f, 8, '1980', 540, 330, 190) if go < .4 else word(f, 8, '$5,800', 540, 330, 180, delay=.42 * n + .35)


# --- line 10: the pack on his chest ------------------------------------------------------------------
def scene_chest(f, i):
    t, n = f.t, f.q[9][1] - f.q[9][0]
    go = f.k(9, .46 * n, .7)
    f.view(FOOT[0] + mix(.35, .72, go), FOOT[1] + mix(3.55, 3.75, go), mix(172, 330, go))
    f.shake(2)
    f.sky([(-30, '#6d6779'), (-9, '#8f8797'), (0, '#c9bdb9'), (9, '#8d8696')])
    bank(f, FOOT[1] - 1.4, '#89819a', '#6d667d', 8, 1.7, 1.2, depth=12)
    mist(f, '#b9b0bd', .6, .1, .8, seed=7, drift=70)
    f.art(stairs(), 0, -.3, AN)
    f.art(man(), *FOOT)
    hx, hy = FOOT[0] + .8, FOOT[1] + 3.9
    with beam(f, cone(FOOT[0] - 3.8, FOOT[1] + 7.2, math.degrees(math.atan2(hy - FOOT[1] - 7.2, 4.6)) + .8 * math.sin(t * 2), 14, 23), warm='#ffd89a', glow=.28):
        with f.world() as p:
            p.box(-20, -40, 40, 30, p.shade(FOOT[0] - 2, FOOT[1] + 6, hx + 2, hy - 3, [(0, '#ffe3a6', .95), (1, '#dba878', .6)]))
        hang(f)
        f.art(man(), *FOOT, flash=.14)
        streaks(f, 40, 24, 120, '#fff6d8', .8, 3200, seed=9, w=4)
    streaks(f, 60, 24, 160, a=.5, speed=4200, seed=3, w=4.5)
    paper(f)


# --- lines 11 and 12: the pack itself ------------------------------------------------------------------
def chest_wall(p):
    """His coat, shirt and harness behind the pack, in inches."""
    p.box(-20, -30, 20, 30, p.shade(-9, 12, 9, -12, [(0, '#8f8272'), (1, '#4f4642')]))
    for x in (-10.5, -7.2, 8.6, 11.8):
        p.line(curve([(x, 30), (x * .96, 6), (x * 1.05, -10), (x * .98, -30)], 8, False), '#453c3a', .28)
    p.poly([(-3.6, 30), (-2.4, 12), (0, 5), (2.4, 12), (3.6, 30)], '#f4efe6', edge=INK, ew=.22)
    for s_ in (-1, 1):
        p.poly([(s_ * 3.6, 30), (s_ * 2.6, 12), (0, 4.4), (s_ * 5.2, 7), (s_ * 7.6, 14), (s_ * 7.2, 30)], '#6f645a', edge=INK, ew=.24)
        q = [(s_ * 6.0, 30), (s_ * 5.4, 12), (s_ * 4.2, 5.2)]
        for w, c in ((2.1, INK), (1.72, WEB)):
            p.line(q, c, w, round_=False)
        for v in (-.5, .5):
            p.line([(a + v, b) for a, b in q], '#a89f88', .1)
        p.box(s_ * 5.6 - 1.5, 13.6, s_ * 5.6 + 1.5, 16.6, '#c9c4c9', edge=INK, ew=.24, r=.3)
        p.box(s_ * 5.6 - .9, 14.4, s_ * 5.6 + .9, 15.8, WEB, edge=INK, ew=.14)
        q = [(s_ * 7.6, -3), (s_ * 11, -7), (s_ * 13, -30)]
        for w, c in ((2.1, INK), (1.72, WEB)):
            p.line(q, c, w, round_=False)


@functools.lru_cache(None)
def silk():
    """What is folded inside: white nylon, line hanks, a spring."""
    def paint(p):
        q = curve([(-7.4, -4.6), (-7.8, -3.6), (-7.8, 3.6), (-7.3, 4.5), (7.3, 4.5), (7.8, 3.6), (7.8, -3.6), (7.4, -4.6), (0, -4.8)], 6)
        p.poly(q, '#6d3f2c')
        with p.clip(q):
            for k in range(9):                                                 # nylon in accordion folds
                y = 4.1 - k * .62
                c = ('#fffaf0', '#f3dcb4')[k % 2]
                w = 6.8 - .12 * (k % 3)
                pts = curve([(-w, y), (-w - .35, y - .3), (-w, y - .6), (w, y - .6), (w + .35, y - .3), (w, y)], 5)
                p.poly(pts, p.shade(0, y, 0, y - .62, [(0, c), (1, '#d9a870')]), edge=INK, ew=.07)
                for x in np.arange(-6, 6.4, 1.5):
                    p.line(curve([(x, y - .05), (x + .2, y - .3), (x + .05, y - .55)], 4, False), '#c98f58', .05, .8)
            for k in range(11):                                                # lines, looped back and forth
                x = -6.4 + k * 1.25
                for o in (-.2, 0, .2):
                    p.line(curve([(x + o, -1.7), (x + o + .05, -3.2), (x + .3 + o, -4.0), (x + .62 + o, -3.2), (x + .62 + o, -1.7)], 6, False), '#fff6e2', .1)
                p.box(x - .3, -2.75, x + .92, -2.35, '#8a4a34', edge=INK, ew=.05)
            for k in range(5):                                                 # spring of the pilot chute
                p.disc(0, 2.6 - .34 * k, 1.5, None, edge=INK, ew=.26, squash=.24)
                p.disc(0, 2.6 - .34 * k, 1.5, None, edge='#d9d4d6', ew=.15, squash=.24)
        ink(p, q, .34)
        p.poly(q, None, edge=CHALK, ew=.08)
    return Art(-8.4, -5.4, 8.4, 5.2, 90, paint, grain=.03)


@functools.lru_cache(None)
def shut():
    return Art(-8.6, -5.4, 10.4, 6.8, 90, lambda p: reserve(p), grain=.03)


def threads(p, k, strain=0., part=1.):
    for n in range(int(24 * part)):
        x = -5.35 + n * .465
        y = -1.62 - .12 * (1 - (x / 5.6) ** 2)
        for (a, b), (c, d) in (((x - .17, y + .5 + .22 * strain), (x + .17, y - .5)), ((x + .17, y + .5 + .22 * strain), (x - .17, y - .5))):
            p.line([(a, b), (c, d)], INK, .30)
            p.line([(a, b), (c, d)], CLUE if k > .5 else mix_hex(WEB, '#ffffff', .2), .16)


def scene_training(f, i):
    t = f.t
    f.view(.3, .6 + .1 * f.since(10), 58 + 2.5 * cl(f.since(10) / 2.2))
    f.shake(1.2)
    with f.world() as p:
        chest_wall(p)
        p.box(-7.2, -6.4, 8.6, 4, '#2b2628', .35, r=1)
    f.art(shut())
    with f.world() as p:
        handle(p)
    sweep = f.k(10, .1, 1.1)
    with beam(f, cone(-9.4 + 1.5 * sweep, 13.6, mix(-74, -52, sweep), 90, 46), warm='#ffd89a', glow=.24):
        with f.world() as p:
            chest_wall(p)
            p.box(-20, -30, 20, 30, '#f2b45a', .22)
        f.art(silk())
        with f.world() as p:
            handle(p)
    streaks(f, 40, 24, 200, a=.4, speed=4200, seed=3, w=5)
    paper(f)
    word(f, 10, 'FOR TRAINING', 540, 330, 140)


def scene_sewn(f, i):
    """Closer still: the handle is pulled, and the thread holds."""
    t, n = f.t, f.q[11][1] - f.q[11][0]
    k = f.k(11, .54 * n, .35)
    pull = max(0, math.sin(cl((f.since(11) - .35) / .4) * math.pi)) + max(0, math.sin(cl((f.since(11) - .95) / .4) * math.pi))
    f.view(mix(1.2, .2, k), mix(-.6, -.9, k), mix(92, 128, f.k(11, .45 * n, .8)))
    f.shake(1 + 4 * pull)
    with f.world() as p:
        chest_wall(p)
    f.art(shut())
    with f.world() as p:
        x = 6.9 + .9 * pull
        for w, c in ((.42, INK), (.22, '#d9d4d6')):
            p.line([(5.4, .1), (x + .2, .4)], c, w)
        handle(p, x)
        for m, (dx, dy) in enumerate(((1.6, 1.5), (2.5, .5), (2.4, -.6), (1.7, -1.5))):                       # four fingers around the steel
            limb(p, [(x + dx + 3.2, dy * 1.25), (x + dx + .9, dy * 1.12), (x + dx - .2, dy)], [1.25, 1.1, .9], SKIN[0], SKIN[1], .14, 14)
        lay(p, curve([(x + 3.6, 2.8), (x + 3.4, -2.8), (x + 7, -3.4), (x + 12, -5), (x + 12, 3), (x + 7, 3.4)], 6), [(0, SKIN[0]), (1, SKIN[1])], (0, 3, 0, -4), .2)
    if k > 0:
        clue(f, 0, -1.6, 2.6, k)
        clue(f, -3.6, -1.6, 1.8, k)
        clue(f, 3.6, -1.6, 1.8, k)
    with beam(f, cone(-1.5, 11.5, -90 + 1.2 * math.sin(t * 2), 30, 58), warm='#ffd89a', glow=.22):
        with f.world() as p:
            chest_wall(p)
            p.box(-20, -30, 20, 30, '#f2b45a', .22)
        f.art(silk(), 0, .14 * pull)
        with f.world() as p:                                                    # the flap, held by the thread
            lift = .5 * pull
            flap = curve([(-5.6, -.7 + lift), (0, -.5 + 2 * lift), (5.6, -.7 + lift), (5.7, -1.5), (0, -1.75), (-5.7, -1.5)], 7)
            lay(p, flap, [(0, '#c9c590'), (1, '#7d7f55')], (0, 0, 0, -1.8), .16)
            low = curve([(-7.6, -1.75), (0, -2.0), (7.6, -1.75), (7.7, -3.6), (7.3, -4.6), (0, -4.8), (-7.3, -4.6), (-7.7, -3.6)], 6)
            lay(p, low, [(0, '#b3b084'), (1, '#6d6f4a')], (0, -1.8, 0, -4.8), .2)
            for x in np.arange(-7.2, 7.4, .42):
                p.line([(x, -2.0), (x, -4.6)], '#5b5d40', .035, .5)
            threads(p, 1 if k > .1 else 0, pull)
    paper(f)
    word(f, 11, 'SEWN SHUT', 540, 330, 170, delay=.54 * n)


# --- line 13: down ----------------------------------------------------------------------------------------
@functools.lru_cache(None)
def forest(seed=2, tone='#4d5a63', n=60, h=9.):
    """A ridge of firs: 60 units wide, floor at 0."""
    def paint(p):
        r = np.random.default_rng(seed)
        p.box(-31, -14, 31, .6, tone)
        for x, a, b in sorted(zip(r.uniform(-31, 31, n), r.random(n), r.random(n)), key=lambda v: v[1]):
            q, y0 = h * (.55 + .5 * a), -.8 + 1.6 * b
            c = mix_hex(tone, '#1c2426', .30 * b)
            p.line([(x, y0 - .4), (x, y0 + q)], mix_hex(tone, '#1c2426', .5), .16)
            for k in range(6):
                y, w = y0 + q * (.12 + .145 * k), q * .19 * (1 - k / 6.6)
                p.poly([(x - w, y), (x - w * .4, y + q * .06), (x, y + q * .27), (x + w * .4, y + q * .06), (x + w, y), (x, y + q * .03)], c)
    return Art(-30, -14, 30, h * 1.2, 34, paint, grain=.05)


def scene_fall(f, i):
    t, u = f.t, f.since(12)
    f.view(0, 0, 44)
    f.sky([(-24, '#2f3a40'), (-8, '#5b6570'), (8, '#a69fae'), (22, '#6d6779')])
    with f.world() as p:
        p.lamp(-3, 14, 16, '#fbe9d2', .5)
    mist(f, '#b9b0bd', .6, -.1, .6, seed=7, drift=20)
    f.art(forest(2, '#707b84'), 1, -12.4 + .5 * u, scale=.8)
    mist(f, '#a9a5b4', .7, .55, .95, seed=5, drift=24)
    f.art(forest(5, '#4d5a63'), -2, -18.6 + .9 * u, scale=1.1)
    mist(f, '#8f8c9c', .45, .7, 1.1, seed=8, drift=30)
    f.art(skin(), -4.2 - 1.6 * u, 13.6 + 1.4 * u, 6, scale=.17, tone=(.86, .84, .9))
    sx, sy = -4.2 - 1.6 * u, 13.4 + 1.4 * u
    x, y = mix(.4, 1.0, cl(u / 3.4)), 1.6 - .5 * u + .25 * math.sin(t * 3)
    spin = -118 + 7 * math.sin(t * 2.2)
    an = math.degrees(math.atan2(y - 1 - sy, x + .4 - sx))
    with beam(f, cone(sx, sy, an, 60, 37), warm='#ffd89a', glow=.22):
        with f.world() as p:                                                      # the light opens the cloud down to the ground
            p.box(-30, -30, 30, 30, p.shade(sx, sy, 6, -20, [(0, '#ffe3a6'), (.5, '#e2b184'), (1, '#7a6a66')]))
            p.poly(curve([(-6, -22), (-1, -16.5), (5.5, -13.6), (14, -12.6), (14, -15), (7, -16.4), (3, -19), (1, -24)], 8), '#e9d3b0', edge=INK, ew=.1)      # a river
            for k in range(7):
                p.line([(1.5 + k * 1.2, -17.2 + .55 * k), (2.6 + k * 1.2, -16.9 + .55 * k)], '#fffbe6', .08)
        f.art(forest(3, '#6b5a4a', 70), 3, -13.4 + .7 * u, scale=.62)
        f.art(forest(6, '#47443f', 60), -3, -21.4 + .9 * u, scale=.95)
    for k, (dx, a) in enumerate(((-.5, .16), (.35, .1))):                         # his own wind
        with f.world() as p:
            for q in range(5):
                p.line([(x + dx - 2.4 + q * 1.1, y + 5.5 + q % 2), (x + dx - 2.6 + q * 1.1, y + 9 + q % 3)], '#fffbe6', .06, .5)
    f.art(man(True), x, y, spin, scale=2.3, pivot=(.1, 3.2), flash=.08)
    r = math.radians(spin)
    px_, py_ = (.8 - .1) * 2.3, (3.9 - 3.2) * 2.3
    clue(f, x + px_ * math.cos(r) - py_ * math.sin(r), y + px_ * math.sin(r) + py_ * math.cos(r), 1.9, 1.)
    streaks(f, 120, 96, 150, a=.6, speed=3000, seed=3, w=3.4)
    paper(f)
    word(f, 12, 'ONE CHANCE', 540, 330, 150)


# --- line 14: nobody knows -----------------------------------------------------------------------------------
def deer(p, x, y, s, t):
    """It looks up at the light."""
    with p.at(x, y, 0, s):
        for a, b in ((-.75, -.72), (-.45, -.5), (.55, .5), (.8, .86)):
            p.line([(a, 1.5), (b, .75), (b, 0)], INK, .2)
            p.line([(a, 1.5), (b, .75), (b, 0)], '#a8653c', .11)
        q = curve([(-1.05, 1.9), (-.9, 1.4), (.3, 1.35), (.95, 1.5), (1.1, 2.0), (1.25, 2.9), (1.0, 3.0), (.7, 2.25), (-.2, 2.2), (-.95, 2.2)], 7)
        lay(p, q, [(0, '#d99a5c'), (1, '#8a5232')], (0, 3, 0, 1.3), .07)
        p.poly(curve([(-1.0, 2.1), (-1.25, 1.95), (-1.15, 1.6), (-.98, 1.75)], 5), '#fbf0d6', edge=INK, ew=.05)
        for a, b in ((-.5, 1.95), (-.1, 1.9), (.25, 1.98), (-.3, 1.7), (.5, 1.8)):
            p.disc(a, b, .05, '#fbe9d2')
        head = curve([(.98, 2.9), (1.02, 3.25), (1.25, 3.35), (1.5, 3.2), (1.85, 3.18), (1.86, 3.02), (1.5, 2.9), (1.25, 2.75)], 6)
        lay(p, head, [(0, '#e0a468'), (1, '#a8653c')], (0, 3.3, 0, 2.8), .06)
        p.disc(1.38, 3.14, .05, INK)
        p.disc(1.84, 3.1, .06, INK)
        k = .06 * math.sin(t * 9)
        p.poly(curve([(1.05, 3.25), (.8, 3.62 + k), (1.0, 3.6 + k), (1.18, 3.32)], 5), '#c98a50', edge=INK, ew=.05)
        for q in ([(1.2, 3.33), (1.15, 3.8), (1.45, 4.15)], [(1.16, 3.7), (1.0, 4.05)], [(1.28, 3.95), (1.2, 4.3)]):
            p.line(q, INK, .1)
            p.line(q, '#f0dcb4', .055)


def scene_nobody(f, i):
    t, u = f.t, f.since(13)
    sweep = -8 + 7.5 * eo(cl(u / 1.7))
    f.view(-.4, 5.2, 58)
    f.sky([(-8, '#3d464c'), (4, '#8b8d99'), (14, '#b9b0b6'), (26, '#6d6779')])
    f.art(forest(2, '#9a98a6'), 2, 9.0, scale=.75)
    mist(f, '#c9c2c8', .7, .1, .6, seed=5, drift=14)
    f.art(forest(5, '#6b7680'), -3, 3.8, scale=1.0)
    mist(f, '#a9a5b4', .6, .3, .75, seed=8, drift=18)

    def trunks(p, lit):
        for x, w in ((-8.4, 1.0), (-5.6, .7), (-3.2, 1.25), (4.4, 1.35), (7.3, .9)):
            c = (('#8a5a3a', '#4f3226') if lit else ('#3f474c', '#262d30'))
            lay(p, curve([(x - w * .75, -4), (x - w * .5, 1), (x - w * .42, 22), (x + w * .42, 22), (x + w * .5, 1), (x + w * .75, -4)], 5), [(0, c[0]), (1, c[1])], (x - w / 2, 0, x + w / 2, 0), .1)
            for y in np.arange(-3, 20, .9):
                p.line(curve([(x - w * .3, y), (x - w * .05, y + .5), (x - w * .15, y + 1.1)], 4, False), c[1], .06, .8)
                p.line(curve([(x + w * .1, y + .4), (x + w * .28, y + .9), (x + w * .2, y + 1.4)], 4, False), c[1], .06, .8)
            for k, y in enumerate((9.5, 11.6, 13.4, 15.2)):
                for s_ in (-1, 1):
                    way = curve([(x, y + .5), (x + s_ * 1.4, y + .25), (x + s_ * (3.3 - .3 * k), y - 1.0)], 7, False)       # a bough with hanging needles
                    low = [(a, b - (.35 + .5 * math.sin(math.pi * n / len(way))) * (1 if n % 2 else .45)) for n, (a, b) in enumerate(way)]
                    p.poly(way + low[::-1], ('#6d7a4e', '#5b6a48')[k % 2] if lit else ('#333c40', '#2c3539')[k % 2])
                    p.line(way, INK if lit else '#20272a', .07)

    def floor(p, lit):
        q = curve([(-14, -1.2), (-7, -.7), (-2, -1.1), (3, -.8), (8, -1.3), (14, -1)], 8, False)
        p.poly(q + [(14, -20), (-14, -20)], p.shade(0, -.8, 0, -9, [(0, '#8a6a3e'), (1, '#4f3a2a')]) if lit else p.shade(0, -.8, 0, -9, [(0, '#3a4245'), (1, '#20272a')]))
        ink(p, q, .08, close=False)
        r = np.random.default_rng(7)
        for a, b, c in r.random((46, 3)):                                          # ferns
            x, y = a * 20 - 10, -1.0 - 6.5 * b * b
            h = .8 + 1.0 * b
            for k in range(5):
                an = math.radians(35 + 27.5 * k)
                p.line(curve([(x, y), (x + h * .6 * math.cos(an), y + h * .75 * math.sin(an)), (x + h * 1.15 * math.cos(an), y + h * .72 * math.sin(an))], 5, False),
                       ('#8a8f4c', '#a89a50', '#6d7a4e')[int(c * 3)] if lit else ('#4d575a', '#434c50', '#38413f')[int(c * 3)], .09 + .05 * b)
    with f.world() as p:
        trunks(p, False)
        floor(p, False)
    with beam(f, cone(-6.5, 24, -84 + (sweep + 8) * 1.9 + .6 * math.sin(t * 1.6), 60, 25), warm='#ffe9b8', glow=.24):
        with f.world() as p:
            p.box(-20, -20, 20, 30, p.shade(-5, 22, 2, -4, [(0, '#fff0c4'), (.6, '#f0c88e'), (1, '#c98f5c')]))
        f.art(forest(5, '#c9a06a'), -3, 3.0, scale=1.0)
        with f.world() as p:
            trunks(p, True)
            floor(p, True)
            deer(p, .5, -1.5, 1.7, t)
        streaks(f, 50, 97, 90, '#fff6d8', .8, 2400, seed=9, w=3)
    mist(f, '#b9b4be', .5, .6, 1.05, seed=3, drift=26)
    streaks(f, 90, 97, 100, a=.5, speed=2600, seed=3, w=3)
    paper(f)


SCENES = {0: scene_tail, 1: scene_case, 2: scene_wants, 3: scene_leave, 4: scene_cockpit, 5: scene_bump, 6: scene_paper, 7: scene_paper, 8: scene_river, 9: scene_chest,
          10: scene_training, 11: scene_sewn, 12: scene_fall, 13: scene_nobody, 14: scene_tail}


def draw(f):
    SCENES[f.i](f, f.i)


def cover(f):
    f.view(4.2, 1.6, 31.5 / 1.17)
    storm(f, glow=(2, 7, 34), k=.65)
    below(f)
    tail(f)
    mist(f, '#cfc7cf', .35, .72, 1.1, seed=5)
    roll(f, -6)
    paper(f)
    f.s.text('HE GOT', 60, 345, 170, INK, align='l', outline=.09)
    f.s.text('OFF.', 60, 520, 170, INK, align='l', outline=.09)


def sound(m):
    m.score('tension', energy=.8)
    snap = lambda t, k=.6: (m.fx(m.clank(1250), t, k * .5, .2), m.fx(m.tick(2300), t + .03, k, .2))      # steel handle and canvas: the sound of the clue
    end = m.at(6) - .1
    m.fx(m.rush(end + .4, 200, 1500), -.2, .55)                                 # wind on the skin
    m.fx(m.rumble(end, 110), 0, .55)
    m.fx(m.whoosh(.9, 300, 3200, False), 0, .6)
    snap(.18, .9)
    snap(.42, .6)
    m.fx(m.ping(81, 1.6), m.at(1) - .05, .3)                                    # the call button
    m.fx(m.knock(240), m.at(1) + .52 * (m.q[1][1] - m.q[1][0]) - .2, .9)
    m.fx(m.clank(620), m.at(1) + .52 * (m.q[1][1] - m.q[1][0]), .35)
    m.fx(m.knock(90), m.at(2) + .1, 1.)
    for k in range(4):
        m.fx(m.knock(130 - 10 * k), m.at(2) + .5 * (m.q[2][1] - m.q[2][0]) + .16 * k, .6, k * .4 - .6)
    for k in range(9):
        m.fx(m.knock(320 + 20 * (k % 3)), m.at(3) + .1 + k * .31, .25, (k % 3 - 1) * .6)
    lamp = m.at(4) + .55
    m.fx(m.tick(900), lamp, .8)
    m.fx(m.ping(76, 1.4), lamp, .5)
    m.fx(m.groan(2.4, 90, 62), m.at(4) + 1.6, .7)
    hit = m.at(5) + .60 * (m.q[5][1] - m.q[5][0])
    m.fx(m.rush(2.2, 500, 5200), hit - 1.4, .5)
    m.fx(m.boom(1.6, 48), hit, 1.)
    m.fx(m.clank(170), hit, .9)
    m.fx(m.clank(150), hit + .42, .5)
    m.fx(m.whoosh(.35, 500, 5000), m.at(6) - .12, .6)
    m.fx(m.knock(140), m.at(6) + .2, .8)
    m.fx(m.whoosh(.6, 300, 2400), m.at(7) - .2, .4)
    for k in range(10):
        m.fx(m.tick(1500 + 60 * (k % 3)), m.at(7) + .25 + k * .085, .35)        # the typewriter of the ticket
    m.fx(m.bell(1.2, 1318), m.at(7) + 1.2, .2)
    m.fx(m.rush(m.at(9) - m.at(8) + .2, 250, 1800), m.at(8) - .1, .35)          # river
    for k in range(9):
        m.fx(m.whoosh(.22, 1500, 6000, k % 2 == 0), m.at(8) + .2 + k * .42, .3, .2)
    m.fx(m.rush(m.at(13) - m.at(9), 200, 1500), m.at(9), .5)
    snap(m.at(9) + .46 * (m.q[9][1] - m.q[9][0]) + .5, .9)
    m.fx(m.boom(1.8, 40), m.q[9][1] + .1, .7)
    m.fx(m.whoosh(1.1, 400, 3000), m.at(10), .4)
    for d in (.35, .95):
        snap(m.at(11) + d, 1.)
        m.fx(m.groan(.5, 130, 170), m.at(11) + d, .8)
    m.fx(m.ping(69, 1.8), m.at(11) + .54 * (m.q[11][1] - m.q[11][0]), .5)
    m.fx(m.whoosh(2.6, 200, 4200, False), m.at(12), .8)
    m.fx(m.boom(2.2, 34), m.at(12) + .05, .7)
    m.fx(m.rush(m.seconds - m.at(13), 1200, 6500), m.at(13), .3)                # rain in the trees
    m.fx(m.ping(57, 2.2), m.at(13) + 1.2, .3)
    snap(m.at(14) + .3, .7)
