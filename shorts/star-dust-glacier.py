"""The airliner that went through a glacier. Units are feet in the near pictures; the way down the ice is drawn far too short.

Avro Lancastrian "Star Dust", August 2, 1947: 76 ft 10 in long, 102 ft across, four engines, two tail fins.
The light is a six-sided crystal. The plane broke into many small pieces; here it is drawn in a few large ones, so that it can be read.
"""
import functools
import math

import numpy as np

from studio.beam import beam, clue, disc, fog, ink, merged, paper, tube
from studio.cut import CHALK, CLUE, INK, RUST, Art, cl, eo, mix, ss
from studio.mind import curve, mix_hex

ID = 'star-dust-glacier'
TOPIC = 'The airliner Star Dust'
KIND = 'air'
OBJECT = 'an airliner inside a glacier'
STATE = 'partly'
STORY = 'follow the object'
TITLE = 'Star Dust Vanished in 1947 and Came Out of a Glacier'
ABOUT = ('On August 2, 1947, the British airliner Star Dust disappeared on the way from Buenos Aires to Santiago with eleven people on board. In 1998 climbers found an engine on a glacier below Mount Tupungato, '
         'and in 2000 an expedition found more, among it a wheel that was still inflated. The crew had probably been held back by the jet stream and came down too early; an avalanche covered the wreck and the ice carried it downhill. '
         'By 2000 only about a tenth of the plane had come out. The last word of its radio, STENDEC, has never been explained for certain. The plane broke into small pieces; the drawings are simplified.')
TAGS = ['Star Dust', 'STENDEC', 'Glacier', 'Aviation History', 'Andes']
SOURCES = [
    ('The search that found nothing, the word repeated twice more, a jet stream still largely unknown, the avalanche, glaciers as rivers of ice, one wheel still fully inflated, ninety percent of the plane still missing in 2000',
     'https://www.pbs.org/wgbh/nova/transcripts/2802vanished.html'),
    ('Last message at 5:41 p.m. with arrival at 5:45; engine found in 1998, wheels in 2000; buried within seconds; about ten percent of the wreckage by 2000, more expected', 'https://en.wikipedia.org/wiki/1947_BSAA_Avro_Lancastrian_Star_Dust_accident'),
    ('76 ft 10 in long, 102 ft across, four engines; arrival expected in four minutes; the word never determined', 'https://www.thisdayinaviation.com/2-august-1947/'),
    ('Eleven people; about 50 miles east of Santiago; descent before the expected position, in cloud, with a strong headwind', 'https://aviation-safety.net/wikibase/336917'),
    ('No theory has emerged as the unequivocal explanation of STENDEC', 'https://www.pbs.org/wgbh/nova/vanished/stendec.html'),
]
LINES = [
    ('An airliner came out|of this *glacier,* fifty years late.', None, .18),
    ('In 1947, its radio said:|*four minutes* to landing.', 'In nineteen forty-seven, its radio said: four minutes to landing.', .22),
    ('Then a word nobody knew.|*STENDEC.* Three times.', 'Then a word nobody knew. Stendeck. Three times.', .22),
    ('Eleven people were gone.|Search planes found *nothing.*', None, .20),
    ('The crew thought the mountains|were *behind* them.', None, .20),
    ('A wind almost *nobody* knew about|had held them back.', None, .22),
    ('An avalanche buried the plane,|probably within *seconds.*', None, .44),
    ('Snow turned to *ice.*|And ice moves *downhill.*', None, .16),
    ('In 1998,|it gave back an *engine.*', 'In nineteen ninety-eight, it gave back an engine.', .22),
    ('Then a wheel, its tire|still full of *air.*', None, .22),
    ('Most of the plane|may still be *inside.*|And STENDEC? Nobody knows.', 'Most of the plane may still be inside. And Stendeck? Nobody knows.', .10),
]

SNOW, PALE, ICE, DEEP, NIGHT = '#f4f8f8', '#d3e5ec', '#9ccbdc', '#4f97b3', '#1f5a76'
ROCK, ROCK2 = '#8a8f9c', '#555c6c'
METAL, METAL2, RED = '#e9ecea', '#8a98a2', '#c2412f'


def lay(p, pts, stops, box, ew=.3, colour=INK):
    p.poly(pts, p.shade(*box, stops))
    if ew:
        ink(p, pts, ew, colour=colour)


def words(f, i, text, y=290, size=150, **k):
    f.big(i, text, y, size, INK, **k)


def share(f, i, k):
    return k * (f.q[i][1] - f.q[i][0])


def crystal(x, y, r, turn=0., squash=1.):
    """The beam: a six-sided plate of ice."""
    return [(x + r * math.cos(math.radians(turn + 60 * k)), y + r * squash * math.sin(math.radians(turn + 60 * k))) for k in range(6)]


def facets(p, x, y, r, w, turn=0.):
    """Three fine lines in the rim of the crystal."""
    q = crystal(x, y, r, turn)
    for k in range(6):
        a, b = q[k], (mix(q[k][0], x, .13), mix(q[k][1], y, .13))
        p.line([a, b], INK, w * 2.2)
        p.line([a, b], CHALK, w)


CODE = dict(S='...', T='-', E='.', N='-.', D='-..', C='-.-.')
UNIT = .050


def morse(word='STENDEC'):
    """(start, length, letter number) of every tone, in seconds."""
    out, at = [], 0.
    for n, c in enumerate(word):
        for s in CODE[c]:
            d = UNIT * (1 if s == '.' else 3)
            out.append((at, d, n))
            at += d + UNIT
        at += 2 * UNIT
    return out


# --- mountains and ice --------------------------------------------------------------------
def peak(p, x, y, w, h, seed, light=SNOW, dark='#a9c2d0', rock=ROCK, ew=.3):
    """One mountain: a lit and a shaded side, rock showing through."""
    r = np.random.default_rng(seed)
    left = [(x - w * .5 * (1 - k / 6) + w * .03 * (r.random() - .5), y + h * (k / 6) ** 1.15) for k in range(6)]
    right = [(x + w * .5 * (1 - k / 6) + w * .03 * (r.random() - .5), y + h * (k / 6) ** 1.15) for k in range(5, -1, -1)]
    top = (x, y + h)
    ridge = [top, (x + w * .05, y + h * .74), (x - w * .03, y + h * .5), (x + w * .09, y + h * .26), (x + w * .02, y)]
    p.poly(left + [top] + right, p.shade(0, y + h, 0, y, [(0, light), (1, mix_hex(light, dark, .5))]))
    p.poly([top] + right + ridge[::-1][:-1], p.shade(0, y + h, 0, y, [(0, dark), (1, mix_hex(dark, light, .3))]))
    for a, b, c in r.random((12, 3)):
        u, v = .12 + .7 * a, (b - .5) * .8
        s = h * (.03 + .06 * c)
        cx, cy = x + v * w * (1 - u) * .8, y + h * u
        p.poly([(cx - s, cy - s), (cx - s * .2, cy + s), (cx + s * .3, cy + s * .2), (cx + s * .9, cy - s * .9)], rock if v < 0 else mix_hex(rock, '#39404e', .35), .85)
    ink(p, left + [top] + right, ew, close=False)


@functools.lru_cache(None)
def range_():
    def paint(p):
        for x, w, h, s, c in ((-46, 44, 34, 1, .5), (-18, 50, 44, 2, .45), (16, 56, 54, 3, .4), (48, 46, 38, 4, .5)):
            peak(p, x, 0, w, h, s, SNOW, mix_hex('#a9c2d0', PALE, c), mix_hex(ROCK, PALE, c), .22)
        for x, w, h, s in ((-34, 36, 20, 5), (2, 40, 22, 6), (36, 40, 24, 7)):
            peak(p, x, -3, w, h, s, '#ffffff', '#b3cdd9', mix_hex(ROCK, PALE, .2), .26)
    return Art(-70, -4, 72, 58, 10, paint, grain=.03)


def icefield(p, x0, x1, y0, y1, seed, tones, size=(8, 15), ew=.2):
    """Blocks of old ice with blue depth in the cracks."""
    r = np.random.default_rng(seed)
    p.box(x0, y0, x1, y1, tones[3])
    x = x0 - 4
    while x < x1 + 2:
        w, y = r.uniform(*size), y1 + 6 * r.random()
        while y > y0 - 2:
            h = r.uniform(size[0] * 1.2, size[1] * 1.7)
            j = (r.random(8) - .5) * size[0] * .42
            q = [(x + .3 + j[0], y - h + j[1]), (x + w - .3 + j[2], y - h + j[3]), (x + w - .2 + j[4], y + j[5]), (x + .2 + j[6], y + j[7])]
            c = tones[int(r.integers(3))]
            p.poly(q, p.shade(x, y, x + w * .7, y - h, [(0, mix_hex(c, '#ffffff', .55)), (.5, c), (1, mix_hex(c, tones[3], .6))]))
            p.line([q[3], q[2]], '#ffffff', ew * 1.4, .85)
            ink(p, q, ew, colour=mix_hex(NIGHT, INK, .3))
            for m in range(2):
                u = .2 + .6 * r.random()
                p.line([(x + w * u, y - h * .1), (x + w * (u + .08), y - h * .45), (x + w * (u - .04), y - h * .8)], '#ffffff', ew * .8, .5)
            y -= h
        x += w


