"""Lake Peigneur, 1980, told backwards from the hole to the thing that made it. Units are feet, the water is y = 0.

The beam is a straight core of light, like the core of rock that a drill brings up. In the first and last pictures the rock is
drawn far too thin: the lake was about 10 ft deep, the mine rooms lay 1,300 ft down and were 75 ft high.
"""
import functools
import math

import cv2
import numpy as np

from studio.beam import beam, clue, disc, ink, merged, paper, slit, tube
from studio.cut import CHALK, CLUE, H, INK, W, Art, cl, cloud_plate, col, eo, mix, ss
from studio.mind import curve, mix_hex

ID = 'ten-foot-lake'
TOPIC = 'Lake Peigneur'
KIND = 'nature'
OBJECT = 'a shallow lake above a salt mine'
STATE = 'partly'
STORY = 'backwards'
TITLE = 'The Ten-Foot Lake That Swallowed Eleven Barges'
ABOUT = ('On November 20, 1980, Lake Peigneur in Louisiana ran out through its own floor into the salt mine below. An oil rig had been drilling right above. '
         'All the miners and the whole rig crew got out. Nine of the eleven barges came up again. '
         'The federal report could not decide whether the drill broke into the mine or the salt was already giving way. The rock layers are simplified, and their depth is shortened in some drawings.')
TAGS = ['Lake Peigneur', 'Louisiana', 'Salt Mine', 'Sinkhole', 'History Mystery']
SOURCES = [
    ('Federal mine report of 1981: 14 3/4-inch bit, pipe stuck between 1,228 and 1,248 ft at about 4:40 a.m., popping from below, hook load above 400,000 pounds, water in the mine at about 8 a.m., '
     'a muddy stream more than two feet deep, power flashed three times, four trips of the cage, rooms 75 ft high at 1,300 ft, whirlpool from about 10:55, exact cause not determined', 'https://usminedisasters.miningquiz.com/saxsewell/1980_jefferson_island.pdf'),
    ('About 10 ft deep, eleven barges, nine came up again, 65 acres of land, canal reversed, no cause named', 'https://en.wikipedia.org/wiki/Lake_Peigneur'),
    ('Eleven barges, a tugboat, two rigs, no deaths or injuries, two days to refill, now about 200 ft deep', 'https://library.louisiana.edu/node/2548'),
    ('About 50 miners, three flashes of the mine lights as the signal, a fall of about 150 ft, nine barges resurfaced', 'https://www.damninteresting.com/lake-peigneur-the-swirling-vortex-of-doom/'),
    ('The water dissolved the salt pillars and made more room for itself', 'https://futura-sciences.com/en/a-drill-crew-in-louisiana-hit-something-under-a-lake-in-1980-by-nightfall-the-lake-was-gone-and-eleven-barges-with-it-g1_900225'),
    ('Historical marker: a fall of about 150 ft, nine barges came back, no lives lost, cause never officially determined', 'https://www.hmdb.org/m.asp?m=118837'),
]
LINES = [
    ('*Eleven barges* vanished|in a lake *ten feet* deep.', None, .30),
    ('Louisiana, 1980. It took two oil rigs,|and *65 acres* of land.', 'Louisiana, nineteen eighty. It took two oil rigs, and sixty-five acres of land.', .26),
    ('Go back *three hours,*|and *1,300 feet* down.', 'Go back three hours, and thirteen hundred feet down.', .26),
    ('Under the lake is a *salt mine,*|with rooms 75 feet high.', 'Under the lake is a salt mine, with rooms seventy-five feet high.', .26),
    ('At eight in the morning, an electrician|finds a *muddy stream* down there.', None, .26),
    ('He flashes the lights *three times.*|That means: *get out.*', None, .26),
    ('About *fifty* people.|Four trips in the cage. *Everybody* lives.', None, .30),
    ('Go back three *more* hours.|On the lake, a drill gets *stuck.*', None, .26),
    ('Something pops below. The rig *tilts.*|The crew gets off, just in time.', None, .40),
    ('This thin line is their hole.|*Less* than fifteen inches wide.', None, .28),
    ('But water *dissolves* salt.|So the drain kept *growing.*', None, .26),
    ('The canal to the sea ran *backwards,*|and fell *150 feet.*', 'The canal to the sea ran backwards, and fell a hundred and fifty feet.', .26),
    ('Days later, *nine* of the barges|popped back *up.*', None, .30),
    ('Did the drill break the mine,|or was the salt *already* failing?', None, .28),
    ("The official report|*couldn't say.*", None, .30),
]

SKY = [(-20, '#ece4cb'), (60, '#efe7cf'), (190, '#c9cdb5'), (420, '#a3ab98')]
MOSS, TEAL, FOAM = '#7f8a66', '#3f8f8c', '#eef0dc'
RUSTY, STEEL, SALT, ROSE = '#b0522f', '#7d8580', '#f7e4d3', '#e29a7c'
# name, colour while the ground is closed, colour in the light
LAYERS = dict(mud=('#8b8067', '#7a5236'), clay=('#a39a7e', '#c9854a'), sand=('#b3aa8c', '#edc67e'), gravel=('#989076', '#c08a5a'), blue=('#878a78', '#4f8c86'),
              cap=('#7b7a6b', '#a3a08c'), salt=('#8f8a80', '#f4d3bd'))


# --- tools ----------------------------------------------------------------------------
def lay(p, pts, stops, box, ew=.1, edge=INK, a=1.):
    p.poly(pts, p.shade(*box, stops), a)
    if ew:
        ink(p, pts, ew, colour=edge)


def limb(p, way, widths, light, dark, w=.05, fine=60):
    q = merged(tube(curve(way, 7, False) if len(way) > 2 else way, widths), fine)
    ys = [y for _, y in way]
    lay(p, q, [(0, light), (1, dark)], (0, max(ys) + .1, 0, min(ys) - .1), w)


@functools.lru_cache(8)
def _plate(seed, size):
    n = cloud_plate(seed, size)
    return np.hstack([n, n[:, ::-1]])


def mist(f, colour='#f0ead6', a=.5, top=0., bottom=1., seed=3, drift=14., size=4):
    """Like studio.beam.mist, but the cloud is mirrored, so it can drift for ever without a seam."""
    f._bake()
    n = np.roll(_plate(seed, size), int(f.t * drift * (1 if seed % 2 else -1)) % (2 * W), axis=1)[:, :W]
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    band = np.clip((y - top) / .12, 0, 1) * np.clip((bottom - y) / .16, 0, 1)
    k = cv2.merge([(np.clip(n * 1.5 - .2, 0, 1) * band * a * 255).astype(np.uint8)] * 3)
    f.img = cv2.add(cv2.multiply(f.img, 255 - k, scale=1 / 255), cv2.multiply(np.full_like(f.img, [int(c * 255) for c in col(colour)[2::-1]]), k, scale=1 / 255))


def word(f, i, text, x=540, y=330, size=150, colour=INK, align='c', delay=.1, until=None):
    if f.clean:
        return
    j = i if until is None else until
    end = f.q[j + 1][0] - .05 if j + 1 < len(f.q) else f.total
    a = ss((f.t - f.q[i][0] - delay) / .13) * (1 - ss((f.t - end + .15) / .15))
    if a > 0:
        f.s.text(text, x, y, size, mix_hex(colour, colour, 0) if isinstance(colour, str) else colour, a, align=align, outline=.09, fit=960)


def print_(f, text, x, y, size, colour, turn=0., family=None, a=1.):
    if a <= 0 or f.clean:
        return
    c = f.s.c
    sx, sy = f.px(x, y)
    c.save()
    c.translate(sx, sy)
    c.rotate(math.radians(-turn))
    f.s.text(text, 0, 0, size * f.z, mix_hex(colour, colour, 0), a, family=family, outline=0, shadow=False)
    c.restore()


def core(x0, x1, top=6000, bottom=-6000):
    return [(x0, top), (x1, top), (x1, bottom), (x0, bottom)]


def share(f, i, k):
    """Seconds into line i after which the fraction k of it is spoken."""
    return k * (f.q[i][1] - f.q[i][0])


# --- the ground --------------------------------------------------------------------------
def strata(p, marks, lit, x0, x1, unit=1., seed=1, wave=1.):
    """marks: (name, top, bottom). unit: the size of a grain. The same ground, closed and dull or open and rich."""
    r = np.random.default_rng(seed)
    n = 60
    for m, (name, a, b) in enumerate(marks):
        tone = LAYERS[name][lit]
        xs = np.linspace(x0, x1, n)
        q = [(x, a + wave * (math.sin(x / (37 * unit) + m * 2) + .5 * math.sin(x / (13 * unit) + m))) for x in xs] if m else [(x, a) for x in xs]
        full = q + [(x1, b - 3 * wave), (x0, b - 3 * wave)]
        p.poly(full, p.shade(0, a, 0, b, [(0, mix_hex(tone, '#ffffff', .10)), (1, mix_hex(tone, '#2a241c', .16))]))
        dark, pale = mix_hex(tone, '#2a241c', .42), mix_hex(tone, '#fff6e0', .45)
        with p.clip(full):
            count = int(min(260, (x1 - x0) * (a - b) / (unit * unit * 60)))
            for u, v, w in r.random((count, 3)):
                x, y = mix(x0, x1, u), mix(a, b, v)
                if name in ('clay', 'mud', 'blue'):
                    p.line([(x - unit * (1.5 + 3 * w), y), (x + unit * (1.5 + 3 * w), y + unit * .3)], dark if w < .7 else pale, unit * .35, .55)
                elif name == 'sand':
                    p.disc(x, y, unit * (.25 + .35 * w), dark if w < .75 else pale, .7)
                elif name == 'gravel':
                    p.disc(x, y, unit * (.9 + 2.2 * w), mix_hex(tone, ('#ffffff', '#2a241c')[int(w * 9) % 2], .22), edge=dark, ew=unit * .22, squash=.7)
                elif name == 'cap':
                    p.line([(x, y), (x + unit * 3 * (w - .3), y - unit * 3), (x + unit * 4 * (w - .5), y - unit * 6)], dark, unit * .3, .6)
                elif name == 'salt':
                    s = unit * (.7 + 1.5 * w)
                    p.poly([(x - s, y), (x, y + s), (x + s, y), (x, y - s)], pale if w > .4 else dark, .35)
            if name == 'salt':                                                 # folded bands
                step = 16 * unit
                for k in range(int((x1 - x0) / step) + 3):
                    x = x0 + k * step - step
                    p.line([(x + unit * (9 * math.sin(y / (30 * unit) + k * .7) + 5 * math.sin(y / (11 * unit) + k)), y) for y in np.linspace(a + 6 * unit, b - 6 * unit, 40)],
                           ('#d99a80' if k % 3 else '#c9785c') if lit else dark, unit * (1.5 + 1.4 * (k % 2)), .55 if lit else .35)
        p.line(q, INK if lit else dark, unit * (.75 if lit else .5), .9)


def whirl(p, cx, cy, rx, ry, t, seed=2, rim=.06, turn=1.6, tones=('#93a07c', '#5f7458', '#2d3f38'), lines=54, pits=1.):
    """Turning water: rings that darken towards the middle, and foam that spirals in."""
    for k in range(14):
        u = 1 - k / 14
        c = mix_hex(tones[0], tones[1], cl((1 - u) * 1.9)) if u > .5 else mix_hex(tones[1], tones[2], cl((.5 - u) * 2.4))
        p.disc(cx, cy - ry * .16 * (1 - u) * pits, rx * u, c, squash=ry / rx)
    r = np.random.default_rng(seed)
    for a, b, w in r.random((lines, 3)):
        rad = (b - t * (.10 + .10 * w)) % 1
        rad = .12 + .88 * rad
        start = a * 2 * math.pi + t * turn * (1.0 + .9 * (1 - rad))
        way = []
        for s in np.linspace(0, .9 + .7 * w, 14):
            q = rad * (1 - .10 * s)
            way.append((cx + rx * q * math.cos(start - s), cy - ry * .16 * (1 - q) * pits + ry * q * math.sin(start - s)))
        p.line(way, FOAM if w > .35 else tones[2], rx * (.006 + .010 * w) * (.5 + rad), .75 * min(1, (1.02 - rad) * 9))


# --- things on the lake --------------------------------------------------------------------
@functools.lru_cache(None)
def barge(tone=RUSTY, cargo=0):
    """A flat deck barge from the side, 130 ft long, deck at y = 0."""
    def paint(p):
        q = [(-65, 0), (65, 0), (65, -5), (54, -13), (-54, -13), (-65, -5)]
        lay(p, q, [(0, mix_hex(tone, '#ffffff', .22)), (.5, tone), (1, mix_hex(tone, '#1c1a16', .5))], (0, 0, 0, -13), .9)
        with p.clip(q):
            p.box(-66, -13, 66, -8.6, '#4a2f28')
            for x in np.arange(-60, 64, 8):
                p.line([(x, 0), (x, -13)], mix_hex(tone, '#1c1a16', .5), .35)
                for y in np.arange(-1.5, -8, -1.4):
                    p.disc(x + 1, y, .22, mix_hex(tone, '#1c1a16', .6))
            for x, a in ((-40, 6), (-8, 4), (22, 7), (47, 5)):                    # rust running down
                p.poly([(x, -1), (x + 3, -1), (x + 1.8, -1 - a)], '#6d3524', .6)
        p.box(-65.6, -1.2, 65.6, .9, mix_hex(tone, '#ffffff', .25), edge=INK, ew=.5)
        for x in np.arange(-56, 60, 16):                                          # tyres
            p.disc(x, -3.6, 2.3, '#2a2822', edge=INK, ew=.4)
            p.disc(x, -3.6, .9, mix_hex(tone, '#1c1a16', .3))
        for x in (-58, 58):
            p.box(x - 1.2, .8, x + 1.2, 3.4, '#4f4c42', edge=INK, ew=.4)
        if cargo == 0:                                                            # drill pipe
            for r_ in range(3):
                p.box(-34 + 2 * r_, .9 + r_ * 1.9, 30 - 2 * r_, 2.8 + r_ * 1.9, ('#9aa39c', '#7d8580')[r_ % 2], edge=INK, ew=.35, r=.9)
            for x in (-26, 0, 22):
                p.box(x, .8, x + 1.2, 7.6, '#4f4c42', edge=INK, ew=.3)
        else:                                                                     # mud tank and pump house
            p.box(-40, .8, -6, 9, '#5f8a86', edge=INK, ew=.5, r=1)
            for x in np.arange(-36, -8, 5):
                p.line([(x, 1), (x, 9)], '#33524f', .35)
            p.box(6, .8, 26, 11, '#e9dfc4', edge=INK, ew=.5)
            p.poly([(4, 11), (28, 11), (25, 14), (7, 14)], '#8a4a34', edge=INK, ew=.4)
            p.box(10, 4.5, 14, 8.5, '#51605a', edge=INK, ew=.3)
            p.box(18, .8, 22.5, 8.5, '#8a6a4a', edge=INK, ew=.3)
    return Art(-68, -15, 68, 16, 9, paint, grain=.05)


