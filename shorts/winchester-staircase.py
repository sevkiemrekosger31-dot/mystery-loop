"""A staircase that ends at the ceiling. Units are feet: the floor of the stair hall is y = 0, its ceiling y = 9.5.

Sarah Winchester's house in San Jose, California. The light has the shape of an arched window, and it opens whatever lies behind the boards.
The rooms, the front and the width of the hallway are simplified. Nobody has a plan of the floor that used to be there.
"""
import functools
import math

import numpy as np

from studio.beam import beam, clue, fog, ink, merged, paper, tube
from studio.cut import CHALK, CLUE, INK, RUST, Art, cl, eo, mix, ss
from studio.mind import curve, mix_hex

ID = 'winchester-staircase'
TOPIC = 'The Winchester Mystery House'
KIND = 'house'
OBJECT = 'a staircase that ends at a ceiling'
STATE = 'partly'
STORY = 'legend taken apart'
TITLE = 'The Winchester House Staircase That Runs Into the Ceiling'
ABOUT = ('Sarah Winchester, heiress to a rifle fortune, kept enlarging her house in San Jose, California, until 1922. The legend says that a psychic told her to build without a stop. '
         "There is no record of that psychic, and in a letter she wrote that she had dismissed all the workmen for the winter. The low steps fit her arthritis, and doors lost their balconies in the 1906 earthquake. "
         "The house's own historian says that the staircase once went upstairs, until a hallway was laid over it. Why she left it there is not known. The drawings are simplified.")
TAGS = ['Winchester Mystery House', 'Sarah Winchester', 'San Jose', 'History Mystery', 'Architecture']
SOURCES = [
    ('The historian of the house: the famous staircase to the ceiling once went upstairs, then a hallway was put over the top of it; she wonders whether Sarah had a sense of humor',
     'https://www.yahoo.com/entertainment/america-most-haunted-house-creepy-165520015.html'),
    ('The letter in which she dismissed all the workmen to rest through the winter; 38 years of building in the legend; the heiress of the rifle company', 'https://www.saturdayeveningpost.com/2026/07/sarah-winchester-and-her-mystery-house/'),
    ('A stairway of 44 steps that rises only ten feet, because of her height and her health; no record of the psychic; breaks of months in the building; doors onto nothing where balconies had been before the 1906 earthquake',
     'https://en.wikipedia.org/wiki/Winchester_Mystery_House'),
    ('The smaller steps were made so that she could climb with her arthritis; the upper floors were taken down after the earthquake', 'https://www.yahoo.com/news/look-inside-famously-creepy-winchester-170328321.html'),
    ('Scant proof for the legend', 'https://www.sfgate.com/sfhistory/article/the-myth-of-the-winchester-mystery-house-16571653.php'),
]
LINES = [
    ('This staircase climbs straight|into the *ceiling.*', None, .20),
    ('The legend: a rifle heiress|built it to fool the *dead.*', None, .22),
    ('And she never stopped.|*38 years,* day and night.', 'And she never stopped. Thirty-eight years, day and night.', .22),
    ('But in a letter, she sent|*all* the workmen home.', None, .24),
    ('The psychic in the story?|*No record.*', None, .22),
    ('*44* tiny steps for ten feet?|She had *arthritis.*', 'Forty-four tiny steps for ten feet? She had arthritis.', .22),
    ('A door that opens onto *nothing?*', None, .20),
    ('The *1906* earthquake|took its balcony.', 'The nineteen oh six earthquake took its balcony.', .50),
    ('Our staircase *did* go up once,|says the house historian.', None, .22),
    ('Then Sarah put a *hallway*|right over the top.', None, .24),
    ('Why leave it? Maybe she had|a sense of *humor.*', None, .10),
]

ROSE, DAWN, CREAM = '#eec4b6', '#f9e6da', '#f0dfb6'
WOOD, WOOD2, WOOD3 = '#a85f3c', '#7a3d28', '#d9986a'
ROOF, ROOF2, TRIM = '#96504a', '#6a3236', '#6f8f95'
CARPET, CARPET2, BRASS = '#b23a42', '#7c2530', '#dba744'
BLACK, BLACK2 = '#3a3038', '#1d181e'
H1 = 9.5                                                                        # the ceiling


def lay(p, pts, stops, box, ew=.06, colour=INK):
    p.poly(pts, p.shade(*box, stops))
    if ew:
        ink(p, pts, ew, colour=colour)


def words(f, i, text, y=290, size=150, **k):
    f.big(i, text, y, size, INK, **k)


def share(f, i, k):
    return k * (f.q[i][1] - f.q[i][0])


def arch(x, y, w, h, n=22):
    """The beam: a window with a round head. (x, y) is the middle of its sill."""
    r = w / 2
    return [(x - r, y), (x - r, y + h - r)] + [(x - r * math.cos(math.pi * k / n), y + h - r + r * math.sin(math.pi * k / n)) for k in range(1, n)] + [(x + r, y + h - r), (x + r, y)]


def fanlight(p, x, y, w, h, lw):
    """Glazing bars in the head of the window, so that the light keeps its shape."""
    r, c = w / 2, y + h - w / 2
    for tone, k in ((INK, 2.2), (CHALK, 1.)):
        p.line([(x - r, c), (x + r, c)], tone, lw * k)
        p.line([(x + r * .34 * math.cos(a), c + r * .34 * math.sin(a)) for a in np.linspace(0, math.pi, 16)], tone, lw * k)
        for a in (.25, .5, .75):
            a *= math.pi
            p.line([(x + r * .34 * math.cos(a), c + r * .34 * math.sin(a)), (x + r * .99 * math.cos(a), c + r * .99 * math.sin(a))], tone, lw * k)


# --- surfaces -----------------------------------------------------------------------------
def wallpaper(p, x0, y0, x1, y1, light, dark, tone, step=1.05):
    p.box(x0, y0, x1, y1, p.shade(0, y1, 0, y0, [(0, light), (1, dark)]))
    k = 0
    for y in np.arange(y0 + step * .4, y1, step * .8):
        k += 1
        for x in np.arange(x0 + (step / 2 if k % 2 else 0), x1, step):
            for a in range(5):
                u = a * 2 * math.pi / 5 + math.pi / 2
                p.disc(x + .13 * step * math.cos(u), y + .13 * step * math.sin(u), .09 * step, tone, .75)
            p.disc(x, y, .06 * step, '#e9b24a', .9)
            p.line(curve([(x, y - .16 * step), (x + .1 * step, y - .34 * step), (x - .04 * step, y - .5 * step)], 5, False), tone, .035 * step, .6)


def panels(p, x0, x1, y0, y1, n, tone=WOOD):
    p.box(x0, y0, x1, y1, p.shade(0, y1, 0, y0, [(0, mix_hex(tone, '#ffd9b0', .25)), (1, mix_hex(tone, '#2a1010', .3))]), edge=INK, ew=.05)
    w = (x1 - x0) / n
    for k in range(n):
        a = x0 + k * w
        p.box(a + .16 * w, y0 + .16 * (y1 - y0), a + .84 * w, y1 - .14 * (y1 - y0), mix_hex(tone, '#2a1010', .22), edge=mix_hex(tone, '#2a1010', .6), ew=.04)
        p.line([(a + .18 * w, y1 - .16 * (y1 - y0)), (a + .82 * w, y1 - .16 * (y1 - y0))], '#f0bd90', .03, .7)


def grain(p, x0, y0, x1, y1, n, seed, tone='#4a2014', a=.35):
    r = np.random.default_rng(seed)
    for u, v, w in r.random((n, 3)):
        x, y, m = mix(x0, x1, u), mix(y0, y1, v), (x1 - x0) * (.05 + .16 * w)
        p.line([(max(x0, x - m), y), (min(x1, x + m), y + .03 * (w - .5))], tone, .025 + .03 * w, a * (.4 + .6 * w))


STEPS, X0 = 15, -7.3                                                            # fifteen steps to the ceiling
RISE, RUN = H1 / STEPS, .86


