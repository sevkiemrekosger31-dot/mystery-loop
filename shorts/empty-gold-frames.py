"""The museum that keeps its empty frames on the wall. Units are feet: the floor is y = 0.

Boston, the night of March 18, 1990. The light has the shape of a picture frame, and whatever it hangs on is opened.
No stolen painting is drawn here, only the places where they were. The rooms are simplified.
"""
import functools
import math

import numpy as np

from studio.beam import beam, clue, fog, ink, merged, paper, tube
from studio.cut import CHALK, CLUE, INK, Art, cl, eo, mix, ss
from studio.mind import curve, mix_hex

ID = 'empty-gold-frames'
TOPIC = 'The Gardner Museum theft'
KIND = 'theft'
OBJECT = 'an empty picture frame on a museum wall'
STATE = 'open'
STORY = 'room by room'
TITLE = 'The Gardner Museum Hangs Empty Frames on Purpose'
ABOUT = ('On March 18, 1990, two men dressed as police officers took 13 works from the Isabella Stewart Gardner Museum in Boston in 81 minutes. The art is valued at about half a billion dollars, '
         'the case is unsolved, and nothing has come back. The empty frames hang as placeholders. Motion sensors followed the thieves upstairs, but recorded nobody in the Blue Room that night '
         'after they came in, although a Manet is missing there; its frame was left at the security office. What that means is disputed and not proved. The rooms are simplified.')
TAGS = ['Gardner Museum', 'Art Heist', 'Boston', 'History Mystery', 'Rembrandt']
SOURCES = [
    ("The museum's own walk through the theft: 81 minutes, the Dutch Room at 1:48, two paintings cut from their frames, loose screws of the flag and the missing eagle, the printout taken along and printed again, "
     'the Blue Room sensors silent and found to be working, like two different crimes', 'https://www.gardnermuseum.org/sites/default/files/uploads/files/TheftAudioWalkTranscript_FINAL_20200301.pdf'),
    ('Empty frames remain hanging as placeholders; 13 works in 81 minutes; $10 million reward', 'https://www.gardnermuseum.org/node/19521'),
    ('The Manet was the only object taken from the first floor, its frame was left on the chair of the security director; the frames do not hang because of the will',
     'https://artsandculture.google.com/story/thirteen-works-explore-the-gardner-s-stolen-art-isabella-stewart-gardner-museum/QAUxZKoNat4oLA?hl=en'),
    ('Dutch Room 1:48 a.m., Short Gallery 1:51 a.m., no motion in the Blue Room, equipment tested, nothing recovered', 'https://en.wikipedia.org/wiki/Isabella_Stewart_Gardner_Museum_theft'),
    ('Valued at more than $500 million, the gilded frames still hang', 'https://www.pbs.org/newshour/arts/what-to-know-about-the-worlds-largest-art-heist-from-a-boston-museum'),
]
TYPE = dict(edge='#101b17')
CAPTION = dict(colour='#F4F0E2', strong='#F6B84B', edge='#101b17')
LINES = [
    ('Empty frames hang|in this museum. On *purpose.*', None, .20),
    ('Two thieves took *half a billion*|dollars in art in 81 minutes.', 'Two thieves took half a billion dollars in art in eighty-one minutes.', .22),
    ('Upstairs, they cut two *Rembrandts*|out of their frames.', None, .22),
    ("Napoleon's flag wouldn't unscrew,|so they took the *eagle* on top.", None, .24),
    ('Motion sensors printed every step.|So they *stole* the printout.', None, .22),
    ('The museum just hit|*print* again.', None, .24),
    ('And one room|came out *blank.*', None, .22),
    ('The *Blue Room.*|Its Manet is gone.', None, .22),
    ('But the sensor worked.|And it saw *nobody.*', None, .34),
    ("The security chief says it's like|*two different crimes.*", None, .22),
    ('Nothing ever came back.|So the frames *wait.*', None, .10),
]

NIGHT, DUSK, HAZE = '#1a2823', '#2f463c', '#9db3a4'
GOLD1, GOLD2, GOLD3 = '#f4d488', '#d39b3c', '#805418'
SILK, SILK2 = '#3f5f4e', '#22382f'
TILE, TILE2 = '#a65a3c', '#5f2e22'
BLUE, BLUE2 = '#7f9fc0', '#48658a'
LIT = '#fff0c8'


def lay(p, pts, stops, box, ew=.05, colour=INK):
    p.poly(pts, p.shade(*box, stops))
    if ew:
        ink(p, pts, ew, colour=colour)


def words(f, i, text, y=290, size=150, **k):
    f.big(i, text, y, size, CHALK, **k)


def share(f, i, k):
    return k * (f.q[i][1] - f.q[i][0])


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# --- gold frames -------------------------------------------------------------------------
def gold(p, x0, y0, x1, y1, w, s=1., dim=0.):
    """A carved frame around the opening x0..y1, w wide. s: the size of the carving. dim: how little light falls on it."""
    g = lambda c: mix_hex(c, NIGHT, dim)
    sides = (([(x0 - w, y1 + w), (x1 + w, y1 + w), (x1, y1), (x0, y1)], (0, y1 + w, 0, y1)), ([(x0 - w, y0 - w), (x1 + w, y0 - w), (x1, y0), (x0, y0)], (0, y0, 0, y0 - w)),
             ([(x0 - w, y0 - w), (x0 - w, y1 + w), (x0, y1), (x0, y0)], (x0 - w, 0, x0, 0)), ([(x1 + w, y0 - w), (x1 + w, y1 + w), (x1, y1), (x1, y0)], (x1, 0, x1 + w, 0)))
    for pts, box in sides:
        p.poly(pts, p.shade(*box, [(0, g(GOLD1)), (.25, g(GOLD2)), (.5, g(GOLD3)), (.62, g(GOLD1)), (.85, g(GOLD2)), (1, g(GOLD3))]), edge=INK, ew=.05 * s)
    for k, c in ((.12, GOLD3), (.44, INK), (.9, GOLD3)):
        d = w * (1 - k)
        p.poly(rect(x0 - d, y0 - d, x1 + d, y1 + d), None, edge=g(c), ew=.04 * s)
    m = w * .72                                                                # beads and leaves
    for a, b, v, turn in ((x0 - w * .3, x1 + w * .3, y1 + m, 0), (x0 - w * .3, x1 + w * .3, y0 - m, 180)):
        n = max(3, int((b - a) / (.42 * s)))
        for k in range(n + 1):
            x = mix(a, b, k / n)
            p.poly(curve([(x - .15 * s, v - .07 * s), (x, v + .13 * s * (1 if turn == 0 else -1)), (x + .15 * s, v - .07 * s), (x, v - .11 * s)], 4), g(GOLD1), edge=g(GOLD3), ew=.03 * s)
    for a, b, u in ((y0 - w * .3, y1 + w * .3, x0 - m), (y0 - w * .3, y1 + w * .3, x1 + m)):
        n = max(3, int((b - a) / (.42 * s)))
        for k in range(n + 1):
            y = mix(a, b, k / n)
            p.poly(curve([(u, y - .15 * s), (u + .12 * s, y), (u, y + .15 * s), (u - .12 * s, y)], 4), g(GOLD1), edge=g(GOLD3), ew=.03 * s)
    for sx, x in ((-1, x0 - w * .5), (1, x1 + w * .5)):                         # corners
        for sy, y in ((-1, y0 - w * .5), (1, y1 + w * .5)):
            q = [(x + w * .78 * (1 if k % 2 else .62) * math.cos(k * math.pi / 6), y + w * .78 * (1 if k % 2 else .62) * math.sin(k * math.pi / 6)) for k in range(12)]
            lay(p, curve(q, 4), [(0, g(GOLD1)), (1, g(GOLD3))], (x - w * .6, y + w * .6, x + w * .6, y - w * .6), .05 * s)
            p.disc(x, y, w * .26, g(GOLD1), edge=g(GOLD3), ew=.04 * s)