@functools.lru_cache(None)
def front_():
    """The closed front of the glacier."""
    def paint(p):
        edge = curve([(-58, 30), (-44, 38), (-30, 33), (-14, 41), (2, 36), (18, 43), (32, 35), (46, 40), (58, 33)], 6, False)
        body = edge + [(58, -31), (-58, -31)]
        with p.clip(body):
            icefield(p, -58, 58, -31, 46, 8, [ICE, PALE, '#b9dbe6', DEEP])
            p.poly(body, p.shade(0, 42, 0, -31, [(0, '#ffffff', .35), (.5, '#ffffff', 0.), (1, NIGHT, .30)]))
        ink(p, body, .5)
        p.line(edge, '#ffffff', 1.1, .9)
    return Art(-58, -31, 58, 46, 11, paint, grain=.04)


# --- the plane ------------------------------------------------------------------------------
HULL = [(39.6, .4), (37.6, 2.2), (33, 3.7), (30.4, 4.0), (28.4, 6.3), (24.4, 6.5), (21.4, 4.6), (6, 4.5), (-14, 4.3), (-30, 3.9), (-38.4, 3.4), (-38.8, 2.2), (-30, -.2), (-14, -2.6), (4, -3.7), (22, -3.7), (33, -2.6), (38, -1.0)]


def lettering(p, text, x, y, size, tone=INK, a=1., family='Alfa Slab One'):
    p.c.save()
    p.c.translate(x, y)
    p.c.scale(1, -1)
    p.c.select_font_face(family)
    p.c.set_font_size(size)
    e = p.c.text_extents(text)
    c = mix_hex(tone, tone, 0)
    p.c.set_source_rgba(*c, a)
    p.c.move_to(-e[4] / 2, 0)
    p.c.show_text(text)
    p.c.restore()


def airscrew(p, x, y, r, turn, blur=True, bent=False):
    """A propeller from the side."""
    if blur:
        p.poly(curve([(x - .5, y), (x, y + r), (x + .5, y), (x, y - r)], 8), '#dfe8ea', .55, edge=INK, ew=.12)
    else:
        for k in range(3):
            a = math.radians(turn + 120 * k)
            way = [(x, y), (x + r * .5 * math.cos(a), y + r * .5 * math.sin(a)), (x + r * (1. if not bent else .82) * math.cos(a + (.5 if bent else 0)), y + r * (1. if not bent else .82) * math.sin(a + (.5 if bent else 0)))]
            q = merged(tube(curve(way, 6, False), [r * .12, r * .2, r * .1]), 20)
            lay(p, q, [(0, '#6f7c86'), (1, '#333c46')], (x - r, y + r, x + r, y - r), r * .035)
            p.disc(way[-1][0], way[-1][1], r * .05, '#f0c040')
    p.poly(curve([(x - .6, y + .8), (x + 1.5, y), (x - .6, y - .8)], 6), METAL2, edge=INK, ew=.14)


def engine_pod(p, x, y, s=1.):
    with p.at(x, y, 0, s):
        q = curve([(7.4, .9), (6.4, 1.8), (1, 2.0), (-7, 1.2), (-8.6, 0), (-7, -1.0), (1, -2.5), (6.2, -2.3), (7.4, -1.1)], 7)
        lay(p, q, [(0, '#fbfcf8'), (.5, '#b3bfc6'), (1, '#6a7782')], (0, 2, 0, -2.5), .24)
        for n in range(6):
            p.box(1.0 + n * .8, .5, 1.5 + n * .8, .95, '#39424c')
        p.poly(curve([(5.8, -2.2), (2.2, -2.5), (2.4, -3.4), (5.4, -3.2)], 5), '#7a8790', edge=INK, ew=.16)


@functools.lru_cache(None)
def airliner():
    """Star Dust from the side, nose to the right."""
    def paint(p):
        lay(p, curve([(-37.6, 9.6), (-34.4, 9.0), (-33.4, 4.5), (-34.6, -.6), (-37.4, -1.0), (-39.6, 3.6)], 7), [(0, METAL), (1, METAL2)], (-34, 8, -39, 0), .24)
        q = curve(HULL, 6)
        lay(p, q, [(0, '#ffffff'), (.4, METAL), (.75, '#a9b6be'), (1, '#6a7782')], (0, 6, 0, -4), .34)
        with p.clip(q):
            for x in np.arange(-36, 38, 4.4):
                p.line([(x, 7), (x, -4)], '#7d8a94', .1, .7)
            p.line([(-40, 1.0), (40, .4)], '#8d99a2', .09)
            p.poly([(-40, 2.35), (40, 1.5), (40, .85), (-40, 1.75)], RED)
        glass = curve([(30.0, 4.1), (28.2, 6.0), (24.6, 6.2), (22.0, 4.7)], 5, False)
        p.poly(glass, '#8fb7c6', edge=INK, ew=.16)
        for x in (24.4, 26.4, 28.2):
            p.line([(x, 4.5), (x - .1, 6.2)], INK, .13)
        for x in (-20, -14.5, -9, -3.5, 2):                                     # a few cabin windows
            p.box(x - .9, 2.4, x + .9, 3.7, '#ffe2a0', edge=INK, ew=.16, r=.3)
        p.box(-27, -.4, -24, 3.3, None, edge='#5f6c76', ew=.14, r=.3)
        lettering(p, 'STAR DUST', 29.6, -1.5, 2.1)
        lay(p, [(16, -1.1), (17.4, -.4), (16.6, .5), (-.5, .8), (-3.5, .1), (0, -.9)], [(0, '#f2f4f0'), (1, '#93a0aa')], (0, .6, 0, -1), .22)      # wing, edge on
        lay(p, curve([(-37.8, 9.2), (-35, 8.8), (-34.2, 4.4), (-35.4, .4), (-37.8, 0), (-39.6, 3.9)], 7), [(0, '#ffffff'), (1, '#a9b6be')], (-35, 8, -39, 1), .26)        # the near fin
        for n, c in enumerate((RED, '#ffffff', '#2f4a78')):
            p.box(-38.2 + n * .9, 4.9, -37.3 + n * .9, 7.0, c)
        p.line([(-38.6, 1.4), (-34.8, 1.9)], '#5f6c76', .12)
        engine_pod(p, 14.4, -1.5, 1.06)
    return Art(-41, -5, 42, 11, 22, paint, grain=.03)


def flying(f, x, y, turn=0., scale=1., t=0., a=1.):
    f.art(airliner(), x, y, turn, scale, a=a)
    with f.world() as p:
        with p.at(x, y, turn, scale):
            airscrew(p, 22.8, -1.7, 6.4, 0)


@functools.lru_cache(None)
def pieces():
    """Three large parts of the same plane, broken."""
    whole = airliner()
    a, rest = whole.split([(-12, 11), (-9.4, 6), (-13.2, 3), (-10.2, 0), (-13, -5)])
    b, c = rest.split([(19, 11), (16.6, 5), (20.4, 2), (17.4, -1), (20, -5)])
    return a, b, c


def wreck(f, x, y, s, t, a=1.):
    tail, middle, nose = pieces()
    f.art(middle, x - 1.5 * s, y - 1 * s, 13, s, a, pivot=(4, 1))
    f.art(nose, x + 17.0 * s, y - 1.6 * s, -24, s, a, pivot=(28, 1))
    f.art(tail, x - 20 * s, y + 8.5 * s, -19, s, a, pivot=(-26, 2))
    with f.world() as p:
        r = np.random.default_rng(4)
        for u, v, w in r.random((24, 3)):                                       # splinters of metal
            px, py, q = x + (u * 74 - 37) * s, y + (v * 34 - 17) * s, (.5 + 1.3 * w) * s
            an = w * 6
            p.poly([(px + q * math.cos(an), py + q * math.sin(an)), (px + q * math.cos(an + 2), py + q * math.sin(an + 2)), (px + q * .7 * math.cos(an + 4), py + q * .7 * math.sin(an + 4))], '#dfe6e8', edge=INK, ew=.14 * s)
        airscrew(p, x + 27 * s, y + 9 * s, 6.2 * s, 24, False, True)


