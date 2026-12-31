"""The chess machine with a person inside. Units are inches: floor at y = 0, the middle of the cabinet at x = 0, its front towards us.

The chest is 42 long, 30 high and 24 deep on three-inch casters, as the old descriptions give it. The inside is simplified.
"""
import functools
import math

import numpy as np

from studio.beam import beam, clue, disc, fog as mist, ink, merged, paper, ribbon, slit, tube
from studio.cut import CHALK, CLUE, INK, RUST, Art, cl, col, eo, mix, ss
from studio.mind import curve, mix_hex

ID = 'chess-machine-candle'
TOPIC = 'The Mechanical Turk'
KIND = 'machine'
OBJECT = 'the chest of a chess-playing automaton'
STATE = 'solved'
STORY = 'you are inside'
TITLE = 'The Chess Machine That Needed a Candle'
ABOUT = ('From 1770 to 1854 a wooden figure called the Turk played chess, and in 1809 Napoleon sat down against it. The gears were for show: a person inside made every move. '
         'The accounts of the Napoleon game do not agree, so the cheating is told as a story, not as a fact. '
         'The secret was explained in print in the 1800s. The drawing of the inside is simplified.')
TAGS = ['Mechanical Turk', 'Chess', 'Napoleon', 'History Mystery', 'Automaton']
SOURCES = [
    ('Napoleon at Schonbrunn in 1809 with conflicting accounts, three illegal moves, the swept board; sliding seat and dummy machinery, magnets, small pegboard, numbered dial; '
     'tubes from the light to the turban, candelabra to cover the smoke; shown for 84 years, burned on July 5, 1854; explained by Silas Mitchell in 1857', 'https://en.wikipedia.org/wiki/Mechanical_Turk'),
    ('The turban hid a chimney; reclining sliding seat, folding partitions, candelabras; Napoleon in Vienna in 1809', 'https://www.ripleys.com/stories/the-mechanical-turk'),
    ('The 1857 explanation: a low seat on iron rails, legs behind the drawer, iron discs under all 64 squares lifted by magnets, a perforated board, a rod to the left arm; '
     'chest three and a half feet long, two deep, two and a half high; the Napoleon stories called apocryphal', 'https://www.chess.com/blog/batgirl/the-last-of-a-veteran-chess-player---the-turk'),
    ('The operator lights a candle inside once the doors are shut and copies each move on a small board; three false moves by Napoleon in one account', 'https://www.americanheritage.com/echec?page=2'),
    ('Robert Willis, 1821: the order in which the doors and the drawer were opened, the candle behind the machinery, the space hidden behind the drawer', 'https://gutenberg.org/cache/epub/61410/pg61410-images.html'),
    ('First shown in 1770, a sliding chair, more than 80 years of play, destroyed by fire in 1854', 'https://www.lindahall.org/about/news/scientist-of-the-day/wolfgang-von-kempelen'),
]
LINES = [
    ('This wooden machine|played *Napoleon* at chess.', None, .24),
    ('First, they opened every door.|Nothing but *gears.*', None, .30),
    ('Now climb *in.*|You are the machine.', None, .26),
    ('Your seat runs on *rails.*|One door opens, and you slide away.', None, .24),
    ('The drawer is *shorter* than it looks.|Your legs are behind it.', None, .28),
    ('Doors shut. Total dark.|You light a *candle.*', None, .28),
    ('Every chess piece hides a *magnet.*|Under its square, a disc jumps up.', None, .24),
    ('So you know the move.|You copy it on a *little board.*', None, .24),
    ('You push a rod, and above you,|a *wooden arm* plays.', None, .30),
    ('In 1809, the story goes,|Napoleon *cheated.* Three times.', 'In eighteen oh nine, the story goes, Napoleon cheated. Three times.', .18),
    ('The arm swept|the *whole board* clean.', None, .52),
    ('Only one thing could *betray* you.|The smoke.', None, .30),
    ('So a tube took it up|through the body, and out of the *turban.*', None, .28),
    ('Candles burned beside the board,|so nobody *wondered.*', None, .26),
    ('It fooled people|for more than *eighty years.*', None, .30),
    ('And you saw that smoke|in the very *first second.*', None, .10),
]

WALL, CREAM, GILT = '#9db8c5', '#f2ead4', '#c79a4a'
OAK, WALNUT, MAPLE = '#5a341d', '#7d4a28', '#b98350'
ROBE, DEEP, FUR, SASH = '#ab2c31', '#6b161f', '#efe3c8', '#dc9a2e'
BRASS, IRON, VELVET = '#e2ad47', '#4a4f56', '#8a2f2b'


def top(x, d):
    """A point on top of the chest: x along it, d inches back from the front edge."""
    return x * (1 - .006 * d), 33 + .26 * d


def shaded(p, pts, stops, box, ew=.28, edge=INK):
    p.poly(pts, p.shade(*box, stops))
    ink(p, pts, ew, colour=edge)


def grain(p, x0, y0, x1, y1, n, seed, tone='#3a1e0e', a=.35, flat=True):
    r = np.random.default_rng(abs(int(seed)))
    for u, v, w in r.random((n, 3)):
        if flat:
            x, y, m = mix(x0, x1, u), mix(y0, y1, v), (x1 - x0) * (.12 + .3 * w)
            q = [(max(x0, x - m), y), (x, y + .18 * (w - .5)), (min(x1, x + m), y + .1 * (u - .5))]
        else:
            x, y, m = mix(x0, x1, u), mix(y0, y1, v), (y1 - y0) * (.12 + .3 * w)
            q = [(x, max(y0, y - m)), (x + .18 * (w - .5), y), (x + .1 * (v - .5), min(y1, y + m))]
        p.line(q, tone, .05 + .07 * w, a * (.4 + .6 * w))


# --- the room ---------------------------------------------------------------------
@functools.lru_cache(None)
def hall():
    """A palace room in morning light. The floor is seen from standing height."""
    fy = lambda s: 66 - 66 * s

    def paint(p):
        p.box(-70, -70, 70, 110, WALL)
        p.poly([(-70, 26), (70, 26), (70, 110), (-70, 110)], p.shade(0, 110, 0, 26, [(0, '#a9c0cb'), (.55, '#bccfd6'), (1, '#d5dfde')]))
        for x0, x1 in ((-23, 23),):                                        # the silk panel behind the figure
            p.box(x0 - 1.6, 32, x1 + 1.6, 104, CREAM, edge='#8b9a9c', ew=.22)
            p.box(x0, 33.6, x1, 102, p.shade(0, 102, 0, 34, [(0, '#86a7b7'), (.45, '#98b5c1'), (1, '#c3d4d8')]), edge=GILT, ew=.5)
            for a in np.arange(x0 + 3.8, x1 - 1, 7.7):                     # damask
                for k, b in enumerate(np.arange(39, 101, 9)):
                    x = a + (3.85 if k % 2 else 0)
                    if x < x1 - 3:
                        p.poly(curve([(x, b + 3.6), (x + 1.7, b + .6), (x, b - 3.2), (x - 1.7, b + .6)], 6), '#c6d8de', .34)
                        p.line([(x, b + 2.2), (x, b - 2.0)], '#86a7b7', .22, .6)
        for s in (-1, 1):                                                  # tall windows
            x = s * 44
            p.box(x - 15.5, 30, x + 15.5, 106, CREAM, edge='#8b9a9c', ew=.25)
            p.box(x - 13, 33, x + 13, 104, p.shade(0, 104, 0, 33, [(0, '#eef3ec'), (1, '#fffdf0')]))
            for u in (-13, -4.4, 4.4, 13):
                p.line([(x + u, 33), (x + u, 104)], '#b9c6c4', .75)
            for v in (33, 50.6, 68, 86, 104):
                p.line([(x - 13, v), (x + 13, v)], '#b9c6c4', .75)
            for n, u in enumerate(np.linspace(0, 1, 7)):                    # curtain gathered to the outside
                o = s * (17 - 7 * u)
                p.poly(curve([(x + o, 107), (x + o - s * 1.6, 80), (x + s * (15.2 - 1.6 * u), 58), (x + s * (15.8 - 3.4 * u), 28), (x + s * 18, 28), (x + s * 18, 107)], 6),
                       ('#d8c9a4', '#cbb88d')[n % 2], edge='#8d7d58', ew=.16)
            p.line([(x + s * 11.5, 57.4), (x + s * 17, 58.6)], GILT, 1.1)
        p.box(-70, 26, 70, 31.4, CREAM, edge='#8b9a9c', ew=.2)             # skirting
        p.line([(-70, 29.8), (70, 29.8)], GILT, .28)
        floor = [(-70, 26), (70, 26), (70, -70), (-70, -70)]
        p.poly(floor, p.shade(0, 26, 0, -60, [(0, '#e9dcbd'), (.4, '#d3b98b'), (1, '#b08b5c')]))
        with p.clip(floor):
            rows = [.6 * 1.09 ** k for k in range(16)]
            for k, (a, b) in enumerate(zip(rows, rows[1:])):
                for n in range(-16, 16):
                    x0, x1 = n * 11, n * 11 + 11
                    q = [(x0 * a, fy(a)), (x1 * a, fy(a)), (x1 * b, fy(b)), (x0 * b, fy(b))]
                    if (n + k) % 2:
                        p.poly(q, '#a87f4e', .30)
                    c = [(mix(q[0][0], q[2][0], .5), mix(q[0][1], q[2][1], .5))]
                    p.line([q[0], c[0], q[2]], '#8a6238', .12 * b, .5)
                    p.line([q[1], c[0], q[3]], '#8a6238', .12 * b, .5)
                    p.poly(q, None, edge='#8a6238', ew=.14 * b, a=.55)
            for s in (-1, 1):                                              # window light on the floor
                p.poly([(s * 30, 26), (s * 56, 26), (s * 74, -34), (s * 26, -34)], '#fff8dc', .34)
    return Art(-62, -66, 62, 106, 13, paint, grain=.03)


# --- the chest --------------------------------------------------------------------
DOORS = {'left': (-20, -7.2), 'mid': (-5.6, 7.0), 'right': (7.0, 19.8)}


def lid(p):
    a, b, c, d = top(-22.4, -1), top(22.4, -1), top(22.4, 25), top(-22.4, 25)
    shaded(p, [a, b, c, d], [(0, '#c99763'), (1, '#8a5630')], (0, 32, 0, 40), .3)
    p.poly([(a[0], a[1] - 1.5), (b[0], b[1] - 1.5), b, a], p.shade(0, 33, 0, 31, [(0, '#a26a3a'), (1, '#5a341d')]))
    ink(p, [(a[0], a[1] - 1.5), (b[0], b[1] - 1.5), b, a], .26)
    p.line([(a[0] + .3, a[1] - .35), (b[0] - .3, b[1] - .35)], '#f0c890', .16, .8)
    q = [top(-10.2, 1.6), top(10.2, 1.6), top(10.2, 22), top(-10.2, 22)]
    p.poly(q, '#3a1d10', edge=GILT, ew=.24)
    for i in range(8):
        for j in range(8):
            x, y = -9 + i * 2.25, 2.8 + j * 2.25
            p.poly([top(x, y), top(x + 2.25, y), top(x + 2.25, y + 2.25), top(x, y + 2.25)], '#f1e4c6' if (i + j) % 2 else '#8a3a2a')


def case(p):
    """The closed chest without its doors: frame, posts, drawer, casters."""
    for x in (-18.6, 18.6):
        p.disc(x, 1.5, 1.45, BRASS, edge=INK, ew=.26)
        p.disc(x, 1.5, .5, '#7a5520')
        p.poly([(x - 1, 2.2), (x + 1, 2.2), (x + .7, 3.6), (x - .7, 3.6)], '#a8742c', edge=INK, ew=.2)
    wood = [(0, '#96602f'), (.5, WALNUT), (1, '#54301a')]
    for q in ([(-21, 3), (21, 3), (21, 5), (-21, 5)], [(-21, 9.6), (21, 9.6), (21, 11.4), (-21, 11.4)], [(-21, 30.3), (21, 30.3), (21, 32), (-21, 32)],
              [(-21, 3), (-20, 3), (-20, 32), (-21, 32)], [(20, 3), (21, 3), (21, 32), (20, 32)], [(-7.2, 11), (-5.6, 11), (-5.6, 31), (-7.2, 31)]):
        p.poly(q, p.shade(-21, 32, 21, 3, wood))
        x0, y0, x1, y1 = q[0][0], q[0][1], q[2][0], q[2][1]
        grain(p, x0, y0, x1, y1, 24, int(x1 * 7 + y1), flat=x1 - x0 > y1 - y0)
    p.poly([(-21, 3), (21, 3), (21, 32), (-21, 32)], None)
    ink(p, [(-21, 3), (21, 3), (21, 32), (-21, 32)], .42)
    for x in (-6.4,):
        for y in (11.4, 30.3):
            p.disc(x, y, .5, GILT, edge=INK, ew=.12)
    lid(p)


def drawer_front(p):
    q = [(-20, 5), (20, 5), (20, 9.6), (-20, 9.6)]
    shaded(p, q, [(0, '#cd9860'), (1, '#8f5a32')], (0, 9.6, 0, 5), .28)
    grain(p, -19.8, 5.2, 19.8, 9.4, 70, 4)
    p.box(-19, 5.8, 19, 8.8, None, edge='#5a341d', ew=.16)
    for x in (-11, 11):
        p.disc(x, 7.3, .85, BRASS, edge=INK, ew=.2)
        p.disc(x - .2, 7.5, .3, '#fff0c0')
    p.disc(0, 7.5, .42, BRASS, edge=INK, ew=.14)
    p.line([(0, 7.4), (0, 6.8)], INK, .22)