@functools.lru_cache(None)
def tug():
    def paint(p):
        q = curve([(-29, 5), (-28, -1), (-22, -4.5), (22, -4.5), (31, 1), (33, 8), (20, 5.2), (0, 4.4)], 6)
        lay(p, q, [(0, '#3f5a56'), (.6, '#2b3d3b'), (1, '#8a3a2a')], (0, 7, 0, -4), .55)
        for x in np.arange(-24, 28, 6.5):
            p.disc(x, 2.0, 1.9, '#23211d', edge=INK, ew=.3)
            p.disc(x, 2.0, .7, '#3f5a56')
        p.box(-16, 4.4, 12, 12, p.shade(0, 12, 0, 4, [(0, '#fbf4e2'), (1, '#c9bfa4')]), edge=INK, ew=.45)
        for x in (-12, -6, 0, 6):
            p.disc(x, 8.4, 1.4, '#33524f', edge=INK, ew=.3)
        p.box(-2, 12, 13, 20, p.shade(0, 20, 0, 12, [(0, '#fbf4e2'), (1, '#c9bfa4')]), edge=INK, ew=.45)
        for x in (0, 4.6, 9.2):
            p.box(x, 14.6, x + 3.2, 18.4, '#4f7f7c', edge=INK, ew=.3)
        p.box(-3.4, 20, 14.4, 21.2, '#a5402c', edge=INK, ew=.35)
        p.box(-12, 12, -6.6, 22, '#a5402c', edge=INK, ew=.45)
        p.box(-12, 18.4, -6.6, 20.4, '#f0e6cc')
        p.line([(5, 21), (5, 31)], INK, .5)
        p.line([(1.6, 27), (8.4, 27)], INK, .35)
    return Art(-31, -6, 35, 33, 14, paint, grain=.04)


@functools.lru_cache(None)
def rig():
    """The land rig on its platform: 130-ft derrick on a 15-ft floor, wooden piles into the lake bed."""
    def paint(p):
        for x in np.arange(-46, 47, 7.6):                                         # piles
            p.line([(x, 5), (x + .6, -14)], INK, 1.7)
            p.line([(x, 5), (x + .6, -14)], '#8a6a4a', 1.05)
        for x in np.arange(-46, 40, 15.2):
            p.line([(x, 3), (x + 7.6, -8)], '#5a4634', .5)
        lay(p, [(-50, 5), (50, 5), (50, 7.6), (-50, 7.6)], [(0, '#c9a878'), (1, '#7d5f40')], (0, 7.6, 0, 5), .5)
        for x in np.arange(-48, 50, 3):
            p.line([(x, 5), (x, 7.6)], '#5a4634', .25)
        for a, b in ((-15, -9), (9, 15)):                                         # legs of the drill floor
            p.box(a, 7.6, b, 22, '#7a3f2c', edge=INK, ew=.5)
            p.line([(a, 7.6), (b, 22)], INK, .4)
            p.line([(b, 7.6), (a, 22)], INK, .4)
        p.line([(-9, 9), (9, 21)], INK, .7)
        p.line([(9, 9), (-9, 21)], INK, .7)
        lay(p, [(-19, 22), (19, 22), (19, 25), (-19, 25)], [(0, '#c0603f'), (1, '#7a3626')], (0, 25, 0, 22), .5)
        leg = lambda s_, y: s_ * mix(12.5, 3.0, (y - 25) / 130)                    # the derrick
        for s_ in (-1, 1):
            p.line([(leg(s_, 25), 25), (leg(s_, 155), 155)], INK, 2.0)
            p.line([(leg(s_, 25), 25), (leg(s_, 155), 155)], '#c0603f', 1.25)
        ys = [25 + 130 * (1 - .885 ** k) / (1 - .885 ** 15) for k in range(16)]
        for k, (a, b) in enumerate(zip(ys, ys[1:])):
            for q in ([(leg(-1, a), a), (leg(1, b), b)], [(leg(1, a), a), (leg(-1, b), b)], [(leg(-1, b), b), (leg(1, b), b)]):
                p.line(q, INK, .95)
                p.line(q, '#d98a5c', .45)
        p.box(-5.4, 155, 5.4, 159, '#5a4634', edge=INK, ew=.5)                    # crown block
        for x in (-2.4, 0, 2.4):
            p.disc(x, 159, 1.7, '#b9b39c', edge=INK, ew=.4)
        p.poly([(-9.5, 96), (-3, 96), (-3, 98), (-9.5, 98)], '#5a4634', edge=INK, ew=.35)      # the monkey board and the pipe stands
        for k in range(5):
            p.line([(-9.6 + k * .9, 25), (-8.4 + k * .9, 97)], '#8a948c', .5)
        p.box(20, 25, 39, 39, p.shade(0, 39, 0, 25, [(0, '#f7efd9'), (1, '#c0b594')]), edge=INK, ew=.5)     # doghouse
        p.poly([(18.6, 39), (40.4, 39), (39, 42.4), (20, 42.4)], '#7a3626', edge=INK, ew=.45)
        for x in (23, 31):
            p.box(x, 31, x + 5, 36, '#4f7f7c', edge=INK, ew=.35)
        p.poly([(20, 22), (39, 22), (39, 25), (20, 25)], '#7a3626', edge=INK, ew=.4)
        for x in (22, 37):
            p.line([(x, 7.6), (x, 22)], INK, 1.1)
        p.box(-46, 7.6, -23, 16, '#5f8a86', edge=INK, ew=.5, r=1)                 # mud pump and tank
        for x in np.arange(-43, -24, 4):
            p.line([(x, 8), (x, 16)], '#33524f', .35)
        p.disc(-34, 19, 3.2, '#d9a23e', edge=INK, ew=.45)
        p.line([(-24, 13), (-19, 30), (-3, 60)], INK, .9)
        p.line([(-24, 13), (-19, 30), (-3, 60)], '#4f4c42', .5)
        for x in np.arange(-19, 20, 4.75):                                        # rail
            p.line([(x, 25), (x, 28.6)], INK, .35)
        p.line([(-19, 28.6), (19, 28.6)], INK, .4)
    return Art(-52, -15, 52, 162, 10, paint, grain=.05)


def hoist(p, y=70, tone='#d9a23e'):
    """Block, kelly and pipe in the middle of the derrick."""
    p.line([(-1.2, 157), (-1.2, y + 8)], INK, .35)
    p.line([(1.2, 157), (1.2, y + 8)], INK, .35)
    p.poly([(-2.6, y), (-3.2, y + 5), (-1.6, y + 9), (1.6, y + 9), (3.2, y + 5), (2.6, y)], tone, edge=INK, ew=.5)
    p.line([(0, y), (0, y - 5)], INK, 1.0)
    p.line([(0, y - 5), (0, 24)], INK, 1.7)
    p.line([(0, y - 5), (0, 24)], '#aab3ab', 1.0)


@functools.lru_cache(None)
def cypress(tone='#7d8a6a', dark='#56614c', seed=1):
    """A bald cypress with hanging moss, 60 ft tall, standing in the water at y = 0."""
    def paint(p):
        r = np.random.default_rng(seed)
        q = curve([(-5.4, -1), (-2.6, 4), (-1.6, 14), (-1.1, 34), (-.5, 56), (.5, 56), (1.1, 34), (1.7, 14), (2.9, 4), (5.6, -1)], 6)
        lay(p, q, [(0, mix_hex('#a08a70', tone, .3)), (1, mix_hex('#5f5040', dark, .3))], (-2, 0, 3, 0), .4)
        for x in (-3, -1, .8, 2.8):
            p.line(curve([(x, 0), (x * .5, 7), (x * .35, 22)], 5, False), dark, .3, .7)
        for k in range(15):
            y = 20 + k * 2.6
            s_ = -1 if k % 2 else 1
            reach = (17 - k * .75) * (.7 + .5 * r.random())
            way = curve([(0, y), (s_ * reach * .5, y + 2.6), (s_ * reach, y + 1.4)], 5, False)
            p.line(way, dark, .75 - .03 * k)
            for n, (x, yy) in enumerate(way[2:]):
                for m in range(3):
                    p.disc(x + (r.random() - .5) * 3.4, yy + .6 + (r.random() - .4) * 2.6, 1.0 + 1.5 * r.random(), mix_hex(tone, ('#ffffff', dark)[m % 2], .28 * r.random() + .1), .92, squash=.62)
                if n % 2 == 0:                                                   # moss
                    d = 3 + 6.5 * r.random()
                    p.poly([(x - .7, yy), (x + .7, yy), (x + .25, yy - d * .7), (x, yy - d), (x - .35, yy - d * .6)], mix_hex('#b9b79a', tone, .35), .9)
    return Art(-20, -2, 20, 64, 9, paint, grain=.05)


def shore(f, y=0., k=1., far='#a9b198'):
    """Cypress trees along the water, two rows in the haze."""
    r = np.random.default_rng(5)
    for row, (scale, a, tone) in enumerate(((.55, .55, (1.22, 1.2, 1.18)), (.8, .85, (1.08, 1.08, 1.06)))):
        for n in range(11):
            x = -250 + n * 50 + 26 * r.random()
            if row and abs(x) < 105:
                continue
            f.art(cypress(seed=1 + n % 3), x, y - row * 3, scale=scale * k * (.8 + .4 * r.random()), a=a, tone=tone)
        mist(f, '#efe8d2', .55 - .2 * row, .18, .52, seed=5 + 2 * row, drift=10)


# --- lines 1 and 15: the whole thing -----------------------------------------------------------
THIN = [('mud', 0, -26), ('clay', -26, -62), ('sand', -62, -92), ('gravel', -92, -118), ('blue', -118, -140), ('cap', -140, -160), ('salt', -160, -620)]
ROOF, FLOOR = -252, -330
DRILL = -112.


@functools.lru_cache(None)
def ground(lit):
    return Art(-215, -440, 215, 2, 4.6, lambda p: strata(p, THIN, lit, -215, 215, 1.9, 3 + lit, 1.4), grain=.06 if not lit else .04)