@functools.lru_cache(None)
def hall():
    """The stair hall below the ceiling, with the flight of steps."""
    def paint(p):
        wallpaper(p, -10, 0, 10, H1, '#f6d5c6', '#e7ab9a', '#c9766e')
        panels(p, -10, 10, 0, 3.1, 11)
        p.box(-10, 3.0, 10, 3.35, WOOD3, edge=INK, ew=.05)
        p.box(-10, 0, 10, .5, WOOD2, edge=INK, ew=.05)
        p.box(-10, H1 - .7, 10, H1, CREAM, edge=INK, ew=.06)                     # cornice
        for x in np.arange(-10, 10, .5):
            p.box(x + .1, H1 - .62, x + .36, H1 - .36, '#d6bd8a', edge='#8a6a44', ew=.025)
        for x in (-8.0,):                                                       # a picture of nothing in particular, and a wall lamp
            p.box(x - .9, 5.2, x + .9, 7.6, BRASS, edge=INK, ew=.07)
            p.box(x - .66, 5.44, x + .66, 7.36, p.shade(0, 7.3, 0, 5.4, [(0, '#f3d9c0'), (.5, '#d99a86'), (1, '#8a5a52')]), edge=INK, ew=.05)
        p.poly([(-10, 0), (10, 0), (14, -14), (-14, -14)], p.shade(0, 0, 0, -12, [(0, '#c98a5e'), (1, '#7e4630')]))      # floor
        for k in range(-18, 19):
            p.line([(k * .62, 0), (k * 1.5, -13)], '#5a2c1c', .05, .8)
        r = np.random.default_rng(2)
        for a, b in r.random((70, 2)):
            y = -.4 - 11 * b * b
            x = -9 + 18 * a
            p.line([(x, y), (x + .8, y)], '#5a2c1c', .035, .6)
        for m, (c, d) in enumerate((('#7c2530', 0), ('#dba744', .35), ('#b23a42', .6))):   # rug
            p.poly([(-7 + d, -2.0 - d * .5), (7 - d, -2.0 - d * .5), (9.4 - d * 1.3, -7.6 + d * .8), (-9.4 + d * 1.3, -7.6 + d * .8)], c, edge=INK if not m else None, ew=.07)
        for k in range(7):
            x = -5.4 + k * 1.8
            p.poly(curve([(x, -4.0), (x + .7, -4.8), (x, -5.8), (x - .7, -4.8)], 6), '#e9b9a0', .85, edge='#7c2530', ew=.05)
        # the flight: side wall, steps, runner
        body = [(X0, 0)]
        for k in range(STEPS):
            body += [(X0 + k * RUN, (k + 1) * RISE), (X0 + (k + 1) * RUN, (k + 1) * RISE)]
        body += [(X0 + STEPS * RUN, 0)]
        lay(p, body, [(0, '#c0714a'), (1, '#7a3d28')], (0, H1, 0, 0), .1)
        with p.clip(body):
            for k in range(1, STEPS, 2):                                        # panels under the stair
                x, top = X0 + k * RUN + .3, k * RISE - .25
                if top > .9:
                    p.poly([(x, .5), (x + 1.25, .5), (x + 1.25, top + .75), (x, top - .3)], '#8f4a30', edge='#4a2014', ew=.05)
                    p.line([(x + .08, top - .36), (x + 1.17, top + .6)], '#f0bd90', .04, .8)
            grain(p, X0, 0, X0 + STEPS * RUN, H1, 160, 5)
        for k in range(STEPS):
            x, y = X0 + k * RUN, (k + 1) * RISE
            p.box(x - .08, y - .13, x + RUN + .04, y + .03, WOOD3, edge=INK, ew=.045)
            p.box(x + .02, y - RISE + .03, x + .11, y - .1, CARPET2)
            p.box(x - .06, y + .02, x + RUN, y + .13, CARPET, edge=INK, ew=.035)
            p.disc(x + .06, y - RISE + .16, .05, BRASS)
    return Art(-10, -14, 10, H1, 54, paint, grain=.03)


def banister(p):
    """The rail in front of the steps; it runs into the ceiling too."""
    slope = RISE / RUN
    line = lambda x: (x - X0) * slope + RISE + 2.9
    stop = X0 + (H1 - RISE - 2.9) / slope
    for k in range(STEPS):
        for u in (.25, .7):
            x = X0 + (k + u) * RUN
            y0, y1 = (k + 1) * RISE + .1, min(H1 - .05, line(x))
            if y1 - y0 > .2:
                p.line([(x, y0), (x, y1)], INK, .17)
                p.line([(x, y0), (x, y1)], '#e6b98a', .09)
                if y1 - y0 > 1.6:
                    p.disc(x, y0 + 1.2, .11, '#e6b98a', edge=INK, ew=.04)
    a, b = (X0 - .2, line(X0 - .2)), (stop, H1 - .02)
    p.line([a, b], INK, .36)
    p.line([a, b], WOOD, .24)
    p.line([(a[0], a[1] + .05), (b[0], b[1] + .05)], '#f0bd90', .05, .8)
    x = X0 - .45
    lay(p, [(x - .32, 0), (x + .32, 0), (x + .32, 3.7), (x - .32, 3.7)], [(0, '#c97f56'), (1, WOOD2)], (x - .3, 0, x + .3, 0), .08)
    p.box(x - .2, .8, x + .2, 3.0, '#8f4a30', edge='#4a2014', ew=.04)
    p.box(x - .42, 3.6, x + .42, 3.9, WOOD3, edge=INK, ew=.07)
    p.disc(x, 4.3, .42, p.shade(x - .4, 4.7, x + .4, 3.9, [(0, '#f0bd90'), (1, WOOD2)]), edge=INK, ew=.08)


def gent(p, x, y, h=5.6, hat=0., lift=0., lean=0.):
    """A visitor in a brown coat, from behind and a little from the side. hat: how far his hat is crushed; lift: his hand on the ceiling."""
    with p.at(x, y, lean, h / 5.6):
        for s, a in ((-.24, 0), (.3, RISE)):
            lay(p, [(s - .24, a), (s + .22, a), (s + .26, 2.7), (s - .28, 2.7)], [(0, '#6d6257'), (1, '#4a4038')], (s - .2, 0, s + .2, 0), .07)
            p.poly(curve([(s - .26, a), (s + .5, a), (s + .46, a + .22), (s - .24, a + .3)], 4), '#2a2022', edge=INK, ew=.05)
        coat = curve([(-.42, 4.45), (-.78, 4.1), (-.84, 2.9), (-.92, 1.5), (.86, 1.5), (.82, 2.9), (.76, 4.1), (.4, 4.45)], 6)
        lay(p, coat, [(0, '#c9945c'), (1, '#8a5a34')], (-.8, 4.4, .8, 1.5), .09)
        p.line([(-.02, 2.6), (-.02, 1.55)], '#5a3820', .05)
        p.box(-.5, 2.66, .46, 2.84, '#8a5a34', edge=INK, ew=.04)
        for way, k in (([(-.66, 4.1), (-.98, 3.3), (-.8, 2.5)], 0), ([(.62, 4.1), (1.05, mix(3.4, 4.4, lift)), (mix(.9, 1.06, lift), mix(2.5, 5.3, lift))], 1)):
            q = merged(tube(curve(way, 6, False), [.42, .38, .3]), 40)
            lay(p, q, [(0, '#c9945c'), (1, '#8a5a34')], (-.9, 4.4, .9, 2.5), .07)
            p.disc(*way[-1], .15, '#dba581', edge=INK, ew=.045)
        p.box(-.16, 4.3, .16, 4.7, '#c98f6c', edge=INK, ew=.05)
        p.disc(0, 4.92, .36, '#5f4230', edge=INK, ew=.07, squash=1.12)
        k = 1 - .62 * hat
        p.poly(curve([(-.4, 5.14), (-.38, 5.14 + .42 * k), (0, 5.14 + .56 * k), (.38, 5.14 + .42 * k), (.4, 5.14)], 6), '#3a3038', edge=INK, ew=.07)
        p.poly(curve([(-.62, 5.12), (0, 5.02), (.62, 5.12), (.56, 5.24), (0, 5.2), (-.56, 5.24)], 5), '#3a3038', edge=INK, ew=.06)


def lady(p, x, y, h=4.85, sway=0., face=1, cane=True):
    """Sarah Winchester, four feet ten, always from behind: a black dress, a veil."""
    with p.at(x, y, 0, h / 4.85, sx=h / 4.85 * face):
        if cane:
            p.line([(1.16, 2.25), (1.3 + sway, .02)], INK, .15)
            p.line([(1.16, 2.25), (1.3 + sway, .02)], '#8a5a34', .08)
            p.line(curve([(1.16, 2.25), (1.1, 2.46), (.92, 2.4)], 5, False), INK, .15)
        skirt = curve([(-.42, 2.75), (-.95, 1.9), (-1.3 + .1 * sway, .5), (-1.42 + .2 * sway, .02), (0, -.06), (1.3 + .2 * sway, .02), (1.18 + .1 * sway, .5), (.9, 1.9), (.42, 2.75)], 7)
        lay(p, skirt, [(0, '#574a55'), (.5, BLACK), (1, BLACK2)], (-1.2, 2.7, 1.3, 0), .09)
        for u in (-.7, -.3, .1, .5):
            p.line(curve([(u * .5, 2.5), (u * 1.2, 1.3), (u * 1.7 + .15 * sway, .1)], 6, False), BLACK2, .06, .8)
        for v in (.35, .6):
            p.line(curve([(-1.3, v), (0, v - .1), (1.2, v)], 6, False), '#6d5f6c', .05, .8)
        p.poly(curve([(-.4, 3.95), (-.62, 3.6), (-.46, 2.7), (.46, 2.7), (.62, 3.6), (.4, 3.95)], 6), BLACK, edge=INK, ew=.08)
        for way in ([(-.52, 3.65), (-.9, 3.0), (-.7, 2.4)], [(.52, 3.65), (.98, 3.0), (1.1, 2.34)]):
            q = merged(tube(curve(way, 6, False), [.5, .36, .24]), 40)
            lay(p, q, [(0, '#574a55'), (1, BLACK2)], (-.9, 3.9, 1, 2.3), .07)
        p.disc(0, 4.34, .36, '#4a3f48', edge=INK, ew=.07, squash=1.1)
        veil = curve([(-.4, 4.62), (0, 4.86), (.4, 4.62), (.52, 4.0), (.56, 3.2), (0, 3.02), (-.56, 3.2), (-.52, 4.0)], 7)
        p.poly(veil, '#4a3f48', .86, edge=INK, ew=.06)
        for u in (-.24, .02, .26):
            p.line(curve([(u * .6, 4.6), (u, 3.9), (u * 1.5, 3.15)], 5, False), BLACK2, .05, .7)