def depth(p, x0, y0, x1, y1, t, seed=3, n=70):
    """Inside the ice: clear blue, bands of old summers, bubbles."""
    p.box(x0, y0, x1, y1, p.shade(x0, y1, x1, y0, [(0, '#c9f0f2'), (.45, '#6fc3d3'), (1, '#1f7896')]))
    h = y1 - y0
    for k in range(9):
        v = y0 + h * (k + .4) / 9
        q = [(u, v + h * .03 * math.sin(u / (x1 - x0) * 7 + k)) for u in np.linspace(x0, x1, 20)]
        p.line(q, ('#eafcfb', '#2f8aa6')[k % 2], h * .007, .5)
    r = np.random.default_rng(seed)
    for a, b, c in r.random((n, 3)):
        p.disc(mix(x0, x1, a), mix(y0, y1, b), h * (.002 + .006 * c), '#f4fffd', .8)
    for a, b, c in r.random((7, 3)):                                              # cracks that catch the light
        x, y, s = mix(x0, x1, a), mix(y0, y1, b), h * (.05 + .09 * c)
        p.poly([(x, y), (x + s * .3, y + s), (x + s * .5, y + s * .4), (x + s * .2, y - s * .3)], '#ffffff', .22)


def wheel(p, x, y, r, turn=0., green=0., squash=.94, tread=True):
    """The main wheel with its fat tire: the clue."""
    tone = lambda c, k=1.: mix_hex(c, CLUE, green * k)
    with p.at(x, y, turn, r, sx=r * squash):
        p.disc(0, 0, 1, p.shade(-.7, .8, .7, -.8, [(0, tone('#6d747c')), (.5, tone('#3f464e')), (1, tone('#23282e', .8))]), edge=INK, ew=.05)
        if tread:
            for k in range(36):
                a = k * math.pi / 18
                p.line([(.9 * math.cos(a), .9 * math.sin(a)), (.985 * math.cos(a), .985 * math.sin(a))], INK, .03)
        for q, c in ((.86, '#525a62'), (.74, '#33393f')):
            p.disc(0, 0, q, None, edge=tone(c), ew=.025)
        p.line([(.8 * math.cos(a), .8 * math.sin(a)) for a in np.linspace(1.9, 2.9, 12)], '#ffffff', .05, .5)
        p.disc(0, 0, .56, p.shade(-.4, .5, .4, -.5, [(0, '#f2f4f0'), (1, '#7a8790')]), edge=INK, ew=.045)
        for k in range(6):
            a = k * math.pi / 3 + .3
            p.disc(.36 * math.cos(a), .36 * math.sin(a), .095, '#39424c', edge=INK, ew=.02)
        p.disc(0, 0, .17, '#c9a24a', edge=INK, ew=.035)
        p.disc(0, 0, .07, '#39424c')


def climber(p, x, y, h, tone, face=1, arm=None, t=0.):
    """From behind, with a pack."""
    with p.at(x, y, 0, h / 6, sx=h / 6 * face):
        for s in (-.3, .3):
            lay(p, [(s - .24, 0), (s + .24, 0), (s + .24, 2.8), (s - .24, 2.8)], [(0, '#4f5a68'), (1, '#2c343e')], (s - .2, 0, s + .2, 0), .09)
            p.poly(curve([(s - .3, 0), (s + .36, 0), (s + .3, .34), (s - .28, .34)], 4), '#6a4a30', edge=INK, ew=.07)
        for way in ([(-.8, 4.5), (-1.2, 3.6), (-1.0, 2.8)], arm or [(.8, 4.5), (1.25, 3.6), (1.0, 2.8)]):
            q = merged(tube(curve(way, 6, False), [.5, .46, .36]), 24)
            lay(p, q, [(0, mix_hex(tone, '#ffffff', .2)), (1, mix_hex(tone, '#2a2030', .35))], (0, 4.7, 0, 2.8), .09)
            p.disc(*way[-1], .2, '#3f4a54', edge=INK, ew=.06)
        q = curve([(-.5, 5.0), (-.98, 4.6), (-.95, 3.2), (-.85, 2.5), (.85, 2.5), (.95, 3.2), (.98, 4.6), (.5, 5.0)], 6)
        lay(p, q, [(0, mix_hex(tone, '#ffffff', .2)), (1, mix_hex(tone, '#2a2030', .35))], (0, 5, 0, 2.5), .11)
        p.box(-.68, 2.9, .68, 4.9, '#dba744', edge=INK, ew=.1, r=.24)
        p.box(-.5, 3.1, .5, 3.9, '#b8832c', edge=INK, ew=.06, r=.12)
        p.line([(-.86, 5.02), (.86, 5.02)], '#4f7f8c', .34)
        p.disc(0, 5.52, .42, mix_hex(tone, '#ffffff', .1), edge=INK, ew=.1, squash=1.1)
        p.disc(0, 6.02, .13, '#fff4e0', edge=INK, ew=.05)


def moraine(p, x0, x1, y, bottom, seed=5, s=1.):
    """The rubble at the foot of the ice."""
    r = np.random.default_rng(seed)
    top = [(u, y + 1.2 * s * math.sin(u * .22 / s) + .6 * s * math.sin(u * .7 / s)) for u in np.linspace(x0, x1, 50)]
    p.poly(top + [(x1, bottom), (x0, bottom)], p.shade(0, y, 0, bottom, [(0, '#b9bfc6'), (1, '#6d7480')]))
    p.line(top, INK, .3 * s)
    for a, b, c in sorted(r.random((130, 3)).tolist(), key=lambda q: -q[1] ** .7):
        v = b ** .7
        x, yy, q = mix(x0, x1, a), mix(y - .5 * s, bottom, v), (.5 + 2.0 * c * (.4 + v)) * s
        pts = [(x + q * math.cos(k) * (1 + .2 * math.sin(3 * k + a * 9)), yy + q * .62 * math.sin(k)) for k in np.arange(0, 6.2, .9)]
        lay(p, pts, [(0, '#eef3f4'), (.35, ('#a3a9b2', '#8f8a90', '#b3aca6')[int(c * 3)]), (1, '#5a6170')], (x - q * .5, yy + q * .6, x + q * .5, yy - q * .6), .16 * s)


def glacier(f, green=0., x=3., y=7., r=40., lit=1., word=False):
    """First and last picture."""
    t = f.t
    f.sky([(-30, '#bcd4e0'), (30, '#e6f0f3'), (55, '#fbfcf8'), (95, '#cfe0e9')])
    with f.world() as p:
        p.lamp(-20, 62, 50, '#ffffff', .9)
    f.art(range_(), 0, 34, scale=.72)
    fog(f, '#f4f8f8', .65, .05, .45, seed=3)
    f.art(front_())
    with beam(f, crystal(x, y, r), glow=.24, warm='#fff2cc'):
        with f.world() as p:
            depth(p, x - r, y - r, x + r, y + r, t)
            p.lamp(x - 10, y + 16, 36, '#ffffff', .4)
        drift = .5 * math.sin(t * .9)
        wreck(f, x, y - 2 - drift * .6, 1.0, t)
        with f.world() as p:
            for a, b, c in np.random.default_rng(8).random((26, 3)):               # bubbles in front of it
                p.disc(x - r + 2 * r * a, y - r + 2 * r * b, .25 + .5 * c, '#ffffff', .55)
    with f.world() as p:
        facets(p, x, y, r, .32)
        moraine(p, -58, 58, -29, -98)
        for u, v, h, tone, face in ((27, -33.5, 9.6, '#c8503f', 1), (34.6, -35, 9.2, '#dba744', -1)):
            climber(p, u, v, h, tone, face, [(.8, 4.5), (1.3, 4.6), (1.7, 5.3)] if face > 0 else None)
    if green:
        clue(f, -31, -32, 13, green)
    with f.world() as p:
        p.disc(-30, -41.4, 11, '#2f3844', .35, squash=.22)
        wheel(p, -31, -32, 9.4, 8 + 1.5 * math.sin(t * 1.4), green)
        for u, v, q in ((-41, -41, 3.0), (-33.6, -42.6, 3.6), (-24, -41.6, 2.6)):
            pts = [(u + q * math.cos(k) * (1 + .2 * math.sin(3 * k)), v + q * .6 * math.sin(k)) for k in np.arange(0, 6.2, .9)]
            lay(p, pts, [(0, '#eef3f4'), (.4, '#a3a9b2'), (1, '#5a6170')], (u - q * .5, v + q, u + q * .5, v - q), .22)
    f.rain(60, 5, .28, '#ffffff', 75, -60, -54, 54, .9, seed=2, slant=-.25)
    fog(f, '#f4f8f8', .5, .72, 1., seed=6, drift=20)