def hall(p, x0, x1, roof, floor, t, lamps=True, flood=0., unit=1.):
    """A mined-out room in section: salt pillars at the back, a string of lamps."""
    p.box(x0, floor, x1, roof, p.shade(0, roof, 0, floor, [(0, '#c9705a'), (.5, '#f0ab84'), (1, '#ffd9b0')]))
    h = roof - floor
    step = h * 1.35
    n0, n1 = int(x0 // step) - 1, int(x1 // step) + 2
    for n in range(n0, n1):
        x = n * step
        lay(p, [(x, floor + h * .12), (x + step * .46, floor + h * .12), (x + step * .46, roof), (x, roof)], [(0, '#fbe6d2'), (1, '#e0a184')], (x, 0, x + step * .46, 0), .7 * unit)
        for k in range(4):
            y = mix(floor + h * .2, roof, (k + .4) / 4.2)
            p.line(curve([(x, y), (x + step * .2, y + h * .05), (x + step * .46, y - h * .02)], 5, False), '#c9785c', .7 * unit, .6)
    p.poly([(x0, floor), (x1, floor), (x1, floor + h * .13), (x0, floor + h * .13)], p.shade(0, floor + h * .13, 0, floor, [(0, '#f7cfae'), (1, '#e0a07c')]))
    if lamps:
        p.line([(x, roof - h * .10 - h * .02 * math.sin((x - x0) / step * 5)) for x in np.linspace(x0, x1, 40)], INK, .5 * unit)
        for x in np.arange(n0 * step + step * .72, x1, step * .5):
            p.lamp(x, roof - h * .16, h * .5, (1, .86, .5), .5)
            p.disc(x, roof - h * .15, h * .035, '#fffbe6', edge=INK, ew=.3 * unit)
    if flood:
        q = [(x, floor + h * flood + h * .02 * math.sin(x / (h * .12) + t * 5)) for x in np.linspace(x0, x1, 50)]
        p.poly(q + [(x1, floor), (x0, floor)], p.shade(0, floor + h * flood, 0, floor, [(0, '#5fae9f'), (1, '#2b5f5c')]), .93)
        p.line(q, FOAM, .9 * unit)


def funnel(y, wide=1.):
    """Half width of the hole at a depth."""
    return float(np.interp(-y, [0, 14, 40, 90, 160, 236, 262], [128, 98, 66, 42, 29, 24, 36])) * wide


def scene_lake(f, i):
    t, last = f.t, i == 14
    f.view(0, -17, 2.72 + (.05 * cl(t / 2.6) if not last else 0))
    if not last:
        f.shake(1.6)
    f.sky([(y * 1. , c) for y, c in SKY])
    with f.world() as p:
        p.lamp(10, 112, 190, '#fffbe8', .75)
        p.poly(curve([(-260, 100), (-150, 108), (-60, 103), (40, 109), (150, 102), (260, 108), (260, 92), (-260, 92)], 8), '#b9bfa6')
        p.box(-260, 0, 260, 101, p.shade(0, 100, 0, 0, [(0, '#dcdcc2'), (.4, '#a9b291'), (1, '#7d8c69')]))
    shore(f, 100)
    slide = 9 * eo(cl(t / .55)) + 9 * cl((t - .5) / 2.4)
    if not last:
        with f.world() as p:
            whirl(p, 0, 0, 196, 66, t)
            for k in range(3):                                                     # the back wall of the hole
                p.disc(0, -1, 118 - 14 * k, ('#54684f', '#3f5546', '#2c3d36')[k], squash=.30)
            r = np.random.default_rng(3)
            for a, b, w in r.random((30, 3)):
                s0 = a * math.pi * 2 + t * 3.2
                p.line([(math.cos(s0 + s) * (112 - 40 * b), 32 * math.sin(s0 + s) * (1 - .3 * b)) for s in np.linspace(0, .8, 8)], FOAM, .8 + w, .6)
        lean = 9 + 1.0 * math.sin(t * 2.1) + 2.0 * cl(t / 2.6)
        f.art(rig(), DRILL - 2, 6, lean, scale=.92)
        f.art(barge('#c9a23e', 1), 78, 47, -13 + 2 * math.sin(t * 1.7), scale=.52)
        f.art(barge('#5f8a86', 0), -36, 52, 9 + 2 * math.sin(t * 1.3), scale=.44)
        f.art(tug(), 128, 21, 20 + 2.5 * math.sin(t * 2.4), scale=1.25, )
        mist(f, '#efe8d2', .35, .2, .5, seed=9, drift=18)
    else:
        with f.world() as p:                                                       # calm again
            for k in range(34):
                y = 97 * (1 - (k / 34) ** .6)
                x = (k * 73 + t * 5) % 420 - 210
                q = 6 + (100 - y) * .28
                p.line([(x - q, y), (x + q, y)], FOAM if k % 3 else '#5f7458', .5 + (100 - y) * .012, .65)
        f.art(cypress(seed=2), 152, 6, scale=2.9, tone=(1.02, 1.02, 1.))
        f.art(cypress(seed=1), -172, 10, scale=2.2, tone=(1.06, 1.05, 1.03))
    f.art(ground(0))
    with f.world() as p:                                                           # ten feet of water
        p.poly([(-230, 1.5), (230, 1.5), (230, -9), (-230, -9)], '#5f7f70')
        p.line([(x, 1.2 + .8 * math.sin(x * .09 + t * 3)) for x in np.linspace(-230, 230, 90)], FOAM, 1.1)
        p.line([(-230, -9), (230, -9)], INK, .9)
    x0, x1 = (-128, 84) if not last else (-128, 100)
    with beam(f, core(x0, x1, 3), warm='#fff0cf', glow=.22):
        f.art(ground(1))
        with f.world() as p:
            hall(p, -230, 230, ROOF, FLOOR, t, lamps=not last, flood=(.34 + .05 * cl(t / 3)) if not last else 1.0)
            for y in (ROOF, FLOOR):
                p.line([(-230, y), (230, y)], INK, 4.2)
                p.line([(-230, y - 1.2), (230, y - 1.2)], CHALK, .8)
            ys = np.linspace(2, ROOF - 6, 60)
            wob = lambda y: 2.4 * math.sin(y * .10 + t * 4)
            wide = 1. if not last else 1.25
            left, right = [(-funnel(y, wide) + wob(y) * (not last) + 6, y) for y in ys], [(funnel(y, wide) + wob(y + 9) * (not last) + 6, y) for y in ys]
            p.poly(left + right[::-1], p.shade(0, 0, 0, ROOF, [(0, '#8fae8a'), (.35, '#4f9a90'), (1, '#2b6f70')] if not last else [(0, '#7fa890'), (.5, '#3f8583'), (1, '#1f4f54')]))
            if not last:
                r = np.random.default_rng(8)
                with p.clip(left + right[::-1]):
                    for a, b, w in r.random((64, 3)):                               # water that turns as it falls
                        u = (a + t * (.55 + .4 * w)) % 1
                        y = -u * 252
                        h = funnel(y)
                        s0 = b * 6.28 + t * 5
                        way = [(6 + h * math.sin(s0 + s) * .97, y - s * 13) for s in np.linspace(0, 1.5, 11) if math.cos(s0 + s) > -.1]
                        if len(way) > 2:
                            p.line(way, FOAM if w > .3 else '#1f4f54', 1.4 + 2.4 * w, .8)
                    p.poly([(-funnel(y) * .34 + 6, y) for y in ys] + [(funnel(y) * .34 + 6, y) for y in ys][::-1], '#163c40', .55)
                for a, b, w in r.random((40, 3)):                                   # spray in the hall
                    u = (a + t * 1.4) % 1
                    an = math.pi * (.12 + .76 * b)
                    p.disc(6 + math.cos(an) * 74 * u, FLOOR + 26 + 74 * u * math.sin(an) - 70 * u * u, 2.6 * (1 - u) + .8, FOAM, .9)
                p.disc(6, FLOOR + 26, 44, FOAM, .85, squash=.28)
            for q in (left, right):
                p.line(q, INK, 3.2)
                p.line(q, CHALK, .7)
            if last:                                                               # two of the eleven never came back
                for k in range(16):
                    y = -14 - (k * 37) % 230
                    x = math.sin(k * 2.3) * funnel(y, wide) * .7 + 6
                    p.disc(x, y + (t * 9 + k * 5) % 12, .9 + .5 * (k % 3), None, edge=FOAM, ew=.4, a=.7)
        if last:
            f.art(barge(RUSTY, 0), 10, FLOOR + 62, 63, scale=.72, tone=(.62, .82, .82))
            f.art(barge('#c9a23e', 1), 26, FLOOR + 22, -9, scale=.72, tone=(.6, .8, .8))
        with f.world() as p:                                                        # the clue: a line nobody mentions
            q = [(DRILL, 4), (DRILL, ROOF - 2)]
            p.line(q, INK, 3.4 if not last else 4.4, round_=False)
            p.line(q, '#d9d6c4' if not last else CLUE, 1.7 if not last else 2.6, round_=False)
    if last:
        for y in (-40, -120, -200):
            clue(f, DRILL, y, 13, 1.)
    else:
        f.art(barge(), 2, 40 - slide, 79 + 2.4 * math.sin(t * 2.3), scale=1.42, pivot=(0, -6))
        with f.world() as p:
            for k in range(26):                                                     # water breaking around it
                a = k * .55 + t * 6
                p.disc(2 + 38 * math.cos(a) * (1 + .2 * math.sin(k)), -6 + 9 * math.sin(a), 2.6 + 1.6 * math.sin(k * 2.1 + t * 9), FOAM, .9)
    mist(f, '#f0ead6', .28, .60, 1.05, seed=3, drift=20)
    paper(f)
    if not last:
        word(f, 0, 'TEN FEET', y=320, size=165, delay=-.6)
        word(f, 0, 'DEEP.', y=478, size=165, delay=-.6)


# --- people under ground ------------------------------------------------------------------------
def miner(p, x, y, h=5.8, tone='#d9822b', step=0., face=1, lamp=True, arms=.2):
    """Small and plain: overalls, a hard hat, a lamp."""
    p.person(x, y, h * .98, tone, step=step, arms=arms, face=face, helmet='#f4ead0')
    p.poly([(x - .10 * h, y + .905 * h), (x + .12 * h, y + .905 * h), (x + .07 * h, y + .985 * h), (x - .07 * h, y + .985 * h)], '#f4ead0', edge=INK, ew=.018 * h)
    if lamp:
        p.lamp(x + face * .1 * h, y + .94 * h, .55 * h, (1, .92, .6), .55)
        p.disc(x + face * .1 * h, y + .94 * h, .03 * h, '#fffbe6')


def back(p, x, y, h, tone=('#e8953c', '#9a4f22'), hat='#f4ead0', arm=0., lit=True, belt=True):
    """A miner from behind, large. Feet at y, 1 = his height."""
    k = (lambda c: c) if lit else (lambda c: mix_hex(c, '#4b4a52', .62))
    with p.at(x, y, 0, h):
        for s_ in (-1, 1):
            limb(p, [(s_ * .065, .50), (s_ * .075, .26), (s_ * .07, .05)], [.125, .105, .085], k(tone[0]), k(tone[1]), .010, 300)
            p.poly(curve([(s_ * .02, .02), (s_ * .03, .16), (s_ * .12, .16), (s_ * .135, .02)], 5), k('#33302a'), edge=INK, ew=.010)
        lay(p, curve([(-.115, .46), (-.135, .62), (-.150, .78), (-.06, .845), (.06, .845), (.150, .78), (.135, .62), (.115, .46)], 7), [(0, k(tone[0])), (1, k(tone[1]))], (0, .84, 0, .46), .012)
        for s_ in (-1, 1):
            up = arm if s_ > 0 else 0
            limb(p, [(s_ * .135, .78), (s_ * (.185 + .05 * up), mix(.64, .80, up)), (s_ * (.165 + .08 * up), mix(.50, .97, up))], [.095, .08, .06], k(tone[0]), k(tone[1]), .010, 300)
            p.disc(s_ * (.165 + .08 * up), mix(.475, 1.0, up), .034, k('#8a7a5a'), edge=INK, ew=.009)
        p.line([(-.115, .70), (.115, .70)], k('#f7efc8'), .022)
        for s_ in (-1, 1):
            p.line([(s_ * .07, .84), (s_ * .075, .47)], k('#f7efc8'), .018)
        if belt:
            p.box(-.125, .475, .125, .515, k('#4a3426'), edge=INK, ew=.008)
            p.box(-.10, .40, -.03, .50, k('#6d4a32'), edge=INK, ew=.008)
            p.box(.05, .42, .10, .50, k('#c9a23e'), edge=INK, ew=.008)
        p.box(-.035, .83, .035, .87, k('#c98f66'), edge=INK, ew=.007)
        p.disc(0, .905, .058, k('#5a3d2c'), edge=INK, ew=.009)
        lay(p, curve([(-.085, .905), (-.075, .965), (0, 1.005), (.075, .965), (.085, .905), (.0, .888)], 6), [(0, k('#fffaf0')), (1, k('#c9b78a'))], (0, 1, 0, .89), .010)
        p.line([(0, .90), (0, 1.0)], k('#c9b78a'), .010)


# --- line 2: from above ------------------------------------------------------------------------------
def deck_top(p, x, y, turn, s=1., tone=RUSTY, seed=0):
    with p.at(x, y, turn, s):
        p.box(-67, -20, 69, 14, '#2d3f38', .35, r=5)
        p.box(-65, -17, 65, 17, p.shade(0, 17, 0, -17, [(0, mix_hex(tone, '#ffffff', .28)), (1, tone)]), edge=INK, ew=2.6, r=4)
        p.box(-60, -13, 60, 13, None, edge=mix_hex(tone, '#1c1a16', .45), ew=1.1)
        if seed % 3 == 0:
            for k in range(6):
                p.box(-42, -11 + 3.7 * k, 40, -8.2 + 3.7 * k, '#aab3ab', edge=INK, ew=.8, r=1.2)
        elif seed % 3 == 1:
            for k in range(4):
                p.box(-52 + 27 * k, -9, -31 + 27 * k, 9, mix_hex(tone, '#1c1a16', .25), edge=INK, ew=1.2)
        else:
            p.disc(-26, 0, 11, '#5f8a86', edge=INK, ew=1.4)
            p.box(8, -10, 38, 10, '#f4ead0', edge=INK, ew=1.4)
            p.line([(8, 0), (38, 0)], '#a08a70', 1.0)
        for a in (-1, 1):
            for b in (-1, 1):
                p.disc(a * 60, b * 13, 2, INK)


def crown(p, x, y, r, seed):
    q = np.random.default_rng(seed)
    p.disc(x + r * .2, y - r * .25, r * 1.05, '#2d3f38', .35)
    for n, (a, b, c) in enumerate(q.random((11, 3))):
        an = a * 6.28
        p.disc(x + r * .52 * b * math.cos(an), y + r * .52 * b * math.sin(an), r * (.42 + .22 * c), mix_hex('#6d8054', ('#c3cc98', '#3f5238')[n % 2], .35 * c + .1), edge=INK if n < 3 else None, ew=r * .05)


def scene_above(f, i):
    t, u = f.t, f.since(1)
    f.view(0, 0, 1.13 + .03 * u)
    f.sky([(-900, '#8f9c78'), (900, '#a9b291')])
    with f.world() as p:
        whirl(p, 0, 0, 1000, 1000, t, seed=4, turn=.75, lines=150, pits=0., tones=('#a3ad86', '#64795a', '#2a3d37'))
        p.disc(0, 0, 92, '#1c2b28')

    def land(p, lit):
        """The shore in the lower right corner, breaking off in rings."""
        r = np.random.default_rng(12)
        for ring in range(4):
            slip = max(0., (u - .9 - .45 * ring)) * (16 - 3 * ring)
            r0, r1 = 500 + ring * 92 - slip, 588 + ring * 92 - slip * .8
            for part in range(4):
                a0 = math.radians(-96 + part * 24 + 3 * ring) + .0010 * slip * (part - 1)
                a1 = a0 + math.radians(23.2)
                n = 9
                q = [((r1 + 9 * math.sin(k * 2.1 + ring)) * math.cos(mix(a0, a1, k / n)), (r1 + 9 * math.sin(k * 2.1 + ring)) * math.sin(mix(a0, a1, k / n))) for k in range(n + 1)] \
                    + [((r0 + 12 * math.sin(k * 1.7 + part)) * math.cos(mix(a1, a0, k / n)), (r0 + 12 * math.sin(k * 1.7 + part)) * math.sin(mix(a1, a0, k / n))) for k in range(n + 1)]
                p.poly([(x - 10, y - 16) for x, y in q], '#5a3f2c')
                p.poly(q, ('#93a064', '#a3ad72', '#879659')[(ring + part) % 3], edge=INK, ew=3.2)
                m = (a0 + a1) / 2
                for k in range(2):
                    b, c = r.random(), r.random()
                    an, rad = mix(a0 + .06, a1 - .06, (k + .3 + .4 * b) / 2), mix(r0 + 22, r1 - 22, c)
                    crown(p, rad * math.cos(an), rad * math.sin(an), 25 + 10 * b, int(1000 * b))
                if ring == 1 and part == 2:                                          # a house on the edge
                    x, y = (r0 + r1) / 2 * math.cos(m), (r0 + r1) / 2 * math.sin(m)
                    with p.at(x, y, math.degrees(m) + 80):
                        p.box(-36, -24, 36, 24, '#a5402c', edge=INK, ew=3)
                        p.line([(-36, 0), (36, 0)], '#6d2a1e', 3)
                        for k in range(-3, 4):
                            p.line([(k * 10, -24), (k * 10, 24)], '#6d2a1e', 1.2)
                        p.box(14, 5, 23, 14, '#f4ead0', edge=INK, ew=2)
    with f.world() as p:
        land(p, False)

    def things(f):
        for n, (rad, a, tone) in enumerate(((330, 200, '#5f8a86'), (405, 96, RUSTY), (300, 20, '#c9a23e'), (455, 150, '#7d6a5a'), (215, 285, RUSTY), (212, 128, '#5f8a86'), (430, 246, '#c9a23e'), (520, 60, RUSTY))):
            q = rad - 16 * u * (1.4 - rad / 600)
            an = math.radians(a - 30 * u * (1.5 - rad / 640))
            with f.world() as p:
                deck_top(p, q * math.cos(an), q * math.sin(an), math.degrees(an) + 84, .92, tone, n)
        f.art(rig(), 150 * math.cos(.9 - u * .4), 150 * math.sin(.9 - u * .4), 150 - 24 * u, scale=1.15, pivot=(0, 70))
        f.art(rig(), 255 * math.cos(3.6 - u * .3), 255 * math.sin(3.6 - u * .3), 290 - 18 * u, scale=1.0, pivot=(0, 70))
    things(f)
    f.view(f.cx, f.cy, f.z)
    with beam(f, core(-172, 172), warm='#fff0cf', glow=.2):
        with f.world() as p:                                                          # the water taken away: rings of ground down to the mine
            for r_, name in ((960, 'mud'), (430, 'clay'), (340, 'sand'), (262, 'gravel'), (196, 'blue'), (150, 'cap'), (118, 'salt')):
                q = [((r_ + r_ * .035 * math.sin(k * 1.9 + r_)) * math.cos(k * 2 * math.pi / 60), (r_ + r_ * .035 * math.sin(k * 1.9 + r_)) * math.sin(k * 2 * math.pi / 60)) for k in range(60)]
                p.poly(q, mix_hex(LAYERS[name][1], '#ffffff', .06))
                ink(p, q, 4.4)
                r = np.random.default_rng(int(r_))
                for a, b, w in r.random((90, 3)):
                    d = r_ * (.80 + .18 * b)
                    x, y = d * math.cos(a * 6.283), d * math.sin(a * 6.283)
                    p.disc(x, y, 1.5 + 4 * w, mix_hex(LAYERS[name][1], ('#2a241c', '#ffffff')[int(w * 9) % 2], .3), .7)
            p.disc(0, 0, 76, p.shade(0, 70, 0, -70, [(0, '#c9705a'), (1, '#ffd9b0')]), edge=INK, ew=5)
            p.lamp(0, -10, 80, (1, .86, .5), .8)
            for k in range(3):
                p.box(-60 + 42 * k, -40, -38 + 42 * k, 44, '#fbe6d2', edge=INK, ew=2)
            for n in range(26):                                                       # the last streams
                a = n * .2417 * 2 * math.pi
                way = [(d * math.cos(a - (d - 70) / 420 + .1 * math.sin(d / 30 + t * 6)), d * math.sin(a - (d - 70) / 420)) for d in np.linspace(70, 760, 24)]
                p.line(way, '#4f9a90', 5 + 5 * (n % 3), .8)
                p.line(way, FOAM, 1.6, .8)
            land(p, True)
        things(f)
    mist(f, '#f0ead6', .34, -.1, .3, seed=5, drift=20)
    mist(f, '#f0ead6', .30, .72, 1.1, seed=3, drift=24)
    paper(f)
    word(f, 1, '65 ACRES', y=330, size=170, delay=share(f, 1, .62))


# --- line 3: down ---------------------------------------------------------------------------------------
DEEP = [('mud', 0, -24), ('clay', -24, -150), ('sand', -150, -290), ('gravel', -290, -400), ('blue', -400, -500), ('cap', -500, -590), ('salt', -590, -1790)]


@functools.lru_cache(None)
def deep(lit):
    return Art(-245, -1780, 245, 2, 2.7, lambda p: strata(p, DEEP, lit, -245, 245, 3.0, 13 + lit, 3.0), grain=.05)


def scene_down(f, i):
    t, u, n = f.t, f.since(2), f.q[2][1] - f.q[2][0]
    k = cl((u - .05) / (n - .25))
    y = mix(-130, -1330, k * k * (3 - 2 * k))
    f.view(0, y, 2.62)
    f.shake(5 * math.sin(math.pi * k))
    f.sky([(-60, '#ece4cb'), (240, '#c9cdb5')])
    with f.world() as p:
        whirl(p, 0, 0, 230, 62, t)
    f.art(deep(0))
    with beam(f, core(-104, 104, 4), warm='#fff0cf', glow=.2):
        f.art(deep(1))
        with f.world() as p:
            hall(p, -230, 230, -1300, -1375, t)
            hall(p, -230, 230, -1500, -1575, t)
            for q in (-1300, -1375, -1500, -1575):
                p.line([(-230, q), (230, q)], INK, 4)
                p.line([(-230, q - 1.4), (230, q - 1.4)], CHALK, .8)
            for x, w in ((58, 26),):                                                   # the shaft of the mine beside us
                p.box(x - w / 2, -1780, x + w / 2, 0, '#5a3a30')
                for q in np.arange(0, -1780, -22):
                    p.line([(x - w / 2, q), (x + w / 2, q)], '#a86a4a', 2.2)
                for s_ in (-1, 1):
                    p.line([(x + s_ * w / 2, 0), (x + s_ * w / 2, -1780)], INK, 3.6)
                    p.line([(x + s_ * w / 2, 0), (x + s_ * w / 2, -1780)], CHALK, .8)
                p.line([(x, 0), (x, -1780)], '#d9d6c4', 1.2)
            p.line([(-78, 4), (-78, -1300)], INK, 3.6, round_=False)                    # the line
            p.line([(-78, 4), (-78, -1300)], '#d9d6c4', 1.8, round_=False)
            for q in range(100, 1700, 100):                                             # depth marks
                p.line([(-104, -q), (-90, -q)], INK, 3)
    if not f.clean:
        for q in range(200, 1500, 100):
            if q != 1300 and abs(-q - f.cy) < 420:
                x, yy = f.px(-34, -q)
                if 1290 < yy < 1470:
                    continue
                f.s.text(f'{q:,} FT', x + 10, yy + 18, 50, INK, outline=.16, shadow=False)
        if abs(-1300 - f.cy) < 420:
            x, yy = f.px(-22, -1300)
            f.s.text('1,300 FT', x + 14, yy - 26, 78, INK, outline=.14, shadow=False)
    paper(f)
    back_ = cl((u - .1) / (n * .8))
    minutes = int(mix(655, 480, eo(back_)))
    clock(f, minutes)


def clock(f, minutes, y=300, a=1.):
    """The time of day, running backwards."""
    if f.clean:
        return
    f.s.pill(200, y - 120, 680, 172, mix_hex('#f1efe6', '#f1efe6', 0), .88 * a, 26)
    f.s.text(f'{minutes // 60}:{minutes % 60:02d} A.M.', 540, y + 14, 128, INK, a, outline=0, shadow=False, fit=620)


# --- line 4: the hall --------------------------------------------------------------------------------------
@functools.lru_cache(None)
def salt_room(lit):
    """A room 100 ft wide and 75 ft high, seen along its length; the vanishing point is (0, 20)."""
    def paint(p):
        at = lambda x, y, d: (x / d, 20 + (y - 20) / d)                               # d = 1 is the front plane
        if not lit:
            strata(p, [('salt', 150, -80)], 0, -64, 64, .42, 5, .6)
            return
        strata(p, [('salt', 150, -80)], 1, -64, 64, .42, 6, .6)
        L, R, T, B = -50, 50, 75, 0
        far = 5.2
        p.poly([at(L, B, 1), at(R, B, 1), at(R, B, far), at(L, B, far)], p.shade(0, 0, 0, 16, [(0, '#e9b896'), (1, '#ffe6c8')]))
        p.poly([at(L, T, 1), at(R, T, 1), at(R, T, far), at(L, T, far)], p.shade(0, 75, 0, 30, [(0, '#b9604c'), (1, '#f0ab84')]))
        for s_, c0, c1 in ((L, '#f3bd9a', '#fff0dc'), (R, '#d98f72', '#ffe0c0')):
            p.poly([at(s_, B, 1), at(s_, T, 1), at(s_, T, far), at(s_, B, far)], p.shade(s_, 0, s_ / far, 0, [(0, c0), (1, c1)]))
            for k in range(12):                                                         # bands of dirty salt
                y = 4 + k * 6.1
                way = [at(s_, y + 1.8 * math.sin(d * 5 + k), d) for d in np.linspace(1, far, 20)]
                p.line(way, '#c9785c', .55 - .02 * k, .6)
            for d0, d1 in ((1.25, 1.75), (2.2, 2.9), (3.5, 4.4)):                          # rooms that cross this one
                q = [at(s_, B, d0), at(s_, 62, d0), at(s_, 62, d1), at(s_, B, d1)]
                p.poly(q, p.shade(q[0][0], 0, q[2][0], 0, [(0, '#8a4038'), (1, '#d98c74')]), edge=INK, ew=.5 / d0 ** .5)
                w = [at(s_, B, d0), at(s_, 62, d0), at(s_ * 1.18, 58, d0 * 1.12), at(s_ * 1.18, B, d0 * 1.12)]
                p.poly(w, '#fbe6d2', .5)
        q = [at(L, B, far), at(R, B, far), at(R, T, far), at(L, T, far)]
        p.poly(q, p.shade(0, 30, 0, 16, [(0, '#e9a184'), (1, '#fff3df')]), edge=INK, ew=.25)
        p.box(-3.6, 16.2, 3.6, 25, '#8a4038', edge=INK, ew=.2)
        r = np.random.default_rng(4)
        for a, b in r.random((70, 2)):                                                   # tracks and loose salt
            d = 1 + 4 * a * a
            x, y = at(mix(L, R, b), B, d)
            p.disc(x, y, .5 / d, '#fff6ea', edge='#c9785c', ew=.10 / d, squash=.6)
        for x in (-17, -11, 13, 19):
            p.line([at(x, 0, 1), at(x * .8, 0, far)], '#c9785c', .5, .5)
        for x in (-22, 22):                                                              # lamps on the ceiling
            way = [at(x, T, d) for d in np.linspace(1, far, 12)]
            p.line(way, INK, .3)
            for d in (1.15, 1.5, 2.0, 2.7, 3.7):
                a, b = at(x, T - 2, d)
                p.lamp(a, b, 15 / d, (1, .88, .55), .55)
                p.disc(a, b, 1.5 / d, '#fffbe6', edge=INK, ew=.3 / d)
        for a, b in (((L, B), (L, T)), ((R, B), (R, T)), ((L, T), (R, T)), ((L, B), (R, B))):
            p.line([a, b], INK, 1.7)
            p.line([a, b], CHALK, .3)
    return Art(-60, -70, 60, 136, 11, paint, grain=.04)


def hauler(p, x, y, s=1., t=0.):
    """A dump truck with salt, 27 ft long, 13 high, driving left."""
    with p.at(x, y + .08 * abs(math.sin(t * 11)), 0, s):
        p.disc(0, 0, 15, '#7a4030', .4, squash=.08)
        p.poly(curve([(-3.4, 9.6), (1, 12.8), (6, 14.4), (11, 12.6), (13, 10)], 7), '#fffaf2', edge=INK, ew=.4)
        lay(p, [(-5, 10.6), (13.6, 10.8), (12, 4.2), (-1.6, 4.2)], [(0, '#f0b03a'), (1, '#b8691f')], (0, 10.8, 0, 4), .45)
        for a in (0, 3.6, 7.2, 10.6):
            p.line([(a, 10.4), (a + .2, 4.5)], '#8a4c18', .35)
        p.poly([(-13.4, 10.4), (-5, 10.6), (-5.2, 9.6), (-13.4, 9.6)], '#c98527', edge=INK, ew=.35)
        lay(p, [(-12.6, 9.4), (-6, 9.4), (-5, 3.4), (-13.6, 3.4), (-13.6, 6.2)], [(0, '#f7c35a'), (1, '#c07a24')], (0, 9.4, 0, 3), .45)
        p.poly([(-12.2, 8.9), (-7.4, 8.9), (-7.2, 6.4), (-12.9, 6.4)], '#4f8f8c', edge=INK, ew=.3)
        miner(p, -9.2, 4.0, 5.0, '#3f6a6a', face=-1, lamp=False)
        p.box(-14, 2.4, 12, 3.8, '#4a3a30', edge=INK, ew=.35)
        for a in (-9.4, 7.6):
            p.disc(a, 2.7, 2.7, '#33302a', edge=INK, ew=.45)
            p.disc(a, 2.7, 1.25, '#e9dfc4', edge=INK, ew=.3)
            for k in range(6):
                an = k * math.pi / 3 + t * 3
                p.line([(a, 2.7), (a + 1.1 * math.cos(an), 2.7 + 1.1 * math.sin(an))], INK, .2)
        p.lamp(-14, 5, 10, (1, .92, .65), .6)
        p.disc(-13.8, 5, .55, '#fffbe6', edge=INK, ew=.2)


def scene_hall(f, i):
    t, u = f.t, f.since(3)
    f.view(0, 35 - 1.0 * u, 9.9 + .25 * u)
    f.art(salt_room(0))
    x0, x1 = -39 - 1.2 * u, 39 + 1.2 * u
    with beam(f, core(x0, x1), warm='#fff0cf', glow=.2):
        f.art(salt_room(1))
        with f.world() as p:
            for a, b, s_, st in ((-6.5, 14.6, .30, 0), (4.4, 13.4, .38, 1.3)):
                hauler(p, a + .4 * u, b, s_, t + st)
            hauler(p, 11 - 2.6 * u, 2.2, .98, t)
            for a, b, h, c in ((-31, 1.6, 5.8, '#3f6a6a'), (-27.6, 2.4, 5.6, '#d9822b'), (28, 5.4, 4.6, '#a5402c')):
                miner(p, a, b, h, c, step=.25 * math.sin(t * 5 + a), face=1 if a < 0 else -1)
            k = f.k(3, share(f, 3, .5), .5)
            if k > 0:                                                                    # how high
                y = 75 * k
                p.line([(-35.5, .8), (-35.5, y)], INK, 1.1)
                p.line([(-35.5, .8), (-35.5, y)], CHALK, .45)
                for q in ((.8, 1), (y, -1)):
                    p.line([(-37.4, q[0] + 2.6 * q[1]), (-35.5, q[0]), (-33.6, q[0] + 2.6 * q[1])], INK, 1.1)
                    p.line([(-37.4, q[0] + 2.6 * q[1]), (-35.5, q[0]), (-33.6, q[0] + 2.6 * q[1])], CHALK, .45)
    paper(f)
    word(f, 3, '75 FEET', y=330, size=170, delay=share(f, 3, .5))


# --- line 5: the stream ----------------------------------------------------------------------------------------
def tunnel(p, lit, t):
    """The station at 1,300 ft. The floor at the front is y = 0."""
    k = (lambda c: c) if lit else (lambda c: mix_hex(c, '#5d5b62', .74))
    p.box(-9, -9, 9, 14, p.shade(0, 12, 0, 0, [(0, k('#c9705a')), (1, k('#f7cfae'))]))
    for n in range(13):
        y = .3 + n * .8
        p.line([(x, y + .12 * math.sin(x * 1.7 + n) + .06 * math.sin(x * 4 + n)) for x in np.linspace(-9, 9, 50)], k('#d98c74' if n % 2 else '#fbe6d2'), .10 + .04 * (n % 3), .7)
    for d, a in ((1.0, 3.25), (1.5, 2.2), (2.2, 1.55)):                                    # timber frames, deeper and deeper
        h = 2.0 + 6.0 / d
        w = 3.1 / d
        q = [(-.9 - w, 1.9), (-.9 - w, h), (-.9 + w, h), (-.9 + w, 1.9)]
        p.poly(q, k(('#a8503f', '#7a332e', '#4a2024')[int(d > 1.2) + int(d > 2)]))
        for z0 in (q[0:2], q[1:3], q[2:4]):
            p.line(z0, INK, .52 / d)
            p.line(z0, k('#b98a55'), .36 / d)
        p.lamp(-.9, h - .5 / d, 2.0 / d, (1, .88, .55), .7 if lit else .25)
        p.disc(-.9, h - .45 / d, .14 / d, '#fffbe6' if lit else k('#fffbe6'), edge=INK, ew=.03)
    p.poly([(-9, 1.95), (9, 1.95), (9, -9), (-9, -9)], p.shade(0, 2, 0, -5, [(0, k('#b98a5c')), (.4, k('#8a6242')), (1, k('#4f3a2e'))]))      # mud
    for n in range(46):
        y = 1.9 - 6.2 * (n / 46) ** 1.3
        x = (n * 2.37 + t * (1.0 + .5 * (1.9 - y))) % 14 - 7
        q = .25 + .26 * (1.9 - y)
        p.line(curve([(x - q, y), (x, y + .07 + .02 * q), (x + q, y - .03)], 5, False), k('#f0d9b4' if n % 3 else '#6d4a34'), .035 + .02 * (1.9 - y), .85)


def drum(p, x, y, s, turn, tone, lit, t, n=0):
    k = (lambda c: c) if lit else (lambda c: mix_hex(c, '#5d5b62', .74))
    y += .10 * s * math.sin(t * 3.1 + n * 2)
    with p.at(x, y, turn + 5 * math.sin(t * 2.3 + n), s):
        lay(p, [(-1.45, -.95), (1.45, -.95), (1.45, .95), (-1.45, .95)], [(0, k(mix_hex(tone, '#ffffff', .35))), (.5, k(tone)), (1, k(mix_hex(tone, '#1c1a16', .45)))], (0, .95, 0, -.95), .08)
        for a in (-.5, .5):
            p.box(a - .07, -1.0, a + .07, 1.0, k(mix_hex(tone, '#ffffff', .2)), edge=INK, ew=.05)
        p.disc(1.45, 0, .95, k(mix_hex(tone, '#ffffff', .2)), edge=INK, ew=.08, squash=1)
        p.disc(1.45, 0, .78, k(tone), edge=INK, ew=.04)
        p.disc(1.7, .4, .14, k('#e9dfc4'), edge=INK, ew=.04)
    p.poly(curve([(x - 2.1 * s, y - .35 * s), (x - .8 * s, y - .1 * s), (x + .9 * s, y - .18 * s), (x + 2.6 * s, y - .4 * s), (x + 1.4 * s, y - 1.3 * s), (x - 1.4 * s, y - 1.3 * s)], 6), k('#8a6242'))
    p.line(curve([(x - 2.1 * s, y - .35 * s), (x - .8 * s, y - .1 * s), (x + .9 * s, y - .18 * s), (x + 2.6 * s, y - .4 * s)], 6, False), k('#f0d9b4'), .09 * s)


def scene_stream(f, i):
    t, u = f.t, f.since(4)
    f.view(.1, 3.1, 118 + 5 * u)
    pos = [(-2.3 + .20 * u, 1.62, .42, 12, '#c9a23e'), (.2 + .3 * u, 1.25, .62, -14, '#4f8f8c'), (-2.2 + .5 * u, .15, .98, 9, RUSTY)]

    def all_(lit):
        with f.world() as p:
            tunnel(p, lit, t)
            for n, (x, y, s_, a, c) in enumerate(pos):
                drum(p, x, y, s_, a, c, lit, t, n)
            back(p, 2.05, -.75, 6.2, lit=lit, arm=.0)
            for q, c in ((.62, '#8a6242'), (.60, '#f0d9b4')):                             # the mud around his knees
                way = curve([(1.0, 1.02), (1.6, 1.16), (2.1, 1.08), (2.7, 1.16), (3.2, .98)], 6, False)
                if q == .62:
                    p.poly(way + [(3.4, -1.4), (.8, -1.4)], c if lit else mix_hex(c, '#5d5b62', .74))
                else:
                    p.line(way, c if lit else mix_hex(c, '#5d5b62', .74), .07)
    all_(False)
    x = -.55 + .30 * u
    with beam(f, core(x - 2.5, x + 2.5), warm='#fff0cf', glow=.2):
        all_(True)
    paper(f)
    clock(f, 480) if u < share(f, 4, .52) else word(f, 4, 'TWO FEET DEEP', size=130, delay=share(f, 4, .52))


# --- line 6: three flashes ----------------------------------------------------------------------------------------
def flash(u):
    """Lamps on or off: three times dark."""
    return 0. if any(a < u < a + .22 for a in (.30, .78, 1.26)) else 1.


def scene_flash(f, i):
    t, u, half = f.t, f.since(5), share(f, 5, .60)
    on = flash(u)
    if u < half:
        f.view(.05, .25, 262)
        f.shake(3 * (1 - on))
        pull = 0. if on else 1.

        def box(p, lit):
            k = (lambda c: c) if lit else (lambda c: mix_hex(c, '#33343c', .78))
            p.box(-3, -5, 3, 5, p.shade(0, 4, 0, -4, [(0, k('#e09a7c')), (1, k('#fbe0c8'))]))
            for n in range(14):
                y = -4 + n * .62
                p.line([(x, y + .05 * math.sin(x * 4 + n)) for x in np.linspace(-3, 3, 30)], k('#c9785c' if n % 2 else '#fff3e4'), .05, .6)
            for x in (-.55, .55):                                                            # pipes with the cables
                p.line([(x, 1.2), (x, 5)], INK, .24)
                p.line([(x, 1.2), (x, 5)], k('#8a948c'), .17)
                p.line([(x, -1.2), (x, -5)], INK, .24)
                p.line([(x, -1.2), (x, -5)], k('#8a948c'), .17)
            lay(p, [(-1.15, -1.3), (1.15, -1.3), (1.15, 1.35), (-1.15, 1.35)], [(0, k('#5f8a86')), (1, k('#33524f'))], (0, 1.3, 0, -1.3), .05)
            for a in (-1, 1):
                for b in (-1, 1):
                    p.disc(a * 1.03, .02 + b * 1.2, .05, k('#d9d6c4'), edge=INK, ew=.018)
            p.box(-.98, -1.12, .98, .98, k('#f4ead0'), edge=INK, ew=.03)
            for x in (-.6, 0, .6):                                                            # three copper blades
                p.box(x - .15, .55, x + .15, .85, k('#c9753a'), edge=INK, ew=.025)
                p.box(x - .15, -.95, x + .15, -.62, k('#c9753a'), edge=INK, ew=.025)
                a = math.radians(mix(90, 28, pull))
                tip = (x + .0, -.72 + 1.42 * math.sin(a))
                p.line([(x, -.72), tip], INK, .22)
                p.line([(x, -.72), tip], k('#f0a35c'), .14)
            y = -.72 + 1.0 * math.sin(math.radians(mix(90, 28, pull)))
            p.box(-.82, y - .09, .82, y + .09, k('#7a3626'), edge=INK, ew=.03, r=.05)
            hx, hy = .98, y                                                                   # the handle, the glove
            p.line([(.8, y), (1.35, y)], INK, .20)
            p.line([(.8, y), (1.35, y)], k('#33302a'), .13)
            limb(p, [(3.2, -1.9), (2.2, -.7 + .4 * y), (1.52, hy - .02)], [.95, .78, .50], k('#e8953c'), k('#9a4f22'), .045)
            lay(p, curve([(1.62, hy + .27), (1.28, hy + .33), (1.0, hy + .24), (.98, hy - .22), (1.28, hy - .32), (1.62, hy - .27)], 7), [(0, k('#d9b878')), (1, k('#8a6a3a'))], (0, hy + .3, 0, hy - .3), .04)
            for n in range(3):
                p.line([(1.0, hy + .12 - .12 * n), (1.3, hy + .13 - .12 * n)], INK, .025)
        with f.world() as p:
            box(p, False)
        if on:
            with beam(f, core(-1.42, 1.36), warm='#fff0cf', glow=.24):
                with f.world() as p:
                    box(p, True)
                    p.lamp(0, 2.6, 3.4, (1, .92, .65), .35)
        else:
            with f.world() as p:
                for k in range(9):                                                              # sparks
                    a = k * .7 + t * 30
                    p.line([(-.6 + .6 * (k % 3), .55), (-.6 + .6 * (k % 3) + .3 * math.cos(a), .55 + .3 * math.sin(a))], '#fffbe6', .035)
            f.veil('#1f2026', .34)
        count = sum(u > a for a in (.30, .78, 1.26))
        paper(f)
        if count:
            word(f, 5, f'{count}', y=360, size=270, delay=0)
        return
    # the whole mine: everybody runs for the shaft
    v = u - half
    f.view(0, -1390, 2.75 + .10 * v)
    f.art(deep(0), 0, 0)
    lamps = 1. if flash(v % 1.0 + .1) else 0.
    with beam(f, core(-132, 132), warm='#fff0cf', glow=.2):
        f.art(deep(1))
        with f.world() as p:
            for roof, floor, wet in ((-1000, -1099, 0.), (-1300, -1375, .22 + .05 * v), (-1500, -1575, 0.)):
                hall(p, -230, 230, roof, floor, t, lamps=lamps > 0, flood=wet)
                if not lamps:
                    p.box(-230, floor, 230, roof, '#4a2024', .5)
                for q in (roof, floor):
                    p.line([(-230, q), (230, q)], INK, 4)
                    p.line([(-230, q - 1.4), (230, q - 1.4)], CHALK, .8)
            p.box(-17, -1790, 17, -500, '#5a3a30')
            for q in np.arange(-520, -1790, -26):
                p.line([(-17, q), (17, q)], '#a86a4a', 2.4)
            for s_ in (-1, 1):
                p.line([(s_ * 17, -500), (s_ * 17, -1790)], INK, 4)
                p.line([(s_ * 17, -500), (s_ * 17, -1790)], CHALK, .8)
            cage(p, 0, -1366, 3.0, 0, t, simple=True)
            for floor, base in ((-1375, 0), (-1575, 3)):
                for k in range(9):
                    s_ = -1 if (k + base) % 2 else 1
                    x = s_ * max(20, 36 + 17 * k - 34 * v)
                    miner(p, x, floor + 6, 31, ('#d9822b', '#3f6a6a', '#a5402c')[k % 3], step=1.0 * math.sin(t * 11 + k), face=-s_, arms=.3)
    paper(f)
    word(f, 5, 'GET OUT', y=330, size=180, delay=half)


# --- line 7: the cage ------------------------------------------------------------------------------------------------
def cage(p, x, y, s, trip, t, simple=False):
    """A steel mine cage, 7 ft wide and 8 high."""
    with p.at(x, y, 0, s):
        p.box(-3.5, 0, 3.5, 8, '#f3bd8a' if not simple else '#e9b896', edge=INK, ew=.3)
        if not simple:
            for row, (yy, h) in enumerate(((.9, 5.7), (.35, 5.9))):
                for k in range(5 - row):
                    a = -2.5 + k * 1.25 + row * .62
                    back(p, a, yy, h, tone=(('#d9822b', '#8a4a20'), ('#4f8f8c', '#2b5552'), ('#b0522f', '#6a2c1c'))[(k + row + trip) % 3], belt=False)
                    p.lamp(a, yy + h * .97, 1.0, (1, .92, .6), .5)
        for a in np.arange(-3.5, 3.6, 1.0):
            p.line([(a, 0), (a, 3.4)], INK, .22)
            p.line([(a, 0), (a, 3.4)], '#d9a23e', .11)
        for b in (0, 3.4, 8):
            p.line([(-3.6, b), (3.6, b)], INK, .52)
            p.line([(-3.6, b), (3.6, b)], '#d9a23e', .30)
        for a in (-3.5, 3.5):
            p.line([(a, 0), (a, 8)], INK, .52)
            p.line([(a, 0), (a, 8)], '#d9a23e', .30)
        p.poly([(-3.7, 8.1), (3.7, 8.1), (1.0, 9.6), (-1.0, 9.6)], '#c0603f', edge=INK, ew=.26)
        p.line([(0, 9.6), (0, 60)], INK, .30)
        p.line([(0, 9.6), (0, 60)], '#d9d6c4', .13)


def scene_cage(f, i):
    t, u, n = f.t, f.since(6), f.q[6][1] - f.q[6][0]
    trip = min(3, int(4 * cl((u + .05) / (n * .92))))
    f.view(0, 4.6, 104)
    f.shake(2)
    run = t * 17

    def rock(p, lit):
        c = LAYERS['salt'][lit]
        p.box(-9, -9, 9, 16, c)
        for k in range(9):
            x = -8.4 + k * 2.1
            p.line([(x + .5 * math.sin((y - run) * .5 + k) + .2 * math.sin((y - run) * 1.3 + k), y) for y in np.linspace(-9, 16, 60)], ('#d99a80', '#c9785c')[k % 2] if lit else '#75706a', .22 + .1 * (k % 3), .6)
        for k in range(70):
            y = (k * 1.317 - run) % 25 - 9
            x = (k * 2.71) % 18 - 9
            p.poly([(x - .16, y), (x, y + .16), (x + .16, y), (x, y - .16)], '#fff6ea' if lit else '#a9a398', .7)
    with f.world() as p:
        rock(p, False)
    with beam(f, core(-4.45, 4.45), warm='#fff0cf', glow=.22):
        with f.world() as p:
            p.box(-9, -9, 9, 16, p.shade(-4.4, 0, 4.4, 0, [(0, '#8a4438'), (.5, '#c9785c'), (1, '#8a4438')]))
            for k in range(7):                                                               # shaft timbers rush past
                y = (k * 4.0 - run) % 28 - 10
                p.box(-4.5, y, 4.5, y + .7, '#7a4a34', edge=INK, ew=.1)
                p.line([(-4.4, y + .56), (4.4, y + .56)], '#d9a070', .08)
            for s_ in (-1, 1):
                p.box(s_ * 4.05 - .2, -9, s_ * 4.05 + .2, 16, '#a8703c', edge=INK, ew=.1)
            p.lamp(0, 4.4, 8, (1, .88, .55), .5)
            cage(p, .05 * math.sin(t * 7), .35, 1.0, trip, t)
            q = [(x, -4.6 + .3 * u + .14 * math.sin(x * 2 + t * 6)) for x in np.linspace(-5, 5, 40)]           # the water follows
            p.poly(q + [(5, -9), (-5, -9)], '#3f8f8c')
            p.line(q, FOAM, .16)
            p.lamp(0, 12, 6, (1, .96, .8), .5)
    paper(f)
    if u < n * .60:
        word(f, 6, f'TRIP {min(4, 1 + int(4 * cl(u / (n * .58))))}', y=330, size=170, delay=0)
    else:
        word(f, 6, 'EVERYBODY OUT', y=330, size=130, delay=n * .60)


# --- lines 8 and 9: the rig --------------------------------------------------------------------------------------------
DAWN = [(-30, '#e9dcc8'), (18, '#efd9c4'), (70, '#d3c0b4'), (150, '#a5a39c'), (260, '#7f8780')]


def water(f, t, horizon=16., tone=('#cfcdb8', '#7f8c74')):
    with f.world() as p:
        p.box(-300, 0, 300, horizon, p.shade(0, horizon, 0, 0, [(0, tone[0]), (1, tone[1])]))
        for k in range(30):
            y = horizon * (1 - (k / 30) ** .7)
            x = (k * 47 + t * 3) % 260 - 130
            q = 3 + (horizon - y) * .8
            p.line([(x - q, y), (x + q, y)], FOAM if k % 3 else '#64795a', .22 + .03 * (horizon - y), .6)


@functools.lru_cache(None)
def bed(lit):
    return Art(-110, -170, 110, 1, 9, lambda p: strata(p, [('mud', -10.5, -34), ('clay', -34, -72), ('sand', -72, -108), ('gravel', -108, -170)], lit, -110, 110, .8, 21 + lit, .7), grain=.05)


def scene_rig(f, i):
    t, u = f.t, f.since(7)
    f.view(0, 62 + 1.0 * u, 6.35 + .10 * u)
    f.sky(DAWN)
    with f.world() as p:
        p.lamp(26, 40, 90, '#fff3dc', .7)
    for x, s_, sd in ((-88, 1.0, 1), (-62, .72, 2), (70, .85, 3), (94, 1.1, 1), (40, .5, 2)):
        f.art(cypress(seed=sd), x, 12, scale=s_, a=.8, tone=(1.12, 1.06, 1.04))
    mist(f, '#f0e4d2', .8, .15, .72, seed=5, drift=16)
    water(f, t)
    f.art(barge('#5f8a86', 1), 78, 5, 0, scale=.62, tone=(.95, .92, .9))
    grey = (.86, .86, .86)

    def works(p, stuck):
        hoist(p, 74 + 1.2 * math.sin(t * 2.2) * (1 - stuck))
        for a, c, st in ((-7, '#d9822b', .1), (6.5, '#3f6a6a', 0), (12, '#a5402c', .2)):
            miner(p, a, 25, 5.8, c, step=st, face=1 if a < 0 else -1, arms=.5)
    f.art(rig(), tone=grey)
    with f.world() as p:
        works(p, 0)
    mist(f, '#f0e4d2', .42, .25, .85, seed=9, drift=22)
    f.art(bed(0))
    with f.world() as p:
        q = [(x, .3 * math.sin(x * .3 + t * 2.4)) for x in np.linspace(-110, 110, 90)]
        p.poly(q + [(110, -10.5), (-110, -10.5)], '#64806c', .82)
        p.line(q, FOAM, .5)
    stuck = f.k(7, share(f, 7, .72), .2)
    with beam(f, core(-28.5, 28.5), warm='#fff0cf', glow=.2):
        f.sky([(-30, '#fbeeda'), (60, '#f7d9bd'), (170, '#e2c3ac')])
        with f.world() as p:
            p.lamp(12, 40, 60, '#fffbe8', .6)
        water(f, t, tone=('#e9e2c8', '#93a888'))
        f.art(rig())
        with f.world() as p:
            works(p, 0)
        f.art(bed(1))
        with f.world() as p:
            p.poly([(-110, 0), (110, 0), (110, -10.5), (-110, -10.5)], '#5fa39a', .75)
            p.line([(x, .3 * math.sin(x * .3 + t * 2.4)) for x in np.linspace(-110, 110, 90)], FOAM, .5)
            jolt = .5 * math.sin(t * 40) * stuck * math.exp(-2 * max(0, f.since(7, share(f, 7, .72))))
            p.line([(jolt, 24), (jolt * .5, -170)], INK, 1.9)
            p.line([(jolt, 24), (jolt * .5, -170)], '#d9d6c4', 1.1)
            for k in range(8):                                                              # the pipe turns until it sticks
                y = -4 - k * 8 - (t * 6 * (1 - stuck)) % 8
                p.line([(-.55, y), (.55, y + 1.0)], '#7d8580', .3)
    paper(f)
    clock(f, int(mix(480, 280, eo(cl(u / (share(f, 7, .5)))))))


def scene_tilt(f, i):
    t, u, half = f.t, f.since(8), share(f, 8, .30)
    if u < half:                                                                             # very close: the gauge that weighs the pipe
        f.view(0, .2, 86)
        pops = [.18, .55, .92]
        kick = max([math.exp(-9 * (u - a)) * (u > a) for a in pops])
        f.shake(12 * kick)
        level = .20 + .66 * eo(cl((u - .05) / 1.0)) + .06 * kick

        def dial(p, lit):
            k = (lambda c: c) if lit else (lambda c: mix_hex(c, '#6d6f68', .72))
            p.box(-9, -13, 9, 13, p.shade(0, 12, 0, -12, [(0, k('#c0603f')), (1, k('#7a3626'))]))
            for y in (-9.6, 9.8):
                p.box(-9, y - .5, 9, y + .5, k('#8a3f2c'), edge=INK, ew=.1)
                for x in np.arange(-8.4, 9, 1.4):
                    p.disc(x, y, .2, k('#e9a184'), edge=INK, ew=.05)
            p.disc(.25, -.35, 5.9, '#3a221c', .4)
            p.disc(0, 0, 5.75, k('#4f4c42'), edge=INK, ew=.26)
            p.disc(0, 0, 5.2, k('#d9a23e'), edge=INK, ew=.12)
            p.disc(0, 0, 4.75, k('#fbf4e2'), edge=INK, ew=.12)
            a0, a1 = math.radians(218), math.radians(-38)
            p.line([(4.05 * math.cos(a), 4.05 * math.sin(a)) for a in np.linspace(mix(a0, a1, .74), a1, 20)], k('#a5402c'), .55, round_=False)
            for n in range(26):
                a = mix(a0, a1, n / 25)
                r0 = 3.65 if n % 5 == 0 else 4.0
                p.line([(r0 * math.cos(a), r0 * math.sin(a)), (4.4 * math.cos(a), 4.4 * math.sin(a))], INK, .16 if n % 5 == 0 else .08)
            a = mix(a0, a1, level)
            p.line([(-1.1 * math.cos(a), -1.1 * math.sin(a)), (3.9 * math.cos(a), 3.9 * math.sin(a))], INK, .42)
            p.line([(-1.0 * math.cos(a), -1.0 * math.sin(a)), (3.8 * math.cos(a), 3.8 * math.sin(a))], k('#a5402c'), .24)
            p.disc(0, 0, .55, k('#4f4c42'), edge=INK, ew=.12)
            for x in (-6.7, 6.7):
                p.line([(x, 13), (x, -13)], INK, .9)
                p.line([(x, 13), (x, -13)], k('#aab3ab'), .6)
        with f.world() as p:
            dial(p, False)
        with beam(f, core(-4.6, 4.6), warm='#fff0cf', glow=.2):
            with f.world() as p:
                dial(p, True)
                p.poly([(-3.6, 1.2), (-1.6, 3.9), (-.6, 3.9), (-2.9, .8)], '#ffffff', .35)
        a0, a1 = math.radians(218), math.radians(-38)
        for n in range(6):
            a = mix(a0, a1, n / 5)
            print_(f, str(n * 100), 2.95 * math.cos(a), 2.95 * math.sin(a) - .2, .62, '#12201d')
        print_(f, '1,000 POUNDS', 0, -2.55, .50, '#12201d')
        paper(f)
        if u > pops[0]:
            word(f, 8, 'POP', y=330, size=200 * (1 + .25 * kick), delay=0)
        return
    v = u - half
    lean = 5 + 13 * ss(cl(v / 2.6)) + .8 * math.sin(t * 5)
    f.view(4, 46, 7.6)
    f.shake(2.4)
    f.sky([(-30, '#e9dcc8'), (20, '#f3e2cb'), (90, '#d9cdb9'), (190, '#a9ab9d')])
    with f.world() as p:
        p.lamp(-20, 40, 90, '#fff8e4', .7)
    for x, s_, sd in ((-74, 1.0, 1), (48, .72, 2), (66, .95, 3)):
        f.art(cypress(seed=sd), x, 13, scale=s_, a=.8, tone=(1.12, 1.09, 1.05))
    mist(f, '#f3ead8', .75, .15, .72, seed=5, drift=16)
    water(f, t, tone=('#d9d6c0', '#8a9a7c'))
    f.art(rig(), 4, -1 - .8 * v, lean, tone=(.88, .87, .86), pivot=(10, 0))
    mist(f, '#f3ead8', .35, .3, .8, seed=9, drift=22)
    f.art(bed(0))
    with f.world() as p:
        p.poly([(-110, 0), (110, 0), (110, -10.5), (-110, -10.5)], '#64806c', .82)
    with beam(f, core(-37, 11), warm='#fff0cf', glow=.2):
        f.sky([(-30, '#fff3df'), (60, '#f9e3c4'), (170, '#e2d0b0')])
        water(f, t, tone=('#ece6cc', '#98ad8c'))
        f.art(rig(), 4, -1 - .8 * v, lean, pivot=(10, 0))
        f.art(bed(1))
        with f.world() as p:
            p.poly([(-110, 0), (110, 0), (110, -10.5), (-110, -10.5)], '#5fa39a', .75)
            p.line([(-6, 0), (-6, -170)], INK, 1.9)
            p.line([(-6, 0), (-6, -170)], '#d9d6c4', 1.1)
            for k in range(14):                                                               # the lake begins to run down along it
                y = -10 - ((k * 9.3 + t * 42) % 120)
                p.line([(-6 + (1.7 if k % 2 else -1.7), y), (-6 + (1.7 if k % 2 else -1.7), y - 7)], '#4f9a90', 1.0)
    with f.world() as p:                                                                      # the boat with the crew
        x, y = 8 + 7.5 * v, -3.6 + .3 * math.sin(t * 5)
        for k, c in enumerate(('#d9822b', '#3f6a6a', '#a5402c', '#d9822b', '#c9a23e', '#3f6a6a', '#a5402c')):
            miner(p, x - 11 + k * 3.7, y + 1.0, 9.0, c, face=1, arms=.25 + .25 * (k % 2), step=.05)
        lay(p, curve([(x - 17, y + 5.4), (x - 16, y - .6), (x + 14, y - .6), (x + 21, y + 6.4), (x + 8, y + 5.0)], 6), [(0, '#f4ead0'), (1, '#a08a66')], (0, y + 6, 0, y), .5)
        p.line([(x - 16.4, y + 3.4), (x + 17, y + 3.6)], '#a5402c', .9)
        p.box(x - 20.4, y + .6, x - 16.6, y + 6.8, '#33524f', edge=INK, ew=.4, r=.6)
        for k in range(9):
            p.disc(x - 20 - k * 3.1, y - .4 + math.sin(k + t * 9), 1.9 - .15 * k, FOAM, .9)
        q = [(a, .5 * math.sin(a * .3 + t * 2.4) - 3.0) for a in np.linspace(-110, 110, 90)]
        p.poly(q + [(110, -9), (-110, -9)], '#64806c', .72)
        p.line(q, FOAM, .55)
    paper(f)


# --- line 10: the clue ------------------------------------------------------------------------------------------------------
def scene_line(f, i):
    t, u, half = f.t, f.since(9), share(f, 9, .48)
    if u < half:
        k = f.k(9, .15, .5)
        f.view(DRILL + 34 - 16 * eo(cl(u / 1.6)), -80 - 12 * u, 3.0 + .55 * u)
        f.sky([(y, c) for y, c in SKY])
        with f.world() as p:
            p.lamp(DRILL, 112, 190, '#fffbe8', .7)
            p.box(-330, 0, 260, 101, p.shade(0, 100, 0, 0, [(0, '#dcdcc2'), (1, '#7d8c69')]))
        shore(f, 100)
        f.art(cypress(seed=2), -196, 20, scale=1.0)
        f.art(rig(), DRILL, 6, 4, scale=.92)
        for x in (-430, 0):
            f.art(ground(0), x)
        with f.world() as p:
            p.poly([(-430, 1.5), (230, 1.5), (230, -9), (-430, -9)], '#5f7f70')
        w = 62
        with beam(f, core(DRILL - w, DRILL + w, 3), warm='#fff0cf', glow=.2):
            for x in (-430, 0):
                f.art(ground(1), x)
            with f.world() as p:
                p.poly([(-430, 1.5), (230, 1.5), (230, -9), (-430, -9)], '#5fa39a')
                hall(p, -430, 230, ROOF, FLOOR, t)
                for y in (ROOF, FLOOR):
                    p.line([(-430, y), (230, y)], INK, 4.2)
                    p.line([(-430, y - 1.2), (230, y - 1.2)], CHALK, .8)
        for y in np.linspace(0, ROOF, 9):
            clue(f, DRILL, y, 9, k)
        with f.world() as p:
            q = [(DRILL, 12), (DRILL, mix(12, ROOF, 1))]
            p.line(q, INK, 5.0, round_=False)
            p.line(q, '#d9d6c4', 2.6, round_=False)
            if k > 0:
                p.line([(DRILL, 12), (DRILL, mix(12, ROOF, k))], CLUE, 2.8, round_=False)
        paper(f)
        return
    v = u - half                                                                                # as wide as a hand is long, twice: units are inches
    f.view(0, 0, 41 + 2.0 * v)
    r = 7.375

    def hole(p, lit):
        if lit:
            p.box(-20, -30, 20, 30, LAYERS['salt'][1])
        else:
            p.box(-20, -30, 20, 30, LAYERS['salt'][0])
        q = np.random.default_rng(6)
        for n in range(9):
            x = -19 + n * 4.6
            p.line([(x + 1.1 * math.sin(y * .22 + n) + .5 * math.sin(y * .7 + n), y) for y in np.linspace(-30, 30, 70)], ('#d99a80', '#c9785c')[n % 2] if lit else '#75706a', .5 + .3 * (n % 3), .6)
        for a, b, w in q.random((170, 3)):
            x, y, s_ = a * 40 - 20, b * 56 - 28, .25 + .7 * w
            p.poly([(x - s_, y), (x, y + s_), (x + s_, y), (x, y - s_)], '#fffaf2' if lit else '#a9a398', .55, edge='#e2b39c' if lit else None, ew=.05)
        side = lambda s_: [(s_ * (r + .16 * math.sin(y * 1.3 + s_) + .10 * math.sin(y * 3.1)), y) for y in np.linspace(-30, 30, 90)]
        a, b = side(-1), side(1)
        p.poly(a + b[::-1], p.shade(-r, 0, r, 0, [(0, '#2b5552'), (.5, '#4f9a90'), (1, '#2b5552')]) if lit else '#4f544c')
        for s_ in (a, b):
            p.line(s_, INK, .62)
            p.line(s_, CLUE if lit else '#a9a398', .34)
        for n in range(34):                                                                       # drilling mud and salt crumbs on their way up
            x = -6.6 + (n * 2.93) % 13.2
            y = (n * 3.7 + t * 9) % 56 - 28
            if abs(x) > 2.9:
                p.disc(x, y, .16 + .12 * (n % 3), '#fffaf2' if lit else '#a9a398', .85)
        lay(p, [(-2.25, -30), (2.25, -30), (2.25, 30), (-2.25, 30)], [(0, '#7d8580'), (.35, '#e9ebe2'), (1, '#5f6864')] if lit else [(0, '#6d716a'), (1, '#565a54')], (-2.25, 0, 2.25, 0), .26)
        for y0 in ((-11 + 2 * v) % 30 - 8,):                                                       # a joint of the pipe
            lay(p, [(-3.2, y0), (3.2, y0), (3.2, y0 + 7), (-3.2, y0 + 7)], [(0, '#8a948c'), (.35, '#fbfcf4'), (1, '#64706a')] if lit else [(0, '#747870'), (1, '#5a5e58')], (-3.2, 0, 3.2, 0), .28)
            for k in range(3):
                p.line([(-3.1, y0 + 3.1 + .35 * k), (3.1, y0 + 3.1 + .35 * k)], INK, .09)
    with f.world() as p:
        hole(p, False)
    for y in (-14, -5, 4, 13):
        for x in (-r, r):
            clue(f, x, y, 2.4, 1.)
    with beam(f, core(-9.6, 9.6), warm='#fff0cf', glow=.18):
        with f.world() as p:
            hole(p, True)
            k = eo(cl(v / .4))
            p.box(-r, 8.6, r, 8.75, INK, k)
            for s_ in (-1, 1):
                p.line([(0, 9.4), (s_ * (r - .3) * k, 9.4)], INK, .62)
                p.line([(s_ * ((r - .3) * k - 1.1), 10.2), (s_ * (r - .3) * k, 9.4), (s_ * ((r - .3) * k - 1.1), 8.6)], INK, .62)
                p.line([(0, 9.4), (s_ * (r - .3) * k, 9.4)], CHALK, .26)
                p.line([(s_ * ((r - .3) * k - 1.1), 10.2), (s_ * (r - .3) * k, 9.4), (s_ * ((r - .3) * k - 1.1), 8.6)], CHALK, .26)
    paper(f)
    word(f, 9, 'UNDER 15 INCHES', y=330, size=130, delay=half + .05)


# --- line 11: salt in water ------------------------------------------------------------------------------------------------------
def scene_melt(f, i):
    t, u, n = f.t, f.since(10), f.q[10][1] - f.q[10][0]
    g = ss(cl((u - .2) / (n - .1)))
    f.view(0, 0, 46)
    f.shake(1.5 + 3 * g)
    half = lambda y: mix(.62, 4.9 + .9 * math.sin(y * .55 + 1) - .10 * y, g) + (.10 + .34 * g) * math.sin(y * 1.9 + 2) + .14 * g * math.sin(y * 4.3)

    def salt(p, lit):
        p.box(-14, -24, 14, 24, LAYERS['salt'][lit])
        for k in range(12):
            x = -13 + k * 2.3
            p.line([(x + .7 * math.sin(y * .33 + k) + .3 * math.sin(y + k), y) for y in np.linspace(-24, 24, 80)], ('#d99a80', '#c9785c')[k % 2] if lit else '#75706a', .26 + .2 * (k % 3), .6)
        q = np.random.default_rng(16)
        for a, b, w in q.random((210, 3)):
            x, y, s_ = a * 28 - 14, b * 48 - 24, .12 + .42 * w
            p.poly([(x - s_, y), (x, y + s_), (x + s_, y), (x, y - s_)], '#fffaf2' if lit else '#a9a398', .55, edge='#e2b39c' if lit else None, ew=.03)
    with f.world() as p:
        salt(p, False)
    with beam(f, core(-7.6, 7.6), warm='#fff0cf', glow=.2):
        with f.world() as p:
            salt(p, True)
            ys = np.linspace(-24, 24, 120)
            a, b = [(-half(y), y) for y in ys], [(half(y + 7), y) for y in ys]
            p.poly(a + b[::-1], p.shade(-5, 0, 5, 0, [(0, '#8fc9bd'), (.25, '#4f9a90'), (.75, '#3f8583'), (1, '#8fc9bd')]))
            with p.clip(a + b[::-1]):
                for k in range(70):                                                                   # falling water
                    x = math.sin(k * 2.4) * (half(0) * .96)
                    y = 24 - (k * 3.1 + t * (34 + 9 * (k % 4))) % 52
                    p.line([(x, y), (x + .15 * math.sin(k), y - 2.4 - k % 3)], FOAM if k % 4 else '#2b5f5c', .10 + .10 * (k % 3), .8)
            for s_, way in ((-1, a), (1, b)):                                                       # a pale, eaten edge
                p.line(way, '#ffffff', .55, .85)
                p.line(way, INK, .22)
            for k in range(30):                                                                      # crumbs that let go
                w = (k * .173 + t * .9) % 1
                y0 = 17 - (k * 5.3) % 36
                s_ = -1 if k % 2 else 1
                x = s_ * (half(y0) - .2 - 1.6 * w * g)
                d = (.16 + .26 * (k % 3)) * (1 - w) * (.4 + .6 * g)
                y = y0 - 9 * w * w
                p.poly([(x - d, y), (x, y + d), (x + d, y), (x, y - d)], '#fffaf2', edge=INK, ew=.05)
            if g < .9:                                                                                # the pipe, soon gone
                p.line([(0, 24), (.3 * math.sin(t * 3), -24)], INK, .5, 1 - g)
                p.line([(0, 24), (.3 * math.sin(t * 3), -24)], '#d9d6c4', .3, 1 - g)
    paper(f)
    word(f, 10, 'SALT DISSOLVES', y=330, size=130, delay=.35)


# --- line 12: the canal ---------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def shrimper():
    """A Gulf shrimp boat, 52 ft, with its booms up."""
    def paint(p):
        for s_ in (-1, 1):                                                                             # booms and nets
            p.line([(2, 8), (2 + s_ * 13, 38)], INK, .7)
            p.line([(2, 8), (2 + s_ * 13, 38)], '#e9dfc4', .35)
            p.poly(curve([(2 + s_ * 13, 38), (2 + s_ * 9, 20), (2 + s_ * 4, 10), (2 + s_ * 7, 22)], 6), '#8fa89a', .55, edge=INK, ew=.15)
        p.line([(2, 4), (2, 37)], INK, 1.0)
        p.line([(2, 4), (2, 37)], '#e9dfc4', .55)
        for x in (-22, 24):
            p.line([(2, 36), (x, 6)], INK, .2)
        lay(p, curve([(-27, 6), (-26, -2), (-20, -4.5), (17, -4.5), (27, 2), (31, 10), (18, 6.2), (0, 5)], 6), [(0, '#fffaf0'), (.55, '#e4dcc4'), (.6, '#a5402c'), (1, '#6d2a1e')], (0, 8, 0, -4.5), .5)
        p.line(curve([(-26.6, 4.2), (0, 3.4), (18, 4.4), (29.6, 8)], 6, False), '#3f8583', .8)
        p.box(-19, 4.6, -3, 13, p.shade(0, 13, 0, 4, [(0, '#fffaf0'), (1, '#c9bfa4')]), edge=INK, ew=.4)
        p.box(-20.4, 13, -1.6, 14.4, '#3f8583', edge=INK, ew=.35)
        for x in (-17, -12, -7.4):
            p.box(x, 8.6, x + 3.4, 11.8, '#33524f', edge=INK, ew=.28)
        for x in (6, 11):
            p.box(x, 5, x + 4, 8, '#c9a23e', edge=INK, ew=.3)
    return Art(-30, -6, 34, 40, 13, paint, grain=.04)


@functools.lru_cache(None)
def crater(lit):
    marks = [('mud', -9, -34), ('clay', -34, -74), ('sand', -74, -108), ('gravel', -108, -134), ('blue', -134, -240)]
    return Art(-150, -230, 10, 4, 7, lambda p: strata(p, marks, lit, -150, 10, .9, 31 + lit, .8), grain=.05)


def scene_fall(f, i):
    t, u = f.t, f.since(11)
    f.view(-6 + 1.5 * u, -78, 5.35 + .08 * u)
    f.shake(2)
    f.sky([(-160, '#8d9a86'), (-40, '#c6cbb2'), (30, '#efe7cf'), (110, '#c3c8b1'), (220, '#9aa391')])
    with f.world() as p:
        p.lamp(40, 20, 90, '#fffbe8', .7)
        far = curve([(-20, -4), (30, 1), (70, -3), (130, 2), (130, -200), (-20, -200)], 5)
        p.poly(far, p.shade(0, 0, 0, -150, [(0, '#b0ab8c'), (.4, '#a3a288'), (1, '#8fa08f')]))                 # the other side of the crater
        for y in (-22, -52, -80, -108):
            p.line([(x, y + 2 * math.sin(x * .12 + y)) for x in np.linspace(-20, 130, 40)], '#8f8c74', .9, .7)
    for x, a, s_ in ((48, -7, .55), (76, 14, .62), (98, -4, .7)):
        f.art(cypress(seed=1 + int(x) % 3), x, 0, a, scale=s_, a=.8, tone=(1.1, 1.1, 1.08))
    mist(f, '#f0ead6', .75, .22, .86, seed=5, drift=18)
    f.art(crater(0), -2)
    for x, s_, sd in ((-118, .9, 1), (-96, .62, 2), (-34, .7, 3)):
        f.art(cypress(seed=sd), x, 3, scale=s_)

    def cataract(p, lit):
        c = (lambda q: q) if lit else (lambda q: mix_hex(q, '#8f9a8c', .55))
        top_ = [(-150, 0), (-20, 0), (-4, -1), (4, -4), (10, -10)]
        p.poly(curve(top_, 6, False) + [(6, -12), (-150, -10.5)], p.shade(0, 0, 0, -11, [(0, c('#7fc0b2')), (1, c('#3f8583'))]))
        ys = np.linspace(-6, -156, 40)
        d = np.sqrt(np.maximum(0, -ys - 4))
        near = [(6 + 2.5 * v, y) for v, y in zip(d, ys)]
        wall = [(-2 + .5 * v + 1.5 * math.sin(y * .2), y) for v, y in zip(d, ys)]
        p.poly([(-4, -1), (6, -5)] + near + wall[::-1], p.shade(-4, 0, 40, 0, [(0, c('#4f9a90')), (.5, c('#a9dccd')), (1, c('#e9f7ec'))]))
        for k in range(46):
            w = k / 46
            u0 = (k * .377 + t * (.75 + .25 * (k % 3))) % 1
            way = []
            for m in np.linspace(0, .22, 7):
                v = u0 + m
                if v < 1:
                    y = -6 - 150 * v ** 1.6
                    q = math.sqrt(max(0, -y - 4))
                    way.append((mix(-2 + .5 * q, 6 + 2.5 * q, w), y))
            if len(way) > 1:
                p.line(way, '#ffffff' if k % 3 else c('#3f8583'), .8 + .6 * (k % 2), .85)
        for k in range(16):                                                                              # the water runs the wrong way
            x = -150 + (k * 23.7 + t * 34) % 150
            p.line([(x - 7, -1.4 - (k % 3) * 2.6), (x + 7, -1.6 - (k % 3) * 2.6)], FOAM, .55, .85)
        ink(p, near, .8, close=False)
        p.line(curve(top_, 6, False), INK, .5)
    with f.world() as p:
        cataract(p, False)
        q = [(x, -156 + 1.6 * math.sin(x * .2 + t * 5)) for x in np.linspace(-160, 160, 80)]
        p.poly([(6, -156)] + q[40:] + [(160, -330), (6, -330)], '#4f7a6c')
        p.box(-8, -330, 160, -157, '#4f7a6c')
    with beam(f, core(-22, 44), warm='#fff0cf', glow=.2):
        with f.world() as p:
            p.box(-60, -330, 80, 60, p.shade(0, 40, 0, -150, [(0, '#fff3dc'), (1, '#cfe0cc')]))
        f.art(crater(1), -2)
        with f.world() as p:
            p.box(-60, -330, 80, -157, p.shade(0, -157, 0, -260, [(0, '#5fae9f'), (1, '#1f4f54')]))
            cataract(p, True)
            for k in range(60):
                w = (k * .137 + t * 1.3) % 1
                an = math.pi * ((k * .318) % 1)
                p.disc(20 + 34 * w * math.cos(an), -156 + 30 * w * math.sin(an), 4.2 * (1 - w) + 1.0, '#ffffff', .8 * (1 - w) + .1)
    bob = math.sin(t * 2.1)
    f.art(shrimper(), -52 + 3.0 * u, 1.6, -7 + 3 * bob, scale=.92)
    f.art(shrimper(), -104 + 2.4 * u, 1.4, 4 - 2 * bob, scale=.74)
    mist(f, '#f5f2e4', .75, .66, 1.05, seed=3, drift=40)
    paper(f)
    word(f, 11, 'BACKWARDS', y=300, size=150) if u < share(f, 11, .55) else word(f, 11, '150 FEET', y=300, size=165, delay=share(f, 11, .55))


# --- line 13: they come back -------------------------------------------------------------------------------------------------------------
def scene_back(f, i):
    t, u = f.t, f.since(12)
    f.view(0, 6, 3.5)
    f.sky([(-10, '#fbeed4'), (60, '#f3e3c3'), (170, '#d3d3ba'), (330, '#a9b5a6')])
    with f.world() as p:
        p.lamp(-40, 100, 150, '#fffbe8', .8)
        p.box(-200, 0, 200, 62, p.shade(0, 62, 0, 0, [(0, '#e4e4cc'), (1, '#7fa390')]))
        for k in range(40):
            y = 60 * (1 - (k / 40) ** .6)
            x = (k * 61 + t * 5) % 340 - 170
            q = 4 + (62 - y) * .22
            p.line([(x - q, y), (x + q, y)], FOAM if k % 3 else '#5f8a7c', .5 + (62 - y) * .012, .65)
    f.art(cypress(seed=1), -128, 60, scale=.62, a=.8, tone=(1.12, 1.12, 1.1))
    f.art(cypress(seed=3), 124, 60, scale=.7, a=.8, tone=(1.12, 1.12, 1.1))
    f.art(cypress(seed=2), 88, 60, scale=.5, a=.7, tone=(1.16, 1.16, 1.14))
    mist(f, '#f5efdc', .6, .2, .5, seed=5, drift=14)
    for x, y, s_, tone, c, a in ((-112, 42, .30, '#5f8a86', 0, 3), (64, 47, .26, RUSTY, 1, -2), (118, 30, .42, '#c9a23e', 0, 3), (-84, 21, .52, RUSTY, 1, -4)):
        f.art(barge(tone, c), x, y + 1.2 * math.sin(t * 1.9 + x), a + 2 * math.sin(t * 1.5 + x), scale=s_)
    rise = lambda t0: cl(f.since(12, t0) / .55)

    def deepwater(p, lit):
        p.box(-200, -330, 200, 0, p.shade(0, 0, 0, -230, [(0, '#8fc9bd'), (.4, '#3f8583'), (1, '#163c40')]) if lit else p.shade(0, 0, 0, -230, [(0, '#7f9a86'), (1, '#4a5f56')]))
        for k in range(44):
            x = math.sin(k * 5.1) * 62 + (k % 3) * 9
            y = -260 + (k * 17.3 + t * (60 + 8 * (k % 5))) % 256
            p.disc(x, y, 1.2 + 1.6 * (k % 3), None, edge=FOAM if lit else '#a9b8a6', ew=.6, a=.8)
    with f.world() as p:
        deepwater(p, False)
    with beam(f, core(-70, 70, 1), warm='#fff0cf', glow=.18):
        with f.world() as p:
            deepwater(p, True)
            for k in range(5):                                                                                # daylight from above
                x = -70 + k * 34
                p.poly([(x, 0), (x + 13, 0), (x - 12, -230), (x - 40, -230)], p.shade(0, 0, 0, -210, [(0, '#f7ffe9', .34), (1, '#f7ffe9', 0)]))
        f.art(barge('#c9a23e', 0), 30, -196 + 38 * u, 66 + 4 * math.sin(t), scale=.62, tone=(.62, .84, .82))
        f.art(barge('#5f8a86', 1), -34, -250 + 40 * u, 108 + 4 * math.sin(t * 1.2), scale=.62, tone=(.52, .76, .76))
    k = rise(.12)                                                                                              # the one that jumps
    y = -70 + 128 * eo(k) - 26 * max(0, f.since(12, .7)) ** 1.6
    f.art(barge(), -4, y, 82 + 9 * cl(f.since(12, .6)), scale=1.12, pivot=(0, -6))
    with f.world() as p:
        q = [(x, 1.4 * math.sin(x * .12 + t * 4)) for x in np.linspace(-200, 200, 90)]
        p.line(q, FOAM, 1.6)
        s0 = max(0, f.since(12, .30))
        if s0 > 0:
            for n in range(64):                                                                                # splash
                an = math.radians(38 + 104 * ((n * .618) % 1))
                v = 62 + 70 * ((n * .377) % 1)
                x, yy = -4 + (10 if n % 2 else -10) + v * math.cos(an) * s0, v * math.sin(an) * s0 - 62 * s0 * s0
                if yy > -3:
                    p.disc(x, yy, 3.4 * (.4 + (n * .23) % 1), '#fffdf2', edge=INK if n % 4 == 0 else None, ew=.4)
            for ring, (w, h, c) in enumerate(((50, 34, '#cfe6da'), (38, 26, '#fffdf2'))):                           # the crown of water
                g = math.sin(math.pi * cl(s0 / 1.9)) ** .7
                way = [(-4 - w, -2)]
                for n in range(9):
                    x = -4 - w + 2 * w * (n + .5) / 9
                    lean = (x + 4) / w
                    way += [(x - w / 11, 3 + 2 * math.sin(n * 2.3)), (x + lean * 11 * g, 4 + h * g * (.45 + .55 * abs(math.sin(n * 1.9 + ring))) * (1.15 - .5 * abs(lean) + .35 * (abs(lean) > .5)))]
                way += [(-4 + w, -2)]
                p.poly(curve(way, 5), c, .95, edge=INK, ew=.8)
    mist(f, '#f5efdc', .25, .7, 1.1, seed=3, drift=20)
    paper(f)
    word(f, 12, '9 OF 11', y=320, size=190, delay=.35)


# --- line 14: the map ---------------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def plan(lit):
    """The mine from above on a blueprint, in inches; lit: the same place as it really was."""
    def paint(p):
        r = np.random.default_rng(9)
        cells = [(i, j) for i in range(-6, 5) for j in range(-7, 7) if not (i > 1 + .6 * j / 3 or (i > 0 and j > 3) or (i < -4 and j < -4))]
        cut = lambda i, j: (i * 1.72 + .2 * math.sin(j), j * 1.72 + .2 * math.sin(i * 2))
        if not lit:
            p.box(-11, -17, 11, 17, p.shade(-9, 15, 9, -15, [(0, '#4f8a94'), (1, '#33626e')]))
            for k in np.arange(-11, 11.1, 1.0):
                p.line([(k, -17), (k, 17)], '#8fbfc0', .02, .5)
            for k in np.arange(-17, 17.1, 1.0):
                p.line([(-11, k), (11, k)], '#8fbfc0', .02, .5)
            for i, j in cells:
                x, y = cut(i, j)
                p.box(x - .86, y - .86, x + .86, y + .86, '#5f9aa2')
            for i, j in cells:
                x, y = cut(i, j)
                p.box(x - .46, y - .46, x + .46, y + .46, '#33626e', edge='#f4f7ea', ew=.07, r=.06)
            for i, j in cells:                                                                               # edge of the mined part
                x, y = cut(i, j)
                for (a, b), q in (((1, 0), ((.86, -.86), (.86, .86))), ((-1, 0), ((-.86, -.86), (-.86, .86))), ((0, 1), ((-.86, .86), (.86, .86))), ((0, -1), ((-.86, -.86), (.86, -.86)))):
                    if (i + a, j + b) not in cells:
                        p.line([(x + u, y + v) for u, v in q], '#f4f7ea', .10)
            p.disc(-5.2, 6.9, .5, None, edge='#f4f7ea', ew=.08)
            p.line([(-5.7, 6.9), (-4.7, 6.9)], '#f4f7ea', .06)
            p.line([(-5.2, 6.4), (-5.2, 7.4)], '#f4f7ea', .06)
            for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):                                           # compass rose
                p.poly([(6.6, 10.4), (6.6 + 1.5 * math.cos(a), 10.4 + 1.5 * math.sin(a)), (6.6 + .4 * math.cos(a + .4), 10.4 + .4 * math.sin(a + .4))], '#f4f7ea', .9)
            p.disc(6.6, 10.4, 1.75, None, edge='#f4f7ea', ew=.05)
            p.box(3.4, -13.8, 8.4, -11.2, None, edge='#f4f7ea', ew=.06)
            for y in (-11.8, -12.4, -13.0):
                p.line([(3.8, y), (7.6, y)], '#f4f7ea', .06, .8)
        else:
            strata(p, [('salt', 18, -18)], 1, -11, 11, .10, 7, 0)
            for i, j in cells:
                x, y = cut(i, j)
                p.box(x - .9, y - .9, x + .9, y + .9, p.shade(x, y + .9, x, y - .9, [(0, '#e09a7c'), (1, '#f7bf96')]))
            for i, j in cells:
                x, y = cut(i, j)
                p.lamp(x + .86, y + .86, .9, (1, .9, .6), .5)
                p.box(x - .40, y - .62, x + .52, y + .30, '#a5574a')
                p.box(x - .46, y - .46, x + .46, y + .46, p.shade(x - .4, y + .4, x + .4, y - .4, [(0, '#fffaf2'), (1, '#f0cdb4')]), edge=INK, ew=.06)
                for k in range(3):
                    p.line([(x - .36, y + .28 - .26 * k), (x + .36, y + .2 - .26 * k)], '#d99a80', .05, .8)
    return Art(-11, -17, 11, 17, 62, paint, grain=.05)