def hallway(p, x0, x1, green=0., ready=1.):
    """The corridor above: joists, boards and runner across the top of the stairs, then the wall of the upper floor."""
    wallpaper(p, x0, H1 + 1.3, x1, H1 + 14, '#bcd2d0', '#8fb0b2', '#5f868c', 1.15)
    panels(p, x0, x1, H1 + 1.3, H1 + 3.9, max(2, int((x1 - x0) / 1.7)), '#b8734c')
    p.box(x0, H1 + 3.8, x1, H1 + 4.1, WOOD3, edge=INK, ew=.05)
    tone = lambda c, k=1.: mix_hex(c, CLUE, green * k)
    p.box(x0, H1, x1, H1 + 1.3, '#4a2418')
    n = int((x1 - x0) / 1.15)
    for k in range(n):                                                         # joists, sawn through
        if k < n * ready:
            x = x0 + .25 + k * 1.15
            p.box(x, H1 + .06, x + .42, H1 + .9, tone('#d9986a', .9), edge=INK, ew=.05)
            p.disc(x + .21, H1 + .48, .1, None, edge=mix_hex('#8a4a30', INK, .3), ew=.03)
    for k in range(n):
        if k < n * ready:
            x = x0 + k * 1.15
            p.box(x, H1 + .9, x + 1.13, H1 + 1.12, tone('#c97f56'), edge=INK, ew=.045)
    p.box(x0, H1 + 1.12, mix(x0, x1, cl(ready)), H1 + 1.3, tone(CARPET), edge=INK, ew=.04)


def wall_lamp(p, x, y, t):
    p.line(curve([(x, y - .5), (x + .5, y - .6), (x + .6, y)], 6, False), INK, .15)
    p.line(curve([(x, y - .5), (x + .5, y - .6), (x + .6, y)], 6, False), BRASS, .08)
    p.disc(x, y - .5, .2, BRASS, edge=INK, ew=.05)
    p.lamp(x + .6, y + .4, 3.0, (1, .86, .55), .5 + .05 * math.sin(t * 7))
    p.poly(curve([(x + .36, y), (x + .22, y + .5), (x + .42, y + .86), (x + .78, y + .86), (x + .98, y + .5), (x + .84, y)], 6), '#fff2c8', edge=INK, ew=.05)


WIN = (2.5, 4.6, 7.9, 10.3)                                                    # the window of light in the first picture


def stairwell(f, green=0., sarah=None, hat=0., lit=1.):
    """First and last picture: below the ceiling a room, above it only mist, until the light goes through."""
    t = f.t
    f.sky([(-8, '#8a5a48'), (H1, '#f3d3c6'), (14, DAWN), (30, '#f4d7cb')])
    with f.world() as p:
        p.lamp(-3, 16, 13, '#fffaf0', .9)
        for k in range(9):                                                     # the faint frame of a house nobody can see into
            p.line([(-9 + k * 2.3, H1 + 1.3), (-9 + k * 2.3, 30)], '#dba999', .16, .5)
        p.box(-12, H1 + 5.6, 12, H1 + 5.9, '#dba999', .4)
    fog(f, '#fdf3ea', .75, .0, .46, seed=3)
    f.art(hall())
    with f.world() as p:
        p.box(-12, H1, 12, H1 + 1.3, '#7a4a3c', edge=INK, ew=.1)                # the ceiling from the side
        p.line([(-12, H1 + 1.26), (12, H1 + 1.26)], '#f0bd90', .06, .7)
    x, y, w, h = WIN
    if lit > 0:
        with beam(f, arch(x, y, w, h), glow=.2, warm='#ffe7b0'):
            with f.world() as p:
                hallway(p, -2, 7.4, green)
                wall_lamp(p, 3.2, H1 + 4.6 - .1, t)
                p.box(.1, H1 + 1.3, 1.9, H1 + 5.6, WOOD2, edge=INK, ew=.07)     # a door along the corridor
                for a in (1.7, 3.5):
                    p.box(.36, H1 + a, 1.64, H1 + a + 1.3, '#9a5236', edge='#4a2014', ew=.04)
                p.disc(1.66, H1 + 3.3, .1, BRASS, edge=INK, ew=.03)
                if sarah is not None:
                    lady(p, sarah, H1 + 1.3, 3.85, .12 * math.sin(t * 5), cane=True)
            f.art(hall())
            with f.world() as p:
                p.lamp(x, H1 - 1.5, 5, (1, .86, .55), .28)
    with f.world() as p:
        banister(p)
        with p.clip([(-12, 0), (12, 0), (12, H1), (-12, H1)]):
            gent(p, X0 + 6.45 * RUN, 6 * RISE + .12, 5.45, hat, 1.)
        fanlight(p, *WIN, .05)
    if green:
        clue(f, x + .3, H1 + .8, 2.6, green * .8)
    fog(f, '#fdf3ea', .5, .0, .2, seed=5)
    fog(f, '#f3d9cc', .35, .78, 1., seed=6, drift=20)


# --- the house from outside --------------------------------------------------------------
def shingles(p, pts, x0, y0, x1, y1, tone, s=1.1):
    with p.clip(pts):
        p.box(x0, y0, x1, y1, tone)
        k = 0
        for y in np.arange(y1, y0 - s, -s * .62):
            k += 1
            for x in np.arange(x0 - s, x1 + s, s * .8):
                q = x + (s * .4 if k % 2 else 0)
                p.disc(q, y, s * .42, mix_hex(tone, ('#ffe6cf', '#3a1a1c')[int(x * 7 + k) % 2], .10), edge=mix_hex(tone, '#2a1214', .6), ew=s * .05)


def window(p, x, y, w, h, lit=False, round_=False):
    q = arch(x, y, w, h, 12) if round_ else [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h), (x - w / 2, y + h)]
    p.poly([(x + (a - x) * 1.3, y - .12 * h + (b - y) * 1.2) for a, b in q], CREAM, edge=INK, ew=.16)
    p.poly(q, p.shade(0, y + h, 0, y, [(0, '#ffe2a0' if lit else '#a9c0c4'), (1, '#f0a85a' if lit else '#5f7f88')]), edge=INK, ew=.14)
    p.line([(x, y), (x, y + h)], CREAM, .2)
    p.line([(x - w / 2, y + h * .55), (x + w / 2, y + h * .55)], CREAM, .2)


def gable(p, x, y, w, h, tone=CREAM, eave=1.2, lit=False):
    q = [(x - w / 2, y), (x + w / 2, y), (x, y + h)]
    p.poly([(x - w / 2 - eave, y - .3), (x + w / 2 + eave, y - .3), (x, y + h + eave * 1.2)], ROOF2, edge=INK, ew=.25)
    shingles(p, q, x - w / 2, y, x + w / 2, y + h, '#d9a48a', 1.5)
    p.poly(q, None, edge=INK, ew=.2)
    for s in (-1, 1):
        p.line([(x + s * (w / 2 + eave * .7), y), (x, y + h + eave * .7)], CREAM, .55)
    window(p, x, y + h * .12, w * .17, h * .42, lit, True)