def silk(p, x0, y0, x1, y1, light, dark, tone, s=1.5):
    """Damask on the wall."""
    p.box(x0, y0, x1, y1, p.shade(0, y1, 0, y0, [(0, light), (1, dark)]))
    k = 0
    for y in np.arange(y0 - s, y1 + s, s * .72):
        k += 1
        for x in np.arange(x0 - s, x1 + s, s):
            u = x + (s / 2 if k % 2 else 0)
            if not (x0 - .1 < u < x1 + .1 and y0 - .2 < y < y1 + .2):
                continue
            p.poly(curve([(u, y + .46 * s), (u + .17 * s, y + .16 * s), (u + .30 * s, y + .04 * s), (u + .12 * s, y - .10 * s), (u, y - .36 * s), (u - .12 * s, y - .10 * s), (u - .30 * s, y + .04 * s), (u - .17 * s, y + .16 * s)], 5), tone, .5)
            p.poly(curve([(u, y + .26 * s), (u + .07 * s, y + .06 * s), (u, y - .14 * s), (u - .07 * s, y + .06 * s)], 5), light, .7)


def tiles(p, x0, x1, y1, y0, light=TILE, dark=TILE2, n=13):
    """The old red tiles, running away from us."""
    p.box(x0, y0, x1, y1, p.shade(0, y1, 0, y0, [(0, dark), (1, light)]))
    rows = [y1 - (y1 - y0) * (k / 9) ** 1.5 for k in range(10)]
    for a, b in zip(rows, rows[1:]):
        p.line([(x0, a), (x1, a)], '#2a1410', .05, .9)
        p.line([(x0, a - .04), (x1, a - .04)], '#e0a184', .02, .35)
    mid = (x0 + x1) / 2
    for k in range(-n, n + 1):
        p.line([(mid + k * .85, y1), (mid + k * 2.3, y0)], '#2a1410', .05, .9)


def sensor(p, x, y, s, t, green=0., blink=True, thin=1.):
    """A motion sensor of 1990: a small white box in the corner of the room. The clue."""
    tone = lambda c: mix_hex(c, CLUE, green)
    with p.at(x, y, 0, s):
        p.box(-.14, .5, .14, .8, tone('#b9b8a8'), edge=INK, ew=.05 * thin)
        lay(p, [(-.42, -.55), (.42, -.55), (.5, .55), (-.5, .55)], [(0, tone('#fbf6e6')), (1, tone('#b8b5a2'))], (0, .55, 0, -.55), .07 * thin)
        p.poly(curve([(-.3, -.36), (.3, -.36), (.32, .12), (0, .22), (-.32, .12)], 5), '#2a3532', edge=INK, ew=.05 * thin)
        for k in range(4):
            p.line([(-.24 + k * .16, -.32), (-.24 + k * .16, .12)], '#6f7f7a', .025)
        on = (t * 1.5) % 1 < .5 or not blink
        p.disc(0, .36, .075, tone('#ff5a3a') if on else '#5a2a22', edge=INK, ew=.025 * thin)
        if on and green < .5:
            p.lamp(0, .36, .6, '#ff5a3a', .55)


def visitor(p, x, y, h, coat='#6f5f7a', skirt=False):
    """From behind, hands folded, looking up."""
    with p.at(x, y, 0, h / 5.6):
        for s in (-.24, .24):
            lay(p, [(s - .19, 0), (s + .19, 0), (s + .2, 2.5), (s - .2, 2.5)], [(0, '#39424a'), (1, '#1f262b')], (s - .2, 0, s + .2, 0), .06)
            p.poly(curve([(s - .24, 0), (s + .24, 0), (s + .2, .22), (s - .2, .22)], 4), '#1a1a1c', edge=INK, ew=.05)
        q = curve([(-.36, 4.5), (-.82, 4.2), (-.9, 3.0), (-.86, 1.5), (.86, 1.5), (.9, 3.0), (.82, 4.2), (.36, 4.5)], 6)
        lay(p, q, [(0, mix_hex(coat, '#fff0d0', .3)), (1, mix_hex(coat, '#14181c', .45))], (0, 4.5, 0, 1.5), .08)
        p.line([(0, 2.6), (0, 1.55)], '#2a2630', .05)
        for s in (-1, 1):
            q = merged(tube(curve([(s * .7, 4.1), (s * 1.06, 3.3), (s * .22, 2.72)], 6, False), [.44, .38, .26]), 40)
            lay(p, q, [(0, mix_hex(coat, '#fff0d0', .22)), (1, mix_hex(coat, '#14181c', .4))], (0, 4.2, 0, 2.6), .07)
        p.disc(0, 2.72, .2, '#d9a582', edge=INK, ew=.05)
        p.poly(curve([(-.5, 4.36), (-.2, 4.72), (.2, 4.72), (.5, 4.36), (0, 4.24)], 5), '#c9785a', edge=INK, ew=.06)        # scarf
        p.disc(0, 5.06, .4, '#5a3f2c', edge=INK, ew=.07, squash=1.14)
        for u in (-.2, 0, .2):
            p.line(curve([(u, 5.44), (u * 1.3, 5.1), (u, 4.72)], 5, False), '#3a281c', .04, .8)


# --- the Dutch Room ------------------------------------------------------------------------
@functools.lru_cache(None)
def room():
    """The wall with two big frames and nothing in them, lit by what is left of the evening."""
    def paint(p):
        silk(p, -8, 0, 8, 19, SILK, SILK2, '#54785f', 1.5)
        p.box(-8, 17.4, 8, 20, '#2a211a', edge=INK, ew=.1)                        # beams of the ceiling
        for x in np.arange(-8, 8, 1.9):
            p.box(x, 17.5, x + .7, 20, '#4a3626', edge=INK, ew=.06)
        lay(p, rect(-8, 0, 8, 2.3), [(0, '#5a3f2a'), (1, '#33231a')], (0, 2.3, 0, 0), .07)
        for x in np.arange(-8, 8, 2.1):
            p.box(x + .25, .45, x + 1.85, 1.95, '#4a3322', edge='#1f140e', ew=.05)
        p.box(-8, 2.2, 8, 2.55, '#7a5638', edge=INK, ew=.06)
        tiles(p, -9, 9, 0, -12)
        gold(p, -7.9, 5.0, -5.35, 10.2, .5, .8, .35)                                # the second empty frame
        p.box(-7.9, 5.0, -5.35, 10.2, p.shade(0, 10, 0, 5, [(0, '#4f7360'), (1, '#35523f')]), edge=INK, ew=.06)
    return Art(-7, -12, 7, 20, 62, paint, grain=.04)


OPEN = (-3.15, 4.6, 3.15, 11.4)                                                  # the opening of the big frame