def panel(p, x0, x1, key=None, seed=1):
    """One closed door, 19 inches high."""
    y0, y1 = 11.4, 30.3
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    shaded(p, q, [(0, '#c08a55'), (1, '#845028')], (x0, y1, x1, y0), .3)
    grain(p, x0 + .1, y0 + .1, x1 - .1, y1 - .1, 70, seed, flat=False)
    for d, tone, w in ((1.5, '#4e2c17', .34), (1.95, '#e2b27a', .16), (2.5, '#4e2c17', .16)):
        c = 1.4
        r = [(x0 + d + c, y0 + d), (x1 - d - c, y0 + d), (x1 - d, y0 + d + c), (x1 - d, y1 - d - c), (x1 - d - c, y1 - d), (x0 + d + c, y1 - d), (x0 + d, y1 - d - c), (x0 + d, y0 + d + c)]
        p.poly(r, None, edge=tone, ew=w)
    m = (x0 + x1) / 2
    p.poly(curve([(m, 25.6), (m + 2.1, 20.9), (m, 16.2), (m - 2.1, 20.9)], 8), '#e0b27c', .75, edge='#4e2c17', ew=.14)      # inlay
    p.line([(m, 24.8), (m, 17)], '#4e2c17', .12)
    if key is not None:
        p.poly(curve([(key, 22.7), (key + .62, 21.6), (key + .4, 19.8), (key, 19.2), (key - .4, 19.8), (key - .62, 21.6)], 8), BRASS, edge=INK, ew=.14)
        p.disc(key, 21.4, .22, INK)
        p.line([(key, 21.3), (key, 20.4)], INK, .16)


@functools.lru_cache(None)
def chest(closed=True):
    def paint(p):
        case(p)
        if closed:
            drawer_front(p)
            panel(p, *DOORS['left'], key=-8.3, seed=11)
            panel(p, *DOORS['mid'], seed=12)
            panel(p, *DOORS['right'], key=8.2, seed=13)
    return Art(-24, -.4, 24, 41, 46, paint, grain=.03)


@functools.lru_cache(None)
def door(name):
    x0, x1 = DOORS[name]
    return Art(x0 - .3, 11, x1 + .3, 30.7, 40, lambda p: panel(p, x0, x1, dict(left=-8.3, mid=None, right=8.2)[name], dict(left=11, mid=12, right=13)[name]), grain=.03)