@functools.lru_cache(None)
def mansion():
    """The front, as it looked before 1906: simplified, with its seven-story tower."""
    def paint(p):
        def wing(x0, x1, y1, floors, n, lit=()):
            lay(p, [(x0, 0), (x1, 0), (x1, y1), (x0, y1)], [(0, '#f6e6c0'), (1, '#d9bd8a')], (x0, y1, x1, 0), .25)
            for y in np.arange(1, y1, .9):
                p.line([(x0, y), (x1, y)], '#c2a070', .07, .8)
            hh = y1 / floors
            for k in range(floors):
                p.box(x0 - .3, k * hh - .25, x1 + .3, k * hh + .25, CREAM, edge=INK, ew=.1)
                for m in range(n):
                    window(p, x0 + (m + .5) * (x1 - x0) / n, k * hh + hh * .28, min(2.6, (x1 - x0) / n * .42), hh * .5, (k, m) in lit, k % 2 == 1)
        # the tower
        for k, (w, a, b) in enumerate(((15, 0, 52), (13, 52, 64), (10.5, 64, 75))):
            lay(p, [(8 - w / 2, a), (8 + w / 2, a), (8 + w / 2, b), (8 - w / 2, b)], [(0, '#f6e6c0'), (1, '#cfb07c')], (8 - w / 2, 0, 8 + w / 2, 0), .25)
            p.box(8 - w / 2 - .7, b - .5, 8 + w / 2 + .7, b + .4, TRIM, edge=INK, ew=.15)
        for k, y in enumerate((36, 44, 54.5, 66)):
            for s in (-1, 1):
                window(p, 8 + s * 2.9, y, 2.3, 5.4, k == 2, True)
        for x, w, a, b in ((8, 13, 75, 91),):
            p.poly(curve([(x - w / 2, a), (x - w * .30, a + 4), (x - w * .09, b - 4), (x, b)], 8, False) + curve([(x, b), (x + w * .09, b - 4), (x + w * .30, a + 4), (x + w / 2, a)], 8, False),
                   p.shade(x - w / 2, 0, x + w / 2, 0, [(0, '#b46a5e'), (1, ROOF2)]), edge=INK, ew=.25)
            p.line([(x, b), (x, b + 4)], INK, .4)
            p.disc(x, b + 1.4, .6, BRASS, edge=INK, ew=.14)
        wing(-44, -22, 27, 3, 4, ((1, 1),))
        wing(22, 46, 25, 3, 4, ((0, 2), (2, 1)))
        for x0, x1, y, h in ((-45.4, -20.6, 27, 8), (20.6, 47.4, 25, 8)):
            lay(p, [(x0, y), (x1, y), (x1 - 4, y + h), (x0 + 4, y + h)], [(0, '#b46a5e'), (1, ROOF2)], (0, y + h, 0, y), .25)
            for v in np.arange(y + 1, y + h, 1.1):
                p.line([(x0 + (v - y) * .5, v), (x1 - (v - y) * .5, v)], '#5a2a2e', .1, .7)
        for x in (-38, -27, 30, 41):                                            # chimneys
            p.box(x - 1.1, 31, x + 1.1, 42, '#b5654a', edge=INK, ew=.2)
            for v in np.arange(32, 41.5, 1.1):
                p.line([(x - 1.1, v), (x + 1.1, v)], '#6d3226', .08)
            p.box(x - 1.5, 41.4, x + 1.5, 42.6, '#8a4434', edge=INK, ew=.16)
        gable(p, -33, 24, 14, 13, lit=True)
        gable(p, 35, 22, 15, 13)
        wing(-23, 1, 34, 4, 4, ((1, 2), (3, 0)))
        gable(p, -11, 34, 25, 17, lit=True)
        # round turret
        lay(p, [(13, 0), (25, 0), (25, 37), (13, 37)], [(0, '#f6e6c0'), (.6, '#dcc290'), (1, '#b8965f')], (13, 0, 25, 0), .25)
        for k in range(4):
            p.box(12.6, k * 9.2 - .25, 25.4, k * 9.2 + .25, CREAM, edge=INK, ew=.1)
            for m, x in enumerate((15.3, 19, 22.7)):
                window(p, x, k * 9.2 + 2.6, (1.5, 2.1, 1.5)[m], 4.8, k == 2, True)
        p.poly(curve([(11.6, 37), (14.6, 41), (18, 49), (19, 55)], 8, False) + curve([(19, 55), (20, 49), (23.4, 41), (26.4, 37)], 8, False), p.shade(12, 0, 26, 0, [(0, '#b46a5e'), (1, ROOF2)]), edge=INK, ew=.25)
        p.line([(19, 55), (19, 59)], INK, .35)
        # porch
        lay(p, [(-28, 9.6), (12, 9.6), (9, 13), (-25, 13)], [(0, '#b46a5e'), (1, ROOF2)], (0, 13, 0, 9.6), .22)
        for x in np.arange(-26.5, 12, 4.7):
            p.box(x - .45, 0, x + .45, 9.6, CREAM, edge=INK, ew=.13)
            p.poly([(x - 1.5, 9.6), (x + 1.5, 9.6), (x + .4, 7.8), (x - .4, 7.8)], CREAM, edge=INK, ew=.1)
        for x in np.arange(-26.5, 7.5, .78):
            p.line([(x, .6), (x, 2.9)], CREAM, .22)
        p.line([(-26.5, 3), (11.6, 3)], INK, .5)
        p.line([(-26.5, 3), (11.6, 3)], CREAM, .3)
        p.poly([(-7, 0), (-1, 0), (-.4, -2.4), (-7.6, -2.4)], '#b98a5e', edge=INK, ew=.16)
        for v in (-.8, -1.6):
            p.line([(-7.3, v), (-.7, v)], INK, .12)
        p.box(-6.2, 0, -1.8, 7.6, WOOD2, edge=INK, ew=.16)
        window(p, -4, 2.6, 2.4, 4.2, True, True)
    return Art(-48, -3, 50, 97, 13, paint, grain=.04)


def palm(p, x, y, h, t, a=1.):
    way = curve([(x, y), (x + h * .03, y + h * .5), (x - h * .01, y + h)], 8, False)
    p.line(way, INK, h * .045, a)
    p.line(way, '#b98f74', h * .03, a)
    for k in range(11):
        u = math.pi * (k / 10 * 1.3 - .15) + .05 * math.sin(t * 1.4 + k)
        q = curve([(x, y + h), (x + h * .2 * math.cos(u), y + h + h * .17 * math.sin(u) + h * .03), (x + h * .36 * math.cos(u), y + h + h * .13 * math.sin(u) - h * .12)], 6, False)
        p.line(q, INK, h * .03, a)
        p.line(q, '#8a9a86', h * .018, a)


def scene_legend(f, i):
    """She stands before her house; behind her, only shadows."""
    t = f.t
    k = cl(f.since(1) / 4)
    f.view(mix(-2, -1, k), 27, mix(15.4, 16.2, k))
    f.sky([(-20, '#dba28e'), (0, '#f0c7b6'), (30, DAWN), (100, '#e9b8a8')])
    with f.world() as p:
        p.lamp(18, 52, 40, '#fffaf0', .95)
        for x, h in ((-38, 62), (31, 56), (-27, 48)):
            palm(p, x, 0, h, t, .55)
    fog(f, '#fdf0e6', .55, .0, .6, seed=3)
    f.art(mansion(), 0, 3)
    fog(f, '#fdf0e6', .55, .28, .74, seed=4)
    with beam(f, arch(-11, 5, 24, 36), glow=.25, warm='#ffdf9c'):
        f.art(mansion(), 0, 3, flash=.1)
        with f.world() as p:
            wallpaper(p, -25, 3, 3, 46, '#f6d5c6', '#e7ab9a', '#c9766e', 3)
            for y in (13, 23.5, 34):
                p.box(-25, y - .5, 3, y + .5, WOOD2, edge=INK, ew=.2)
            for n in range(12):                                                 # the staircase, small, in the heart of the house
                p.box(-20 + n * 1.35, 13.5, -18.65 + n * 1.35, 14.3 + n * .8, WOOD if n % 2 else '#c0714a', edge=INK, ew=.14)
            for x, y in ((-18, 28), (-5, 28), (-17, 6), (-6, 6)):
                p.lamp(x, y + 3, 7, (1, .84, .46), .55)
                p.box(x - .5, y - .3 * 0, x + .5, y + 2.6, '#fff2c8', edge=INK, ew=.14)
    with f.world() as p:
        fanlight(p, -11, 5, 24, 36, .2)
        p.poly([(-50, 3.4), (50, 3.4), (50, -40), (-50, -40)], p.shade(0, 3, 0, -34, [(0, '#e3b59e'), (.4, '#cf937e'), (1, '#9a5f58')]))
        p.poly([(-8, 3.4), (0, 3.4), (13, -40), (-21, -40)], '#efcdb4', .8)
        for n in range(7):                                                     # long shadows with nobody in front of them
            x = -24 + n * 7.6
            reach = mix(.25, 1., eo(cl((f.since(1, .7) - .12 * n) / 1.4)))
            lean = (-4 - x) * .30
            y0 = -37
            tip = y0 + 30 * reach
            at = lambda u, s, w: (x + lean * u + s * w, mix(y0, tip, u))
            body = [at(0, -1, 2.5), at(.5, -1, 1.9), at(.74, -1, 2.3), at(.80, -1, .8), at(.9, -1, 1.25), at(1, 0, 0), at(.9, 1, 1.25), at(.80, 1, .8), at(.74, 1, 2.3), at(.5, 1, 1.9), at(0, 1, 2.5)]
            p.poly(curve(body, 6), '#4a2430', .42)
        p.poly(curve([(-10, -12.3), (4, -12.5), (9, -14), (-4, -15), (-14, -13.6)], 7), '#4a2430', .5)
        lady(p, -3.4, -13, 21, .1 * math.sin(t * 1.6))
    paper(f)
    words(f, 1, 'THE LEGEND', 290, 170, delay=.1)


def carpenter(p, x, y, h, t, phase, vest):
    """Kneeling on the beams, hammering."""
    a = abs(math.sin(t * 5.2 + phase)) ** .6
    with p.at(x, y, 0, h / 4):
        p.line([(-.5, .1), (.2, .25), (.3, 1.2)], INK, .66)
        p.line([(-.5, .1), (.2, .25), (.3, 1.2)], '#6a5a6a', .48)
        q = curve([(-.3, 1.0), (.75, 1.0), (.95, 2.1), (.6, 2.9), (-.05, 2.85), (-.4, 2.0)], 6)
        lay(p, q, [(0, mix_hex(vest, '#ffffff', .25)), (1, mix_hex(vest, '#2a1010', .3))], (-.4, 2.9, .9, 1), .09)
        p.disc(.55, 3.35, .36, '#8a5f48', edge=INK, ew=.08, squash=1.1)
        p.poly(curve([(.12, 3.5), (.2, 3.88), (.62, 3.96), (1.0, 3.72), (1.25, 3.5), (.6, 3.46)], 5), '#8a6a52', edge=INK, ew=.07)
        ex, ey = 1.25, mix(2.1, 2.9, a)
        hx, hy = 1.75, mix(1.25, 3.3, a)
        p.line([(.6, 2.6), (ex, ey), (hx, hy)], INK, .42)
        p.line([(.6, 2.6), (ex, ey), (hx, hy)], '#f0dfc4', .27)
        tx, ty = hx + mix(.75, .5, a), hy + mix(-.05, .6, a)
        p.line([(hx, hy), (tx, ty)], INK, .16)
        p.line([(hx, hy), (tx, ty)], '#d9a05c', .09)
        with p.at(tx, ty, mix(-4, 50, a)):
            p.box(-.14, -.34, .14, .34, '#8f9aa2', edge=INK, ew=.06)