def scene_map(f, i):
    t, u, half = f.t, f.since(13), share(f, 13, .46)
    k = f.k(13, half - .1, .5)
    X, Y = 2.42, .1                                                                                              # where the plotted hole falls: on the very edge
    f.view(mix(-.2, .6, k), mix(.6, -.2, k), mix(61, 78, eo(cl(u / 3.2))))
    f.sky([(-20, '#a08a66'), (20, '#c9b58a')])
    f.art(plan(0), 0, 0, -3)
    crack = [[(X, Y), (X - .5, Y + .55), (X - .9, Y + 1.5), (X - 1.9, Y + 2.0), (X - 2.3, Y + 3.2), (X - 3.4, Y + 3.9)], [(X - .9, Y + 1.5), (X - .5, Y + 2.6), (X - 1.0, Y + 3.8)],
             [(X, Y), (X - .7, Y - .5), (X - 1.5, Y - .6), (X - 2.2, Y - 1.6), (X - 3.4, Y - 1.8)], [(X - 1.5, Y - .6), (X - 1.6, Y - 1.8), (X - 2.4, Y - 3.0)]]
    x0 = mix(X - 1.4, X - 3.3, k)
    with beam(f, core(x0 - 2.4, x0 + 4.2), warm='#fff0cf', glow=.18):
        f.art(plan(1), 0, 0, -3)
        with f.world() as p:
            for n, way in enumerate(crack):                                                                        # or was the salt already going?
                g = cl(k * 1.4 - .15 * n)
                if g > 0:
                    m = max(2, int(len(way) * g + .5))
                    p.line(way[:m], INK, .30)
                    p.line(way[:m], '#5fae9f', .13)
    with f.world() as p:
        for r_ in (.62,):
            p.disc(X, Y, r_ + .10, INK)
            p.disc(X, Y, r_, '#f4f7ea')
            p.disc(X, Y, r_ * .72, CLUE, edge=INK, ew=.07)
            p.line([(X - 1.3, Y), (X - .75, Y)], INK, .12)
            p.line([(X + .75, Y), (X + 1.3, Y)], INK, .12)
            p.line([(X, Y - 1.3), (X, Y - .75)], INK, .12)
            p.line([(X, Y + .75), (X, Y + 1.3)], INK, .12)
        with p.at(-3.5, -9.7, 17):                                                                                # ruler and pencil on the paper
            p.box(-6.3, -.95, 6.7, .55, '#5a4634', .35)
            p.box(-6.5, -.7, 6.5, .7, p.shade(0, .7, 0, -.7, [(0, '#f0cf8c'), (1, '#c99a50')]), edge=INK, ew=.08)
            for n in range(53):
                p.line([(-6.3 + n * .24, .7), (-6.3 + n * .24, .7 - (.42 if n % 4 == 0 else .22))], INK, .045)
        with p.at(5.4, -11.4, 58 + 2 * math.sin(t * 1.6)):
            p.box(-3.6, -.3, 2.9, .12, '#1f3a40', .35)
            for a, b, c in ((-.21, -.07, '#a5402c'), (-.07, .07, '#d9634a'), (.07, .21, '#8a3322')):
                p.box(-3.5, a, 2.6, b, c)
            p.poly([(2.6, -.21), (3.4, 0), (2.6, .21)], '#f0d9b4', edge=INK, ew=.05)
            p.poly([(3.16, -.06), (3.4, 0), (3.16, .06)], INK)
            p.box(-3.5, -.21, 2.6, .21, None, edge=INK, ew=.07)
            p.box(-4.0, -.21, -3.5, .21, '#e29a7c', edge=INK, ew=.06)
    clue(f, X, Y, 1.0, .8)
    mist(f, '#f0ead6', .22, .0, .3, seed=5, drift=10)
    paper(f)
    word(f, 13, 'THE DRILL', y=330, size=160) if u < half else word(f, 13, 'OR THE SALT', y=330, size=145, delay=half)