# --- the figure ---------------------------------------------------------------------
def sleeve(p, way, widths, light='#c23a3a', dark=DEEP, w=.42):
    """A bent sleeve that grows out of the shoulder: no line where it meets the body."""
    q = merged(tube(curve(way, 8, False), widths), 16)
    ys = [y for _, y in way]
    p.poly(q, p.shade(0, max(ys), 0, min(ys), [(0, light), (1, dark)]))
    n = max(range(len(q)), key=lambda k: q[k][1])                          # leave the shoulder open
    q = q[n:] + q[:n]
    m = len(q) // 14
    ink(p, q[m:-m], w, close=False)
    for d in (-.9, .9):
        f_ = [(x + d, y + .3 * d) for x, y in curve(way, 6, False)]
        p.line(f_[len(f_) // 3:len(f_) * 3 // 4], dark, w * .7, .55)


@functools.lru_cache(None)
def turk():
    """Everything but the arm that plays (on our right)."""
    def paint(p):
        back = curve([(-3.6, 55), (-8.6, 53.2), (-11.6, 49), (-13.4, 43), (-14.6, 37), (0, 35), (14.2, 37), (12.8, 43), (11.2, 49), (8.6, 53.2), (3.6, 55)], 10)
        shaded(p, back, [(0, '#c23a3a'), (.5, ROBE), (1, DEEP)], (-10, 54, 12, 37), .42)
        for x, k in ((-8.4, -1), (8.4, 1), (-10.8, -1), (10.8, 1)):        # folds
            p.line(curve([(x * .82, 51), (x, 45), (x * 1.08, 38)], 8, False), DEEP, .34, .7)
        r = np.random.default_rng(5)
        for x, y in zip(r.uniform(-12.6, 12.6, 60), r.uniform(38, 52, 60)):  # woven flowers
            if abs(x) > 5.4 and abs(x) < 13.6 - (y - 38) * .28:
                p.disc(x, y, .26, SASH, .75)
        tunic = curve([(-3.0, 54.5), (-3.8, 47), (-4.6, 37), (4.6, 37), (3.8, 47), (3.0, 54.5)], 8)
        shaded(p, tunic, [(0, '#f4dfae'), (1, '#c9a25c')], (-4, 54, 4, 37), .2)
        with p.clip(tunic):
            for x in np.arange(-5, 5, 1.05):
                p.line([(x * .72, 55), (x, 36)], '#b8543a', .26, .8)
        p.poly(curve([(-5, 43.4), (0, 42.4), (5, 43.4), (5.2, 40.2), (0, 39.2), (-5.2, 40.2)], 8), SASH, edge=INK, ew=.22)
        for k in range(4):
            p.line(curve([(-4.9, 42.8 - .8 * k), (0, 41.8 - .8 * k), (4.9, 42.8 - .8 * k)], 6, False), '#94601a', .16, .8)
        for s in (-1, 1):                                                  # fur edge
            f_ = curve([(s * 2.2, 55.6), (s * 5.0, 54.2), (s * 6.6, 47), (s * 7.4, 37), (s * 4.4, 37), (s * 3.9, 47), (s * 3.0, 53)], 8)
            shaded(p, f_, [(0, '#fff8e4'), (1, '#cdb88e')], (-6, 55, 6, 37), .26)
            for y in np.arange(38.5, 53.5, 2.3):
                x = s * (5.8 - (y - 38) * .075)
                p.line([(x, y), (x - s * .15, y - .85)], '#4a3324', .32)
        # neck and head: a carved wooden face, no real person
        p.poly([(-1.9, 56.6), (1.9, 56.6), (2.3, 53.6), (-2.3, 53.6)], '#9a6338', edge=INK, ew=.22)
        p.line([(-2.0, 55.2), (2.0, 55.2)], '#4e2c17', .2)
        face = curve([(-3.15, 62.4), (-3.2, 59.6), (-2.5, 57.3), (0, 55.6), (2.5, 57.3), (3.2, 59.6), (3.15, 62.4)], 10)
        shaded(p, face, [(0, '#d9a16a'), (1, '#a4683a')], (-3, 62, 3, 56), .32)
        p.poly(curve([(-3.1, 59.7), (-1.5, 58.6), (0, 58.9), (1.5, 58.6), (3.1, 59.7), (2.7, 56.9), (0, 53.6), (-2.7, 56.9)], 8), '#241a18', edge=INK, ew=.2)     # beard
        p.poly(curve([(0, 59.0), (1.7, 58.7), (3.0, 59.7), (1.4, 58.1), (0, 58.4), (-1.4, 58.1), (-3.0, 59.7), (-1.7, 58.7)], 6), '#0f0b0c')
        p.line([(-.85, 57.8), (.85, 57.8)], '#8a3a2a', .3)
        p.line(curve([(-.2, 61.4), (-.55, 59.7), (.3, 59.4)], 6, False), '#6e4020', .2)
        for s in (-1, 1):
            p.poly(curve([(s * .7, 61.0), (s * 1.5, 61.5), (s * 2.4, 61.0), (s * 1.5, 60.6)], 6), '#f6ecd6', edge=INK, ew=.13)
            p.line(curve([(s * .5, 62.0), (s * 1.6, 62.7), (s * 2.7, 62.1)], 6, False), '#241a18', .38)
        # turban
        t = curve([(-4.9, 63.4), (-5.5, 66), (-4.2, 69.4), (-1.6, 71.2), (1.6, 71.2), (4.2, 69.4), (5.5, 66), (4.9, 63.4), (0, 62.2)], 12)
        shaded(p, t, [(0, '#fffaf0'), (.55, '#ecdcba'), (1, '#b99d6c')], (-4, 71, 5, 62), .42)
        with p.clip(t):
            for k in range(7):
                y = 62.6 + k * 1.35
                p.line(curve([(-6, y + 1.9), (-2, y - .1 + .1 * k), (2.4, y + .9), (6, y + 2.8)], 8, False), '#a58a5c', .2, .9)
                p.line(curve([(-6, y + 1.55), (-2, y - .42 + .1 * k), (2.4, y + .55), (6, y + 2.45)], 8, False), '#fffdf5', .16, .7)
        p.poly(curve([(-1.7, 71.0), (-1.2, 72.3), (0, 72.8), (1.2, 72.3), (1.7, 71.0), (0, 70.4)], 8), ROBE, edge=INK, ew=.26)      # red cap in the middle
        p.disc(0, 72.55, .42, '#1a1110', squash=.5)                        # the opening nobody noticed
        p.poly(curve([(0, 67.6), (1.05, 66), (0, 64.2), (-1.05, 66)], 6), '#4a78a0', edge=GILT, ew=.34)
        p.disc(-.25, 66.5, .26, '#e8f4ff')
        # the arm that only rests (on our left)
        sleeve(p, [(-8.4, 51.4), (-12.6, 47.4), (-15.0, 42.8), (-13.2, 39.6), (-8.8, 38.2)], [4.2, 6.0, 6.2, 5.2, 3.7])
        p.poly(ribbon([(-9.4, 38.5), (-8.0, 38.0)], [4.0, 3.9]), FUR, edge=INK, ew=.22)
        p.poly(curve([(-8.2, 39.4), (-6.0, 39.1), (-4.0, 38.2), (-4.2, 37.3), (-6.4, 36.9), (-8.2, 37.1)], 8), '#c58a55', edge=INK, ew=.24)
        for k in range(3):
            p.line([(-5.8, 38.8 - k * .6), (-4.3, 38.2 - k * .4)], '#6e4020', .14)
    return Art(-20, 34, 20, 74, 44, paint, grain=.03)


def reach(hx, hy, lift=0.):
    """Elbow for a hand at (hx, hy)."""
    return mix(14.6, (hx + 14) / 2, .25), 43.4 + .25 * (hy - 39) + lift


def playing_arm(p, hx, hy, close=1., bare=False):
    """The arm on our right. bare shows the rods inside instead of the sleeve."""
    ex, ey = reach(hx, hy)
    if bare:
        for a, b in (((8.8, 50.4), (ex, ey)), ((ex, ey), (hx + 1.2, hy + .6))):
            p.line([a, b], INK, 1.9)
            p.line([a, b], '#c58a55', 1.45)
            p.line([(a[0] - .2, a[1] + .25), (b[0] - .2, b[1] + .25)], '#f0c890', .3)
            n = np.hypot(b[0] - a[0], b[1] - a[1])
            dx, dy = -(b[1] - a[1]) / n * 1.7, (b[0] - a[0]) / n * 1.7
            p.line([(a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)], INK, .5)
            p.line([(a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)], BRASS, .3)
        for x, y in ((8.8, 50.4), (ex, ey), (hx + 1.2, hy + .6)):
            p.disc(x, y, 1.5, BRASS, edge=INK, ew=.26)
            p.disc(x, y, .5, '#7a5520')
    else:
        sleeve(p, [(8.4, 51.4), (mix(8.4, ex, .62) + .9, mix(51.4, ey, .55)), (ex + .6, ey), (mix(ex, hx, .45), mix(ey, hy, .62) - .5), (hx + 2.6, hy + 1.2)], [4.2, 6.0, 6.2, 5.2, 3.8])
        p.poly(ribbon([(hx + 2.9, hy + 1.35), (hx + 1.6, hy + .8)], [4.1, 3.9]), FUR, edge=INK, ew=.24)
    wooden_hand(p, hx, hy, close)


def wooden_hand(p, x, y, close=1., s=1.):
    """Seen from the front, fingers pointing down and to our left around (x, y)."""
    with p.at(x, y, 0, s):
        p.poly(curve([(2.0, 1.9), (.2, 2.0), (-1.1, 1.3), (-.9, .3), (.6, -.2), (2.0, .1)], 8), '#c58a55', edge=INK, ew=.24)
        for k in range(3):
            o = (1 - close) * (.5 - .1 * k)
            q = [(-.4 + .55 * k, 1.0), (-1.05 + .5 * k - o, .1), (-.6 + .42 * k - o, -.95)]
            p.line(q, INK, .74)
            p.line(q, ('#d29a64', '#c98f59', '#bd8350')[k], .5)
            p.disc(*q[1], .13, '#6e4020')
        q = [(.9, .7), (.75 + (1 - close) * .7, -.3), (.2 + (1 - close) * .8, -1.0)]
        p.line(q, INK, .7)
        p.line(q, '#d9a36c', .46)


# --- chess pieces, about 3.4 inches for the king -------------------------------------
SHAPES = {
    'pawn': [(.62, 0), (.62, .22), (.46, .34), (.24, .7), (.22, 1.05), (.40, 1.14), (.22, 1.24), (.37, 1.5), (.30, 1.78), (0, 1.9)],
    'rook': [(.72, 0), (.72, .28), (.52, .42), (.36, .9), (.36, 1.5), (.6, 1.66), (.6, 2.15), (0, 2.15)],
    'bishop': [(.72, 0), (.72, .28), (.5, .42), (.26, .95), (.24, 1.6), (.46, 1.7), (.24, 1.82), (.42, 2.15), (.28, 2.55), (.08, 2.72), (.12, 2.86), (0, 2.95)],
    'queen': [(.78, 0), (.78, .3), (.55, .45), (.28, 1.1), (.26, 2.0), (.52, 2.12), (.28, 2.26), (.58, 2.9), (.3, 2.84), (.14, 3.0), (0, 3.12)],
    'king': [(.8, 0), (.8, .3), (.56, .45), (.3, 1.1), (.28, 2.1), (.54, 2.22), (.3, 2.36), (.56, 2.95), (.12, 3.02), (.12, 3.16), (.3, 3.2), (.3, 3.36), (.12, 3.36), (.12, 3.56), (0, 3.56)],
}
HORSE = [(.72, 0), (.72, .28), (.5, .42), (.42, .7), (.62, 1.5), (.55, 2.2), (.2, 2.62), (.12, 2.85), (-.06, 2.6), (-.34, 2.44), (-.78, 1.98), (-.72, 1.72), (-.44, 1.74), (-.12, 1.86), (-.3, 1.5), (-.44, 1.0), (-.42, .7), (-.5, .42), (-.72, .28), (-.72, 0)]


def piece(p, kind, x, y, s=1., red=False, turn=0., ew=.1, face=1):
    a, b, c = ('#e2604a', '#b03027', '#6e1a18') if red else ('#fffaf0', '#ead9b4', '#b0925c')
    with p.at(x, y, turn, s, sx=s * face):
        if kind == 'knight':
            q = curve(HORSE[3:-3], 5, False)
            q = HORSE[:3] + q + HORSE[-3:]
        else:
            h = SHAPES[kind]
            q = h + [(-u, v) for u, v in h[::-1]]
        p.poly(q, p.shade(-.7, 0, .7, 0, [(0, b), (.3, a), (.65, b), (1, c)]))
        ink(p, q, ew)
        if kind == 'knight':
            p.disc(-.26, 2.18, .07, INK)
            for k in range(4):
                p.line([(.42 - .02 * k, 2.2 - .34 * k), (.2, 2.0 - .34 * k)], c, .07)
        p.line([(-.6, .3), (.6, .3)], c, .07, .9)


GAME = [('rook', -8, 21, 1), ('knight', -5.6, 21, 1), ('king', .8, 21, 1), ('bishop', 3.4, 21, 1), ('rook', 7.8, 21, 1), ('pawn', -7.8, 18.6, 1), ('pawn', -5.6, 16.4, 1), ('pawn', -1.2, 14, 1),
        ('pawn', 5.6, 18.6, 1), ('pawn', 7.8, 18.6, 1), ('queen', -1.2, 9.6, 0), ('pawn', 1.1, 11.8, 0), ('pawn', -7.8, 5, 0), ('pawn', -5.6, 5, 0), ('pawn', 5.6, 5, 0), ('pawn', 7.8, 5, 0),
        ('rook', -7.8, 2.9, 0), ('bishop', -3.4, 2.9, 0), ('king', 1.1, 2.9, 0), ('knight', 5.6, 2.9, 0)]


@functools.lru_cache(None)
def position(skip=()):
    def paint(p):
        for n, (kind, x, d, red) in enumerate(GAME):
            if n not in skip:
                p.disc(*top(x + .15, d - .2), .85, '#1a0d08', .35, squash=.35)
                piece(p, kind, *top(x, d), 1.0 - .008 * d, red, ew=.13, face=1 if x < 0 else -1)
    return Art(-12, 32, 12, 44, 60, paint)


# --- what is inside -------------------------------------------------------------------
def gear(p, x, y, r, n, turn, tone=BRASS, dark='#8c5f22', spokes=5, ew=.16):
    q = []
    for k in range(n):
        a = 2 * math.pi * k / n + math.radians(turn)
        w = math.pi / n
        for d, u in ((-.62, .87), (-.34, 1.0), (.34, 1.0), (.62, .87)):
            q.append((x + r * u * math.cos(a + d * w), y + r * u * math.sin(a + d * w)))
    p.poly(q, p.shade(x - r, y + r, x + r, y - r, [(0, '#ffdf8e' if tone == BRASS else '#9aa1a8'), (.5, tone), (1, dark)]), edge=INK, ew=ew)
    if spokes:
        for k in range(spokes):
            a, b = (2 * math.pi * (k + e) / spokes + math.radians(turn) for e in (.14, .86))
            h = [(x + r * .72 * math.cos(v), y + r * .72 * math.sin(v)) for v in np.linspace(a, b, 7)] + [(x + r * .3 * math.cos(v), y + r * .3 * math.sin(v)) for v in np.linspace(b - .12, a + .12, 4)]
            p.poly(h, '#3a1712', edge=INK, ew=ew * .8)
    p.disc(x, y, r * .17, '#5a3a14', edge=INK, ew=ew * .8)


TRAIN = [(-16.2, 26.4, 3.5, 18, 1, BRASS, 5), (-10.8, 23.2, 2.9, 15, -1.2, BRASS, 4), (-15.6, 19.2, 3.9, 20, -.9, '#c98f35', 6), (-9.6, 17.2, 2.1, 11, 1.64, IRON, 0),
         (-16.4, 13.5, 2.2, 12, 1.5, BRASS, 0), (-11.0, 13.4, 2.6, 14, -1.29, BRASS, 5), (-9.2, 28.2, 2.0, 11, 1.64, IRON, 0)]


def works(p, t, speed=26.):
    """The clockwork in the small cupboard: it turns, and does nothing."""
    p.box(-19.2, 11.9, -7.6, 12.5, '#a8742c', edge=INK, ew=.16)
    for x in (-18.6, -8.2):
        p.box(x - .35, 11.9, x + .35, 30.0, '#b98a3a', edge=INK, ew=.14)
    for x, y, r, n, w, tone, s in TRAIN[::-1]:
        gear(p, x, y, r, n, t * speed * w * 3.5 / max(r, 1), tone, '#22262c' if tone == IRON else '#8c5f22', s)
    p.box(-14.2, 28.6, -10.4, 30.2, '#c98f35', edge=INK, ew=.16, r=.3)         # a pinned barrel, like a music box
    for k in range(6):
        p.disc(-13.9 + k * .64, 29.4 + .4 * math.sin(k * 2 + t * 3), .11, '#fff0c0')


@functools.lru_cache(None)
def room():
    """The empty inside of the chest, cut open from the front."""
    def paint(p):
        p.box(-20.4, 4.4, 20.4, 31.6, p.shade(20, 20, -20, 18, [(0, '#c8643a'), (.45, '#96382c'), (1, '#5b211f')]))
        for x in np.arange(-20, 20.4, 3.4):                                # boards of the back wall
            p.line([(x, 10), (x, 31.6)], '#3f1716', .16, .7)
        grain(p, -20, 10, 20, 31.4, 150, 9, '#3f1716', .5, flat=False)
        for x, y, r, s in ((14.6, 26, 3.4, 1), (-1.8, 26.6, 3.0, -1)):       # the brass quadrants of the old drawings
            q = [(x, y - r)] + [(x + s * r * math.sin(a), y - r + r * math.cos(a) * 1.0) for a in np.linspace(0, math.pi / 2, 12)]
            p.poly(q, None, edge='#d9a441', ew=.4, a=.7)
        p.box(-20.4, 4.4, 20.4, 10.2, p.shade(0, 10, 0, 4.4, [(0, '#4a1c1a'), (1, '#2a1110')]))        # the space behind the drawer
        for y in (5.5, 6.2):
            p.box(-20, y - .16, 20, y + .16, '#7d848c', edge=INK, ew=.08)         # rails
        for x in np.arange(-19, 20, 2.6):
            p.box(x, 4.7, x + .7, 6.6, '#6b4526', edge=INK, ew=.06)
    return Art(-20.6, 4, 20.6, 32, 46, paint, grain=.05)


def cuts(p, drawer=False):
    """Sawn faces: ink with a thin chalk line."""
    for q in ((-21, 3, 21, 4.5), (-21, 3, -20, 32), (20, 3, 21, 32), (-7.0, 10.2, -5.9, 31), (-21, 31.2, 21, 32.2)):
        p.box(*q, INK)
        x0, y0, x1, y1 = q
        if x1 - x0 > y1 - y0:
            p.line([(x0 + .3, y1 - .22), (x1 - .3, y1 - .22)], CHALK, .13, .9)
        else:
            p.line([(x1 - .22, y0 + .5), (x1 - .22, y1 - .5)], CHALK, .13, .9)


def plates(p, up=-1, k=0.):
    """The row of iron discs that hang under the board."""
    for n in range(8):
        x, lift = -8 + n * 2.28, k if n == up else 0.
        p.line([(x - .5, 31.2), (x + .1, 30.6 + .3 * lift)], '#caa15a', .1)
        p.line([(x + .1, 31.0), (x + .1, 30.1 + .75 * lift)], '#caa15a', .09)
        p.disc(x + .1, 30.0 + .75 * lift, .62, '#aeb6bd' if n != up or lift < .1 else '#fff2c4', edge=INK, ew=.12, squash=.42)


def flame(p, x, y, s, t, seed=0.):
    """A candle flame about 1.6 s high, standing on (x, y)."""
    b = .18 * math.sin(t * 7.3 + seed) + .1 * math.sin(t * 12.1 + 2 * seed)
    h = 1.65 + .14 * math.sin(t * 9.7 + seed)
    for w, u, tone in ((.46, 1., '#f28a24'), (.33, .8, '#ffc846'), (.17, .5, '#fff6d8')):
        p.poly(curve([(x, y), (x + w * s, y + .42 * s * u), (x + (w * .55 + b * .5) * s, y + h * .62 * s * u), (x + b * s, y + h * s * u), (x + (-w * .55 + b * .5) * s, y + h * .62 * s * u), (x - w * s, y + .42 * s * u)], 6), tone, .95)
    p.line([(x, y - .15 * s), (x, y + .3 * s)], '#2a1812', .09 * s)


def candle(p, x, y, t, s=1., high=3.4, lit=True, seed=0.):
    """Candle in a brass chamberstick; (x, y) is the middle of its foot. Returns the foot of the flame."""
    with p.at(x, y, 0, s):
        p.poly(curve([(-2.1, .5), (-1.5, 0), (1.5, 0), (2.1, .5), (1.4, .42), (-1.4, .42)], 6), BRASS, edge=INK, ew=.14)
        p.disc(2.5, .62, .55, None, edge=INK, ew=.4)
        p.disc(2.5, .62, .55, None, edge=BRASS, ew=.22)
        p.box(-.62, .3, .62, 1.2, '#c98f35', edge=INK, ew=.13)
        p.box(-.45, 1.1, .45, high, p.shade(-.5, 0, .5, 0, [(0, '#fffdf2'), (1, '#dcc795')]), edge=INK, ew=.13, r=.1)
        for u, d in ((-.36, .5), (.2, .9), (.38, .4)):
            p.line([(u, high - .12), (u, high - d)], '#fffef6', .13)
            p.disc(u, high - d, .09, '#fffef6')
    if lit:
        flame(p, x, y + high * s, s, t, seed)
    return x, y + high * s


def limb(p, way, widths, light, dark, w=.26):
    q = merged(tube(curve(way, 6, False), widths), 18)
    xs, ys = [v[0] for v in q], [v[1] for v in q]
    p.poly(q, p.shade(min(xs), max(ys), max(xs), min(ys), [(0, light), (1, dark)]))
    ink(p, q, w)


LINEN, BREECH, VEST = ('#fff6e0', '#d2b98c'), ('#5f8ea6', '#2f5265'), ('#eab042', '#a86a1c')


def player(p, x, t, bend=1., vest=VEST, hand=None, rod=None):
    """You: sitting on the sliding seat with the back to the clockwork, x is the seat. bend 1: knees up, 0: legs straight behind the drawer."""
    with p.at(x, 0):
        p.box(-3.4, 7.0, 3.6, 8.0, '#8a5630', edge=INK, ew=.2, r=.2)         # the seat
        for u in (-2.4, 2.4):
            p.disc(u, 6.5, .62, IRON, edge=INK, ew=.16)
            p.disc(u, 6.5, .2, '#c9ced3')
        far = [(1.2, 9.6), (mix(9.6, 9.0, bend), mix(8.8, 12.2, bend)), (mix(18.6, 14.6, bend), mix(7.6, 6.4, bend))]
        near = [(0, 9.8), (mix(9.0, 9.4, bend), mix(9.4, 15.0, bend)), (mix(18.0, 13.6, bend), mix(8.2, 6.4, bend))]
        for way, m in ((far, .82), (near, 1.)):
            k, a = way[1], way[2]
            limb(p, [mix_(way[1], way[2], .1), mix_(way[1], way[2], .5), a], [3.0 * m, 2.9 * m, 1.7 * m], '#fffaf0' if m == 1 else '#d8c9ac', '#c2a97e' if m == 1 else '#9c835c')   # stocking
            limb(p, [way[0], mix_(way[0], k, .5), k, mix_(k, a, .12)], [4.6 * m, 4.2 * m, 3.5 * m, 3.2 * m], BREECH[0] if m == 1 else BREECH[1], BREECH[1] if m == 1 else '#22404f')
            p.line([mix_(k, a, .08), mix_(k, a, .16)], '#e8d6a8', .4)
            p.poly(curve([(a[0] - .9, a[1] - 1.2), (a[0] - .8, a[1] + .8), (a[0] + .7, a[1] + .7), (a[0] + 3.3, a[1] - .4), (a[0] + 3.3, a[1] - 1.3)], 8), '#241a18', edge=INK, ew=.2)
            p.box(a[0] + .5, a[1] - .1, a[0] + 1.5, a[1] + .7, None, edge='#ead9a8', ew=.22)
        body = curve([(-3.0, 8.8), (-3.6, 13.6), (-3.2, 18.6), (-1.0, 21.8), (2.4, 22.0), (3.6, 19.4), (3.4, 14.4), (3.4, 8.8)], 10)
        p.poly(body, p.shade(4, 20, -4, 10, [(0, vest[0]), (1, vest[1])]))
        ink(p, body, .32)
        p.line(curve([(3.0, 19.4), (2.6, 14), (2.9, 9.4)], 8, False), '#6e4312', .2)
        for k in range(5):
            p.disc(3.0 - .1 * (k % 2), 18 - k * 1.8, .2, '#fff0c0', edge=INK, ew=.06)
        p.line(curve([(-2.8, 12), (-.4, 11), (2.8, 11.4)], 8, False), '#7a4a14', .2, .7)
        # head, turned to the candle and up to the discs
        p.poly([(-.2, 21.2), (2.4, 21.6), (2.8, 24), (.4, 24)], '#d99a68', edge=INK, ew=.2)
        p.poly(curve([(-1.0, 22.6), (.6, 23.2), (2.9, 23.0), (3.2, 21.6), (.6, 20.9), (-1.2, 21.4)], 8), LINEN[0], edge=INK, ew=.2)
        with p.at(1.6, 25.6, 14):
            f_ = curve([(-1.6, 1.9), (.4, 2.6), (1.9, 2.0), (2.3, 1.0), (2.2, .5), (2.95, -.35), (2.35, -.75), (2.4, -1.3), (1.9, -2.2), (.5, -2.2), (-1.0, -1.4), (-2.0, .2)], 8)
            p.poly(f_, p.shade(3, 0, -2, 0, [(0, '#f7c48c'), (1, '#b8764a')]))
            ink(p, f_, .24)
            h_ = curve([(2.2, 1.4), (2.0, 2.6), (.2, 3.3), (-2.0, 2.6), (-3.0, .6), (-2.6, -1.4), (-1.4, -1.9), (-.8, -.6), (-.2, .9), (1.0, 1.5)], 8)
            p.poly(h_, p.shade(0, 3, 0, -2, [(0, '#7a4a2a'), (1, '#3f2415')]))
            ink(p, h_, .22)
            for k in range(3):
                p.line(curve([(1.4 - k * .9, 2.5 - .1 * k), (-.8 - .5 * k, 1.9 - .5 * k), (-2.1, -.4 - .3 * k)], 6, False), '#2a170d', .12, .8)
            tail = curve([(-2.4, -1.0), (-3.5, -1.8), (-4.2, -3.6), (-3.3, -3.4), (-2.6, -2.2), (-1.8, -1.6)], 8)
            p.poly(tail, '#5a3420', edge=INK, ew=.18)
            p.line([(-3.3, -1.1), (-2.3, -2.0)], '#c23a3a', .62)
            p.disc(-.2, .0, .5, '#d08c5c', edge=INK, ew=.12, squash=1.3)
            p.line([(1.35, .62), (2.0, .72)], INK, .17)
        # arms: one on the small board, one on the rod
        for way, m in (((rod, .86) if rod else (None, 1)), ((hand, 1.) if hand else (None, 1))):
            if way is None:
                continue
            hx, hy = way[0] - x, way[1]
            ex, ey = (.6 + hx) / 2 + (1.6 if hy < 20 else 1.0), min(18.8, (19.6 + hy) / 2) - 2.8
            limb(p, [(.4, 20.0), (mix(.4, ex, .5) - .3, mix(20.0, ey, .5) - .3), (ex, ey), (mix(ex, hx, .82), mix(ey, hy, .82))], [3.4 * m, 3.4 * m, 2.7 * m, 2.1 * m], *(LINEN if m == 1 else ('#dcc79a', '#a88d5e')))
            p.line([(mix(ex, hx, .78), mix(ey, hy, .78)), (mix(ex, hx, .86), mix(ey, hy, .86))], '#fffaf0', 2.1 * m)
            fist(p, hx, hy, 1.0 * m, math.degrees(math.atan2(hy - ey, hx - ex)))


def mix_(a, b, u):
    return mix(a[0], b[0], u), mix(a[1], b[1], u)


def fist(p, x, y, s, turn, skin=('#f3bd88', '#bb7a4c')):
    with p.at(x, y, turn, s):
        q = merged([curve([(-1.7, -.8), (-1.6, .8), (0, 1.1), (.9, .7), (.9, -.8), (0, -1.1)], 6), *tube([(-.6, .9), (.5, 1.25), (1.25, .95)], [.8, .8, .6])], 40)
        p.poly(q, p.shade(0, 1, 0, -1, [(0, skin[0]), (1, skin[1])]))
        ink(p, q, .2)
        for k in range(3):
            p.line([(.15, .4 - k * .5), (1.0, .42 - k * .46)], INK, .1, .7)


def pegs(p, x, y, turn=-12., s=1., up=0):
    """The player's own small board, seen from the side, with its pegs."""
    with p.at(x, y, turn, s):
        p.box(-4.2, -.45, 4.2, .3, '#a8693a', edge=INK, ew=.18)
        for n in range(8):
            u = -3.6 + n * 1.03
            red = n % 3 == 0
            v = .3 + (.9 if n == up else 0)
            p.line([(u, v), (u, v + .75)], INK, .42)
            p.line([(u, v), (u, v + .75)], '#c23a3a' if red else '#f6ead0', .26)
            p.disc(u, v + .95, .3, '#c23a3a' if red else '#f6ead0', edge=INK, ew=.1)


def smoke(p, way, t, w=(.4, 1.6), tone=CHALK, a=.8, wild=1., n=3, fade=True):
    """Threads of smoke along a path (bottom to top), twisting as they climb."""
    q = np.array(way, float)
    u = np.linspace(0, 1, len(q))
    d = np.gradient(q, axis=0)
    d /= np.maximum(1e-9, np.hypot(d[:, 0], d[:, 1]))[:, None]
    side = np.stack([-d[:, 1], d[:, 0]], 1)
    y0, y1 = q[0], q[-1]
    for k in range(n):
        sway = np.sin(u * (5 + 1.3 * k) - t * (2.1 + .3 * k) + k * 2.2) * (.15 + u) * wild * (.5 + .3 * k)
        c = q + side * sway[:, None]
        band = ribbon(c, [mix(*w, v) * (1 - .22 * k) * (.72 + .5 * abs(math.sin(v * 7 - t * 1.7 + k * 1.9))) for v in np.linspace(0, 1, 12)])
        ink_ = [(0, tone, a * .95), (.55, tone, a * .7), (1, tone, 0.)] if fade else [(0, tone, a), (1, tone, a)]
        p.poly(band, p.shade(*y0, *y1, ink_))



def pinch(p, x, y, turn=0., s=1., coat=('#4b6072', '#26343f'), skin=('#f3c08e', '#bd7e52'), reach_=14.):
    """Thumb and fingers meet at (x, y); the arm leaves along the turned x axis."""
    with p.at(x, y, turn, s):
        q = merged(tube([(4.6, .1), (reach_, .3)], [3.6, 4.6]), 14)
        p.poly(q, p.shade(0, 2, 0, -2, [(0, coat[0]), (1, coat[1])]))
        ink(p, q, .3)
        p.poly([(4.4, -1.75), (5.9, -1.85), (5.9, 2.0), (4.4, 1.85)], '#fffaf0', edge=INK, ew=.2)
        def finger(way, w, tone):
            q = merged(tube(curve(way, 6, False), w), 40)
            p.poly(q, p.shade(0, 1.6, 0, -1.6, [(0, tone[0]), (1, tone[1])]))
            ink(p, q, .13)
            return q
        dim = tuple(mix_hex(c, '#8a5232', .35) for c in skin)
        finger([(1.05, .15), (1.75, .62), (3.1, .3)], [.5, .62, .8], dim)            # behind the piece
        finger([(.62, .42), (1.5, 1.12), (3.1, .8)], [.52, .66, .9], dim)
        palm = merged([curve([(2.3, 1.1), (3.4, 1.55), (4.7, 1.35), (4.8, -1.3), (3.6, -1.35), (2.4, -.75)], 8)], 30)
        p.poly(palm, p.shade(0, 1.5, 0, -1.4, [(0, skin[0]), (1, skin[1])]))
        ink(p, palm, .15)
        finger([(.05, .22), (1.0, 1.05), (2.1, 1.3), (3.2, .95)], [.46, .62, .74, .86], skin)
        p.poly(curve([(2.7, 1.32), (3.5, 1.3), (3.5, .62), (2.7, .58)], 5), skin[0])
        finger([(.05, -.2), (.95, -.62), (2.0, -.72), (3.3, -.35)], [.46, .66, .74, .95], skin)
        p.poly(curve([(2.7, -.75), (3.6, -.72), (3.6, .1), (2.8, .1)], 5), mix_hex(*skin, .5))
        p.line([(1.0, .78), (1.22, 1.3)], INK, .06, .6)
        p.poly(curve([(.0, -.02), (.42, -.16), (.5, -.36), (.12, -.3)], 5), '#ffe2c4', edge=INK, ew=.05)


@functools.lru_cache(None)
def bonaparte():
    """The guest, from behind: the hat worn across, a plain dark coat. Feet at y = 0, about 60 high with the hat."""
    def paint(p):
        q = curve([(-3.4, 48.4), (-8.6, 46.6), (-10.6, 41), (-12.4, 26), (-13.4, 4), (-14, -22), (14, -22), (13.4, 4), (12.4, 26), (10.6, 41), (8.6, 46.6), (3.4, 48.4)], 10)
        shaded(p, q, [(0, '#66808f'), (1, '#3c5361')], (0, 48, 0, 10), .5)
        p.line([(0, 46), (0, -22)], '#2b3d48', .34)
        for s in (-1, 1):
            p.line(curve([(s * 7.2, 44), (s * 7.0, 34), (s * 7.8, 22)], 8, False), '#2b3d48', .4)
            p.poly(curve([(s * 4.6, 47.6), (s * 9.4, 46.6), (s * 10.6, 43.8), (s * 5.4, 45.2)], 8), GILT, edge=INK, ew=.26)
            for k in range(6):
                p.line([(s * (6.4 + .8 * k), 45.3 - .25 * k), (s * (6.8 + .8 * k), 42.8 - .2 * k)], '#e8c878', .34)
        p.poly([(-3.4, 47.4), (3.4, 47.4), (3.0, 51), (-3.0, 51)], '#a63a34', edge=INK, ew=.3)
        shaded(p, curve([(-3.0, 50.6), (-3.5, 53.6), (-2.6, 56), (2.6, 56), (3.5, 53.6), (3.0, 50.6), (0, 50)], 8), [(0, '#5a4434'), (1, '#33241a')], (0, 56, 0, 50), .3)
        hat = curve([(-10.4, 54.4), (-7.6, 56.6), (-4.4, 60.8), (0, 62.2), (4.4, 60.8), (7.6, 56.6), (10.4, 54.4), (6.0, 54.0), (0, 54.8), (-6.0, 54.0)], 12)
        shaded(p, hat, [(0, '#556873'), (1, '#25333c')], (-8, 62, 8, 54), .5)
        p.line(curve([(-9, 54.9), (-4.6, 59.4), (0, 60.8), (4.6, 59.4), (9, 54.9)], 8, False), '#8fa3ad', .24, .7)
    return Art(-14.6, -22, 14.6, 63.5, 24, paint, grain=.03)


RISE = [(0, 72.5), (.5, 76), (-.8, 80), (1.3, 85), (-.6, 91), (1.8, 98), (.4, 106)]


def rise(p, t, k=0., wide=4.4, a=.92):
    """The thread of smoke above the turban. k: how green."""
    way = curve(RISE, 9, False)
    if k < 1:
        smoke(p, way, t, (.55, wide), '#fbfaf3', a * (1 - k), .55)
    if k > 0:
        smoke(p, way, t, (.6, wide * .9), CLUE, .95 * k, .55)


def stage(f, hand=(5.6, 41.), green=0., smoke_=True, skip=(), close=1., look=0., body=True, closed=True, haze=.42):
    """The room, the figure and the closed chest."""
    t = f.t
    f.art(hall())
    mist(f, '#eef3f0', haze, .02, .62, seed=3)
    if smoke_:
        with f.world() as p:
            rise(p, t, green)
    f.art(turk())
    with f.world() as p:                                                   # painted eyes that roll
        for s in (-1, 1):
            p.disc(s * 1.55 + .34 * look, 61.02, .36, '#5f7480', edge=INK, ew=.1)
            p.disc(s * 1.55 + .34 * look, 61.02, .13, INK)
    f.art(chest(closed))
    f.art(position(skip))
    if body:
        with f.world() as p:
            playing_arm(p, *hand, close)


def inside(f, x=-1., bend=1., lit=1., vest=VEST, hand=(8.6, 18.4), rod=(9.4, 25.4), you=True, up=-1, k=0.):
    """Everything behind the doors, seen from the front."""
    t = f.t
    f.art(room(), tone=None if lit > .5 else (.7, .62, .62))
    with f.world() as p:
        if you:
            if lit:
                p.lamp(17, 17, 20, a=.55)
            p.line([(rod[0] + .3, rod[1] - 1.6), (rod[0] - .3, 31)], INK, .7) if rod else None
            p.line([(rod[0] + .3, rod[1] - 1.6), (rod[0] - .3, 31)], '#e8bd62', .4) if rod else None
            player(p, x, t, bend, vest, hand=hand, rod=rod)
            if hand:
                pegs(p, hand[0] + .6, hand[1] - 1.2, up=5)
            if lit:
                candle(p, 17, 12.4, t)
                p.lamp(17, 17.4, 5, (1, .9, .6), .7)
        else:
            p.poly(curve([(8, 11.2), (17, 11.2), (17.6, 13), (16.6, 14.6), (8.4, 14.6), (7.4, 13)], 8), '#c8443c', edge=INK, ew=.26)      # the red cushion
            for u in (8.0, 17.0):
                p.disc(u, 14.4, .4, GILT, edge=INK, ew=.1)
        works(p, t)
        plates(p, up, k)
        cuts(p)


def words(f, i, text, y=300, size=150, **k):
    f.big(i, text, y, size, INK, **k)


# --- seen from above ------------------------------------------------------------------
@functools.lru_cache(None)
def above():
    """Straight down on the chest: front edge at y = 0, the figure behind it."""
    def paint(p):
        p.box(-26, -30, 26, 56, '#d9c193')
        for i in range(-3, 4):
            for j in range(-4, 8):
                x, y = i * 9, j * 9
                p.box(x, y, x + 9, y + 9, ('#e0cba0', '#cdb07c')[(i + j) % 2], edge='#a07a48', ew=.12)
                p.line([(x, y), (x + 9, y + 9)], '#a07a48', .1, .5)
        for q in (curve([(-15, 24), (-17, 33), (-9, 41), (9, 41), (17, 33), (15, 24)], 10),):
            shaded(p, q, [(0, '#c23a3a'), (1, DEEP)], (-14, 40, 14, 25), .45)
        for s in (-1, 1):
            p.line(curve([(s * 5, 24.5), (s * 6, 32), (s * 3, 39.4)], 8, False), FUR, 2.2)
        p.box(-22.5, -.8, 22.5, 24.8, p.shade(-20, 24, 20, 0, [(0, '#b98350'), (1, WALNUT)]), edge=INK, ew=.42, r=.5)
        grain(p, -22, 0, 22, 24, 160, 21)
        for r_, tone in ((6.9, '#c9b083'), (6.4, '#f1e4c6')):
            p.disc(0, 33.6, r_, tone, edge=INK, ew=.36)
        for k in range(26):                                                # turban folds
            a = k * .62
            p.line([(math.cos(a + e) * (1.6 + k * .18), 33.6 + math.sin(a + e) * (1.6 + k * .18)) for e in np.linspace(0, 1.1, 8)], '#b99d6c', .22, .8)
        p.disc(0, 33.6, 1.9, ROBE, edge=INK, ew=.26)
        p.disc(0, 33.6, .62, '#140c0a')
    return Art(-24, -29, 24, 55, 26, paint, grain=.03)


def you_above(p, x, bend):
    """The same person from above, facing right."""
    for s, m in ((-1, 0), (1, 1)):
        knee, foot = (x + mix(10.5, 7.6, bend), 16.6 + s * 2.1), (x + mix(20.5, 11.6, bend), 16.6 + s * 1.7)
        limb(p, [knee, foot], [2.8, 2.1], '#fffaf0', '#c2a97e', .3)
        limb(p, [(x + 1.5, 16.6 + s * 1.9), knee], [4.2, 3.6], *BREECH, .34)
        q = curve([(foot[0] - .4, foot[1] - 1.1), (foot[0] + 2.8, foot[1] - .7), (foot[0] + 3.2, foot[1]), (foot[0] + 2.8, foot[1] + .7), (foot[0] - .4, foot[1] + 1.1)], 6)
        p.poly(q, '#241a18', edge=INK, ew=.2)
    q = curve([(x - 3.6, 16.6), (x - 3.0, 21.4), (x + .2, 23.0), (x + 2.8, 21), (x + 3.2, 16.6), (x + 2.8, 12.2), (x + .2, 10.2), (x - 3.0, 11.8)], 8)
    shaded(p, q, [(0, VEST[0]), (1, VEST[1])], (x, 23, x, 10), .36)
    for s in (-1, 1):
        limb(p, [(x, 16.6 + s * 5.0), (x + 4.4, 16.6 + s * 4.6), (x + 7.0, 16.6 + s * 1.9)], [3.4, 2.9, 2.0], *LINEN, .3)
        fist(p, x + 7.6, 16.6 + s * 1.6, .9, -40 * s)
    p.box(x + 6.8, 13.6, x + 11.4, 19.6, '#a8693a', edge=INK, ew=.24, r=.2)
    for n in range(16):
        p.disc(x + 7.6 + (n % 4) * 1.0, 14.5 + (n // 4) * 1.4, .27, '#c23a3a' if n % 3 else '#fff6e0', edge=INK, ew=.07)
    p.poly(curve([(x - 2.6, 17.4), (x - 5.4, 17.0), (x - 6.4, 16.2), (x - 5.2, 15.9), (x - 2.6, 15.8)], 6), '#5a3420', edge=INK, ew=.2)
    p.line([(x - 3.4, 15.6), (x - 3.4, 17.6)], '#c23a3a', .8)
    p.disc(x + .2, 16.6, 3.0, '#6b4026', edge=INK, ew=.34, squash=.92)
    for k in range(5):
        p.line(curve([(x + 2.4, 15.2 + .7 * k), (x - .4, 15.4 + .6 * k), (x - 2.5, 16.6)], 6, False), '#3a2113', .16, .7)


def scene_above(f, i):
    t, mid = f.t, .52 * (f.q[3][1] - f.q[3][0])
    f.view(0, 13.6, 23.6 + .5 * cl(f.since(3) / 3))
    f.art(above())
    go = f.k(3, mid - .15, .55)
    a, b = f.k(3, .1, .35) * (1 - f.k(3, mid - .1, .3)), f.k(3, mid + .25, .35)
    x = mix(4.5, -14.2, go)
    with beam(f, slit(-21, 12, 21, 12, 24.2), glow=.1):
        with f.world() as p:
            p.box(-21, 0, 21, 24, p.shade(-20, 0, 20, 0, [(0, '#7a2c28'), (1, '#b04a34')]))
            grain(p, -21, 0, 21, 24, 90, 31, '#3f1716', .5)
            for y in (13.4, 19.8):
                p.line([(-20.4, y), (20.4, y)], INK, .8)
                p.line([(-20.4, y), (20.4, y)], '#aab1b8', .4)
            p.lamp(14, 17, 15, a=.4)
            you_above(p, x, 1 - go)
            p.box(-20.6, .2, -7.4, 9.4, '#4a1c1a', .55)
            for n, (u, w, r_) in enumerate(((-18.4, .8, 4.2), (-15.6, .7, 3.4), (-13.2, .8, 4.0), (-10.6, .7, 3.0), (-8.6, .6, 3.8))):      # gears, edge on
                p.box(u - w / 2, 5 - r_, u + w / 2, 5 + r_, (BRASS, '#c98f35', IRON)[n % 3], edge=INK, ew=.18)
                for v in np.arange(-r_ + .3, r_, .62):
                    y = 5 + ((v + r_ + t * 1.6 * (-1) ** n) % (2 * r_)) - r_
                    p.line([(u - w / 2, y), (u + w / 2, y)], INK, .14, .8)
            p.line([(-20, 5), (-7.6, 5)], '#8c5f22', .5)
            p.box(-7.2, 0, -6.2, 10.4, INK)
            for q in ((-21, 0, 21, .7), (-21, 23.3, 21, 24), (-21, 0, -20.2, 24), (20.2, 0, 21, 24)):
                p.box(*q, INK)
            for k, x0, x1 in ((a, -19.6, -7.6), (b, -5.6, 19.4)):              # daylight through the open doors
                if k > 0:
                    p.box(x0, 0, x1, .8, '#fff4cc', k)
                    far = 9.6 if x0 < -10 else 12.2
                    p.poly([(x0, 0), (x1, 0), (x1 + (1.5 if x0 > -10 else 0), far * k), (x0 + (3 if x0 > -10 else 1), far * k)], p.shade(0, 0, 0, far, [(0, '#fff6d2', .72), (1, '#fff0b8', .30)]))
    with f.world() as p:
        for k, x0, x1 in ((a, -19.8, -7.2), (b, -5.8, 7.0), (b, 19.8, 7.0)):       # the doors themselves
            w = x1 - x0
            an = math.radians(100 * k)
            p.line([(x0, -.4), (x0 + w * math.cos(an), -.4 - abs(w) * math.sin(an))], INK, 1.7)
            p.line([(x0, -.4), (x0 + w * math.cos(an), -.4 - abs(w) * math.sin(an))], MAPLE, 1.1)
        with p.at(mix(-13, 7, ss(f.since(3, mid - .2) / .7)), -17.5):          # the showman and his candle
            q = curve([(-9.5, 0), (-7, 4.4), (0, 5.4), (7, 4.4), (9.5, 0), (7, -3.6), (0, -4.6), (-7, -3.6)], 8)
            shaded(p, q, [(0, '#8c7aa0'), (1, '#54446a')], (-8, 4, 8, -4), .42)
            limb(p, [(7, 1.5), (7.6, 6), (4.4, 9)], [3.6, 3.0, 2.2], '#8c7aa0', '#54446a', .34)
            p.disc(4.0, 10.0, 1.1, '#f3c08e', edge=INK, ew=.24)
            p.lamp(3.4, 11.4, 9, a=.6)
            p.disc(3.4, 11.4, .8, '#fffdf2', edge=INK, ew=.16)
            p.disc(3.4, 11.4, .34, '#ffb52e')
            p.disc(0, .6, 3.7, '#efe6d2', edge=INK, ew=.36)
            p.line([(0, -2.8), (0, -5.6)], INK, 1.5)
            p.line([(0, -2.8), (0, -5.6)], '#efe6d2', 1.0)
        smoke(p, curve([(0, 33.6), (1.6, 36.4), (.4, 40), (3, 44)], 8, False), t, (.7, 3.4), '#fffdf5', .85, .5)


# --- seen from the side: the drawer ------------------------------------------------------
@functools.lru_cache(None)
def flank():
    """The end of the chest, cut open. x = 0 is the back, x = 24 the front."""
    def paint(p):
        p.box(0, 3, 24, 32, p.shade(0, 20, 24, 18, [(0, '#7a2c28'), (1, '#b8523a')]))
        for x in np.arange(2, 24, 3):
            p.line([(x, 11), (x, 32)], '#3f1716', .12, .7)
        grain(p, 0, 11, 24, 32, 80, 41, '#3f1716', .5, flat=False)
        p.box(0, 4.4, 24, 10.3, p.shade(0, 0, 24, 0, [(0, '#2a1110'), (1, '#5a2320')]))
        for a, b, c, d in ((-.9, 3, 24.9, 4.4), (-.9, 3, 0, 32.4), (13.6, 10.3, 24.9, 11.2), (24, 11.2, 24.9, 32.4), (-.9, 31.2, 24.9, 32.4)):
            p.box(a, b, c, d, INK)
        p.line([(0, 4.2), (24, 4.2)], CHALK, .1)
        p.line([(-.2, 4.6), (-.2, 31)], CHALK, .1)
        p.line([(13.8, 11.0), (23.8, 11.0)], CHALK, .1)
        for x in (1.5, 11.6):                                                # rails, end on
            p.poly([(x - .5, 4.4), (x + .5, 4.4), (x + .2, 4.8), (x + .2, 5.4), (x + .4, 5.7), (x - .4, 5.7), (x - .2, 5.4), (x - .2, 4.8)], '#aab1b8', edge=INK, ew=.1)
        for x, r in ((17, 4.0), (19.2, 2.8), (21.6, 4.4)):                      # clockwork, edge on
            p.box(x - .3, 20 - r, x + .3, 20 + r, BRASS, edge=INK, ew=.14)
            for v in np.arange(-r + .2, r, .5):
                p.line([(x - .3, 20 + v), (x + .3, 20 + v)], '#8c5f22', .1)
        p.line([(15.6, 20), (23.4, 20)], '#8c5f22', .5)
    return Art(-1.2, 2.8, 25.2, 32.6, 50, paint, grain=.04)


def sole(p, x, y, face):
    """A shoe seen from below, buckle side up."""
    with p.at(x, y, 7 * face):
        q = curve([(-1.25, .2), (-1.45, 2.6), (-.9, 4.3), (0, 4.7), (.9, 4.3), (1.45, 2.6), (1.25, .2), (0, -.3)], 8)
        shaded(p, q, [(0, '#8a6242'), (1, '#4a3020')], (-1, 4, 1, 0), .2)
        p.poly(curve([(-.95, .3), (-1.0, 1.3), (1.0, 1.3), (.95, .3), (0, 0)], 6), '#33211a', edge=INK, ew=.1)
        for k in range(9):
            a = math.pi * (.08 + .84 * k / 8)
            p.disc(1.02 * math.cos(a), 2.7 + 1.55 * math.sin(a), .07, '#e2c08a')


def scene_drawer(f, i):
    t = f.t
    out = f.k(4, -.1, .8)
    f.view(mix(13, 18.4, out), 14.4, mix(37, 31.5, f.k(4, 0, 1.6)))
    f.art(hall(), 40, -30, scale=1.7)
    mist(f, '#eef3f0', .5, 0, 1., seed=5)
    with f.world() as p:
        p.box(-20, -40, 60, 1.6, p.shade(0, 1.6, 0, -24, [(0, '#e0cba0'), (1, '#b08b5c')]))
        for k in range(-3, 14):
            p.line([(k * 6 - 6, 1.6), (k * 11 - 40, -40)], '#8a6238', .12, .6)
        for y in (0, -3, -8, -16):
            p.line([(-20, y), (60, y)], '#8a6238', .12, .6)
        p.box(-1.6, 33, 25.6, 34.6, p.shade(0, 34.6, 0, 33, [(0, '#c99763'), (1, '#6b4022')]), edge=INK, ew=.3)
        for x in (2, 22):
            p.disc(x, 2.3, 1.5, BRASS, edge=INK, ew=.26)
        p.box(-1, 3, 25, 33, p.shade(0, 33, 24, 3, [(0, '#a26a3a'), (1, '#6b4022')]), edge=INK, ew=.4)
        grain(p, -1, 3, 25, 33, 90, 44, flat=False)
    with beam(f, [(-2, 2.4), (25.4, 2.4), (25.4, 24), (-2, 28.5)], glow=.1):
        f.art(flank())
        with f.world() as p:
            p.lamp(7, 16, 12, a=.35)
            for s, m in ((1, .86), (-1, 1.)):                                  # legs that come towards us
                x = 6.6 + s * 2.5
                limb(p, [(x + s * .4, 17.5), (x, 9.5)], [5.0, 3.6], *(BREECH if m == 1 else (BREECH[1], '#22404f')), .3)
                sole(p, x, 5.7, s)
    d = 9.2 * out
    with f.world() as p:                                                    # the drawer, on its way out
        p.box(14.0 + d, 5.0, 24.6 + d, 5.7, '#b57f48', edge=INK, ew=.2)
        p.box(14.0 + d, 5.0, 14.8 + d, 9.4, '#b57f48', edge=INK, ew=.2)
        p.box(14.8 + d, 5.7, 24 + d, 9.0, '#c8553f', edge=INK, ew=.14)
        for n, (kind, u, red, turn) in enumerate((('king', 16.4, 0, 0), ('pawn', 18.0, 1, 0), ('knight', 19.6, 0, 0), ('rook', 21.3, 1, 0), ('bishop', 22.9, 0, 0))):
            piece(p, kind, u + d, 5.8, 1.02, red, turn, ew=.12)
        p.box(24.4 + d, 4.8, 25.7 + d, 9.9, p.shade(24, 0, 26, 0, [(0, '#cd9860'), (1, '#8f5a32')]), edge=INK, ew=.3)
        p.disc(26.5 + d, 7.4, .8, BRASS, edge=INK, ew=.2)
    f.big(4, 'HIDDEN SPACE', 330, 140, INK, delay=1.45)


# --- the dark ------------------------------------------------------------------------------
def scene_dark(f, i):
    """Very close: the last line of daylight closes, then a flame."""
    t = f.t
    lit = f.k(5, 1.72, .55)
    shut = 1 - f.k(5, -.05, .75)
    f.view(0, 9.4, 92 + 5 * cl(f.since(5) / 3))
    f.sky([(-6, '#1c1114'), (24, '#2a1a1c')])

    def box(p, bright):
        p.box(-9, -4, 9, 24, p.shade(-6, 0, 7, 8, [(0, '#c8643a'), (1, '#5b211f')]) if bright else '#2b1a1b')
        for x in np.arange(-7.6, 8, 2.2):
            p.line([(x, 2), (x, 20)], '#3f1716' if bright else '#1b1012', .1)
        for x, y, r, n, w, tone in ((-5.0, 13.4, 2.6, 16, 1, BRASS), (-3.0, 9.2, 1.9, 12, -1.35, '#c98f35'), (-6.0, 6.4, 1.9, 12, 1.3, BRASS)):
            gear(p, x, y, r, n, t * 16 * w, tone if bright else '#3f2b22', '#8c5f22' if bright else '#2a1c18', 5, .1)
        for n in range(5):                                                    # iron discs and their numbers
            x = -4.6 + n * 2.3
            p.line([(x - .5, 18.6), (x, 17.5)], '#caa15a' if bright else '#3a2a26', .09)
            p.disc(x, 17.3, .62, '#bfc7cd' if bright else '#33282a', edge=INK, ew=.09, squash=.36)
        p.box(-9, 18.4, 9, 19.1, '#8a5630' if bright else '#1d1214', edge=INK, ew=.1)
        p.box(-9, -4, 9, 3.4, p.shade(0, 3.4, 0, -4, [(0, '#a8693a'), (1, '#5a341d')]) if bright else '#241618', edge=INK, ew=.14)
        for a in range(8):                                                    # the small board on the knees
            for b in range(4):
                x, y = (-3.4 + a * .97) * (1 - .035 * b), -1.8 + b * 1.0
                if bright:
                    p.poly([(x - .47, y - .42), (x + .47, y - .42), (x + .46, y + .5), (x - .46, y + .5)], '#e8cf9a' if (a + b) % 2 else '#8a3a2a')
                p.disc(x, y, .1, '#1a0d08')
    with f.world() as p:
        box(p, False)
        if shut > 0:                                                         # the door closing
            p.poly([(5.5 - 4.6 * shut, 3.4), (5.5, 3.4), (5.5, 18.4), (5.5 - 4.6 * shut, 18.4)], '#fff4cc', .95)
            p.poly([(5.5 - 4.6 * shut, 3.4), (5.5, 3.4), (1, -3), (-9 * shut - 1, -3)], '#fff0b8', .4 * shut)
        else:
            p.line([(5.5, 3.6), (5.5, 18.2)], '#fff0b8', .05, .55)
    r = 5.35 * lit * (1 + .012 * math.sin(t * 11)) + .02
    if lit > .01:
        with beam(f, disc(.6, 9.2, r), glow=.18):
            with f.world() as p:
                box(p, True)
                p.lamp(1.2, 9.6, 9, (1, .8, .4), .75)
        f.s.glow(*f.px(1.2, 8.6), 520 * lit, (1, .7, .3), .35)
    with f.world() as p:
        candle(p, 1.2, 3.2, t, 1.12, 4.2, lit=False)
        tip = (mix(4.8, 1.3, f.k(5, 1.2, .45)) + 5 * f.k(5, 2.25, .5), 8.35 + 2 * f.k(5, 2.25, .5))
        p.line([tip, (tip[0] + 2.6, tip[1] + 1.1)], '#d8b57a', .16)               # a lighted taper
        flame(p, tip[0], tip[1], .5, t, 3)
        pinch(p, tip[0] + 2.4, tip[1] + 1.0, 22, .92, coat=LINEN)
        if lit > 0:
            flame(p, 1.2, 3.2 + 4.2 * 1.12, 1.35 * lit, t)


# --- the board in section --------------------------------------------------------------------
def scene_magnet(f, i):
    t, z = f.t, 142
    land = f.q[6][0] + .52 * (f.q[6][1] - f.q[6][0]) + .15
    u = t - land
    f.view(0, -.95, z + 8 * cl(f.since(6) / 4))
    drop = 1.5 * (1 - ss((t - land + .32) / .32))
    jump = min(1., max(0, u) * 9) * (1 + .16 * math.exp(-max(0, u) * 5) * math.sin(max(0, u) * 40)) if u > 0 else 0
    f.sky([(-8, '#c3d4d8'), (0, '#c3d4d8'), (7, '#a3bbc6')])
    mist(f, '#eef3f0', .6, 0, .7, seed=7, size=3)
    with f.world() as p:
        for k, (kind, x) in enumerate((('queen', -3.0), ('rook', 3.1))):          # other pieces, further back
            piece(p, kind, x, .55, .92, k == 1, ew=.05)
        for n in range(-3, 4):                                               # the top, a little from above
            x = n * 2.25
            p.poly([(x - 1.125, 0), (x + 1.125, 0), ((x + 1.125) * .93, .72), ((x - 1.125) * .93, .72)], '#8a3a2a' if n % 2 == 0 else '#f1e4c6', edge='#3a1d10', ew=.03)
        p.box(-6, -.5, 6, 0, p.shade(0, 0, 0, -.5, [(0, '#b57f48'), (1, '#6b4022')]), edge=INK, ew=.06)
        p.box(-6, -9, 6, -.5, p.shade(-4, 0, 4, -8, [(0, '#a26a3a'), (1, '#54301a')]))
        grain(p, -6, -9, 6, -.5, 120, 51)
        p.box(-3.4, -8, 3.4, -1.2, None, edge='#3f2415', ew=.09)
        p.box(-3.2, -7.8, 3.2, -1.4, None, edge='#d9a56c', ew=.03)
        piece(p, 'knight', 0, .3 + drop, 1.0, True, ew=.055)
    with beam(f, [(-1.75, -6.3), (1.95, -6.3), (2.6, 5.4), (-2.4, 5.4)], glow=.12):
        with f.world() as p:
            p.box(-6, -9, 6, -.5, p.shade(-2, 0, 2, -6, [(0, '#a8452f'), (1, '#5b211f')]))
            for x in (-2, -.9, .2, 1.3, 2.4):
                p.line([(x, -8), (x, -.5)], '#3f1716', .05)
            p.lamp(.4, -5.4, 5, a=.75)
            q = [(-6, -.42), (6, -.42), (6, 0), (-6, 0)]
            p.poly(q, INK)
            p.line([(-6, -.05), (6, -.05)], CHALK, .035)
            for n in (-1, 0, 1):
                x, k = n * 2.25, jump if n == 0 else 0
                p.line([(x - .75, -.42), (x - .75, -.95 + .1 * k), (x + .05, -1.1 + .3 * k)], INK, .13)
                p.line([(x - .75, -.42), (x - .75, -.95 + .1 * k), (x + .05, -1.1 + .3 * k)], '#e8bd62', .075)
                y = -1.95 + 1.02 * k
                spring = [(x + .17 * math.sin(v * 5 * math.pi), mix(-.46, y + .1, v)) for v in np.linspace(0, 1, 46)]
                p.line(spring, '#d08a3a', .05)
                p.disc(x, y - .06, .72, '#4a4f56', edge=INK, ew=.06, squash=.30)
                p.disc(x, y, .72, '#e4eaee' if k else '#9aa3aa', edge=INK, ew=.06, squash=.30)
                number(p, str(36 + n), x, -3.25, .62)
            if u > 0:
                for k in range(2):
                    v = cl(u / .7 - .25 * k)
                    p.disc(0, -.9, .7 + 1.5 * v, None, edge='#ffd98a', ew=.07 * (1 - v) + .001, a=1 - v, squash=.4)
            piece(p, 'knight', 0, .3 + drop, 1.0, True, ew=.055)
            y = .3 + drop
            p.poly([(-.62, y + .03), (.62, y + .03), (.62, y + .27), (.42, y + .42), (.3, y + .66), (-.3, y + .66), (-.42, y + .42), (-.62, y + .27)], '#f3d2a4', edge=INK, ew=.05)
            p.box(-.44, y + .05, .44, y + .5, '#3d464d', edge=INK, ew=.05)
            p.box(-.44, y + .05, .44, y + .2, '#d6483c', edge=INK, ew=.04)
    away = 3.2 * ss(u / .6) if u > 0 else 0
    with f.world() as p:
        pinch(p, -.1 + away * .5, 2.75 + drop + away, 52, .82)
    f.big(6, 'MAGNET', 250, 160, INK, delay=land - f.q[6][0] + .15)


def number(p, text, x, y, size, tone='#f1e4c6'):
    p.c.save()
    p.c.translate(x, y)
    p.c.scale(1, -1)
    p.c.select_font_face('Alfa Slab One')
    p.c.set_font_size(size)
    e = p.c.text_extents(text)
    p.c.set_source_rgba(*col(tone))
    p.c.move_to(-e[4] / 2, size * .36)
    p.c.show_text(text)
    p.c.restore()


# --- what you see in there ---------------------------------------------------------------------
def scene_copy(f, i):
    """Your own knees, your own board."""
    t = f.t
    k = f.k(7, 1.15, .7)
    f.view(0, 0, 60 + 3 * cl(f.since(7) / 3))
    f.sky([(-16, '#2c1a1a'), (16, '#21150f')])

    def spot(a, b):
        s = 1 - .034 * b
        return (a - 3.5) * 1.75 * s, -7.6 + b * 1.42 * (1 - .012 * b)

    def scene(p, bright):
        p.box(-10, -17, 10, 17, p.shade(0, 12, 0, -12, [(0, '#7a2c28'), (1, '#c8643a')]) if bright else '#2c1b1b')
        for x in np.arange(-9, 10, 2.4):
            p.line([(x, 4), (x, 17)], '#3f1716' if bright else '#1d1213', .12)
        for n in range(6):                                                    # discs above, one still up
            x, up = -6.6 + n * 2.7, n == 3
            y = 10.4 + (.9 if up else 0)
            p.line([(x, 12.6), (x, y)], '#d9a55a' if bright else '#3a2a26', .1)
            p.disc(x, y, .95, ('#fff2c4' if up else '#aeb6bd') if bright else '#352a2b', edge=INK, ew=.12, squash=.34)
        p.box(-10, 12.4, 10, 13.4, '#8a5630' if bright else '#20140f', edge=INK, ew=.14)
        for s in (-1, 1):                                                      # knees
            q = curve([(s * 1.0, -17), (s * 1.6, -6), (s * 4.6, .4), (s * 8.6, -3), (s * 9.4, -17)], 10)
            p.poly(q, p.shade(0, 0, 0, -14, [(0, BREECH[0]), (1, BREECH[1])]) if bright else '#24282c', edge=INK, ew=.22)
        b = [(-7.7, -8.9), (7.7, -8.9), (5.9, 3.7), (-5.9, 3.7)]
        p.poly(b, p.shade(0, 4, 0, -9, [(0, '#8a5630'), (1, '#b98350')]) if bright else '#33211a')
        ink(p, b, .3)
        for a in range(8):
            for c in range(8):
                q = [spot(a - .5, c - .5), spot(a + .5, c - .5), spot(a + .5, c + .5), spot(a - .5, c + .5)]
                if bright:
                    p.poly(q, '#ecd6a4' if (a + c) % 2 else '#9a4632')
                p.disc(*spot(a, c), .15, '#1a0d08')
        if bright:
            for a, c, red in ((0, 7, 1), (2, 7, 1), (4, 7, 1), (6, 7, 1), (1, 6, 1), (3, 6, 1), (6, 5, 1), (3, 3, 0), (4, 2, 0), (0, 1, 0), (6, 1, 0), (2, 0, 0), (7, 0, 0)):
                peg(p, *spot(a, c), 1 - .03 * c, red)

    with f.world() as p:
        scene(p, False)
    with beam(f, disc(.4, 1.6, 8.4 + .1 * math.sin(t * 9)), glow=.14):
        with f.world() as p:
            scene(p, True)
            p.lamp(-6.4, 5.6, 9, (1, .82, .45), .6)
    a, b = spot(1, 7), spot(2, 4)
    x, y = mix(a[0], b[0], k), mix(a[1], b[1], k) + 2.4 * math.sin(math.pi * k) + .5 * (1 - k) * ss(f.since(7, .8) / .3)
    with f.world() as p:
        candle(p, -7.0, 1.2, t, 1.0, 3.6)
        p.lamp(-7.0, 6.0, 4.6, (1, .85, .5), .6)
        peg(p, x, y, .9, 1)
        pinch(p, x + .1, y + 1.25, -48, 1.12, coat=LINEN)
        pinch(p, -5.4, -6.9, -132, 1.12, coat=LINEN)
    f.big(7, 'YOUR BOARD', 330, 150, INK, delay=.2)


def peg(p, x, y, s, red):
    with p.at(x, y, 0, s):
        for w, tone in ((.62, INK), (.42, '#d6483c' if red else '#fff6e0')):
            p.line([(0, .1), (0, 1.0)], tone, w)
        p.disc(0, 1.3, .46, '#e2604a' if red else '#fffaf0', edge=INK, ew=.12)
        p.disc(-.13, 1.42, .12, '#ffffff', .8)


# --- the third move ------------------------------------------------------------------------------
def scene_cheat(f, i):
    t = f.t
    span = f.q[9][1] - f.q[9][0]
    go = f.q[9][0] + .50 * span
    n = min(2, max(0, int((t - go) / .62)))
    v = cl((t - go - n * .62) / .62)
    fwd = ss(v / .42) if t > go else 0
    back = ss((v - .55) / .4) if t > go and n < 2 else 0
    slide = fwd - back
    f.view(.6, 45.4, 34 + 4 * f.k(9, .2, 2.5))
    stage(f, hand=(mix(8.6, 6.8, back), mix(42.4, 41.2, back)), skip=(19,), look=math.sin(t * 3) * .8 if t > go else .2, smoke_=False)
    a, b = top(5.6, 2.9), top(5.6, 14.2)
    x, y = mix(a[0], b[0], slide), mix(a[1], b[1], slide)
    with beam(f, slit(11.4, 37.6, 11.4, 53.6, 13), glow=.1):
        with f.world() as p:
            p.box(3, 36, 20, 56, p.shade(4, 54, 18, 38, [(0, '#c8643a'), (1, '#6b2723')]))
            playing_arm(p, mix(8.6, 6.8, back), mix(42.4, 41.2, back), bare=True)
    with f.world() as p:
        if t > go:
            p.line([a, (x, y)], RUST, .34, .9)
        p.disc(x + .1, y - .1, .8, '#1a0d08', .35, squash=.35)
        piece(p, 'knight', x, y + .25 * (0 < slide < 1), .98, ew=.12)
        if back < .5:
            pinch(p, x + .4, y + 2.0, -62, .95, reach_=22)
    if t > go:
        f.big(9, ('ONCE', 'TWICE', 'THREE TIMES')[n], 250, 160, RUST if n == 2 else INK, delay=go - f.q[9][0] - .05)
    else:
        f.big(9, '1809', 250, 180, INK, delay=-.05)


def scene_sweep(f, i):
    """The board from straight above, the wooden arm goes round like the hand of a clock."""
    t = f.t
    k = f.k(10, .32, .62)
    f.view(0, -2.6, 44 - 3 * f.k(10, .3, 1.2))
    f.shake(7 * max(0, 1 - abs(f.since(10, .7)) / .4))
    with f.world() as p:
        p.box(-20, -30, 20, 30, p.shade(-12, 20, 12, -20, [(0, '#b98350'), (1, '#7d4a28')]))
        grain(p, -14, -24, 14, 24, 160, 61)
        p.box(-10.4, -10.4, 10.4, 10.4, '#3a1d10', edge=GILT, ew=.34)
        for a in range(8):
            for b in range(8):
                p.box(-9 + a * 2.25, -9 + b * 2.25, -6.75 + a * 2.25, -6.75 + b * 2.25, '#f1e4c6' if (a + b) % 2 else '#8a3a2a')
    an = mix(16, -168, k)
    hx, hy = 8.6 * math.cos(math.radians(an)), 3 + 10.4 * math.sin(math.radians(an))
    r = np.random.default_rng(6)
    with beam(f, slit(-13, 11, 13, -13, 19), glow=.13):
        with f.world() as p:
            p.lamp(3, 2, 20, (1, .93, .7), .35)
    with f.world() as p:
        shoulder = (4.5, 19)
        q = merged(tube(curve([shoulder, (mix(shoulder[0], hx, .5) + 4.2 * (1 - k), mix(shoulder[1], hy, .45)), (hx, hy)], 8, False), [8, 7.4, 4.4]), 12)
        p.poly(q, '#1a0d08', .22)
    kinds = list(SHAPES) + ['knight']
    for m, (a, b, c, d, e) in enumerate(r.random((22, 5))):
        x, y = -7.9 + 2.25 * int(a * 8), -7.9 + 2.25 * int(b * 8)
        th = math.degrees(math.atan2(y - 3, x)) % 360 - 360 if y < 3 else math.degrees(math.atan2(y - 3, x))
        hit = f.q[10][0] + .32 + .62 * cl((16 - th) / 184) * .9
        s = max(0., t - hit)
        away = 30 * (1 - math.exp(-1.5 * s))
        g = math.atan2(y - 3 - 7, x + 5 - 10 * c)
        with f.world() as p:
            big = 1 + .9 * math.sin(min(math.pi, s * 2.6)) * (s > 0)
            piece(p, kinds[int(d * 6)], x + math.cos(g) * away, y - 1.2 + math.sin(g) * away, big * 1.02, m % 2 == 0, turn=(s * 520 * (1 if e > .5 else -1)) if s else 0, ew=.12)
    with f.world() as p:
        sleeve(p, [shoulder, (mix(shoulder[0], hx, .5) + 4.2 * (1 - k), mix(shoulder[1], hy, .45)), (mix(shoulder[0], hx, .86), mix(shoulder[1], hy, .86))], [8.4, 7.6, 5.0], w=.5)
        a = math.degrees(math.atan2(hy - 19, hx - 4.5))
        with p.at(hx, hy, a):
            p.poly([(-2.2, -2.5), (-.5, -2.3), (-.5, 2.3), (-2.2, 2.5)], FUR, edge=INK, ew=.3)
            q = merged([*tube([(0, 0), (2.4, 0)], [3.6, 3.4]), *[u for m in range(4) for u in tube([(2.2, 1.3 - m * .86), (5.0 - .3 * abs(m - 1), 1.5 - m * 1.0)], [.86, .74])], *tube([(.6, -1.2), (2.4, -2.8)], [1.0, .8])], 30)
            p.poly(q, p.shade(0, 2, 0, -2, [(0, '#d9a36c'), (1, '#a4683a')]))
            ink(p, q, .28)
            for m in range(4):
                p.disc(2.6, 1.32 - m * .86, .17, '#6e4020')
            p.line([(.2, 1.4), (.2, -1.4)], '#6e4020', .16)
    f.big(10, 'NO MORE GAME', 330, 150, INK, delay=.75)


# --- the smoke ---------------------------------------------------------------------------------------
def scene_keyhole(f, i):
    """The closed door, so near that the keyhole is a window."""
    t = f.t
    f.view(0, 0, 64 + 4 * cl(f.since(11) / 3))
    hole = disc(0, 2.2, 4.0, 60)
    low = [(-2.5, -.9), (-3.9, -8.0), (3.9, -8.0), (2.5, -.9)]
    a0 = [q for q in hole if q[1] > -.95]
    a0.sort(key=lambda q: -math.atan2(q[0], q[1] - 2.2))
    shape = a0 + low
    with f.world() as p:
        p.box(-10, -17, 10, 17, p.shade(-8, 14, 8, -14, [(0, '#c08a55'), (1, '#7a4726')]))
        grain(p, -10, -17, 10, 17, 260, 71, flat=False)
        for d, tone, w in ((8.1, '#4e2c17', .4), (8.45, '#e2b27a', .14)):
            p.box(-d, -15.5, d, 15.5, None, edge=tone, ew=w)
        q = curve([(0, 9.6), (3.4, 8.3), (5.4, 5.0), (5.1, 0), (5.9, -5.4), (4.8, -9.6), (0, -11.8), (-4.8, -9.6), (-5.9, -5.4), (-5.1, 0), (-5.4, 5.0), (-3.4, 8.3)], 10)
        shaded(p, q, [(0, '#f6d27c'), (.5, BRASS), (1, '#94641f')], (-5, 9, 5, -10), .4)
        for y in (8.2, -10.4):
            p.disc(0, y, .55, '#b98a3a', edge=INK, ew=.14)
            p.line([(-.35, y - .2), (.35, y + .2)], INK, .14)
    with beam(f, shape, glow=.1):
        with f.world() as p:
            p.box(-10, -17, 10, 17, p.shade(0, 8, 0, -8, [(0, '#5b211f'), (1, '#c8643a')]))
            for x in np.arange(-6, 7, 1.9):
                p.line([(x, -9), (x, 9)], '#3f1716', .1)
            p.lamp(0, -1.6, 7.5, (1, .8, .4), .85)
            candle(p, 0, -8.1, t, 1.05, 4.6)
            p.lamp(0, -2.4, 3.2, (1, .9, .6), .7)
        for n in range(3):
            f.puffs(0, 2.2 + n, 12, 3.6, 5.2, 2.6, '#d9d5cb', .55, .22, seed=n + 2)
    full = f.k(11, .3, 2.2)
    with f.world() as p:                                                       # it finds its way out
        for n, (x, y, s) in enumerate(((.4, 4.6, 1), (-2.4, 3.2, -1), (2.3, 2.6, 1))):
            way = curve([(x, y), (x + s * .7, y + 2.2), (x - s * .5, y + 5), (x + s * 1.3, y + 8.4 * full), (x + s * .4, y + 12.5 * full)], 9, False)
            smoke(p, way, t + n, (.08, 2.5), '#fbfaf3', .9 * full, .5, 2)
    f.big(11, 'THE SMOKE', 300, 160, INK, delay=(f.q[11][1] - f.q[11][0]) * .68)


FLUE = [(16.9, 18.4), (16.9, 23), (15.6, 27.4), (10, 29.4), (3.2, 30.8), (.6, 34.5), (0, 40), (0, 50), (0, 58), (0, 66), (0, 72.6)]


def tin(p, ew=.5):
    way = curve(FLUE[1:], 8, False)
    q = merged(tube(way, 2.5), 16)
    p.poly(q, p.shade(-1.3, 0, 1.3, 0, [(0, '#dfe5e6'), (1, '#98a3a8')]), .96)
    ink(p, q, .3)
    p.poly([(14.6, 21.2), (19.2, 21.2), (17.9, 24.2), (15.9, 24.2)], '#b9c2c6', edge=INK, ew=.28)
    for x, y in ((0, 41), (0, 47), (0, 56.4)):
        p.box(x - 1.5, y - .3, x + 1.5, y + .3, '#7f8a90', edge=INK, ew=.14)


def follow(f, u):
    """The green thread inside the tube, as far as u (0..1)."""
    way = curve(FLUE, 10, False)
    n = max(3, int(len(way) * u))
    with f.world() as p:
        smoke(p, way[:n], f.t, (.7, 1.3), CLUE, 1., .22, 3, fade=False)
    return way[n - 1]


def scene_tube(f, i):
    t = f.t
    u = cl(f.since(12, .15) / max(1., f.q[12][1] - f.q[12][0] - .55))
    cx, cy, z = f.track([(12, (8, 25, 34)), ((12, .5), (6, 32, 30)), ((12, 1.7), (0, 56, 25))], 1.4)
    f.view(cx, cy, z)
    stage(f, smoke_=False)
    k = f.k(12, 2.35, .5)
    shape = [(-9.5, 5), (20.6, 5), (20.6, 31.6), (9.4, 34), (6.2, 73.6), (-6.2, 73.6)]
    with beam(f, shape, glow=.12):
        inside(f)
        with f.world() as p:
            body = curve([(-3.6, 55), (-8.2, 52.6), (-10.6, 46), (-11.4, 33.8), (11.4, 33.8), (10.6, 46), (8.2, 52.6), (3.6, 55), (2.9, 57), (4.3, 60), (5.2, 65), (3.8, 70), (0, 72.4), (-3.8, 70), (-5.2, 65), (-4.3, 60), (-2.9, 57)], 10)
            p.poly(body, p.shade(-9, 50, 9, 36, [(0, '#c8643a'), (1, '#6b2723')]))
            ink(p, body, .9)
            p.line(body + body[:1], CHALK, .13, .9)
            for y in (37.5, 43.5, 49.5):                                         # the frame of the figure
                w = 10 - .16 * (y - 37)
                p.box(-w, y - .5, w, y + .5, '#a8693a', edge=INK, ew=.2)
            for x in (-6.2, 6.2):
                p.box(x - .5, 34, x + .5, 51, '#8a5630', edge=INK, ew=.2)
            p.box(-20.6, 31.2, 20.6, 34, INK)
            p.line([(-20, 33.7), (20, 33.7)], CHALK, .13)
            tin(p)
        follow(f, u)
    if k > 0:
        clue(f, 0, 74, 5, k)
        with f.world() as p:
            rise(p, t, 1., a=k)
    if u < 1:
        x, y = curve(FLUE, 10, False)[max(0, int((len(FLUE) - 1) * 10 * u) - 1)]
        f.s.glow(*f.px(x, y), 150, CLUE, .5)
    f.big(12, 'A CHIMNEY', 300, 160, INK, delay=2.3)


def candelabrum(p, x, y, t, s=1., seed=0):
    with p.at(x, y, 0, s):
        p.poly(curve([(-2.6, 0), (-1.2, .9), (-.5, 2), (.5, 2), (1.2, .9), (2.6, 0)], 6), BRASS, edge=INK, ew=.2)
        for u in (-1, 1):
            w = curve([(0, 7.4), (u * 1.6, 6.2), (u * 3.5, 7.0), (u * 3.7, 9.0)], 8, False)
            p.line(w, INK, .85)
            p.line(w, '#f0c25a', .5)
        p.line([(0, 1.6), (0, 10.6)], INK, .95)
        p.line([(0, 1.6), (0, 10.6)], '#f0c25a', .6)
        for n, (u, v) in enumerate(((-3.7, 9.0), (0, 10.6), (3.7, 9.0))):
            p.poly([(u - .8, v), (u + .8, v), (u + .5, v - .6), (u - .5, v - .6)], BRASS, edge=INK, ew=.14)
            p.box(u - .4, v, u + .4, v + 3.8, '#fffaf0', edge=INK, ew=.16)
            smoke(p, curve([(u, v + 5.2), (u + .3, v + 8), (u - .5, v + 12), (u + .7, v + 17), (u, v + 23)], 7, False), t + seed + n, (.25, 1.9), '#fbfaf3', .75, .45, 2)
            p.lamp(u, v + 4.6, 3.4, a=.5)
            flame(p, u, v + 3.8, .95, t, seed + n * 2.1)


def scene_candles(f, i):
    t = f.t
    f.view(0, 52.5, 27 - 2.2 * f.k(13, 0, 3))
    stage(f, green=1., hand=(8.4, 40.6), look=.5 * math.sin(t * 1.3))
    with f.world() as p:
        for x, n in ((-15.4, 1), (17.6, 5)):
            candelabrum(p, x, 37.6 if x < 0 else 35.2, t, 1.18, n)
    with beam(f, slit(-.6, 63.2, .6, 79, 13.4), glow=.12):
        with f.world() as p:
            head_ = curve([(-2.9, 57), (-4.3, 60), (-5.2, 65), (-3.8, 70), (0, 72.4), (3.8, 70), (5.2, 65), (4.3, 60), (2.9, 57)], 10)
            p.poly(head_, p.shade(-5, 60, 5, 66, [(0, '#c8643a'), (1, '#6b2723')]))
            ink(p, head_, .8)
            p.line(head_, CHALK, .12, .9)
            q = [(-1.25, 50), (1.25, 50), (1.25, 72.6), (-1.25, 72.6)]
            p.poly(q, p.shade(-1.3, 0, 1.3, 0, [(0, '#dfe5e6'), (1, '#98a3a8')]), edge=INK, ew=.26)
            smoke(p, [(0, 50 + v) for v in range(0, 25, 2)], t, (1.2, 1.2), CLUE, 1., .2, 3, fade=False)
    f.big(13, 'NOBODY ASKED', 300, 150, INK, delay=1.3)


def visitor(p, x, y, s, kind, tone):
    """A head from behind, for the crowd: wig, hat, bonnet, top hat."""
    light, dark = tone
    with p.at(x, y, 0, s):
        q = curve([(-3, -2), (-9, -4), (-11.5, -12), (-12, -30), (12, -30), (11.5, -12), (9, -4), (3, -2)], 8)
        shaded(p, q, [(0, light), (1, dark)], (0, -2, 0, -26), .4)
        if kind == 0:                                                          # tricorne and queue
            p.disc(0, 2.6, 4.0, '#efe6d2', edge=INK, ew=.34, squash=1.1)
            p.line([(0, -1), (0, -7)], INK, 1.9)
            p.line([(0, -1), (0, -7)], '#efe6d2', 1.3)
            p.line([(-1.2, -1.6), (1.2, -1.6)], ROBE, 1.0)
            shaded(p, curve([(-8.4, 5.6), (-3.4, 9.6), (0, 8.4), (3.4, 9.6), (8.4, 5.6), (0, 3.8)], 8), [(0, light), (1, dark)], (0, 9, 0, 4), .38)
        elif kind == 1:                                                        # high hair with a ribbon
            shaded(p, curve([(-3.6, -1), (-5.4, 5), (-4.6, 11.4), (0, 13.6), (4.6, 11.4), (5.4, 5), (3.6, -1), (0, -2)], 8), [(0, '#fbf4e2'), (1, '#cdbb95')], (-4, 12, 4, 0), .4)
            for u in (-2.6, 0, 2.6):
                p.line(curve([(u, 11.4), (u * 1.3, 5), (u * .9, -.6)], 6, False), '#b09c72', .24)
            p.line(curve([(-5, 7.6), (0, 6.2), (5, 7.6)], 6, False), light, 1.3)
        elif kind == 2:                                                        # top hat
            p.disc(0, 2.4, 3.8, '#6b4a34', edge=INK, ew=.34, squash=1.12)
            q = [(-4.4, 4.6), (4.4, 4.6), (5.0, 13.4), (-5.0, 13.4)]
            shaded(p, q, [(0, light), (1, dark)], (-5, 13, 5, 5), .4)
            p.poly(curve([(-7.2, 5.4), (0, 3.6), (7.2, 5.4), (0, 4.8)], 8), dark, edge=INK, ew=.34)
            p.line([(-4.4, 6.2), (4.4, 6.2)], '#2b3338', 1.3)
        else:                                                                  # hair pinned up, with a comb
            p.poly([(-1.6, -3), (1.6, -3), (1.5, 1), (-1.5, 1)], '#d9a06c', edge=INK, ew=.26)
            shaded(p, curve([(-3.6, .6), (-4.3, 4.4), (-2.8, 7.4), (0, 8.4), (2.8, 7.4), (4.3, 4.4), (3.6, .6), (0, -.4)], 8), [(0, '#8a5a38'), (1, '#4a2c1a')], (-4, 8, 4, 0), .36)
            shaded(p, curve([(-2.6, 7.6), (-2.9, 10), (0, 12), (2.9, 10), (2.6, 7.6), (0, 6.8)], 8), [(0, '#8a5a38'), (1, '#4a2c1a')], (-3, 12, 3, 7), .34)
            for u in (-1.9, 0, 1.9):
                p.line(curve([(u * 1.7, 1.2), (u * 1.5, 4.4), (u * .5, 7.2)], 6, False), '#2f1a10', .2, .8)
            p.poly([(-2.6, 7.2), (2.6, 7.2), (3.2, 8.6), (-3.2, 8.6)], GILT, edge=INK, ew=.24)

TONES = [('#8fa6b2', '#5c7684'), ('#b9a0ad', '#84697a'), ('#c7a878', '#93734a'), ('#a9b7a2', '#74866f'), ('#7f92a6', '#52657a')]


def crowd(f, late, rows=((-7, .92), (-19, 1.25)), t0=0):
    t, r = f.t, np.random.default_rng(4)
    with f.world() as p:
        for row, (y, s) in enumerate(rows):
            for n in range(5 - row):
                x = (-30 + n * 15 if row == 0 else -28 + n * 19) + 3 * r.random()
                visitor(p, x, y + .35 * math.sin(t * 2 + n * 2 + row), s, (n + row) % 2 + (2 if late else 0), TONES[(n * 2 + row * 3) % 5])


def scene_years(f, i):
    t = f.t
    k = ss(f.since(14, .1) / 1.9)
    f.view(0, 27, 13.6 + .7 * cl(f.since(14) / 2.6))
    stage(f, green=1., hand=(5.6 + 1.4 * math.sin(t * 5), 41 + .8 * math.cos(t * 5)))
    vest = [VEST, ('#c8566a', '#7c2a3c'), ('#7fa5c4', '#3d6180'), ('#d8d0bc', '#998f78'), ('#b98ac0', '#6d4776')][int(k * 4.99)]
    with beam(f, slit(4.5, 2, 4.5, 35, 32), glow=.12):
        inside(f, vest=vest, hand=(8.6 + .4 * math.sin(t * 6), 18.4))
    mist(f, '#f3f1e6', .35, .45, .9, seed=4)
    crowd(f, k > .5)
    year = int(round(mix(1770, 1854, k)))
    if not f.clean:
        f.s.text(str(year), 540, 300, 200, INK, f.k(14, -.05, .2), outline=.07)


def opening(f, green):
    t = f.t
    f.view(0, 28.4, 14.9 + .22 * cl(f.since(0) / 2.4 if green == 0 else 0))
    p_ = .5 + .5 * math.sin(t * 2.6 - 1.2) if green == 0 else .5
    x, d = 5.6 - 2.2 * ss(p_ * 1.2), 18.6 - 2.2 * ss(p_ * 1.2)
    a = top(x, d)
    if green > 0:
        clue(f, .4, 82, 8, green)
    stage(f, hand=(a[0] + .3, a[1] + 1.7), green=green, skip=(8,), look=-.6 + .5 * math.sin(t * 1.7))
    with f.world() as p:
        piece(p, 'pawn', a[0], a[1], .86, True, ew=.13)
        wooden_hand(p, a[0] + .3, a[1] + 1.9, 1.)
    s = 1.2 * math.sin(t * 1.1)
    with beam(f, slit(-35 + s, 62, -6.6 + s, 1.5, 19), glow=.24):
        inside(f, you=False)
    mist(f, '#f3f1e6', .34, .55, .95, seed=4)
    f.art(bonaparte(), 27.5, -23.5, scale=.94)


def draw(f):
    i = f.i
    if i == 0:
        opening(f, 0)
        paper(f)
        words(f, 0, 'IT PLAYED NAPOLEON', 246, 118, delay=-.4)
    elif i == 1:
        f.view(0, 21, f.track([(0, (15.4,)), (1, (22.6,))], .7)[0])
        half = .50 * (f.q[1][1] - f.q[1][0])
        stage(f, closed=False)
        a, b = f.k(1, .12, .6), f.k(1, half - .1, .6)
        with f.world() as p:
            drawer_front(p)
        for k, x0, x1 in ((a, -20, -7.2), (b, -5.6, 19.8)):
            with beam(f, slit((x0 + x1) / 2, 11.3, (x0 + x1) / 2, 30.4, x1 - x0), rim=False, glow=.1):
                inside(f, you=False)
                with f.world() as p:
                    c = mix(-24, 22, cl(f.since(1) / 3.4))                       # the candle that is carried past behind it
                    p.lamp(c, 21, 13, (1, .86, .5), .8)
        with f.world() as p:
            for name, k, hinge, far in (('left', a, -20, -.52), ('mid', b, -5.6, .10), ('right', b, 19.8, -.52)):
                x0, x1 = DOORS[name]
                with p.at(hinge, 0, 0, 1, sx=mix(1, far, k)):
                    panel(p, x0 - hinge, x1 - hinge, {'left': -8.3 - hinge, 'mid': None, 'right': 8.2 - hinge}[name], {'left': 11, 'mid': 12, 'right': 13}[name])
        mist(f, '#f3f1e6', .3, .6, 1., seed=4)
        crowd(f, False, ((-9.5, .74), (-17, .9)))
        paper(f)
        words(f, 1, 'ONLY GEARS', 300, 160, delay=half)
    elif i == 2:
        k = f.k(2, .05, .8)
        cx, cy, z = f.track([(2, (0, 21, 22.6)), ((2, .2), (3.4, 17.8, 27.2))], 1.3)
        f.view(cx, cy, z + .8 * cl(f.since(2) / 3))
        stage(f)
        with beam(f, slit(mix(18, 3.6, k), 2.4, mix(18, 3.6, k), 40, mix(1, 33.5, k)), glow=.12):
            inside(f, up=3, k=f.k(2, 1.5, .2))
        mist(f, '#f3f1e6', .26, .62, 1., seed=4)
        paper(f)
        words(f, 2, 'YOU ARE INSIDE', 300, 150, delay=1.2)
    elif i == 8:
        cx, cy, z = f.track([(8, (6, 20, 27)), ((8, .5), (4, 35.5, 19.6))], 1.6)
        f.view(cx, cy, z)
        k = .5 - .5 * math.cos(min(math.pi * 2, max(0, f.since(8, .7)) * 2.4))
        hand = (mix(7.4, 1.6, k), mix(41.2, 42.6, k))
        stage(f, hand=hand, skip=(8,), look=-.5)
        with beam(f, [(-7, 5), (20.6, 5), (20.6, 32), (21, 54), (-1.4, 54), (-7, 32)], glow=.12):
            inside(f, rod=(mix(9.4, 6.4, k), mix(25.4, 26.4, k)))
            with f.world() as p:
                way = [(mix(9.1, 6.1, k), 31), (mix(11, 9, k), 38), (8.8, 50.4)]
                for w, tone in ((1.0, INK), (.6, '#f0c25a')):
                    p.line(way, tone, w)
                p.disc(*way[1], .8, BRASS, edge=INK, ew=.2)
                playing_arm(p, *hand, bare=True)
        with f.world() as p:
            piece(p, 'pawn', hand[0] - .2, hand[1] - 2.0, .86, True, ew=.13)
            wooden_hand(p, *hand, 1.)
        paper(f)
    elif i == 15:
        opening(f, f.k(15, -.1, .3))
        paper(f)
    else:
        {3: scene_above, 4: scene_drawer, 5: scene_dark, 6: scene_magnet, 7: scene_copy, 9: scene_cheat, 10: scene_sweep, 11: scene_keyhole, 12: scene_tube, 13: scene_candles, 14: scene_years}[i](f, i)
        paper(f)


def cover(f):
    f.view(1.5, 31, 17.6, 1010)
    stage(f, green=.5, hand=(6.2, 41.2))
    with beam(f, slit(4.6, 2.6, 4.6, 34.6, 31.4), glow=.16):
        inside(f)
    mist(f, '#f3f1e6', .3, .8, 1., seed=4)
    paper(f)
    f.s.text("SOMEONE'S INSIDE", 540, 268, 150, INK, outline=.08, fit=990)


def sound(m):
    m.score('carnival', energy=.45, quiet=[(m.at(5), m.at(6)), (m.at(11) - .5, m.at(12))])
    m.fx(ramp_(m.rush(2.2, 900, 5200)), 0, .16)                                 # the thin hiss of a flame, before anybody explains it
    for k in range(int(m.at(2) * 6)):
        m.fx(m.tick(1350 if k % 2 else 1100), k / 6, .22, -.4)
    m.fx(m.knock(240), .35, .5, .3)
    half = .5 * (m.q[1][1] - m.q[1][0])
    for d in (.15, half):
        m.fx(m.groan(.7, 210, 260), m.at(1) + d, .28)
        m.fx(m.knock(130), m.at(1) + d + .5, .6)
    m.fx(m.whoosh(.9, 200, 1800), m.at(2) - .1, .5)
    m.fx(m.knock(95), m.at(2) + .85, .7)
    mid = .52 * (m.q[3][1] - m.q[3][0])
    m.fx(m.rumble(.7, 220), m.at(3) + mid - .15, .8)
    m.fx(m.clank(300), m.at(3) + mid + .4, .35)
    m.fx(m.rumble(.8, 260), m.at(4) - .1, .7)
    m.fx(m.knock(160), m.at(4) + .7, .6)
    m.fx(m.boom(1.6, 48), m.at(5) + .7, .8)
    m.fx(m.whoosh(.6, 600, 5200), m.at(5) + 1.65, .4)
    m.fx(m.flames(1.8), m.at(5) + 1.8, .3)
    land = .52 * (m.q[6][1] - m.q[6][0]) + .15
    m.fx(m.knock(320), m.at(6) + land, .8)
    m.fx(m.clank(1150), m.at(6) + land + .08, .45)
    m.fx(m.knock(420), m.at(7) + 1.8, .6)
    m.fx(m.groan(1.3, 150, 190), m.at(8) + .6, .35)
    m.fx(m.knock(230), m.at(8) + 2.1, .7)
    go = .5 * (m.q[9][1] - m.q[9][0])
    for k in range(3):
        m.fx(m.knock(300 - 30 * k), m.at(9) + go + .62 * k + .26, .8, .3)
    m.fx(m.whoosh(.7, 250, 3000), m.at(10) + .28, .7)
    for k in range(16):
        m.fx(m.knock(260 + 37 * (k * 5 % 9)), m.at(10) + .45 + .075 * k, .42, (k % 5 - 2) * .35)
    m.fx(m.rush(m.q[11][1] - m.at(11) + .2, 900, 5200), m.at(11), .3)
    m.fx(m.whoosh(2.4, 300, 3800), m.at(12) + .1, .4)
    m.fx(m.bell(1.8, 988), m.at(12) + 2.35, .4)
    for k in range(3):
        m.fx(m.whoosh(.35, 700, 3000), m.at(13) + .1 + .22 * k, .22, k * .5 - .5)
    m.fx(m.crowd(2.6), m.at(14) - .1, .35)
    for k in range(21):
        m.fx(m.tick(1200), m.at(14) + .1 + .09 * k, .2)
    m.fx(m.bell(2.0, 1318), m.at(15) + .1, .3)


def ramp_(a):
    return a * np.linspace(1, .15, len(a))