# --- single pictures ------------------------------------------------------------------------
def scene_radio(f, i):
    """5:41 in the evening. In the clouds, a man at a key."""
    t = f.t
    f.view(.3 * math.sin(t * 1.3), .5 + .25 * math.sin(t * 2.1), 61 + 2 * cl(f.since(1) / 4))
    f.sky([(-16, '#a9c7d6'), (-7, '#7fa9be'), (6, '#8fb6c9'), (16, '#c9dfe8')])
    for k in range(3):
        u = (t * (.34 + .1 * k) + k * .37) % 1
        f.cloud([(14 - 32 * u + d, 9.4 + 2.2 * k + e, q) for d, e, q in ((0, 0, 2.9), (2.6, .6, 2.3), (-2.5, .3, 2.1))], '#ffffff', '#dbe9ef', 1.)
        f.cloud([(14 - 32 * ((u + .4) % 1) + d, -10.4 - 2.0 * k + e, q) for d, e, q in ((0, 0, 3.1), (2.8, .5, 2.5), (-2.7, .3, 2.3))], '#ffffff', '#dbe9ef', 1.)
    with f.world() as p:
        top, low = 6.3, -7.4                                                    # a stretch of the fuselage, drawn as tall as the picture needs
        p.box(-12, low, 12, top, p.shade(0, top, 0, low, [(0, '#ffffff'), (.35, METAL), (.75, '#a9b6be'), (1, '#66737e')]), edge=INK, ew=.14)
        for x in np.arange(-11.5, 12, 2.9):
            p.line([(x, low), (x, top)], '#7d8a94', .05)
            for y in np.arange(low + .3, top, .42):
                p.disc(x - .16, y, .045, '#7d8a94')
                p.disc(x + .16, y, .045, '#7d8a94')
        p.box(-12, -4.75, 12, -4.15, RED, edge=INK, ew=.05)
        for x in (-7.5, 7.6):
            p.box(x - .9, 1.2, x + .9, 3.6, '#8fb7c6', edge=INK, ew=.13, r=.4)
            p.line([(x - .5, 3.0), (x + .1, 3.3)], '#ffffff', .1, .8)
    with beam(f, crystal(0, .8, 6.3, 0), glow=.26, warm='#ffe2a0'):
        with f.world() as p:
            p.box(-8, -6, 8, 7, p.shade(0, 6, 0, -5, [(0, '#e9c48c'), (1, '#8a5a3c')]))
            for x in np.arange(-7, 8, 1.8):                                     # ribs of the cabin
                p.line(curve([(x, -4), (x, 3), (x + .3, 6.5)], 6, False), '#6a4430', .16)
            p.lamp(1.2, 4.2, 5.5, (1, .88, .58), .6)
            p.box(-8, -6, 8, -3.9, '#5f4030', edge=INK, ew=.1)
            p.box(1.6, -.6, 5.0, 3.6, '#4a5a54', edge=INK, ew=.12, r=.14)          # the radio
            for u, v in ((2.3, 2.7), (3.3, 2.7), (4.3, 2.7)):
                p.disc(u, v, .36, '#fff3cf', edge=INK, ew=.07)
                a = 1.57 + .8 * math.sin(t * 6 + u * 3)
                p.line([(u, v), (u + .27 * math.cos(a), v + .27 * math.sin(a))], RUST, .06)
            for u, v in ((2.4, 1.5), (3.6, 1.5), (2.4, .4), (3.6, .4)):
                p.disc(u, v, .34, '#23282e', edge=INK, ew=.06)
                p.line([(u, v), (u + .2, v + .22)], '#fff3cf', .06)
            p.box(4.3, .1, 4.8, 1.9, '#2f3a38', edge=INK, ew=.05)
            p.box(.5, -1.1, 6.5, -.6, '#a8683c', edge=INK, ew=.1)                    # desk
            p.box(5.2, -3.9, 5.5, -1.1, '#7a4a2c', edge=INK, ew=.07)
            p.box(-3.5, -3.4, -.6, -2.9, '#8a4a34', edge=INK, ew=.09)               # seat and operator, from the side and behind
            p.box(-3.7, -3.1, -3.2, .3, '#8a4a34', edge=INK, ew=.09)
            p.line([(-2.0, -3.4), (-2.0, -3.9)], INK, .3)
            leg = merged(tube(curve([(-2.3, -2.5), (-.2, -2.3), (.1, -3.7)], 6, False), [.95, .8, .6]), 24)
            lay(p, leg, [(0, '#5a6a80'), (1, '#333f50')], (0, -2, 0, -3.8), .09)
            p.poly(curve([(-.3, -3.9), (.9, -3.9), (.8, -3.5), (-.2, -3.4)], 4), '#2a2426', edge=INK, ew=.07)
            body = curve([(-3.1, -2.8), (-3.2, -.6), (-2.7, .9), (-1.5, 1.1), (-1.0, -.4), (-1.1, -2.8)], 7)
            lay(p, body, [(0, '#6f83a0'), (1, '#3a475c')], (-3, 1, -1, -2), .1)
            hand = .07 * math.sin(t * 31) * (math.sin(t * 7) > -.5)
            arm = merged(tube(curve([(-1.9, .5), (-.7, -.8), (.9, -.15 + hand)], 7, False), [.72, .6, .42]), 24)
            lay(p, arm, [(0, '#7f93b0'), (1, '#435268')], (0, .8, 0, -1), .09)
            p.disc(1.0, -.15 + hand, .26, '#e0b08c', edge=INK, ew=.06)
            p.box(.8, -.6, 1.7, -.42, '#c9a24a', edge=INK, ew=.05)
            p.box(-2.2, .9, -1.7, 1.5, '#d9a582', edge=INK, ew=.06)
            p.disc(-1.85, 2.1, .72, '#6a4a34', edge=INK, ew=.1, squash=1.1)
            p.line(curve([(-2.5, 2.2), (-1.85, 3.02), (-1.2, 2.2)], 7, False), INK, .22)     # headphones
            p.disc(-1.75, 2.0, .34, '#2f3a42', edge=INK, ew=.07)
    with f.world() as p:
        facets(p, 0, .8, 6.3, .05)
    f.rain(30, 30, .09, '#ffffff', 16, -16, -10, 30, .8, seed=5, slant=-1.2)
    paper(f)
    words(f, 1, '5:41 P.M.', 270, 190, delay=.0)


def scene_word(f, i):
    """The key, very near. The dots and dashes are the real ones."""
    t = f.t
    u = f.since(2, .30)
    down = any(a <= u < a + d for a, d, _ in morse())
    done = max([n for a, _, n in morse() if u >= a] or [-1])
    f.view(0, 0, 118 + 4 * cl(f.since(2) / 3))
    with f.world() as p:
        p.box(-6, -10, 6, 10, p.shade(-5, 8, 5, -8, [(0, '#dfe9ec'), (1, '#8fa6b3')]))
        for n in range(15):                                                     # log paper under the instrument
            p.line([(-6, 9.4 - n * 1.3), (6, 9.4 - n * 1.3)], '#a9bfca', .035)
        p.line([(-3.9, -10), (-3.9, 10)], '#d98a7a', .05)
    k = .16 if down else 0
    with beam(f, crystal(0, -.5, 4.25, 30), glow=.3, warm='#ffe2a0'):
        with f.world() as p:
            p.box(-6, -6, 6, 6, p.shade(-3, 4, 3, -4, [(0, '#f6d9a8'), (1, '#b9824c')]))
            p.lamp(-1, 2, 5, (1, .92, .7), .6)
    with f.world() as p:
        p.poly(curve([(-3.2, -3.2), (3.5, -3.2), (3.8, -2.6), (-2.9, -2.6)], 3), '#3a2a20', .35)
        lay(p, curve([(-3.1, -2.9), (-3.1, -2.2), (3.2, -2.2), (3.2, -2.9)], 3), [(0, '#7a4a34'), (1, '#3f241a')], (0, -2.2, 0, -2.9), .1)     # wooden base
        for x, h in ((1.3, 1.2), (-.9, .9)):
            p.box(x - .32, -2.2, x + .32, -2.2 + h, p.shade(x - .3, 0, x + .3, 0, [(0, '#f6d27a'), (1, '#8f6420')]), edge=INK, ew=.08)
        with p.at(1.3, -.9, 5 * (1 if down else 0) + 1):
            lay(p, curve([(-3.3, -.16), (-3.3, .16), (1.5, .2), (1.5, -.2)], 3), [(0, '#ffe7a4'), (.5, '#d9a441'), (1, '#8a5f22')], (0, .2, 0, -.2), .08)
            p.disc(1.3, .12, .34, '#d9a441', edge=INK, ew=.07)
        y = -.72 - k * 2.0
        p.box(-2.15, y - .25, -1.75, y + .1, '#8a5f22', edge=INK, ew=.06)
        p.poly(curve([(-2.75, y + .1), (-2.6, y + .42), (-1.95, y + .55), (-1.3, y + .42), (-1.15, y + .1)], 5), '#23282e', edge=INK, ew=.08)
        hand = merged(tube(curve([(-1.95, y + .85), (-2.6, y + 2.3), (-4.4, y + 4.2), (-8, y + 6.2)], 8, False), [.78, 1.05, 1.9, 2.6]), 26)
        lay(p, hand, [(0, '#f6cfae'), (1, '#b88462')], (-5, 4, -2, 0), .1)
        for m in range(2):
            q = merged(tube(curve([(-2.75 - .55 * m, y + .95 + .18 * m), (-3.3 - .6 * m, y + 1.9), (-4.4, y + 3.3)], 7, False), [.66, .8, .9]), 26)
            lay(p, q, [(0, '#f0c4a0'), (1, '#b07c5a')], (-5, 4, -2, 0), .08)
        p.poly(curve([(-2.24, y + .78), (-2.12, y + 1.14), (-1.84, y + 1.16), (-1.7, y + .8), (-1.95, y + .62)], 5), '#fbe3d0', edge=INK, ew=.05)
        if down:
            p.lamp(-.9, -1.1, 1.6, '#ffffff', .8)
        facets(p, 0, -.5, 4.25, .03, 30)
    paper(f)
    if not f.clean:
        text = 'STENDEC'
        size = 168
        wide = [f.s.width(c, size) + 10 for c in text]
        x = 540 - sum(wide) / 2
        for n, c in enumerate(text):
            if n <= done:
                f.s.text(c, x + wide[n] / 2, 290, size, INK, 1, outline=.08)
                marks = CODE[c]
                total = sum(14 if m == '.' else 36 for m in marks) + 10 * (len(marks) - 1)
                u0 = x + wide[n] / 2 - total / 2
                for m in marks:
                    w = 14 if m == '.' else 36
                    f.s.pill(u0, 330, w, 14, RUST, 1., 7)
                    u0 += w + 10
            x += wide[n]