def scene_never(f, i):
    """Day and night over an unfinished roof."""
    t = f.t
    since = f.since(2)
    f.view(0, 0, 50 + 1.5 * cl(since / 4))
    phase = since * 1.5                                                         # one day takes a little more than a second
    day = ss(.5 + .75 * math.cos(phase * math.pi))
    sky = lambda a, b: mix_hex(b, a, day)
    f.sky([(-20, sky('#e9b8a4', '#5d4450')), (2, sky('#f9e2d2', '#8a6670')), (20, sky('#f4cfc0', '#4a3644'))])
    with f.world() as p:
        for k in range(2):
            u = (phase / 2 + .25 + k * .5) % 1
            x, y = -11 + 22 * u, 2 + 8.2 * math.sin(math.pi * u)
            p.lamp(x, y, 5, '#fff6dc', .8 if k == 0 else .35)
            p.disc(x, y, 1.5, '#fff3cf' if k == 0 else '#e9dfe0', edge=INK, ew=.09)
            if k:
                p.disc(x + .6, y + .3, 1.2, sky('#f9e2d2', '#7a5a66'))
    fog(f, '#fdf0e6', .35 + .25 * day, .1, .7, seed=3)

    def frame(p, lit):
        c = (lambda c: c) if lit else (lambda c: mix_hex(mix_hex(c, '#3a2430', .55), c, day))
        p.box(-12, -18, 12, -3.4, c('#ecd9a8'), edge=INK, ew=.12)                # the finished wall
        for y in np.arange(-18, -3.4, .55):
            p.line([(-12, y), (12, y)], c('#b8965f'), .05)
        for x in (-7.6, 0, 7.6):
            window(p, x, -10.6, 3.0, 5.0, True, True)
        p.box(-12, -3.9, 12, -3.0, c('#d9986a'), edge=INK, ew=.1)
        for x in np.arange(-11, 12, 2.2):                                       # studs
            p.box(x - .22, -3.1, x + .22, 1.2, c('#e6b98a'), edge=INK, ew=.08)
        p.box(-12, 1.1, 12, 1.7, c('#d9986a'), edge=INK, ew=.1)
        for x, s in ((-5.5, 1), (5.5, 1)):                                      # rafters of two gables
            for u in np.linspace(-5.2, 5.2, 2):
                p.line([(x + u, 1.5), (x, 7.6)], INK, .62)
                p.line([(x + u, 1.5), (x, 7.6)], c('#e6b98a'), .44)
            p.line([(x, 1.5), (x, 7.6)], INK, .5)
            p.line([(x, 1.5), (x, 7.6)], c('#e6b98a'), .34)
            p.line([(x - 2.6, 4.5), (x + 2.6, 4.5)], INK, .5)
            p.line([(x - 2.6, 4.5), (x + 2.6, 4.5)], c('#d9986a'), .34)
        for x in (-10.4, -1.0, 8.9):                                            # ladders
            for s in (-.45, .45):
                p.line([(x + s, -14), (x + s + .5, 2.6)], INK, .2)
                p.line([(x + s, -14), (x + s + .5, 2.6)], c('#c97f56'), .12)
            for v in np.arange(-13.4, 2.4, .9):
                u = (v + 14) / 16.6 * .5
                p.line([(x - .45 + u, v), (x + .45 + u, v)], c('#c97f56'), .13)
        for n, (x, y, vest) in enumerate(((-7.3, 1.7, '#b8503c'), (-.4, 1.7, '#5f868c'), (4.0, 4.62, '#dba744'), (6.6, -3.0, '#b8503c'), (-5.2, -3.0, '#5f868c'))):
            carpenter(p, x, y, 3.5, t, n * 1.7, vest if lit else c(vest))
    with f.world() as p:
        frame(p, False)
    with beam(f, arch(0, -6.6, 9.2, 15.4), glow=.28, warm='#ffdf9c'):
        f.sky([(-20, '#f0c7b0'), (2, '#fff1dc'), (20, '#f9dcc8')])
        with f.world() as p:
            p.lamp(0, 4, 9, '#fffaf0', .8)
            frame(p, True)
            p.lamp(0, -1, 8, (1, .84, .46), .25)
    with f.world() as p:
        fanlight(p, 0, -6.6, 9.2, 15.4, .06)
    fog(f, '#f3d9cc', .4, .8, 1., seed=6)
    paper(f)
    n = max(1, int(38 * eo(since / max(1., share(f, 2, .8)))))
    if not f.clean:
        f.s.text(f'{n} YEARS', 540, 310, 190, INK, outline=.08)


def script(p, text, x, y, size, a=1., tone=(.17, .12, .20)):
    """Her hand, more or less."""
    p.c.save()
    p.c.translate(x, y)
    p.c.scale(1, -1)
    p.c.select_font_face('Patrick Hand')
    p.c.set_font_size(size)
    p.c.set_source_rgba(*tone, a)
    p.c.move_to(0, 0)
    p.c.show_text(text)
    p.c.restore()


def scene_letter(f, i):
    """Her own words."""
    t = f.t
    k = cl(f.since(3) / 3.2)
    f.view(0, mix(.2, -.1, k), mix(108, 114, k))
    with f.world() as p:
        p.box(-6, -10, 6, 10, p.shade(-5, 8, 5, -8, [(0, '#c0714a'), (1, '#6a3222')]))
        for x in np.arange(-6, 6, 1.5):
            p.line([(x, -10), (x, 10)], '#4a2014', .06)
        r = np.random.default_rng(3)
        for a, b, c in r.random((90, 3)):
            p.line([(-5.4 + 11 * a, -9 + 18 * b), (-5.4 + 11 * a + .03, -9 + 18 * b + .4 + c)], '#4a2014', .03, .5)
        with p.at(0, .3, -2.5):
            p.poly([(-3.9, -4.3), (4.2, -4.3), (4.2, 4.7), (-3.9, 4.7)], '#2a1010', .35)
            lay(p, [(-4.05, -4.1), (4.05, -4.1), (4.05, 4.9), (-4.05, 4.9)], [(0, '#fff7e6'), (1, '#ead6b4')], (-4, 5, 4, -4), .06)
            p.line([(-4.0, .42), (4.0, .42)], '#d9c29a', .05)
            p.line([(0, 4.8), (0, -4.0)], '#d9c29a', .03, .7)
            for n in range(4):
                p.line(curve([(-3.5 + .1 * m, 4.1 - n * .46 + .07 * math.sin(m * 1.9 + n)) for m in range(0, 60 - 9 * (n % 3))], 2, False), '#8a7a86', .04, .8)
            for n in range(3):
                p.line(curve([(-3.5 + .1 * m, -2.9 - n * .44 + .07 * math.sin(m * 1.7 + n)) for m in range(0, 66 - 12 * n)], 2, False), '#8a7a86', .04, .8)
    with f.world() as p:
        hx = 3.9 + .05 * math.sin(t * 2)                                        # tools, laid down
        with p.at(-2.9, -5.5, 24):
            p.line([(-2.0, 0), (1.6, 0)], INK, .36)
            p.line([(-2.0, 0), (1.6, 0)], '#d9a05c', .24)
            p.box(1.3, -.75, 2.0, .7, '#8f9aa2', edge=INK, ew=.08, r=.1)
        with p.at(hx - .6, -5.3, -14):
            for m in range(3):
                p.box(-2.4 + m * .1, -.28 - m * .34, 1.8 + m * .1, -m * .34, '#f0c65a', edge=INK, ew=.05)
                for u in np.arange(-2.2, 1.8, .3):
                    p.line([(u + m * .1, -m * .34), (u + m * .1, -.12 - m * .34)], INK, .025)
    with beam(f, [(x + .22 * (y + 2), y) for x, y in arch(-.1, -2.5, 7.6, 7.7)], glow=.75, warm='#fff0c4', rim=True):
        with f.world() as p:
            with p.at(0, .3, -2.5):
                p.poly([(-4.05, -4.1), (4.05, -4.1), (4.05, 4.9), (-4.05, 4.9)], '#fffaee', .35)
    with f.world() as p:
        with p.at(0, .3, -2.5):
            shown = f.since(3, .1) / max(.8, share(f, 3, .8))
            rows = (('...dismissed', 1.62, 1.18), ('all the workmen', .42, 1.18), ('to take such rest', -.72, .86), ('as I might', -1.66, .86))
            p.c.save()
            for n, (text, y, size) in enumerate(rows):
                u = cl(.5 * (n == 0) + shown * 3.2 - n * .55)
                if n < 2 and shown > .8:
                    p.line(curve([(-3.4, y - .2), (-.5, y - .28), (3.2 if n else 2.2, y - .16)], 6, False), RUST, .09, cl((shown - .8) * 5))
                if u > 0:
                    with p.clip([(-4, y - .6), (-4 + 8 * u, y - .6), (-4 + 8 * u, y + 1.1), (-4, y + 1.1)]):
                        script(p, text, -3.5, y, size)
            p.c.restore()
    paper(f)
    words(f, 3, 'SENT HOME', 290, 170, delay=share(f, 3, .55))