SCENES = {0: scene_lake, 1: scene_above, 2: scene_down, 3: scene_hall, 4: scene_stream, 5: scene_flash, 6: scene_cage, 7: scene_rig, 8: scene_tilt, 9: scene_line, 10: scene_melt,
          11: scene_fall, 12: scene_back, 13: scene_map, 14: scene_lake}


def draw(f):
    SCENES[f.i](f, f.i)


def cover(f):
    scene_lake(f, 0)


def sound(m):
    m.score('earth', energy=.75)
    pipe = lambda t, k=.8: (m.fx(m.clank(196), t, k, -.4), m.fx(m.knock(92), t, k, -.4))       # steel in rock: the sound of the clue
    n = lambda i: m.q[i][1] - m.q[i][0]
    m.fx(m.rush(m.at(2) + .3, 160, 1300), -.3, .8)                                                # the hole in the lake
    m.fx(m.rumble(m.at(2), 70), 0, .8)
    pipe(.16, 1.)
    m.fx(m.groan(2.4, 70, 52), .3, .9)
    m.fx(m.whoosh(.8, 200, 2200, False), 0, .5)
    m.fx(m.crack(), m.at(1) + .5 * n(1), .7, .4)
    m.fx(m.crack(), m.at(1) + .8 * n(1), .6, .5)
    m.fx(m.groan(1.8, 90, 60), m.at(1) + .3, .7, -.3)
    m.fx(m.whoosh(2.4, 180, 3600, False), m.at(2), .7)
    for k in range(22):
        m.fx(m.tick(1500), m.at(2) + .1 + k * .105, .22)
    m.fx(m.boom(1.8, 40), m.at(2) + n(2) - .15, .8)
    m.fx(m.rumble(n(3) + .5, 130), m.at(3), .8, .3)                                                # trucks in the hall
    m.fx(m.horn(.5, 233), m.at(3) + 1.5, .3, .3)
    m.fx(m.rush(n(4) + .3, 250, 1500), m.at(4) - .1, .6)
    for k, d in enumerate((.35, .95, 1.5, 2.35, 3.0)):                                             # fuel drums against each other
        m.fx(m.clank(130 + 22 * (k % 3)), m.at(4) + d, .7, (-1) ** k * .4)
    for d in (.30, .78, 1.26):
        m.fx(m.knock(210), m.at(5) + d, 1.)
        m.fx(m.crack(), m.at(5) + d, .35)
        m.fx(m.tick(700), m.at(5) + d + .22, .9)
    m.fx(m.alarm(1.3, 392), m.at(5) + .62 * n(5), .5)
    m.fx(m.rumble(n(6), 160), m.at(6), .5)
    for k in range(4):
        m.fx(m.bell(1.0, 880), m.at(6) + k * .145 * n(6) + .05, .35)
        m.fx(m.knock(150), m.at(6) + k * .145 * n(6) + .05, .6)
    m.fx(m.crowd(1.4), m.at(6) + .62 * n(6), .35)
    m.fx(m.whoosh(1.0, 300, 3000), m.at(7) - .1, .5)
    for k in range(12):
        m.fx(m.tick(1500), m.at(7) + .1 + k * .13, .22)
    m.fx(m.rumble(.74 * n(7), 120), m.at(7), .6)
    pipe(m.at(7) + .72 * n(7), 1.)
    m.fx(m.groan(1.0, 120, 150), m.at(7) + .75 * n(7), .8)
    for d in (.18, .55, .92):
        m.fx(m.crack(), m.at(8) + d, .8)
        m.fx(m.boom(.9, 50), m.at(8) + d, .7)
    m.fx(m.groan(2.8, 84, 48), m.at(8) + .32 * n(8), 1.)
    m.fx(m.rumble(1.6, 260), m.at(8) + .5 * n(8), .35, .3)
    pipe(m.at(9) + .15, 1.)
    m.fx(m.ping(67, 2.0), m.at(9) + .2, .5)
    pipe(m.at(9) + .48 * n(9), .7)
    m.fx(m.rush(n(10) + .3, 200, 3400), m.at(10) - .1, .5)
    for k in range(9):
        m.fx(m.crack(), m.at(10) + .4 + k * .28, .16 + .02 * k, (-1) ** k * .5)
    m.fx(m.rush(n(11) + .5, 140, 4200), m.at(11) - .1, 1.)
    m.fx(m.horn(1.0, 175), m.at(11) + .2, .4, -.6)
    m.fx(m.rumble(1.0, 200), m.at(12), .6)
    m.fx(m.boom(1.6, 52), m.at(12) + .30, 1.)
    m.fx(m.rush(1.3, 900, 7000), m.at(12) + .35, .8)
    for d in (1.1, 1.75):
        m.fx(m.rush(.6, 700, 5000), m.at(12) + d, .3, .5)
    m.fx(m.tick(1200), m.at(13) + .1, .5)
    pipe(m.at(13) + .3, .5)
    m.fx(m.crack(), m.at(13) + .48 * n(13), .5)
    m.fx(m.groan(1.6, 66, 50), m.at(13) + .5 * n(13), .6)
    m.fx(m.rush(m.seconds - m.at(14), 200, 900), m.at(14), .3)
    pipe(m.at(14) + .35, .5)