def scene_search(f, i):
    """Out of the window of a search plane."""
    t = f.t
    f.view(0, 0, 60)
    f.sky([(-16, '#55636f'), (16, '#8fa3b0')])
    with f.world() as p:
        p.box(-10, -17, 10, 17, p.shade(-9, 12, 9, -12, [(0, '#8d9aa6'), (1, '#46525e')]))
        for x in np.arange(-9, 10, 3):
            p.line([(x, -17), (x, 17)], '#35404a', .07)
            for y in np.arange(-16, 17, .7):
                p.disc(x + .22, y, .05, '#35404a')
        p.poly(crystal(0, 1.2, 8.1), '#5f6c78', edge=INK, ew=.16)
        for a, b in [(crystal(0, 1.2, 7.7)[k]) for k in range(6)]:
            p.disc(a, b, .17, '#c3ced4', edge=INK, ew=.05)
    move = (f.since(3)) * 2.6
    with beam(f, crystal(0, 1.2, 7.2), glow=.14, warm='#ffffff'):
        f.sky([(-8, '#dfeaf0'), (2, '#cfe2ec'), (12, '#86b2c9')])
        with f.world() as p:
            for row, (y, sc, sp, a) in enumerate(((.6, .32, .4, .45), (-1.6, .5, .7, .2), (-5.0, .8, 1.0, 0.))):
                for n in range(-1, 6):
                    x = -14 + n * 7.4 * (1 + .2 * row) - (move * sp) % (7.4 * (1 + .2 * row)) + row * 2.3
                    peak(p, x, y - 3, 12 * (.7 + .5 * sc), (5.5 + 2.2 * math.sin(n * 2.2 + row)) * (.6 + sc), 20 + n % 5 + row * 7, mix_hex('#ffffff', '#eef4f6', a), mix_hex('#7fa9be', '#dfeaf0', a), mix_hex(ROCK, '#dfeaf0', a), .07)
            p.box(-12, -9, 12, -7.2, '#ffffff')
            x, y = 6.5 - f.since(3) * 1.5, 5.2 + .2 * math.sin(t * 2)                 # the second search plane
            p.poly(curve([(x - 1.5, y), (x - .9, y + .22), (x + 1.0, y + .26), (x + 1.5, y + .7), (x + 1.55, y), (x + .6, y - .2), (x - 1.0, y - .22)], 5), '#dba744', edge=INK, ew=.07)
            p.poly([(x - .5, y + .1), (x + .4, y + .1), (x + .7, y - .5), (x + .2, y - .5)], '#a8742c', edge=INK, ew=.05)
            p.line([(x - 1.55, y + .5), (x - 1.55, y - .5)], INK, .08, .6)
        fog(f, '#ffffff', .22, .3, .75, seed=4, drift=60)
    with f.world() as p:
        facets(p, 0, 1.2, 7.2, .06)
        q = curve([(-3.4, -13), (-3.6, -8.6), (-2.3, -7.0), (-.9, -6.5), (.9, -6.5), (2.3, -7.0), (3.6, -8.6), (3.4, -13)], 7, False)       # the observer, from behind
        lay(p, q + [(3.4, -18), (-3.4, -18)], [(0, '#a86a3c'), (1, '#4f2f1c')], (0, -6, 0, -13), .14)
        p.poly(curve([(-1.5, -7.0), (0, -6.2), (1.5, -7.0), (1.2, -7.9), (-1.2, -7.9)], 5), '#f0e0c0', edge=INK, ew=.11)
        p.disc(0, -4.6, 1.5, '#8a5a34', edge=INK, ew=.14, squash=1.12)
        p.line(curve([(-1.45, -4.3), (0, -2.95), (1.45, -4.3)], 7, False), '#5f3a20', .2)
        for s in (-1, 1):                                                       # hands at the glasses
            arm = merged(tube(curve([(s * 2.8, -7.8), (s * 3.5, -5.6), (s * 1.75, -4.2)], 7, False), [1.3, 1.1, .8]), 22)
            lay(p, arm, [(0, '#b87848'), (1, '#5f3820')], (0, -4, 0, -8), .11)
            p.disc(s * 1.62, -4.1, .42, '#e0b08c', edge=INK, ew=.08)
    paper(f)
    words(f, 3, 'NOTHING', 270, 210, delay=share(f, 3, .7))


def scene_ahead(f, i):
    """Cloud all around. Only the light knows what is in front."""
    t = f.t
    k = cl(f.since(4) / 3)
    f.view(0, 0, 10.2)
    f.sky([(-90, '#a9c4d2'), (0, '#e6eff3'), (90, '#c9dbe4')])
    with f.world() as p:
        p.lamp(-20, 40, 70, '#ffffff', .6)
    fog(f, '#ffffff', .6, .0, 1., seed=3, drift=70, size=5)
    bx, by, r = mix(15, 18, k), -13, 35
    with beam(f, crystal(bx, by, r), glow=.16, warm='#fff2cc'):
        f.sky([(-60, '#5f9ab5'), (40, '#a9d0df')])
        with f.world() as p:
            for x, y, w, h, s in ((46, -62, 62, 54, 33), (20, -62, 84, 71, 31), (-5, -62, 46, 36, 32)):
                peak(p, x, y, w, h, s, '#ffffff', '#86aec4', ROCK2, .6)
            f_ = [(-60, -48), (-20, -46), (10, -50), (60, -48), (60, -80), (-60, -80)]
            p.poly(f_, '#e9f2f5', edge=INK, ew=.4)
    flying(f, mix(-28, -21, k), 15 + 1.0 * math.sin(t * 1.9), -4 + .8 * math.sin(t * 1.3), .60, t)
    with f.world() as p:
        facets(p, bx, by, r, .3)
    f.cloud([(-52 + d - (t * 26) % 170 + 90, e, q) for d, e, q in ((0, 42, 13), (13, 45, 11), (-13, 43, 10), (60, -58, 15), (74, -56, 12), (48, -55, 11))], '#ffffff', '#c3d6df', .85)
    fog(f, '#ffffff', .55, .66, 1., seed=6, drift=90)
    fog(f, '#ffffff', .4, .0, .3, seed=5, drift=90)
    paper(f)
    words(f, 4, 'STILL AHEAD', 290, 170, delay=share(f, 4, .5))


def tiny(p, x, y, s, tone, ghost=False, tilt=0.):
    """The plane as a small sign on the map, from the side."""
    with p.at(x, y, tilt, s):
        q = curve([(4.0, 0), (3.0, .5), (2.4, .85), (-3.0, .5), (-3.7, 1.35), (-4.1, 1.35), (-4.0, .1), (-1.2, -.42), (2.8, -.42)], 5)
        if ghost:
            p.poly(q, '#ffffff', .55)
            p.line(q + q[:1], tone, .16, 1., dash=[.38, .3])
            p.line([(-.9, 0), (1.5, -.05)], tone, .2, 1., dash=[.38, .3])
        else:
            lay(p, q, [(0, '#ffffff'), (1, '#8a98a2')], (0, 1, 0, -.5), .16)
            p.poly([(-1.1, .1), (1.8, .1), (1.3, -.3), (-.6, -.3)], '#aebac2', edge=INK, ew=.1)
            p.line([(2.1, .7), (2.1, -.8)], INK, .1, .7)
            p.line([(-3, .2), (3.6, .05)], RED, .14)