def scene_psychic(f, i):
    """The curtain opens on an empty chair."""
    t = f.t
    f.view(0, 0, 76 + 3 * cl(f.since(4) / 3))
    with f.world() as p:
        p.box(-8, -13, 8, 13, '#6a2a36')
        for k in range(18):                                                     # closed curtain
            x = -7.6 + k * .9
            s = .05 * math.sin(t * 1.2 + k)
            lay(p, curve([(x - .5, 13), (x - .42 + s, 4), (x - .55, -5.4), (x + .55, -5.5), (x + .45 + s, 4), (x + .5, 13)], 5), [(0, '#a84a52'), (.5, '#c4666a'), (1, '#7a2c3a')], (x - .5, 0, x + .5, 0), .06)
        p.box(-8, -5.9, 8, -5.1, BRASS, edge=INK, ew=.08)
        p.box(-8, -13, 8, -5.9, p.shade(0, -6, 0, -12, [(0, '#9a5236'), (1, '#4a2018')]))
        for k in range(-9, 10):
            p.line([(k * .9, -5.9), (k * 1.6, -13)], '#3a1810', .06, .8)
    w = mix(3.2, 8.4, f.k(4, .0, .8))
    with beam(f, arch(0, -5.0, w, 10.8 + .25 * w), glow=.2, warm='#ffdf9c'):
        with f.world() as p:
            wallpaper(p, -6, -6, 6, 9, '#8f5f6c', '#5f3a48', '#b98088', 1.3)
            p.lamp(0, .5, 6.5, (1, .80, .42), .55)
            p.box(-6, -7, 6, -4.4, '#7a3d28', edge=INK, ew=.08)
            # the chair, seen from the front, with nobody in it
            lay(p, curve([(-1.5, -2.6), (-1.6, 1.8), (-1.15, 3.1), (0, 3.6), (1.15, 3.1), (1.6, 1.8), (1.5, -2.6)], 7), [(0, '#a85f3c'), (1, '#5a2a1c')], (-1.5, 3, 1.5, -2), .12)
            lay(p, curve([(-1.08, -1.9), (-1.12, 1.6), (-.8, 2.5), (0, 2.8), (.8, 2.5), (1.12, 1.6), (1.08, -1.9)], 7), [(0, '#d9737a'), (1, '#8a2f3c')], (-1, 2.6, 1, -1.6), .08)
            for x, y in ((-.5, 1.6), (.5, 1.6), (0, .8), (-.5, 0), (.5, 0), (0, -.8)):
                p.disc(x, y, .1, '#6a1f2c', edge=INK, ew=.03)
            # round table with a cloth, a candle, an open book of names
            cloth = curve([(-3.5, -1.5), (-3.2, -3.2), (-3.7, -5.2), (3.7, -5.2), (3.2, -3.2), (3.5, -1.5)], 6, False)
            lay(p, cloth, [(0, '#f3dfc4'), (1, '#b88a76')], (0, -1.5, 0, -5), .1)
            for x in np.arange(-3, 3.1, .85):
                p.line(curve([(x, -1.9), (x * 1.04, -3.4), (x * 1.1, -5.1)], 5, False), '#a8745f', .05, .7)
            p.disc(0, -1.5, 3.5, '#f9ead2', edge=INK, ew=.1, squash=.24)
            for s in (-1, 1):
                page = curve([(0, -1.35), (s * .9, -1.12), (s * 1.9, -1.3), (s * 2.1, -1.92), (s * 1.0, -1.78), (0, -1.98)], 4)
                lay(p, page, [(0, '#fffdf4'), (1, '#dccaa6')], (0, -1.1, s * 2, -1.9), .06)
                for n in range(4):
                    if s > 0 and n == 2:
                        continue                                                # the line where a name should be
                    p.line([(s * .3, -1.38 - n * .12), (s * 1.7, -1.34 - n * .13)], '#6d5f6c', .035)
            p.poly(curve([(.24, -1.58), (1.0, -1.50), (1.76, -1.56), (1.78, -1.68), (1.0, -1.62), (.24, -1.70)], 4), None, edge=RUST, ew=.06)
            for x in (-2.7, 2.75):
                p.box(x - .17, -1.35, x + .17, .1, '#fffaf0', edge=INK, ew=.06)
                p.poly(curve([(x, .12), (x + .15, .42), (x + .02 * math.sin(t * 9), .88), (x - .15, .42)], 5), '#ffb03a', edge='#d9662a', ew=.04)
                p.lamp(x, .5, 2.2, (1, .84, .46), .5 + .08 * math.sin(t * 11 + x))
    with f.world() as p:
        if w > 7:
            fanlight(p, 0, -5.0, w, 10.8 + .25 * w, .045)
    paper(f)
    words(f, 4, 'NO RECORD', 290, 170, delay=share(f, 4, .62))


def scene_steps(f, i):
    """Very near: her boots, her cane, and steps as low as a hand is wide."""
    t = f.t
    go = f.since(5) * .62
    rise, run = 10 / 44, .98
    n0 = go                                                                    # she climbs; the view climbs with her
    f.view(n0 * run + .05, n0 * rise + .62, 268)
    with f.world() as p:
        a, b = f.cx, f.cy
        wallpaper(p, a - 3, b - 5, a + 3, b + 5, '#f3cdbd', '#dd9a8a', '#b9605e', .62)

    def flight(p, lit):
        first = int(math.floor(n0)) - 4
        for k in range(first, first + 11):
            x, y = k * run, k * rise
            lay(p, [(x, y - 9), (x + run + .02, y - 9), (x + run + .02, y), (x, y)], [(0, '#c97f56' if lit else '#a8654a'), (.25, WOOD2), (1, '#4a2014')], (0, y, 0, y - 4.5), .02)
            p.box(x - .05, y - .07, x + run, y, WOOD3, edge=INK, ew=.018)
            p.box(x - .04, y, x + run, y + .035, CARPET if lit else '#96414a', edge=INK, ew=.012)
            p.box(x - .005, y - rise + .03, x + .03, y - .07, CARPET2)
    with f.world() as p:
        flight(p, False)
        k = int(round(n0)) + 1                                                  # an ordinary step beside it, dashed
        x, y = (k + 1) * run, k * rise
    with beam(f, arch(f.cx, f.cy - 1.72, 3.1, 4.3), glow=.2, warm='#ffe7b0'):
        with f.world() as p:
            wallpaper(p, f.cx - 2, f.cy - 2, f.cx + 2, f.cy + 3, '#fde6d6', '#f0b8a4', '#c9766e', .62)
            flight(p, True)
    with f.world() as p:
        fanlight(p, f.cx, f.cy - 1.72, 3.1, 4.3, .014)
        phase = n0 % 1
        base = math.floor(n0)
        def boot(step, lift):
            bx, by = (step + .44) * run, step * rise + .036 + lift
            p.poly(curve([(bx - .20, by + .62), (bx + .06, by + .62), (bx + .08, by + .26), (bx + .34, by + .16), (bx + .38, by), (bx - .22, by), (bx - .23, by + .2)], 6), p.shade(bx - .2, 0, bx + .3, 0, [(0, '#5a4652'), (1, BLACK2)]), edge=INK, ew=.03)
            p.box(bx - .23, by, bx - .06, by + .07, '#2a1c20', edge=INK, ew=.012)
            for m in range(4):
                p.disc(bx + .03, by + .25 + .1 * m, .022, BRASS, edge=INK, ew=.008)
        move = ss(phase)
        boot(base - .5 + 0 * move, 0)
        boot(base - .5 + 1.0 * move + .0, .14 * math.sin(math.pi * phase))
        cx_, cy_ = (base + 1 + move * 1.0) * run + .12, (base + 1) * rise + .03
        top = (n0 * run + .62, n0 * rise + 2.9)
        foot = (cx_, max(cy_, (math.floor(cx_ / run)) * rise + .036) + .10 * math.sin(math.pi * phase))
        p.line([foot, top], INK, .12)
        p.line([foot, top], '#9a6238', .08)
        p.box(foot[0] - .06, foot[1], foot[0] + .06, foot[1] + .13, BRASS, edge=INK, ew=.018)
        sx = n0 * run - .06                                                    # the hem of the black dress
        sy = n0 * rise + .44
        hem = curve([(sx - .84, sy + 9), (sx - 1.0, sy + 1.2), (sx - .98 + .03 * math.sin(t * 5), sy + .05), (sx - .5, sy - .05), (sx, sy + .03), (sx + .5, sy - .02), (sx + .78 + .03 * math.sin(t * 5), sy + .1), (sx + .62, sy + 1.2), (sx + .5, sy + 9)], 7)
        lay(p, hem, [(0, '#574a55'), (.5, BLACK), (1, BLACK2)], (sx - .9, 0, sx + .8, 0), .035)
        for u in (-.6, -.25, .1, .42):
            p.line(curve([(sx + u * .6, sy + 3.2), (sx + u * .9, sy + 1.4), (sx + u * 1.1, sy + .08)], 6, False), BLACK2, .035, .9)
        for v in (.2, .34):
            p.line(curve([(sx - .97, sy + v), (sx, sy + v - .05), (sx + .74, sy + v)], 6, False), '#7a6a78', .022, .9)
    paper(f)
    if not f.clean:
        f.s.text('44', 850, 340, 280, INK, outline=.07)


@functools.lru_cache(None)
def outside():
    """A stretch of the outer wall, two floors high, 24 by 44 ft."""
    def paint(p):
        p.box(-12, -22, 12, 22, CREAM)
        for y in np.arange(-22, -4, .62):
            p.box(-12, y, 12, y + .62, p.shade(0, y + .62, 0, y, [(0, '#f6e6c0'), (1, '#d9bd8a')]), edge='#a8865a', ew=.035)
        shingles(p, [(-12, -4), (12, -4), (12, 22), (-12, 22)], -12, -4, 12, 22, '#e0a890', 1.0)
        p.box(-12, -4.7, 12, -3.7, TRIM, edge=INK, ew=.08)
        for x in np.arange(-12, 12, .9):
            p.box(x + .2, -5.3, x + .6, -4.7, CREAM, edge=INK, ew=.05)
        for x in (-8.8, 8.8):
            window(p, x, -1.2, 2.4, 5.0, False, True)
            window(p, x, -13.6, 2.6, 5.4, False, True)
        window(p, 0, -13.6, 3.0, 5.4, True, True)
        p.box(-12, 9.6, 12, 10.5, TRIM, edge=INK, ew=.08)
    return Art(-12, -22, 12, 22, 44, paint, grain=.04)