def gallery(f, green=0., who=1.):
    """First and last picture."""
    t = f.t
    f.art(room())
    with beam(f, rect(*OPEN), glow=.34, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            silk(p, -4, 4, 4, 14, '#c9ba86', '#948c5e', '#dfd19c', 1.5)
            p.poly(rect(-2.7, 5.0, 2.7, 11.0), '#e0d4a0', .35)                     # cloth that never faded behind the canvas
            p.poly(rect(-2.7, 5.0, 2.7, 11.0), None, edge='#7a7048', ew=.05, a=.7)
            p.lamp(0, 11, 6.5, LIT, .6)
            for s in (-1, 1):
                p.line([(s * 1.9, 11.4), (s * .2, 12.3)], '#3a281c', .07)
            for x in (-1.9, 1.9):                                                 # hooks with nothing on them
                p.disc(x, 10.5, .14, GOLD1, edge=INK, ew=.05)
                p.line(curve([(x, 10.4), (x + .02, 10.1), (x + .2, 10.0), (x + .26, 10.2)], 5, False), INK, .09)
                p.line(curve([(x, 10.4), (x + .02, 10.1), (x + .2, 10.0), (x + .26, 10.2)], 5, False), GOLD2, .05)
            r = np.random.default_rng(3)
            for a, b, c in r.random((34, 3)):                                     # dust in the light
                u = (b + t * .03 * (.5 + c)) % 1
                p.disc(-3 + 6 * a + .2 * math.sin(t * .8 + c * 9), 5 + 8 * u, .02 + .035 * c, '#fffbe8', .8 * math.sin(math.pi * u))
    with f.world() as p:
        gold(p, *OPEN, .78, 1.15)
        p.box(-.9, 3.15, .9, 3.55, GOLD2, edge=INK, ew=.06)                          # the plate under it
        p.line([(-.6, 3.35), (.6, 3.35)], GOLD3, .06)
        p.poly([(-2.6, 0), (2.6, 0), (4.6, -9), (-4.6, -9)], '#ffdf9c', .13)         # the light on the floor
    if green:
        clue(f, 4.95, 9.9, 1.5, green)
    with f.world() as p:
        sensor(p, 4.95, 9.9, 1.2, t, green)
        if who:
            visitor(p, -1.5, -3.6, 6.1, '#7a6a8a')
            visitor(p, .75, -3.3, 5.5, '#4f7480')
    fog(f, HAZE, .16, .0, .5, seed=3)
    fog(f, '#5f7a6c', .30, .74, 1., seed=6, drift=18)


# --- the palace from the street ------------------------------------------------------------
@functools.lru_cache(None)
def palace():
    """Four floors of plain brick, like a house in Venice turned inside out. Simplified."""
    def paint(p):
        lay(p, rect(-34, 0, 34, 62), [(0, '#5f7263'), (1, '#33443b')], (0, 62, 0, 0), .4)
        r = np.random.default_rng(3)
        for a, b, c in r.random((420, 3)):
            x, y = -34 + 68 * a, 62 * b
            p.box(x, y, x + 1.6, y + .5, ('#748a78', '#2a3a32')[int(c * 2)], .35)
        for y in (15, 31, 46):
            p.box(-34.4, y - .5, 34.4, y + .4, '#7f9484', edge=INK, ew=.18)
        p.box(-36, 60.4, 36, 63, '#7f9484', edge=INK, ew=.3)
        p.poly([(-36.5, 63), (36.5, 63), (31, 69), (-31, 69)], '#7a4636', edge=INK, ew=.3)
        for x in np.arange(-35, 36, 1.7):
            p.line([(x, 63), (x * .86, 69)], '#4a261e', .16)
        for n, x in enumerate(np.linspace(-26, 26, 5)):
            for y, w, h in ((3.6, 5.2, 8), (19, 5.6, 9), (35, 5.6, 8), (49.4, 4.6, 7)):
                if y == 3.6 and n == 2:
                    continue
                q = [(x - w / 2, y), (x - w / 2, y + h * .62)] + curve([(x - w / 2, y + h * .62), (x - w * .36, y + h * .86), (x, y + h * 1.06), (x + w * .36, y + h * .86), (x + w / 2, y + h * .62)], 6, False) + [(x + w / 2, y)]
                p.poly([(x + (a - x) * 1.24, y - .6 + (b - y) * 1.08) for a, b in q], '#8fa392', edge=INK, ew=.22)
                p.poly(q, p.shade(0, y + h, 0, y, [(0, '#24352f'), (1, '#3f5850')]), edge=INK, ew=.2)
                p.line([(x, y), (x, y + h * .98)], '#8fa392', .34)
                p.line([(x - w / 2, y + h * .5), (x + w / 2, y + h * .5)], '#8fa392', .28)
        p.box(-5, 0, 5, 12, '#8fa392', edge=INK, ew=.3)
        p.box(-3.6, 0, 3.6, 10.6, '#3a2a20', edge=INK, ew=.3)
    return Art(-37, -1, 37, 70, 15, paint, grain=.05)


def officer(p, x, y, h, t, k, torch=True):
    """One of the two men, from behind: a long dark coat and a flat cap. Nothing on it can be read."""
    step = math.sin(t * 5 + k * 2)
    with p.at(x, y + .07 * abs(step) * h / 5.8, 0, h / 5.8):
        for s in (-1, 1):
            up = .32 * max(0, s * step)
            lay(p, [(s * .26 - .2, up), (s * .26 + .2, up), (s * .26 + .2, 2.4), (s * .26 - .2, 2.4)], [(0, '#4a5a66'), (1, '#26323a')], (-.5, 0, .5, 0), .07)
        q = curve([(-.4, 4.7), (-.88, 4.35), (-.96, 3.0), (-.96, 1.7), (.96, 1.7), (.96, 3.0), (.88, 4.35), (.4, 4.7)], 6)
        lay(p, q, [(0, '#5f7484'), (1, '#2c3942')], (0, 4.7, 0, 1.7), .09)
        p.box(-.94, 2.72, .94, 2.94, '#1a2024', edge=INK, ew=.05)
        for s, way in ((-1, [(-.76, 4.25), (-1.1, 3.4), (-.9, 2.6)]), (1, [(.76, 4.25), (1.2, 3.6), (1.5, 3.5)] if torch else [(.76, 4.25), (1.1, 3.4), (.9, 2.6)])):
            qq = merged(tube(curve(way, 6, False), [.46, .4, .3]), 36)
            lay(p, qq, [(0, '#5f7484'), (1, '#2c3942')], (0, 4.4, 0, 2.5), .07)
            p.disc(*way[-1], .17, '#d9a582', edge=INK, ew=.05)
        p.disc(0, 5.12, .38, '#4a3426', edge=INK, ew=.07, squash=1.1)
        p.poly(curve([(-.58, 5.34), (-.5, 5.7), (0, 5.82), (.5, 5.7), (.58, 5.34), (0, 5.26)], 6), '#33434e', edge=INK, ew=.08)


def scene_street(f, i):
    """1:24 in the morning, after St. Patrick's Day."""
    t = f.t
    k = cl(f.since(1) / 4.4)
    f.view(0, 24, mix(17.5, 18.6, k))
    f.sky([(-20, '#26362f'), (0, '#4a6357'), (40, '#6f8a7a'), (80, '#33473e')])
    with f.world() as p:
        p.lamp(0, 44, 46, '#c9dcc4', .5)
    fog(f, HAZE, .5, .0, .6, seed=3)
    f.art(palace())
    fog(f, HAZE, .35, .3, .72, seed=4)
    with f.world() as p:
        p.poly([(-50, 0), (50, 0), (50, -50), (-50, -50)], p.shade(0, 0, 0, -30, [(0, '#4a5f54'), (1, '#1f2d27')]))
        p.box(-50, -1.2, 50, 0, '#7f9484', edge=INK, ew=.2)
        for n in range(9):                                                     # wet street
            p.line([(-30 + n * 8, -6 - 2 * (n % 4)), (-22 + n * 8, -6 - 2 * (n % 4))], '#a9c0ae', .25, .35)
    x0, y0, x1, y1 = -12.5, 3.4, 12.5, 31.0
    with beam(f, rect(x0, y0, x1, y1), glow=.4, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            silk(p, -14, 0, 14, 33, '#b98a5c', '#8a5f40', '#d9b07a', 4)
            p.lamp(6, 26, 16, LIT, .7)
            for n in range(13):                                                 # a stone stair to the second floor
                a, b = -13 + n * 2.2, 3.4 + n * 1.5
                p.poly([(a, 0), (a + 2.3, 0), (a + 2.3, b + 1.5), (a, b + 1.5)], p.shade(0, b + 1.5, 0, b - 8, [(0, '#e9d3ac'), (1, '#8a6a4c')]), edge=INK, ew=.14)
                p.box(a - .2, b + 1.2, a + 2.3, b + 1.6, '#fbe9c4', edge=INK, ew=.1)
            go = f.since(1) * 1.15
            for m, lag in ((0, 0.), (1, 2.9)):
                n = 2.0 + go - lag * 1.15 + .8
                x, y = -13 + n * 2.2 + .9, 3.4 + math.floor(max(0, n)) * 1.5 + 1.6
                officer(p, x, y, 12.5, t, m)
                p.lamp(x + 7, y + 7.4, 6.5, '#fffbe0', .5)
                p.poly([(x + 3.3, y + 7.6), (x + 12, y + 11), (x + 12, y + 4)], '#fff6d0', .25)
    with f.world() as p:
        gold(p, x0, y0, x1, y1, 2.1, 3.4)
        for s in (-1, 1):                                                       # street lamps
            x = s * 24
            p.box(x - .5, -3, x + .5, 20, '#26322d', edge=INK, ew=.2)
            p.lamp(x, 23, 15, '#ffe9b0', .6)
            lay(p, [(x - 1.5, 20), (x + 1.5, 20), (x + 2.1, 25), (x - 2.1, 25)], [(0, '#fff6d8'), (1, '#f0c070')], (0, 25, 0, 20), .22)
            p.poly([(x - 2.5, 25), (x + 2.5, 25), (x, 27.6)], '#26322d', edge=INK, ew=.2)
    fog(f, HAZE, .45, .66, 1., seed=6, drift=24)
    paper(f)
    n = max(1, int(81 * eo(cl(f.since(1) / max(1., share(f, 1, .82))))))
    if not f.clean:
        f.s.text(f'{n} MINUTES', 540, 290, 150, CHALK, outline=.1, fit=980)


def scene_cut(f, i):
    """A big canvas comes off its stretcher. Its front is turned away from us."""
    t = f.t
    k = ss(f.since(2, .45) / 1.5)
    f.view(0, 0, mix(96, 102, cl(f.since(2) / 3)))
    with f.world() as p:
        silk(p, -7, -11, 7, 11, SILK, SILK2, '#54785f', 1.5)
        p.box(-7, -6.2, 7, -5.4, '#5a3f2a', edge=INK, ew=.06)
        tiles(p, -8, 8, -6.2, -13)
    x0, y0, x1, y1 = -3.7, -3.6, 3.7, 5.1
    with beam(f, rect(x0, y0, x1, y1), glow=.3, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            silk(p, -4.5, -5, 4.5, 6, '#c9ba86', '#948c5e', '#dfd19c', 1.5)
            p.lamp(0, 3, 5, LIT, .5)
            for a, b, c, d in ((x0, y0, x0 + .75, y1), (x1 - .75, y0, x1, y1), (x0, y1 - .75, x1, y1), (x0, y0, x1, y0 + .75), (x0, .4, x1, 1.1)):       # the wooden support
                p.box(a, b, c, d, p.shade(a, d, c, b, [(0, '#e9c58c'), (1, '#a8763f')]), edge=INK, ew=.06)
            for x, y in ((x0 + .38, y0 + .38), (x1 - .38, y0 + .38), (x0 + .38, y1 - .38), (x1 - .38, y1 - .38)):
                for u in (-.12, .12):
                    p.disc(x + u, y - u, .05, '#6a4a2a')
            r = np.random.default_rng(6)
            edge = []                                                         # the strip that the blade left behind
            for side in range(4):
                for n in range(22):
                    u, d = n / 22, .62 + .30 * r.random()
                    edge.append([(mix(x0, x1, u), y1 - d), (x1 - d, mix(y1, y0, u)), (mix(x1, x0, u), y0 + d), (x0 + d, mix(y0, y1, u))][side])
            p.c.save()
            p.path(rect(x0, y0, x1, y1))
            p.c.new_sub_path()
            for q in edge[::-1]:
                p.c.line_to(*q)
            p.c.close_path()
            p.c.set_fill_rule(1)
            p.c.set_source_rgba(*mix_hex('#7a5632', INK, 0), 1)
            p.c.fill_preserve()
            p.c.set_source_rgba(*INK, 1)
            p.c.set_line_width(.05)
            p.c.stroke()
            p.c.restore()
            for q in edge[::3]:                                               # torn threads
                a = r.random() * 6.28
                p.line([q, (q[0] + .22 * math.cos(a), q[1] + .22 * math.sin(a))], '#e6cf9f', .025)
            top = mix(y1 - .9, y0 - 3.1, k)                                     # the canvas rolls down and out of the frame
            if top > y0 - 2:
                lay(p, [(x0 + .85, y0 - 1), (x1 - .85, y0 - 1), (x1 - .85, top), (x0 + .85, top)], [(0, '#c9ab78'), (1, '#9a7a4a')], (0, y1, 0, y0), .05)
                for u in np.arange(x0 + 1.1, x1 - .9, .32):
                    p.line([(u, y0 - 1), (u, top)], '#8a6a3c', .018, .5)
                for v in np.arange(y0 - .9, top, .32):
                    p.line([(x0 + .85, v), (x1 - .85, v)], '#8a6a3c', .018, .5)
    with f.world() as p:
        gold(p, x0, y0, x1, y1, .82, 1.2)
        if k > 0:
            roll = mix(y1 - .9, y0 - 3.1, k)
            g = .18 + .34 * k
            lay(p, curve([(x0 + .7, roll - g), (x1 - .7, roll - g), (x1 - .6, roll), (x1 - .7, roll + g), (x0 + .7, roll + g), (x0 + .6, roll)], 4), [(0, '#f0d9a8'), (.5, '#c9ab78'), (1, '#6a4c28')], (0, roll + g, 0, roll - g), .07)
            for s in (-1, 1):
                p.disc(s * (x1 - .66), roll, g * .8, '#a8874f', edge=INK, ew=.05)
                p.disc(s * (x1 - .66), roll, g * .4, '#6a4c28', edge=INK, ew=.03)
    fog(f, '#5f7a6c', .30, .74, 1., seed=6, drift=18)
    paper(f)
    words(f, 2, 'CUT OUT', 270, 190, delay=.6)


EAGLE = [(0, 1.35), (.16, 1.62), (.44, 1.66), (.66, 1.46), (.52, 1.40), (.34, 1.22), (.42, .95), (.9, 1.02), (1.6, 1.5), (2.15, 2.3), (2.3, 1.5), (2.12, .7), (1.7, .05), (1.15, -.4), (.7, -.6), (.55, -1.0), (.8, -1.5), (.35, -1.35), (0, -1.6),
         (-.35, -1.35), (-.8, -1.5), (-.55, -1.0), (-.7, -.6), (-1.15, -.4), (-1.7, .05), (-2.12, .7), (-2.3, 1.5), (-2.15, 2.3), (-1.6, 1.5), (-.9, 1.02), (-.42, .95), (-.3, 1.2)]


def eagle(p, x, y, s, turn=0.):
    with p.at(x, y, turn, s):
        p.box(-.8, -2.15, .8, -1.5, GOLD2, edge=INK, ew=.1, r=.1)
        p.box(-.34, -2.7, .34, -2.1, GOLD3, edge=INK, ew=.1)
        q = curve(EAGLE, 4)
        lay(p, q, [(0, '#fbe3a0'), (.45, '#d08f34'), (1, '#6a3f14')], (-1, 2.2, 1, -1.6), .13)
        for sd in (-1, 1):
            for n in range(5):
                p.line(curve([(sd * (.75 + .1 * n), .55 - .16 * n), (sd * (1.3 + .12 * n), .8 - .2 * n + .1), (sd * (2.05 - .1 * n), 1.55 - .36 * n)], 5, False), '#6a3f14', .07)
        for v in (.5, .15, -.2, -.55):
            p.line(curve([(-.36, v), (0, v - .16), (.36, v)], 4, False), '#6a3f14', .06)
        p.disc(.24, 1.43, .06, INK)


def screw(p, x, y, r, turn, out=0.):
    p.disc(x + .06, y - .08 - out * .3, r * 1.05, '#101b17', .5)
    p.disc(x, y, r * (1 + .3 * out), p.shade(x - r, y + r, x + r, y - r, [(0, '#fff0c0'), (1, '#8a5f22')]), edge=INK, ew=.05)
    a = math.radians(turn)
    p.line([(x - r * .7 * math.cos(a), y - r * .7 * math.sin(a)), (x + r * .7 * math.cos(a), y + r * .7 * math.sin(a))], INK, r * .3)


def scene_flag(f, i):
    """Silk from an army that is long gone, and too many screws."""
    t = f.t
    half = share(f, 3, .56)
    k = ss(f.since(3, half) / .9)
    away = eo(f.since(3, half + .35) / .9)
    f.view(0, mix(1.35, 1.6, k), mix(98, 104, k))
    with f.world() as p:
        silk(p, -7, -13, 7, 13, '#6a5a52', '#3a302e', '#85736a', 1.5)
    x0, y0, x1, y1 = -3.5, -5.2, 3.5, 2.7
    with beam(f, rect(x0, y0, x1, y1), glow=.3, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            p.box(-4, -6, 4, 4, '#efe0bd')
            p.lamp(0, 0, 5, LIT, .5)
            wave = lambda u, v: (mix(-2.5, 2.9, u) + .05 * math.sin(v * 9 + u * 4), mix(-4.3, 1.9, v) + .09 * math.sin(u * 9 + 1))
            for n, (a, b) in enumerate((('#5f7fa6', '#3a5478'), ('#fff6e2', '#d6c6a0'), ('#c8503f', '#8a2f26'))):
                u0, u1 = n / 3, (n + 1) / 3
                q = [wave(u, 0) for u in np.linspace(u0, u1, 6)] + [wave(u1, v) for v in np.linspace(0, 1, 8)] + [wave(u, 1) for u in np.linspace(u1, u0, 6)] + [wave(u0, v) for v in np.linspace(1, 0, 8)]
                p.poly(q, p.shade(0, 2, 0, -4, [(0, a), (1, b)]))
            ring = [wave(u, 0) for u in np.linspace(0, 1, 24)] + [wave(1, v) for v in np.linspace(0, 1, 24)] + [wave(u, 1) for u in np.linspace(1, 0, 24)] + [wave(0, v) for v in np.linspace(1, 0, 24)]
            ink(p, ring, .07)
            for a, b in zip(ring[::2], ring[1::2]):                              # golden fringe
                d = (a[0] - .2, a[1] + 1.2)
                n_ = math.hypot(*d)
                p.line([a, (a[0] + .22 * d[0] / n_, a[1] + .22 * d[1] / n_)], GOLD1, .06)
            r = np.random.default_rng(4)
            for a, b, c in r.random((16, 3)):                                     # holes and darns
                p.disc(*wave(.06 + .88 * a, .06 + .88 * b), .06 + .12 * c, '#c9b88e', .9, edge='#7a6a4a', ew=.03, squash=.7)
            for m in range(8):
                a = m * math.pi / 4
                p.line([(.2, -1.2), (.2 + .62 * math.cos(a), -1.2 + .62 * math.sin(a))], GOLD2, .1)
            p.disc(.2, -1.2, .34, GOLD1, edge=INK, ew=.05)
            p.box(-2.86, -5.2, -2.5, 4, p.shade(-2.9, 0, -2.5, 0, [(0, '#c9945c'), (1, '#6a4426')]), edge=INK, ew=.06)
    with f.world() as p:
        for a, b, c, d in ((x0 - .7, y0 - .7, x0, y1 + .7), (x1, y0 - .7, x1 + .7, y1 + .7), (x0 - .7, y1, x1 + .7, y1 + .7), (x0 - .7, y0 - .7, x1 + .7, y0)):
            p.box(a, b, c, d, p.shade(a, d, c, b, [(0, '#b98a5c'), (1, '#5f3d26')]), edge=INK, ew=.07)
        p.poly(rect(x0, y0, x1, y1), None, edge=GOLD1, ew=.09)
        spin = -f.since(3) * 260
        spots = [(x0 - .35, v) for v in (-5.55, -2.6, .2, 3.05)] + [(x1 + .35, v) for v in (-5.55, -2.6, .2, 3.05)] + [(u, y0 - .35) for u in (-1.2, 1.2)] + [(u, 3.05) for u in (1.2,)]
        for n, (x, y) in enumerate(spots):
            if n == 6:
                continue
            screw(p, x, y, .21, 30 + n * 47)
        sx, sy = x1 + .35, .2
        screw(p, sx, sy, .21, spin, .6)
        if k < 1:
            with p.at(sx + .05, sy - .05, -38 + 2 * math.sin(t * 20)):             # the screwdriver
                slide = 6 * k
                p.box(-.1, .1 + slide, .1, 1.9 + slide, p.shade(-.1, 0, .1, 0, [(0, '#eef2f0'), (1, '#7a8884')]), edge=INK, ew=.05)
                lay(p, curve([(-.2, 1.8 + slide), (-.36, 2.3 + slide), (-.34, 3.7 + slide), (0, 4.0 + slide), (.34, 3.7 + slide), (.36, 2.3 + slide), (.2, 1.8 + slide)], 5), [(0, '#f0b04a'), (1, '#b8502c')], (-.3, 0, .3, 0), .07)
        p.line([(-2.68, y1 + .6), (-2.68, 4.3)], INK, .42)                          # the staff goes on above the frame
        p.line([(-2.68, y1 + .6), (-2.68, 4.3)], '#b98a5c', .28)
        if away < 1:
            x, y = mix(-2.68, 3.6, away), 5.65 + 5.5 * away ** 1.4
            p.lamp(x, y, 2.4, LIT, .4)
            eagle(p, x, y, .92, -14 * away)
        else:
            p.poly([(-2.9, 4.2), (-2.46, 4.2), (-2.5, 4.5), (-2.68, 4.38), (-2.84, 4.55)], '#e9c58c', edge=INK, ew=.05)
    fog(f, '#6a5f58', .30, .76, 1., seed=6, drift=18)
    paper(f)
    if f.since(3) < half + .2:
        words(f, 3, 'TOO MANY SCREWS', 235, 150, delay=.35)
    else:
        words(f, 3, 'EAGLE GONE', 250, 170, delay=half + .8)


def typed(p, text, x, y, size, a=1., tone=(.16, .18, .18), family='Special Elite'):
    p.c.save()
    p.c.translate(x, y)
    p.c.scale(1, -1)
    p.c.select_font_face(family)
    p.c.set_font_size(size)
    p.c.set_source_rgba(*tone, a)
    p.c.move_to(0, 0)
    p.c.show_text(text)
    p.c.restore()


LOG = ['1:48  DUTCH ROOM', '1:51  SHORT GALLERY']


def sheet_(p, bottom, top, rows, x0=-3.5, x1=3.5, torn=False):
    """Endless paper with holes along both sides. rows: how many printed lines stand on it, newest at the bottom."""
    q = [(x0, bottom), (x1, bottom), (x1, top), (x0, top)]
    if torn:
        q = [(mix(x0, x1, n / 14), bottom + .22 * (n % 2)) for n in range(15)] + [(x1, top), (x0, top)]
    lay(p, q, [(0, '#fffaec'), (1, '#dfd6bd')], (x0, 0, x1, 0), .06)
    with p.clip(q):
        v = top - .5
        n = 0
        while v > bottom - 1:
            if n % 2:
                p.box(x0 + .45, v - .62, x1 - .45, v, '#d9d2bc', .8)
            p.disc(x0 + .22, v - .3, .1, '#2a3530', edge=INK, ew=.02)
            p.disc(x1 - .22, v - .3, .1, '#2a3530', edge=INK, ew=.02)
            v -= .62
            n += 1
        for s in (x0 + .45, x1 - .45):
            p.line([(s, bottom), (s, top)], '#a8a08a', .02, .8, dash=[.1, .08])


def printer(p, t, y=0., work=True):
    """A dot matrix printer of 1990, from the front."""
    lay(p, curve([(-4.9, y - 2.6), (-4.9, y - .2), (-4.5, y + .5), (4.5, y + .5), (4.9, y - .2), (4.9, y - 2.6)], 4, False), [(0, '#e9e2cc'), (1, '#a8a08a')], (0, y + .5, 0, y - 2.6), .09)
    p.box(-4.0, y + .1, 4.0, y + .5, '#1f2a26', edge=INK, ew=.07)
    x = 2.9 * math.sin(t * 9) if work else 2.9
    p.box(x - .5, y - .05, x + .5, y + .75, '#3a4a44', edge=INK, ew=.07)
    for n in range(3):
        p.box(2.0 + n * .8, y - 1.6, 2.6 + n * .8, y - 1.25, ('#f6b84b', '#c9c2ac', '#c9c2ac')[n], edge=INK, ew=.05)
    p.disc(-4.1, y - 1.4, .13, '#ff5a3a', edge=INK, ew=.04)
    for v in np.arange(-2.3, -1.8, .18):
        p.line([(-3.6, y + v), (1.2, y + v)], '#857d68', .05)


def scene_log(f, i):
    """What the sensors wrote down, line by line."""
    t = f.t
    half = share(f, 4, .56)
    f.view(0, 0, 100)
    with f.world() as p:
        silk(p, -7, -13, 7, 13, '#4a5f56', '#26362f', '#5f7a6c', 1.5)
        p.box(-7, -13, 7, -6.2, p.shade(0, -6, 0, -12, [(0, '#8a5a34'), (1, '#3f2617')]), edge=INK, ew=.09)
    rows = min(len(LOG) * 3, int(f.since(4, .1) / .42))
    gone = eo(f.since(4, half + .1) / .7)
    roll = min(3.9, max(0, f.since(4, .1)) * 1.5)
    x0, y0, x1, y1 = -4.0, -2.6, 4.0, 5.4
    with beam(f, rect(x0, y0, x1, y1), glow=.36, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            silk(p, -5, -7, 5, 8, '#b9a27a', '#8a7452', '#d3bd92', 1.5)
            p.lamp(0, 2, 6, LIT, .6)
    with f.world() as p:
        gold(p, x0, y0, x1, y1, .62, 1.1)
    with f.world() as p:
        with p.at(mix(0, 1.2, gone), 11 * gone ** 1.5, -12 * gone):
            bottom = -3.2 if gone <= 0 else -2.9
            top = bottom + 3.0 + roll
            if gone < 1:
                sheet_(p, bottom, top, rows, torn=gone > 0)
                with p.clip(rect(-3.5, bottom + .2, 3.5, top)):
                    for n, text in enumerate(LOG):
                        y = bottom + .4 + roll - n * 1.35 + .55
                        if f.since(4, .1) > .55 * n:
                            typed(p, text[:4], -2.95, y, .70)
                            typed(p, text[6:], -1.05, y, .47)
                            for m in range(5):                                  # every step a little mark
                                p.poly(curve([(-2.8 + m * 1.1, y - .55), (-2.5 + m * 1.1, y - .4), (-2.2 + m * 1.1, y - .5), (-2.5 + m * 1.1, y - .64)], 4), '#b8402c', .9)
        if gone > 0:                                                            # what stays in the machine
            sheet_(p, -4, -2.75, 0)
        printer(p, t, -3.6, gone <= 0)
    fog(f, '#5f7a6c', .30, .78, 1., seed=6, drift=18)
    paper(f)
    words(f, 4, 'STOLEN TOO', 270, 170, delay=half + .45)


def scene_print(f, i):
    """One key."""
    t = f.t
    press = ss(f.since(5, .72) / .1) * (1 - .6 * ss(f.since(5, .95) / .2))
    f.view(0, 0, 112)
    with f.world() as p:
        p.box(-6, -10, 6, 10, p.shade(-5, 8, 5, -8, [(0, '#8f8a78'), (1, '#4a473c')]))
        for row in range(7):
            for n in range(4):
                x, y = -4.6 + n * 3.1 + (row % 2) * .9, -7.6 + row * 2.7
                if abs(x) < 3.6 and abs(y) < 3.2:
                    continue
                p.box(x - 1.35, y - 1.2, x + 1.35, y + 1.0, '#3f3d34', edge=INK, ew=.07, r=.25)
                lay(p, rect(x - 1.15, y - .85, x + 1.15, y + 1.0), [(0, '#d6cfb8'), (1, '#a39c86')], (0, y + 1, 0, y - 1), .06)
    x0, y0, x1, y1 = -3.5, -2.9, 3.5, 3.5
    with beam(f, rect(x0, y0, x1, y1), glow=.36, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            p.box(-5, -5, 5, 5, p.shade(-3, 3, 3, -3, [(0, '#e0d3b0'), (1, '#b09a72')]))
            d = .32 * press
            p.box(-2.75, -2.35, 2.75, 2.5, '#4a3f30', edge=INK, ew=.1, r=.4)
            p.box(-2.5, -1.9 - d, 2.5, 2.3 - d, p.shade(0, 2.3, 0, -1.9, [(0, '#fffaf0'), (1, '#b9ab88')]), edge=INK, ew=.1, r=.35)
            p.box(-2.15, -1.1 - d, 2.15, 2.1 - d, p.shade(0, 2, 0, -1, [(0, '#fffdf6'), (1, '#e9dfc4')]), edge='#8a7a58', ew=.05, r=.25)
            typed(p, 'PRINT', -1.74, .25 - d, 1.02, family='Alfa Slab One')
    with f.world() as p:
        gold(p, x0, y0, x1, y1, .66, 1.1)
        g = 1.7 * (1 - ss(f.since(5, .25) / .5)) + .5 * ss(f.since(5, 1.15) / .4)   # a finger comes down on it
        fx, fy = .5 + g, -.72 - .32 * press - g * .9
        q = merged(tube(curve([(fx, fy), (fx + .55, fy - 1.5), (fx + 1.9, fy - 4.2), (fx + 3.6, fy - 8)], 8, False), [1.15, 1.35, 1.7, 2.6]), 26)
        lay(p, q, [(0, '#f0c3a0'), (1, '#b07a58')], (fx - .6, 0, fx + 3, 0), .1)
        p.poly(curve([(fx - .38, fy + .1), (fx - .28, fy + .5), (fx + .08, fy + .62), (fx + .4, fy + .44), (fx + .44, fy + .02), (fx + .02, fy - .2)], 6), '#fbe3d0', edge=INK, ew=.05)
        for v in (1.7, 1.95):
            p.line(curve([(fx + .1, fy - v), (fx + .7, fy - v + .12), (fx + 1.25, fy - v + .2)], 5, False), '#8a5a40', .05)
        out = min(5.0, max(0, f.since(5, .9)) * 4.2)                            # and here it is again
        if out > 0:
            with p.clip(rect(-6, 4.25, 6, 12)):
                sheet_(p, 3.6, 4.2 + out, 0, -3.0, 3.0)
                for n, text in enumerate(LOG):
                    y = 3.1 + out - n * 1.1
                    typed(p, text[:4], -2.45, y, .6)
                    typed(p, text[6:], -.85, y, .40)
            p.line([(-3.3, 4.25), (3.3, 4.25)], INK, .16)
    paper(f)


PLAN = dict(dutch=(-3.9, 2.6, 1.0, 6.2), short=(1.0, 2.6, 3.9, 6.2), blue=(-3.9, -3.6, -.2, .2), hall=(-.2, -3.6, 3.9, .2))
WALK = [(-3.0, 3.2), (-2.2, 4.0), (-1.2, 4.6), (-.2, 4.2), (.7, 4.4), (1.8, 4.6), (2.9, 5.2), (3.2, 4.0), (2.2, 3.4), (1.2, 3.8), (.2, 3.4), (-1.0, 3.6), (-2.2, 5.2), (-3.2, 5.4)]


def footprint(p, x, y, turn, s, tone, a=1.):
    with p.at(x, y, turn, s):
        for sd, d in ((-.16, 0), (.16, .34)):
            p.poly(curve([(sd - .1, d), (sd + .1, d), (sd + .12, d + .3), (sd, d + .42), (sd - .12, d + .3)], 4), tone, a)
            p.disc(sd, d - .12, .085, tone, a)


def scene_plan(f, i):
    """The night as a map: two floors, and where the sensors saw somebody."""
    t = f.t
    f.view(0, .6, 112)
    with f.world() as p:
        p.box(-6, -11, 6, 12, p.shade(-5, 9, 5, -9, [(0, '#7a5638'), (1, '#33231a')]))
        for x in np.arange(-6, 6, 1.4):
            p.line([(x, -11), (x, 12)], '#22160f', .06)
    with f.world() as p:
        with p.at(0, 1.4, 1.2):
            p.poly(rect(-4.4, -6.2, 4.6, 6.0), '#101b17', .5)
            lay(p, rect(-4.5, -6.0, 4.5, 6.2), [(0, '#f3ead2'), (1, '#cfc3a2')], (-4, 6, 4, -6), .06)
    path = curve(WALK, 6, False)
    with f.world() as p:
        for key, (x0, y0, x1, y1) in PLAN.items():
            p.box(x0, y0, x1, y1, '#e9dfc2', edge='#2f4a44', ew=.2)
        for a, b in (((1.0, 3.9), (1.0, 4.9)), ((-.2, -2.2), (-.2, -1.2))):        # doors
            p.line([a, b], '#e9dfc2', .24, round_=False)
        n = int(len(path) * cl((f.since(6) + .1) / 1.15))
        for m in range(0, n, 5):
            (x, y), (u, v) = path[m], path[min(len(path) - 1, m + 1)]
            footprint(p, x, y, math.degrees(math.atan2(v - y, u - x)) - 90, .8, '#b8402c')
    k = ss(f.since(6, .15) / .9)
    x0, y0, x1, y1 = (mix(a, b, k) for a, b in zip((-3.9, 2.6, -.1, 6.2), (-3.9, -3.6, -.2, .2)))
    with beam(f, rect(x0, y0, x1, y1), glow=.36, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            p.box(-6, -5, 6, 8, '#a9c0da' if k > .5 else '#fff6dc')
            if k > .5:
                silk(p, -4, -4, 0, .4, '#b3c8de', '#8fabc9', '#cfdeec', .9)
            p.lamp((x0 + x1) / 2, (y0 + y1) / 2, 3, LIT, .5)
            for m in range(0, n, 5):
                (x, y), (u, v) = path[m], path[min(len(path) - 1, m + 1)]
                footprint(p, x, y, math.degrees(math.atan2(v - y, u - x)) - 90, .8, '#b8402c')
    with f.world() as p:
        gold(p, x0, y0, x1, y1, .42, .8)
    with f.world() as p:
        typed(p, '2ND FLOOR', -3.6, 6.75, .62, family='Alfa Slab One')
        typed(p, '1ST FLOOR', .5, .55, .62, family='Alfa Slab One')
        if k > .9:
            typed(p, 'BLUE', -2.72, -1.5, .66, family='Alfa Slab One', tone=(.13, .2, .32))
            typed(p, 'ROOM', -2.86, -2.3, .66, family='Alfa Slab One', tone=(.13, .2, .32))
    paper(f)


@functools.lru_cache(None)
def parlor():
    """The Blue Room as the night left it. Simplified."""
    def paint(p):
        silk(p, -7, 0, 7, 16, BLUE, BLUE2, '#a3bcd6', 1.4)
        p.box(-7, 15, 7, 21, '#d8ccb0')
        p.box(-7, 14.2, 7, 15.2, '#e0cfa4', edge=INK, ew=.08)
        lay(p, rect(-7, 0, 7, 2.2), [(0, '#dccba2'), (1, '#9a8a66')], (0, 2.2, 0, 0), .07)
        for x in np.arange(-7, 7, 2.2):
            p.box(x + .25, .45, x + 1.95, 1.8, '#c9b88e', edge='#7a6a4a', ew=.05)
        tiles(p, -9, 9, 0, -12, '#9a6a4a', '#5a3a2a')
        for x0, y0, x1, y1 in ((-6.9, 8.0, -4.4, 11.4), (3.9, 7.4, 6.9, 11.6)):       # others hang there, turned to grey
            gold(p, x0, y0, x1, y1, .34, .7, .15)
            p.box(x0, y0, x1, y1, p.shade(0, y1, 0, y0, [(0, '#8a7a62'), (1, '#4a4034')]), edge=INK, ew=.05)
        # a desk below
        lay(p, [(-3.4, 4.4), (3.4, 4.4), (3.6, 4.0), (-3.6, 4.0)], [(0, '#c98a52'), (1, '#8a5430')], (0, 4.4, 0, 4), .08)
        p.box(-3.3, 2.9, 3.3, 4.0, p.shade(0, 4, 0, 2.9, [(0, '#a8683c'), (1, '#6a3c22')]), edge=INK, ew=.08)
        for x in (-2.2, 0, 2.2):
            p.box(x - .9, 3.1, x + .9, 3.8, '#b87848', edge='#4a2817', ew=.05)
            p.disc(x, 3.45, .1, GOLD1, edge=INK, ew=.03)
        for x in (-3.0, 3.0):
            p.poly(curve([(x - .16, 2.9), (x + .16, 2.9), (x + .1, 1.2), (x + .2, -.3), (x - .2, -.3), (x - .1, 1.2)], 4), '#7a4628', edge=INK, ew=.07)
        for x, h, c in ((-2.4, 1.5, '#c9785a'), (2.3, 1.2, '#dba744')):
            p.poly(curve([(x - .28, 4.4), (x - .42, 4.4 + h * .4), (x - .14, 4.4 + h * .8), (x - .2, 4.4 + h), (x + .2, 4.4 + h), (x + .14, 4.4 + h * .8), (x + .42, 4.4 + h * .4), (x + .28, 4.4)], 5), c, edge=INK, ew=.07)
    return Art(-7, -12, 7, 21, 62, paint, grain=.04)


def gap(p, x, y, s=1.):
    """The place of a very small painting: a nail, and cloth that is not as faded."""
    p.poly(rect(x - 1.15 * s, y - 1.4 * s, x + 1.15 * s, y + 1.4 * s), '#4f6f98', .8, edge='#33507a', ew=.05)
    for n in range(5):
        p.poly(curve([(x + (-.8 + .4 * n) * s, y + (.5 - .3 * (n % 2)) * s), (x + (-.65 + .4 * n) * s, y + .2 * s), (x + (-.8 + .4 * n) * s, y - .2 * s), (x + (-.95 + .4 * n) * s, y + .2 * s)], 4), '#6f8fb6', .5)
    p.disc(x, y + 1.05 * s, .11 * s, GOLD1, edge=INK, ew=.04)


def scene_blue(f, i):
    """Downstairs."""
    t = f.t
    k = ss(f.since(7, .1) / 1.6)
    f.view(0, mix(6.2, 7.2, k), mix(88, 104, k))
    f.art(parlor())
    with f.world() as p:
        p.box(-9, -12, 9, 24, '#14201c', .42)
    x0, y0, x1, y1 = -3.7, 3.4, 3.7, 12.0
    with beam(f, rect(x0, y0, x1, y1), glow=.34, warm='#ffe2a0', soft=1.2):
        f.art(parlor())
        with f.world() as p:
            p.lamp(0, 10, 6, LIT, .5)
            gap(p, 0, 7.9, 1.15)
    with f.world() as p:
        gold(p, x0, y0, x1, y1, .62, 1.05)
        sensor(p, 4.72, 13.1, .8, t)
    fog(f, '#5f7a8a', .28, .78, 1., seed=6, drift=18)
    paper(f)
    words(f, 7, 'GONE', 260, 200, delay=share(f, 7, .55))


def scene_sensor(f, i):
    """Very near: the little box. Its case is open."""
    t = f.t
    green = f.k(8, share(f, 8, .48), .5)
    f.view(0, 0, 100 + 4 * cl(f.since(8) / 3))
    with f.world() as p:
        silk(p, -7, -12, 7, 12, BLUE, BLUE2, '#a3bcd6', 2.2)
        p.box(-7, -12, 7, 12, '#14201c', .38)
    if green:
        clue(f, 0, .4, 4.2, green)
    with f.world() as p:
        for n in range(11):                                                    # what it watches: an empty room
            a = math.radians(-90 + (n - 5) * 15)
            u = (t * .8 + n * .13) % 1
            p.line([(0, -2), (16 * math.cos(a), -2 + 16 * math.sin(a))], mix_hex('#f6b84b', CLUE, green), .05, .5)
            p.disc(2 * math.cos(a) + 12 * u * math.cos(a), -2 + 2 * math.sin(a) + 12 * u * math.sin(a), .1, mix_hex('#f6b84b', CLUE, green), 1 - u)
        sensor(p, 0, .3, 6.6, t, green, False, .3)
    x0, y0, x1, y1 = -2.3, -2.5, 2.3, 1.7
    with beam(f, rect(x0, y0, x1, y1), glow=.3, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            p.box(-4, -4, 4, 4, p.shade(0, 2, 0, -3, [(0, '#3f6a5c'), (1, '#23443a')]))
            for n in range(9):                                                  # a sound circuit
                y = 1.3 - n * .45
                p.line([(-2.3, y), (-1.2 - .1 * (n % 3), y), (-.9, y - .25), (.9, y - .25), (1.3, y), (2.3, y)], '#d9a441', .05, .8)
            for x, y, w, h in ((-1.55, .9, .7, .36), (1.5, .8, .55, .5), (-1.5, -1.7, .6, .4), (1.45, -1.6, .75, .32)):
                p.box(x - w, y - h, x + w, y + h, '#1a2320', edge=INK, ew=.05)
                for m in range(4):
                    p.line([(x - w * .75 + m * w * .5, y - h), (x - w * .75 + m * w * .5, y - h - .16)], '#dfe6e4', .07)
            p.disc(0, -.5, 1.02, '#c9a24a', edge=INK, ew=.07)
            p.disc(0, -.5, .78, p.shade(-.6, .1, .6, -1.1, [(0, '#6f7f8a'), (1, '#141a20')]), edge=INK, ew=.06)
            p.disc(-.26, -.22, .16, '#eef4f4', .9)
            for m in (-.3, .3):
                p.box(m - .14, -.86, m + .14, -.3, mix_hex('#e0683a', CLUE, green), edge=INK, ew=.04)
            p.lamp(0, -.5, 2.0, mix_hex('#ff8a4a', CLUE, green), .35 + .2 * math.sin(t * 6))
    with f.world() as p:
        gold(p, x0, y0, x1, y1, .42, .8)
    paper(f)
    words(f, 8, 'NOBODY', 270, 210, delay=share(f, 8, .55))


def scene_two(f, i):
    """One house, two floors, two stories."""
    t = f.t
    f.view(0, .3, 84)
    with f.world() as p:                                                       # the brick front between the two frames
        p.box(-7, -12, 7, 12, p.shade(0, 11, 0, -11, [(0, '#5f7263'), (1, '#26362f')]))
        for row in range(34):
            for n in range(9):
                x, y = -7.4 + n * 1.75 + (row % 2) * .87, -12 + row * .72
                p.box(x + .05, y + .05, x + 1.68, y + .66, ('#6f8573', '#50655a', '#5f7263')[(n * 3 + row) % 3], .8, edge='#1a2622', ew=.04)
        p.box(-7, .35, 7, .85, '#8fa392', edge=INK, ew=.08)
    up = (-4.6, 1.5, 4.6, 6.9)
    down = (-4.6, -4.3, 4.6, -.3)
    if up:
        with beam(f, rect(*up), glow=.3, warm='#ffe2a0', soft=1.2):
            with f.world() as p:
                silk(p, -5, 0, 5, 8, '#c9ba86', '#948c5e', '#dfd19c', 1.2)
                tiles(p, -6, 6, 2.9, 0, '#c97a54', '#8a4a34')
                gold(p, -3.9, 3.9, -2.2, 6.1, .24, .5)                             # hanging, leaning, fallen
                with p.at(2.9, 3.7, -11):
                    gold(p, -.8, -.7, .9, 1.3, .24, .5)
                with p.at(.4, 2.4, 78):
                    gold(p, -.55, -1.1, .55, 1.0, .2, .5)
                r = np.random.default_rng(5)
                for a, b, c in r.random((16, 3)):                                 # broken glass
                    x, y, s = -.9 + 3.2 * a, 1.5 + .8 * b, .08 + .14 * c
                    p.poly([(x - s, y), (x, y + s * 1.3), (x + s, y - s * .4)], '#eaf4ee', edge=INK, ew=.02)
                for m, (x, y) in enumerate(curve([(-4.2, 1.5), (-2.6, 2.3), (-1.0, 1.6), (.8, 2.0), (2.4, 1.5), (4.2, 2.3)], 3, False)):
                    if f.since(9) * 9 > m:
                        footprint(p, x, y, -80 + 24 * (m % 3), .62, '#a8321f')
                p.lamp(0, 5, 5, LIT, .35)
    late = f.k(9, share(f, 9, .5), .3)
    with beam(f, rect(*down), glow=.3, warm='#ffe2a0', soft=1.2):
        with f.world() as p:
            silk(p, -5, -5, 5, 0, '#a9c0da', '#6f8fb6', '#cfdeec', 1.2)
            tiles(p, -6, 6, -3.3, -5, '#a8785a', '#7a5038')
            p.poly(rect(-1.0, -2.7, .6, -.8), '#5f80aa', edge='#33507a', ew=.05)
            p.disc(-.2, -.95, .07, GOLD1, edge=INK, ew=.03)
            for x in (-4.0, 1.9):
                p.box(x, -2.7, x + 1.3, -1.0, '#7a6a54', edge=INK, ew=.05)
                gold(p, x, -2.7, x + 1.3, -1.0, .2, .45)
            p.lamp(0, -2, 4, LIT, .35)
            if late:
                p.lamp(4.05, -.95, 1.5, CLUE, .6 * late)
            sensor(p, 4.05, -1.0, .62, t, late)
    with f.world() as p:
        gold(p, *up, .5, .85)
        gold(p, *down, .5, .85)
    paper(f)
    words(f, 9, 'TWO CRIMES', 250, 170, delay=share(f, 9, .5))


def draw(f):
    i = f.i
    if i == 0:
        f.view(0, 5.6, 92 + 2 * cl(f.since(0) / 3))
        gallery(f)
        paper(f)
        words(f, 0, 'NOTHING INSIDE', 250, 150, delay=-.4)
    elif i == 10:
        k = f.k(10, 0, 1.5)
        f.view(mix(1.4, 0, k), mix(8.4, 5.6, k), mix(124, 92, k))
        gallery(f, green=1 - .5 * ss((f.t - f.scene.total + .45) / .4))
        paper(f)
        words(f, 10, 'STILL WAITING', 250, 150, delay=share(f, 10, .55))
    else:
        {1: scene_street, 2: scene_cut, 3: scene_flag, 4: scene_log, 5: scene_print, 6: scene_plan, 7: scene_blue, 8: scene_sensor, 9: scene_two}[i](f, i)


def cover(f):
    f.view(.65, 7.4, 106, 1010)
    gallery(f, green=.35)
    paper(f)
    f.s.text('NOTHING', 540, 330, 190, CHALK, outline=.09, fit=960)


def sound(m):
    m.score('noir', energy=.75, quiet=[(m.at(8) - .1, m.at(9))])
    for k in range(int(m.seconds / 1.34)):                                        # the clue, all night long: a relay that ticks when it looks
        m.fx(m.tick(2600), .05 + 1.34 * k, .30, .5)
        m.fx(m.tick(1900), .13 + 1.34 * k, .18, .5)
    m.fx(m.rumble(3.0, 60), 0, .35)
    for k in range(6):                                                          # steps on tiles
        m.fx(m.knock(132 + 10 * (k % 2)), m.at(0) + .35 + .42 * k, .22, -.3 + .1 * k)
    m.fx(m.rush(4.0, 160, 900), m.at(1) - .1, .4)
    for k in range(9):
        m.fx(m.knock(98 + 8 * (k % 2)), m.at(1) + .2 + .44 * k, .42, (k % 2 - .5) * .4)
    m.fx(m.whoosh(1.5, 900, 5200), m.at(2) + .4, .8)
    m.fx(m.boom(1.4, 52), m.at(2) + 1.9, .6)
    for k in range(5):
        m.fx(m.groan(.34, 420 + 30 * k, 360), m.at(3) + .15 + .36 * k, .4, .4)
    half = m.at(3) + .56 * (m.q[3][1] - m.q[3][0])
    m.fx(m.clank(540), half + .35, .8, -.4)
    m.fx(m.whoosh(.8, 300, 2600), half + .4, .5)
    half = m.at(4) + .56 * (m.q[4][1] - m.q[4][0])
    for k in range(int((half - m.at(4)) / .055)):                                  # the printer
        m.fx(m.tick(1300 + 420 * (k % 5)), m.at(4) + .055 * k, .42, math.sin(k * .5) * .6)
    m.fx(m.crack(), half + .1, .35)
    m.fx(m.whoosh(.7, 700, 5000), half + .12, .7)
    m.fx(m.knock(210), m.at(5) + .74, 1.1)
    for k in range(16):
        m.fx(m.tick(1300 + 420 * (k % 5)), m.at(5) + .95 + .055 * k, .42, math.sin(k * .5) * .6)
    for k in range(8):
        m.fx(m.knock(150), m.at(6) + .05 + .13 * k, .3, -.4 + .1 * k)
    m.fx(m.boom(1.8, 44), m.at(6) + 1.1, .6)
    m.fx(m.bell(2.2, 523), m.at(7) + .1, .3)
    m.fx(m.ping(67, 1.6), m.at(7) + .55 * (m.q[7][1] - m.q[7][0]), .35)
    m.fx(m.ping(79, 1.8), m.at(8) + .5 * (m.q[8][1] - m.q[8][0]), .4)
    m.fx(m.boom(2.0, 40), m.at(9) - .05, .6)
    m.fx(m.crack(), m.at(9) + .2, .2)
    m.fx(m.whoosh(1.6, 150, 1200), m.at(10), .35)