def scene_wind(f, i):
    """A cut through the Andes. Not to scale: heights are stretched."""
    t = f.t
    k = eo(f.since(5, .2) / 1.5)
    f.view(0, 0, 70)
    f.sky([(-14, '#dcebf1'), (4, '#f8fbf9'), (14, '#c3dae6')])
    land = [(-9, -6), (-7.8, -5.4), (-6.6, -4.6), (-5.4, -3.9), (-4.4, -1.6), (-3.5, -2.1), (-2.5, .9), (-1.6, -.1), (-.5, 2.3), (.5, .5), (1.4, 1.5), (2.4, -1.4), (3.4, -.8), (4.6, -4.2), (6.0, -5.2), (7.4, -5.5), (9, -5.5)]
    hx, hy, r = -4.1, 3.3, 3.4
    with f.world() as p:
        full = land + [(9, -16), (-9, -16)]
        lay(p, full, [(0, '#b3bcc6'), (.5, '#8a8f9c'), (1, '#4f5666')], (0, 2, 0, -12), .16)
        with p.clip(full):
            for a, b in zip(land, land[1:]):                                     # lit and shaded slopes
                if b[1] < a[1]:
                    p.poly([a, b, (b[0] - .3, b[1] - 1.5), (mix(a[0], b[0], .35), mix(a[1], b[1], .5) - 1.1), (a[0] + .1, a[1] - 2.0)], '#39404e', .35)
            r_ = np.random.default_rng(3)
            for a, b, c in r_.random((60, 3)):
                x, y = -9 + 18 * a, -14 + 12 * b
                p.line([(x, y), (x + .5 + c, y - .3)], '#39404e', .05, .5)
        for a, b, c in ((-4.4, -1.6, .9), (-2.5, .9, 1.3), (-.5, 2.3, 1.7), (1.4, 1.5, 1.2), (3.4, -.8, .8)):       # snow caps
            p.poly([(a, b), (a + .5 * c, b - .95 * c), (a + .22 * c, b - .72 * c), (a, b - 1.0 * c), (a - .22 * c, b - .7 * c), (a - .46 * c, b - .9 * c)], '#ffffff', edge=INK, ew=.07)
        for n in range(6):                                                     # Santiago
            x = 5.0 + n * .42
            p.box(x, -5.35 - .02 * n, x + .34, -4.9 + .28 * (n % 3), '#f3e4c2', edge=INK, ew=.05)
            p.box(x + .1, -4.95 + .2 * (n % 3), x + .2, -4.85 + .2 * (n % 3), '#d98a4a')
        for n in range(17):                                                    # the headwind, high up
            u = (t * (.55 + .05 * (n % 4)) + n * .237) % 1
            y = 1.9 + (n * .618 % 1) * 5.6
            x = 10 - 21 * u
            p.line([(x, y), (x + 1.6, y + .05), (x + 2.6, y - .02)], '#7fb0c6', .09, .9)
            p.line([(x + .35, y + .22), (x, y), (x + .35, y - .2)], '#7fb0c6', .09, .9)
    with beam(f, crystal(hx, hy, r), glow=.3, warm='#ffe7b0'):
        with f.world() as p:
            p.box(-10, -3, 2, 9, p.shade(0, 7, 0, 0, [(0, '#8fd0e0'), (1, '#d9f0ee')]))
            for n in range(14):
                u = (t * (.9 + .06 * (n % 4)) + n * .237) % 1
                y = .6 + n * .46
                x = hx + 4.6 - 9 * u
                p.line([(x, y), (x + .9, y + .04), (x + 1.7, y - .02)], '#2f86a3', .13, .95)
                p.line([(x + .4, y + .26), (x, y), (x + .4, y - .24)], '#2f86a3', .13, .95)
            tiny(p, hx + .12 * math.sin(t * 9), hy, .66, INK)
    gx = mix(hx, 4.9, k)
    with f.world() as p:
        facets(p, hx, hy, r, .04)
        if k > .05:
            tiny(p, gx, mix(hy, 3.0, k), .52, RUST, True)
            for s, x in ((-1, hx), (1, mix(hx, 6.2, k))):
                p.line([(0, -4.35), (x, -4.35)], CHALK, .11)
                p.line([(x - s * .35, -4.1), (x, -4.35), (x - s * .35, -4.6)], CHALK, .11)
    if not f.clean:
        f.tag('THEY WERE HERE', hx + .9, 6.95, CHALK, f.k(5, .3, .3), 42, 'c')
        f.tag('THEY THOUGHT', 4.9, 4.5, CHALK, f.k(5, 1.2, .3), 42, 'c')
        f.tag('ABOUT 50 MILES', .9, -4.35, CHALK, f.k(5, 1.4, .3), 50, 'c')
    fog(f, '#ffffff', .4, .8, 1., seed=6)
    paper(f)
    words(f, 5, 'HEADWIND', 240, 180, delay=.1)


def scene_avalanche(f, i):
    """Snow comes down, and then it is quiet."""
    t = f.t
    u = f.since(6)
    f.view(0, 0, 17)
    if u > 0:
        f.shake(5 * math.exp(-u * .7))
    f.sky([(-60, '#9fc0d0'), (10, '#c3dbe6'), (60, '#6f9fb8')])
    slope = lambda x: 20 - .62 * (x + 32) + 1.6 * math.sin(x * .21)
    with f.world() as p:
        peak(p, -22, 8, 66, 52, 41, '#ffffff', '#93b6c8', ROCK2, .4)
        peak(p, 20, -12, 60, 46, 42, '#f4f9fa', '#a9c6d4', ROCK, .35)
    fog(f, '#f4f8f8', .5, .1, .55, seed=3)
    with f.world() as p:
        xs = np.linspace(-36, 36, 60)
        q = [(x, slope(x)) for x in xs]
        p.poly(q + [(36, -70), (-36, -70)], p.shade(0, 20, 0, -50, [(0, '#e3eff4'), (.5, '#b3d0de'), (1, '#6f9fb8')]))
        p.line(q, INK, .3)
        for n in range(8):
            p.line([(x, slope(x) - 3 - 4.5 * n) for x in xs], '#a9c9d8', .14, .8)
    bury = ss((u - .7) / 1.6)
    bx, by, r = 5, -8.5, 17.4
    with beam(f, crystal(bx, by, r), glow=.2, warm='#fff2cc'):
        f.sky([(-30, '#bfe0ea'), (10, '#e9f6f6')])
        with f.world() as p:
            lay(p, [(x, slope(x) - 9.5) for x in xs] + [(36, -70), (-36, -70)], [(0, '#d9ecf2'), (1, '#6fb3c9')], (0, 0, 0, -30), .3)
        wreck(f, bx, by - 1.5, .40, t)
        with f.world() as p:
            line = lambda x: slope(x) - 9.5 + 15.5 * bury * ss((u * 30 - (x + 14) * .7) / 14)
            q = [(x, line(x) + .5 * math.sin(x * 1.1 + t * 4) * (bury < 1)) for x in xs]
            p.poly(q + [(36, -70), (-36, -70)], '#a9d6e2', .0 if bury <= 0 else .55)
            p.line(q, '#ffffff', .5, min(1., bury * 4))
            r_ = np.random.default_rng(5)
            for a, b, c in r_.random((90, 3)):
                x, y = bx - r + 2 * r * a, by - r + 2 * r * b
                if y < line(x) and bury > .1:
                    p.disc(x, y, .25 + .5 * c, '#ffffff', .9, edge='#a9c9d8', ew=.06)
    with f.world() as p:
        facets(p, bx, by, r, .16)
    front = mix(-44, 52, cl(u / 2.3))                                            # the powder cloud
    if u > 0:
        balls = []
        r_ = np.random.default_rng(7)
        for a, b, c in r_.random((30, 3)):
            x = front - 30 * a
            if x > -46:
                balls.append((x, slope(min(36, max(-36, x))) + 2.5 + (6 + 5 * math.sin(t * 5 + b * 9)) * b + 2 * (1 - a), (3.2 + 4.6 * c) * (.6 + .6 * (1 - a))))
        f.cloud(balls, '#ffffff', '#a3c4d4', 1.)
        with f.world() as p:
            for a, b, c in r_.random((40, 3)):
                x = front + 3 - 24 * a
                p.disc(x, slope(min(36, max(-36, x))) + 1 + 8 * b * abs(math.sin(t * 6 + c * 9)), .3 + .7 * c, '#ffffff', edge='#8fb0c0', ew=.08)
    fog(f, '#ffffff', .45, .78, 1., seed=6, drift=60)
    paper(f)
    words(f, 6, 'IN SECONDS', 270, 170, delay=share(f, 6, .55))