DOOR = (0, -3.0, 5.4, 9.0)


def doorway(p, t, man=True, slip=0.):
    """The open door in the wall and the corridor behind it."""
    x, y, w, h = DOOR
    wallpaper(p, -5, -4, 5, 8, '#bcd2d0', '#8fb0b2', '#5f868c', 1.0)
    p.poly([(-5, -3.0), (5, -3.0), (3, -1.2), (-3, -1.2)], CARPET, edge=INK, ew=.06)
    p.box(-1.7, -1.2, 1.3, 4.0, WOOD2, edge=INK, ew=.07)
    for a, b in ((-.6, 1.2), (1.6, 3.4)):
        p.box(-1.3, a, .9, b, '#9a5236', edge='#4a2014', ew=.05)
    wall_lamp(p, 1.6, 2.0, t)
    p.lamp(0, 1, 5, (1, .86, .55), .35)


def leaves(p):
    """The two wings of the door, folded back against the wall."""
    x, y, w, h = DOOR
    for s in (-1, 1):
        q = [(x + s * w / 2, y), (x + s * (w / 2 + 1.5), y - .35), (x + s * (w / 2 + 1.5), y + h - w / 2 + .5), (x + s * w / 2, y + h - w / 2)]
        lay(p, q, [(0, '#c0714a'), (1, WOOD2)], (x, 5, x + s * 4, -3), .08)
        for a, b in ((.4, 2.4), (2.9, 5.2)):
            p.poly([(x + s * (w / 2 + .3), y + a), (x + s * (w / 2 + 1.2), y + a - .2), (x + s * (w / 2 + 1.2), y + b + .1), (x + s * (w / 2 + .3), y + b)], '#8f4a30', edge='#4a2014', ew=.05)


def scene_nothing(f, i):
    """Second floor. No balcony, no stairs."""
    t = f.t
    k = cl(f.since(6) / 2.2)
    f.view(0, mix(.9, -1.0, k), 75)
    f.art(outside())
    with beam(f, arch(*DOOR), glow=.3, warm='#ffdf9c'):
        with f.world() as p:
            doorway(p, t)
    with f.world() as p:
        leaves(p)
        fanlight(p, *DOOR, .05)
        p.box(-3.0, -3.35, 3.0, -3.0, WOOD3, edge=INK, ew=.07)
        for x in (-2.0, -.7, .7, 2.0):                                          # the stumps of something
            p.box(x - .16, -4.3, x + .16, -3.9, '#7a3d28', edge=INK, ew=.05)
        lean = 7 * math.sin(f.since(6) * 2.1) * (f.since(6) > .1)
        with p.at(-.3, -3.0, -lean):
            gent(p, 0, 0, 5.0, 0, 0)
        u = f.since(6, .95)                                                     # his hat shows how far it is
        if u > 0:
            with p.at(1.9 + .7 * math.sin(u * 4), 1.6 - 5.2 * u * u, 40 * math.sin(u * 5)):
                p.poly(curve([(-.4, .1), (-.38, .52), (0, .66), (.38, .52), (.4, .1)], 6), '#b8503c', edge=INK, ew=.07)
                p.poly(curve([(-.66, .08), (0, -.02), (.66, .08), (.58, .2), (0, .16), (-.58, .2)], 5), '#b8503c', edge=INK, ew=.06)
    fog(f, '#fdf0e6', .75, .74, 1., seed=6)
    paper(f)
    words(f, 6, 'WATCH YOUR STEP', 290, 150, delay=.35)


def balcony(p):
    lay(p, [(-3.6, -3.9), (3.6, -3.9), (3.6, -3.2), (-3.6, -3.2)], [(0, '#f6e6c0'), (1, '#c2a070')], (0, -3.2, 0, -3.9), .09)
    for x in (-2.6, 2.6):
        p.poly(curve([(x - .3, -3.9), (x + .3, -3.9), (x + .2, -5.6), (x - .2, -5.6)], 4), TRIM, edge=INK, ew=.07)
    for x in np.arange(-3.4, 3.5, .52):
        p.line([(x, -3.2), (x, -.6)], INK, .22)
        p.line([(x, -3.2), (x, -.6)], CREAM, .13)
        p.disc(x, -1.9, .15, CREAM, edge=INK, ew=.05)
    for x in (-3.5, 0, 3.5):
        p.box(x - .24, -3.2, x + .24, -.2, TRIM, edge=INK, ew=.07)
        p.disc(x, .02, .26, BRASS, edge=INK, ew=.06)
    p.box(-3.7, -.75, 3.7, -.42, TRIM, edge=INK, ew=.07)


def scene_quake(f, i):
    """April 18, 1906."""
    t = f.t
    u = f.since(7)
    hit = f.since(7, .35)
    f.view(0, -1.4, 66)
    if hit > 0:
        f.shake(13 * math.exp(-hit * 1.1))
    f.art(outside())
    with beam(f, arch(*DOOR), glow=.3, warm='#ffdf9c'):
        with f.world() as p:
            doorway(p, t)
    drop = max(0, f.since(7, .75))
    with f.world() as p:
        leaves(p)
        fanlight(p, *DOOR, .05)
        p.box(-3.0, -3.35, 3.0, -3.0, WOOD3, edge=INK, ew=.07)
        if hit > 0:                                                            # cracks run over the wall
            g = cl(hit / .5)
            for q in ([(-3.4, -3.4), (-4.6, -1.6), (-4.2, .4), (-5.8, 2.6), (-5.4, 5.0)], [(3.5, -3.2), (4.5, -5.0), (4.0, -7.4), (5.4, -9.6)], [(3.4, 4.6), (4.8, 6.0), (4.6, 7.8), (6.0, 9.4)]):
                n = 1 + g * (len(q) - 1)
                w = q[:int(n) + 1]
                p.line(w, INK, .17)
                p.line([(x + .06, y + .04) for x, y in w], '#fff2dc', .05, .8)
        with p.at(0, -9 * drop * drop, -16 * cl(drop * 1.1)):
            if drop < 1.6:
                balcony(p)
    if drop > 0:
        f.puffs(0, -4.4, 12, 3, 8, 1.5, '#f3dcc8', .55 * math.exp(-drop * .5), .5, seed=3, t=drop)
        f.puffs(0, -13.5, 18, 6, 16, 2.4, '#ecccb6', .8 * cl((drop - .5) * 3), .35, seed=4, t=drop)
        f.burst(0, -3.6, f.q[7][0] + .75, 24, 9, '#f6e6c0', .22, 1.4, 5, 22)
    fog(f, '#fdf0e6', .6, .76, 1., seed=6)
    paper(f)
    words(f, 7, '1906', 290, 230, delay=.0)