def flake(p, x, y, r, turn, tone='#ffffff', w=.1, edge=True):
    for k in range(6):
        a = math.radians(turn + 60 * k)
        u, v = math.cos(a), math.sin(a)
        arms = [[(x, y), (x + r * u, y + r * v)]]
        for s in (.42, .7):
            for e in (-1, 1):
                b = a + e * .9
                arms.append([(x + r * s * u, y + r * s * v), (x + r * (s * u + .3 * math.cos(b)), y + r * (s * v + .3 * math.sin(b)))])
        if edge:
            for q in arms:
                p.line(q, '#5f93ac', r * w * 2.0)
        for q in arms:
            p.line(q, tone, r * w)


def scene_ice(f, i):
    """What years do to a snowflake."""
    t = f.t
    u = f.since(7)
    press = ss((u - .25) / 1.0)
    go = max(0, u - share(f, 7, .55)) * 2.4
    f.view(0, 0, 100)
    with f.world() as p:
        p.box(-6, -10, 6, 10, p.shade(0, 9, 0, -9, [(0, '#e6f1f5'), (.5, '#b9d6e2'), (1, '#6fa6bd')]))
        r = np.random.default_rng(3)
        for a, b, c in sorted(r.random((54, 3)).tolist(), key=lambda q: q[2]):
            y = 9.5 - 19 * b
            x = -5.6 + 11.2 * a + go * .55
            s = (.7 + .8 * c) * (1 - .35 * press)
            flake(p, (x + 6) % 12 - 6, y * (1 - .06 * press) - .5 * press, s, a * 60 + 8 * math.sin(t + b * 9), '#ffffff', .11)
    with beam(f, crystal(0, -.2, 4.7, 30), glow=.24, warm='#fff2cc'):
        with f.world() as p:
            depth(p, -6, -6, 6, 6, t, 9, 50)
            s0 = 1.5
            k = 0
            for row in range(-4, 6):                                            # crystals grown together
                for col_ in range(-4, 6):
                    k += 1
                    x = (col_ + (.5 if row % 2 else 0)) * s0 * 1.74 + (go * (1 + .09 * row)) % (s0 * 1.74)
                    y = row * s0 * 1.5
                    q = crystal(x, y, s0 * mix(.55, .985, press), 30)
                    c = ('#b9ecf0', '#7fd0de', '#4fb0c8', '#9fdfe8')[(row * 3 + col_ * 5) % 4]
                    p.poly(q, p.shade(x - s0, y + s0, x + s0, y - s0, [(0, mix_hex(c, '#ffffff', .6)), (1, c)]), edge='#1f6f8c', ew=.05)
                    p.line([(mix(x, q[2][0], .7), mix(y, q[2][1], .7)), (mix(x, q[3][0], .7), mix(y, q[3][1], .7))], '#ffffff', .07, .9)
    with f.world() as p:
        facets(p, 0, -.2, 4.7, .035, 30)
        if go > 0:                                                             # it slides
            a = min(1, go)
            for y in (5.0,):
                p.line([(-2.6, y), (2.2, y)], INK, .2, a)
                p.poly([(2.0, y + .36), (2.9, y), (2.0, y - .36)], INK, a)
    paper(f)
    words(f, 7, 'IT MOVES', 270, 190, delay=share(f, 7, .58))


@functools.lru_cache(None)
def merlin():
    """A twelve-cylinder engine, worn by fifty years of ice."""
    def paint(p):
        q = curve([(-6.6, 1.6), (-6.2, 2.9), (4.4, 2.9), (6.0, 1.9), (6.8, .6), (6.3, -1.0), (4.0, -2.0), (-4.0, -2.2), (-6.4, -1.0)], 7)
        lay(p, q, [(0, '#aeb6ba'), (.5, '#6f7a82'), (1, '#39424c')], (0, 3, 0, -2), .2)
        lay(p, curve([(-5.8, 2.6), (-5.6, 4.0), (3.6, 4.0), (4.0, 2.6)], 4), [(0, '#8f8a84'), (1, '#4a4a4e')], (0, 4, 0, 2.6), .18)
        for n in range(6):
            x = -5.0 + n * 1.5
            p.box(x - .5, 2.3, x + .5, 3.5, ('#a86a42', '#8a5436')[n % 2], edge=INK, ew=.12)
            p.poly(curve([(x - .34, 2.2), (x + .34, 2.2), (x + .1, 1.0), (x - .6, .8)], 5), '#5a4a44', edge=INK, ew=.12)
            p.disc(x, 3.0, .2, '#2a2a2e')
        for x in np.arange(-5.8, 5.6, .95):
            p.disc(x, -1.1, .16, '#c3ccd0', edge=INK, ew=.05)
        p.line(curve([(-6, .3), (-2, .1), (2, .4), (6, .1)], 6, False), '#2f3840', .3)
        p.line(curve([(-5.5, -.4), (-2, -.5), (3, -.2), (5.6, -.6)], 6, False), '#a86a42', .22)
        lay(p, disc(6.9, .3, 1.35, 30), [(0, '#c3ccd0'), (1, '#4f5a64')], (6, 1.4, 8, -1), .18)
        p.disc(6.9, .3, .5, '#2f3840', edge=INK, ew=.1)
        r = np.random.default_rng(3)
        for a, b, c in r.random((70, 3)):
            p.disc(-6 + 12 * a, -1.8 + 5.4 * b, .05 + .16 * c, ('#a8603a', '#3a3a3e')[int(c * 2)], .6)
    return Art(-8, -3, 9, 5, 60, paint, grain=.08)


def scene_engine(f, i):
    """Down through the ice, and out."""
    t = f.t
    half = share(f, 8, .40)
    if f.since(8) < half:
        u = cl(f.since(8) / max(.5, half))
        f.view(0, 0, 11.2)
        f.sky([(-60, '#cfe2ea'), (20, '#f6faf9'), (80, '#bcd6e2')])
        f.art(range_(), 4, 14, scale=.95)
        fog(f, '#f4f8f8', .55, .1, .55, seed=3)
        bed = lambda x: 22 - .78 * (x + 50) - 7 * math.sin((x + 50) / 100 * math.pi)
        top = lambda x: bed(x) + 21 * math.sin(max(0, min(1, (x + 58) / 104)) * math.pi) ** .55
        xs = np.linspace(-50, 50, 60)
        with f.world() as p:
            p.box(-60, -90, 60, 15, '#eaf2f5')
            lay(p, [(x, top(x)) for x in xs] + [(x, bed(x)) for x in xs[::-1]], [(0, '#ffffff'), (.5, PALE), (1, ICE)], (0, 30, 0, -40), .4)
            for n in range(1, 6):
                p.line([(x, mix(top(x), bed(x), n / 6)) for x in xs], '#8fbdd0', .22, .8)
            for n in range(9):                                                  # crevasses
                x = -38 + n * 9
                p.poly([(x, top(x)), (x + 1.6, top(x + 1.6)), (x + 1.2, top(x) - 5 - n % 3)], DEEP, edge=INK, ew=.14)
            lay(p, [(x, bed(x)) for x in xs] + [(50, -90), (-50, -90)], [(0, '#8a8f9c'), (1, '#4f5666')], (0, 0, 0, -70), .5)
        x = mix(-22, 17, ss(u))
        y = mix(top(x), bed(x), .5)
        with beam(f, crystal(x, y, 18.5), glow=.24, warm='#fff2cc'):
            with f.world() as p:
                depth(p, x - 20, y - 20, x + 20, y + 20, t)
            wreck(f, x, y, .40, t)
            with f.world() as p:
                lay(p, [(v, bed(v)) for v in xs] + [(50, -90), (-50, -90)], [(0, '#c98a5c'), (1, '#6a4634')], (0, 0, 0, -70), .5)
        with f.world() as p:
            facets(p, x, y, 18.5, .2)
        paper(f)
        if not f.clean:
            f.s.text(str(int(mix(1947, 1998, u))), 540, 300, 230, INK, outline=.07)
        return
    f.view(0, 0, 62 + 2 * cl(f.since(8, half) / 2.4))
    f.sky([(-10, '#cfe2ea'), (4, '#f6faf9'), (16, '#bcd6e2')])
    with f.world() as p:
        for x, w, h, s in ((-6, 14, 9, 51), (5, 16, 11, 52)):
            peak(p, x, 1.0, w, h, s, '#ffffff', '#a9c6d4', mix_hex(ROCK, PALE, .3), .09)
    fog(f, '#f4f8f8', .6, .1, .55, seed=3)
    with f.world() as p:
        icefield(p, -10, 10, -2.2, 3.2, 54, [ICE, PALE, '#b9dbe6', DEEP], (1.4, 2.6), .06)
        p.line([(x, 3.2 + .25 * math.sin(x * 1.4)) for x in np.linspace(-10, 10, 40)], '#ffffff', .5)
        moraine(p, -10, 10, -2.0, -17, 9, .19)
    with beam(f, crystal(-.4, -1.4, 7.4, 0), glow=.28, warm='#ffe7b0'):
        with f.world() as p:
            p.box(-10, -2, 10, 7, p.shade(0, 5, 0, -2, [(0, '#8fd8e6'), (1, '#dff6f4')]))
            icefield(p, -10, 10, -2.2, 3.0, 55, ['#8fd8e6', '#c3eef0', '#a9e2ea', '#3fa3bd'], (1.4, 2.6), .06)
            moraine(p, -10, 10, -2.0, -17, 9, .19)
            p.disc(-.2, -4.9, 6.6, '#3a2f34', .4, squash=.14)
        f.art(merlin(), -.5, -2.4, -6, .84)
        with f.world() as p:
            airscrew(p, 5.5, -2.9, 3.1, 64, False, True)
    with f.world() as p:
        facets(p, -.4, -1.4, 7.4, .05)
        climber(p, -5.6, -8.6, 6.1, '#c8503f', 1, [(.8, 4.5), (1.5, 4.5), (2.3, 4.8)])
        climber(p, 5.2, -8.9, 5.8, '#4f8fa0', -1)
    fog(f, '#f4f8f8', .5, .78, 1., seed=6)
    paper(f)
    words(f, 8, 'AN ENGINE', 300, 180, delay=half + .15)


def scene_tire(f, i):
    """Cut open by the light: still round, because there is still air in it."""
    t = f.t
    green = f.k(9, share(f, 9, .52), .5)
    f.view(0, 0, 118 + 5 * cl(f.since(9) / 2.6))
    with f.world() as p:
        icefield(p, -6, 6, -2, 10, 61, [ICE, PALE, '#b9dbe6', DEEP], (1.8, 3.4), .05)
        moraine(p, -6, 6, -2.8, -10, 11, .2)
        p.disc(.2, -3.95, 4.3, '#2f3844', .4, squash=.13)
    if green:
        clue(f, 0, .1, 4.6, green)
    with f.world() as p:
        wheel(p, 0, .1, 4.05, 6, green, 1.0)
    cx, cy, r = 1.15, .1, 3.15
    with beam(f, crystal(cx, cy, r, 0), glow=.26, warm='#fff2cc'):
        with f.world() as p:
            p.box(-6, -6, 6, 6, '#bfe9ee')
            p.disc(0, .1, 4.05, mix_hex('#39424c', CLUE, green * .8), edge=INK, ew=.1)
            p.disc(0, .1, 3.62, p.shade(0, 4, 0, -4, [(0, '#ffffff'), (1, mix_hex('#bfe9ee', CLUE, green * .55))]), edge=INK, ew=.07)
            r_ = np.random.default_rng(5)
            for a, b, c in r_.random((46, 3)):                                   # air, pressing outwards
                an, u = a * 6.28, (b + t * (.25 + .25 * c)) % 1
                d = 2.3 + 1.2 * u
                p.disc(d * math.cos(an + .3 * math.sin(t + c * 5)), .1 + d * math.sin(an + .3 * math.sin(t + c * 5)), .05 + .06 * c, mix_hex('#4f97b3', CLUE, green), 1 - u * .5, edge=mix_hex('#4f97b3', INK, green), ew=.02)
            for k in range(8):
                an = k * math.pi / 4 + .2
                d = 2.55 + .22 * math.sin(t * 4)
                a, b = (d * math.cos(an), .1 + d * math.sin(an)), ((d + .72) * math.cos(an), .1 + (d + .72) * math.sin(an))
                p.line([a, b], INK, .11)
                n = (-math.sin(an), math.cos(an))
                p.poly([(b[0] + .26 * n[0], b[1] + .26 * n[1]), (b[0] + .34 * math.cos(an), b[1] + .34 * math.sin(an)), (b[0] - .26 * n[0], b[1] - .26 * n[1])], INK)
            p.disc(0, .1, 2.2, '#8a98a2', edge=INK, ew=.1)
            p.disc(0, .1, 1.62, p.shade(-1.2, 1.5, 1.2, -1.4, [(0, '#f2f4f0'), (1, '#7a8790')]), edge=INK, ew=.07)
            p.disc(0, .1, .66, '#c9a24a', edge=INK, ew=.08)
            p.disc(0, .1, .28, '#39424c')
    with f.world() as p:
        facets(p, cx, cy, r, .03)
    fog(f, '#f4f8f8', .45, .76, 1., seed=6)
    paper(f)
    words(f, 9, '50 YEARS', 270, 200, delay=.1)


def draw(f):
    i = f.i
    if i == 0:
        f.view(0, 4, 10.3 + .25 * cl(f.since(0) / 3))
        glacier(f)
        paper(f)
        words(f, 0, 'INSIDE THE ICE', 262, 150, delay=-.4)
    elif i == 10:
        f.view(0, 4, 10.3)
        k = ss((f.t - f.scene.total + .45) / .4)
        glacier(f, green=1 - .5 * k)
        paper(f)
        half = share(f, 10, .52)
        if f.since(10) < half:
            words(f, 10, 'STILL IN THERE', 262, 150, delay=.15)
        else:
            words(f, 10, 'STENDEC', 290, 190, delay=half)
    else:
        {1: scene_radio, 2: scene_word, 3: scene_search, 4: scene_ahead, 5: scene_wind, 6: scene_avalanche, 7: scene_ice, 8: scene_engine, 9: scene_tire}[i](f, i)


def cover(f):
    f.view(-1, 3, 11.6, 1010)
    glacier(f, green=.35)
    paper(f)
    f.s.text('FROZEN', 540, 330, 200, INK, outline=.08, fit=900)


def sound(m):
    m.score('space', energy=.5, quiet=[(m.at(6) + 1.8, m.at(7) + .1)])
    m.fx(m.rush(m.seconds, 160, 1100), 0, .30)                                    # wind over ice
    m.fx(m.groan(1.6, 90, 58), .0, .5)                                           # the ice, working
    tone = lambda d: np.sin(2 * np.pi * 720 * np.arange(int(d * 48000)) / 48000) * np.minimum(1, np.minimum(np.arange(int(d * 48000)), np.arange(int(d * 48000))[::-1]) / 200)
    for a, d, n in morse():                                                     # STENDEC, in the first two seconds already
        m.fx(tone(d), .1 + a * .8, .13, .3)
    for k in range(int((m.q[1][1] - m.q[1][0]) / .09)):
        m.fx(tone(.05 if k * 7 % 5 else .11), m.at(1) + .1 + .13 * k, .09 if (k * 5) % 7 else 0, .3)
    m.fx(m.rumble(3.6, 120), m.at(1), .7)
    for a, d, n in morse():
        m.fx(tone(d), m.at(2) + .30 + a, .34)
        m.fx(m.tick(1500), m.at(2) + .30 + a, .25)
    m.fx(m.rumble(3.4, 150), m.at(3), .7)
    m.fx(m.boom(1.8, 46), m.at(3) + .7 * (m.q[3][1] - m.q[3][0]), .5)
    m.fx(m.rumble(3.0, 120), m.at(4), .8)
    m.fx(m.whoosh(1.6, 200, 1500), m.at(4) + .4 * (m.q[4][1] - m.q[4][0]), .6)
    for k in range(3):
        m.fx(m.rush(1.3, 500, 4200), m.at(5) + .1 + 1.0 * k, .8, .6 - .6 * k)
    m.fx(m.rumble(3.2, 90), m.at(6) - .05, 1.5)
    m.fx(m.rush(2.8, 180, 2600), m.at(6) + .05, 1.0)
    m.fx(m.explosion(2.4), m.at(6) + .2, .25)
    for k in range(6):
        m.fx(m.tick(3400 + 260 * k), m.at(7) + .15 + .15 * k, .3, (k % 3 - 1) * .6)
    m.fx(m.groan(1.8, 84, 52), m.at(7) + .5 * (m.q[7][1] - m.q[7][0]), .9)
    m.fx(m.groan(1.5, 76, 60), m.at(8) + .1, .7)
    m.fx(m.crack(), m.at(8) + .4 * (m.q[8][1] - m.q[8][0]), .6)
    m.fx(m.clank(190), m.at(8) + .42 * (m.q[8][1] - m.q[8][0]), .6)
    m.fx(m.knock(96), m.at(9) + .1, .8)
    m.fx(m.rush(1.3, 2400, 9000), m.at(9) + .5 * (m.q[9][1] - m.q[9][0]), .28)
    m.fx(m.groan(1.8, 82, 56), m.at(10) + .1, .5)
    for a, d, n in morse():
        m.fx(tone(d), m.at(10) + .52 * (m.q[10][1] - m.q[10][0]) + a * .8, .16, -.3)