def scene_up(f, i):
    """Looking up the flight, as it was."""
    t = f.t
    k = cl(f.since(8) / 4)
    f.view(0, 0, 100 + 6 * k)
    fy = lambda s: 3.6 - 9.6 * s                                                # where a step lies on the picture: 0 far, 1 near
    fw = lambda s: 2.0 + 3.6 * s
    with f.world() as p:
        wallpaper(p, -6, -11, 6, 11, '#f6d5c6', '#dd9a8a', '#c9766e', 1.1)
        p.box(-6, 8.0, 6, 11, '#f6e9d6', edge=INK, ew=.06)
        p.box(-6, -11, 6, -5.7, p.shade(0, -6, 0, -11, [(0, '#c98a5e'), (1, '#7e4630')]), edge=INK, ew=.06)       # the floor at the foot
        for n in range(-9, 10):
            p.line([(n * .8, -5.7), (n * 1.25, -11)], '#5a2c1c', .05, .8)
        for s in (-1, 1):                                                      # panelled side walls run up with the steps
            p.poly([(s * 6, -11), (s * fw(1), fy(1)), (s * fw(0), fy(0)), (s * 2.6, fy(0) + 1.5), (s * 6, -2.6)], p.shade(0, 4, 0, -8, [(0, '#c97f56'), (1, '#7a3d28')]), edge=INK, ew=.07)
            p.line([(s * 6, -2.6), (s * 2.6, fy(0) + 1.5)], WOOD3, .2)
            for n in range(6):
                u = n / 6
                x0, x1 = mix(2.6, 6, u + .03), mix(2.6, 6, u + .13)
                p.line([(s * x0, mix(fy(0) + 1.1, -3.4, u)), (s * x0, mix(fy(0) + .1, -7.2, u))], '#4a2014', .06)
    x, y, w, h = 0, 2.1, 5.0, 5.9
    sun = f.k(8, .2, .9)
    with beam(f, arch(x, y, w, h), glow=.3 + .4 * sun, warm='#fff0c4'):
        with f.world() as p:
            p.box(-4, 1, 4, 9, p.shade(0, 8, 0, 2, [(0, '#bcd2d0'), (1, '#e9efe2')]))
            window(p, 0, 4.6, 1.7, 2.7, True, True)
            p.lamp(0, 5.8, 3.4, '#fff3cf', .9)
            p.box(-4, 1, 4, 4.0, '#c97f56', edge=INK, ew=.05)
            for s in (-1, 1):
                p.box(s * 1.9 - .5, 3.9, s * 1.9 + .5, 6.3, WOOD2, edge=INK, ew=.06)
                p.box(s * 1.9 - .3, 4.2, s * 1.9 + .3, 6.0, '#9a5236', edge='#4a2014', ew=.04)
            p.poly([(-1.2, 1), (1.2, 1), (.7, 4.0), (-.7, 4.0)], CARPET, edge=INK, ew=.05)
    with f.world() as p:
        fanlight(p, x, y, w, h, .035)
        rows = [1 - (1 - k_ / 13) ** 1.0 for k_ in range(14)]
        rows = [(k_ / 13) ** 1.45 for k_ in range(14)]
        for n, (a, b) in enumerate(zip(rows, rows[1:])):                       # far steps first
            ya, yb = fy(a), fy(b)
            wa, wb = fw(a), fw(b)
            m = mix(ya, yb, .45)
            p.poly([(-wa, ya), (wa, ya), (wb, m), (-wb, m)], p.shade(0, ya, 0, m, [(0, '#e6b98a'), (1, '#d9986a')]), edge=INK, ew=.05)
            p.poly([(-wb, m), (wb, m), (wb, yb), (-wb, yb)], p.shade(0, m, 0, yb, [(0, '#a85f3c'), (1, '#6a3222')]), edge=INK, ew=.05)
            p.poly([(-wa * .6, ya), (wa * .6, ya), (wb * .6, m), (-wb * .6, m)], '#cf5058', edge=INK, ew=.035)
            p.poly([(-wb * .6, m), (wb * .6, m), (wb * .6, yb), (-wb * .6, yb)], CARPET2, edge=INK, ew=.035)
            p.line([(-wb * .6, yb + .05), (wb * .6, yb + .05)], BRASS, .06)
        p.poly([(-1.6, 2.9), (1.6, 2.9), (4.6, -6), (-4.6, -6)], '#fff3cf', .24 * sun)
        step = f.since(8) * 1.6                                                 # she goes up
        s = mix(.66, .12, cl(f.since(8, .1) / max(1, share(f, 8, 1))))
        lady(p, .25 + .08 * math.sin(step * 3), fy(s) + .06 * abs(math.sin(step * 3)), mix(2.3, 6.2, s), .15 * math.sin(step * 3))
    paper(f)
    words(f, 8, 'IT WENT UP', 250, 160, delay=.3)


def scene_cover(f, i):
    """Board by board, a corridor closes the way."""
    t = f.t
    green = f.k(9, share(f, 9, .62), .5)
    n = 9
    f.view(3.4, H1 + .4, 104)
    f.sky([(0, '#e7ab9a'), (H1, '#f3d3c6'), (20, DAWN)])
    f.art(hall())
    with f.world() as p:
        p.box(-4, H1, 10, H1 + 9, p.shade(0, H1 + 8, 0, H1, [(0, '#f9e6da'), (1, '#f0c7b6')]))
        for k in range(8):
            p.line([(-3 + k * 1.9, H1 + 1.3), (-3 + k * 1.9, H1 + 12)], '#dba999', .1, .6)
    with beam(f, arch(3.4, H1 - 4.0, 8.6, 11.6), glow=.2, warm='#ffe7b0'):
        with f.world() as p:
            wallpaper(p, -4, H1, 10, H1 + 12, '#bcd2d0', '#8fb0b2', '#5f868c', 1.15)
            panels(p, -4, 10, H1 + 1.3, H1 + 3.9, 8, '#b8734c')
            p.box(-4, H1 + 3.8, 10, H1 + 4.1, WOOD3, edge=INK, ew=.05)
        f.art(hall())
        with f.world() as p:                                                   # the steps that went on
            for k in range(STEPS, STEPS + 3):
                x = X0 + k * RUN
                y = mix((k + 1) * RISE, H1 - .2, f.k(9, .25 + .17 * (k - STEPS + 4), .25))
                if y < H1 + .1:
                    continue
                p.box(x - .06, H1 - .2, x + RUN, y, '#c0714a', edge=INK, ew=.05)
                p.box(x - .06, y - .02, x + RUN, y + .11, CARPET, edge=INK, ew=.035)
            tone = lambda c, k=1.: mix_hex(c, CLUE, green * k)
            for m in range(n):
                u = cl((f.since(9, .25) - .17 * m) / .22)
                if u <= 0:
                    continue
                x, y = -1.1 + m * 1.12, H1 + 7 * (1 - u * u)
                p.box(x + .33, y + .05, x + .79, y + .92, tone('#d9986a', .9), edge=INK, ew=.05)
                p.disc(x + .56, y + .48, .11, None, edge='#8a4a30', ew=.03)
                p.box(x, y + .92, x + 1.1, y + 1.14, tone('#c97f56'), edge=INK, ew=.05)
            roll = f.k(9, .25 + .17 * n, .6)
            if roll > 0:
                p.box(-1.1, H1 + 1.14, mix(-1.1, 9.0, roll), H1 + 1.34, tone(CARPET), edge=INK, ew=.045)
                if roll < 1:
                    p.disc(mix(-1.1, 9.0, roll), H1 + 1.6, .45, CARPET2, edge=INK, ew=.06)
    if green:
        clue(f, 3.4, H1 + .8, 2.6, green)
    with f.world() as p:
        fanlight(p, 3.4, H1 - 4.0, 8.6, 11.6, .04)
    paper(f)
    words(f, 9, 'A HALLWAY', 250, 170, delay=.3)


def draw(f):
    i = f.i
    if i == 0:
        f.view(.2, 5.7, 62 + 1.5 * cl(f.since(0) / 3))
        stairwell(f, hat=.9 * abs(math.sin(f.t * 2.2 + .6)) ** 3)
        paper(f)
        words(f, 0, 'NO WAY UP', 280, 170, delay=-.4)
    elif i == 10:
        k = f.k(10, share(f, 10, .42), .8)
        f.view(mix(-1.3, .2, k), mix(8.4, 5.7, k), mix(124, 62, k))
        stairwell(f, green=1 - .5 * ss((f.t - f.scene.total + .45) / .4), sarah=mix(5.0, 1.6, cl(f.since(10) / max(1., share(f, 10, 1)))), hat=abs(math.sin(f.t * 4.2)) ** 2)
        paper(f)
    else:
        {1: scene_legend, 2: scene_never, 3: scene_letter, 4: scene_psychic, 5: scene_steps, 6: scene_nothing, 7: scene_quake, 8: scene_up, 9: scene_cover}[i](f, i)


def cover(f):
    f.view(1.2, 6.6, 76, 1010)
    stairwell(f, green=.4)
    paper(f)
    f.s.text('NO WAY UP', 540, 320, 180, INK, outline=.08, fit=960)


def sound(m):
    m.score('clock', energy=.7, quiet=[(m.at(7) + 1.2, m.at(8))])
    for k in range(3):                                                          # the clue, heard first: a hat against a hollow floor
        m.fx(m.knock(118), .06 + .72 * k, .8, .2)
    for k in range(8):
        m.fx(m.groan(.7, 210 + 14 * (k % 3), 160), 1.1 + 3.7 * k, .12, (k % 3 - 1) * .5)     # old wood
    m.fx(m.rush(3.4, 120, 700), m.at(1) - .1, .5)
    m.fx(m.bell(2.4, 392), m.at(1) + .1, .4)
    span = m.q[2][1] - m.q[2][0]
    for k in range(int(span / .15)):
        m.fx(m.knock(230 + 60 * (k % 3)), m.at(2) + .15 * k, .42, (k % 5 - 2) * .35)
    for k in range(11):
        m.fx(m.tick(3200 + 300 * (k % 3)), m.at(3) + .15 + .12 * k, .22, -.2)
    m.fx(m.clank(300), m.at(3) + .6 * (m.q[3][1] - m.q[3][0]), .4)
    m.fx(m.whoosh(.9, 200, 1700), m.at(4) - .05, .5)
    m.fx(m.boom(1.6, 48), m.at(4) + .6 * (m.q[4][1] - m.q[4][0]), .5)
    for k in range(5):
        m.fx(m.knock(160), m.at(5) + .35 + .8 * k, .5)
        m.fx(m.tick(900), m.at(5) + .6 + .8 * k, .4, .3)
    m.fx(m.groan(.9, 330, 240), m.at(6) + .05, .4)
    m.fx(m.whoosh(1.0, 300, 2400, up=False), m.at(6) + .95, .5)
    m.fx(m.rumble(2.8, 80), m.at(7) + .15, 1.4)
    m.fx(m.crack(), m.at(7) + .7, .7)
    m.fx(m.explosion(2.2), m.at(7) + 1.5, .4)
    m.fx(m.bell(2.0, 784), m.at(8) + .2, .3)
    for k in range(5):
        m.fx(m.knock(150 - 6 * k), m.at(8) + .4 + .45 * k, .35)
    for k in range(9):
        m.fx(m.knock(118 + 9 * (k % 4)), m.at(9) + .44 + .17 * k, .75, (k - 4) * .1)
    m.fx(m.whoosh(.6, 200, 1500), m.at(9) + 1.8, .35)
    for k in range(3):
        m.fx(m.knock(118), m.at(10) + .3 + .75 * k, .6, .2)
