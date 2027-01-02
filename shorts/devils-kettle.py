"""The river that loses half of itself. Units are feet: the lip of the falls is y = 21, the lower pool y = -24, the hole lies at x = -14.

The Brule River in Minnesota splits on a nose of rhyolite: one half drops about 50 ft into a pool, the other into a pothole in the rock.
The light is a jagged crack in the stone. Nobody has seen the inside: the chamber and the way out are a simplified guess.
"""
import functools
import math

import numpy as np

from studio.beam import beam, clue, disc, fog, ink, paper
from studio.cut import CHALK, CLUE, INK, RUST, Art, cl, eo, mix, ss
from studio.mind import curve, mix_hex

ID = 'devils-kettle'
TOPIC = "Devil's Kettle"
KIND = 'nature'
OBJECT = 'a waterfall that drops into a hole in the rock'
STATE = 'solved'
STORY = 'the test'
TITLE = "Devil's Kettle Swallows Half a River, But Nothing Is Missing"
ABOUT = ("At Devil's Kettle in Judge C.R. Magney State Park, Minnesota, half of the Brule River drops into a hole in the rock. In late 2016 hydrologists measured the river above and below the falls: "
         '123 and 121 cubic feet per second, practically the same. So the water comes back into the river close below the falls. '
         'The exact way out has never been seen, and a dye test planned for 2017 was not carried out. Why nothing floats up again is the best explanation of the researchers, not a proof. The inside of the rock is a simplified guess.')
TAGS = ["Devil's Kettle", 'Minnesota', 'Waterfall', 'Nature Mystery', 'Geology']
SOURCES = [
    ('123 cubic feet per second above the falls and 121 several hundred feet below, late fall 2016; rhyolite as hard as granite; no tunnels in rhyolite or basalt; recirculating currents that break things up '
     'and hold them under; a dye test planned for 2017', 'https://dnr.state.mn.us/mcvmagazine/issues/2017/mar-apr/devils-kettle-mystery.html'),
    ('GPS trackers, dyes and ping-pong balls thrown in and never found; the stories about Canada and Lake Superior; the other half drops 50 feet; the water probably comes up very close to the falls',
     'https://www.mprnews.org/amp/story/2017/02/28/hydrologists-solve-minnesota-devils-kettle-falls-mystery'),
    ('Flow above and below nearly the same, no loss of water below the kettle', 'https://content.govdelivery.com/accounts/MNDNR/bulletins/18a428c'),
    ('The dye test was not done in the fall of 2017, because the measurement had already answered the question', 'https://archive.wtip.org/dnr-does-not-complete-dye-trace-study'),
    ('Logs and ping-pong balls that vanished, the plunge pool and its currents', 'https://www.startribune.com/article/414996694'),
]
LINES = [
    ('Half of this river|falls into a *hole,* and vanishes.', None, .20),
    ('People threw in ping-pong balls,|even *GPS trackers.* Gone.', 'People threw in ping-pong balls, even G. P. S. trackers. Gone.', .22),
    ('Some said it ran|all the way to *Canada.*', None, .20),
    ("But this rock is old *lava.*|It doesn't make *caves.*", None, .24),
    ('So in 2016, scientists|*measured* the river.', 'So in twenty sixteen, scientists measured the river.', .20),
    ('Above the hole: *123*|cubic feet a second.', 'Above the hole: one hundred twenty-three cubic feet a second.', .20),
    ('Below the falls: *121.*', 'Below the falls: one hundred twenty-one.', .50),
    ("For a river, that's the *same.*|Nothing is missing.", None, .22),
    ('It must slip back in|just *below* the falls.', None, .24),
    ('And the balls? The hole|probably *tears* them apart.', None, .22),
    ('One dye test could show|the way *out.*|They called it off.', None, .10),
]

MIST, GOLD_, AMBER, BROWN, FOAM = '#f4ead2', '#dca53c', '#5b93ad', '#2c566e', '#f8fbf4'
ROCK = ['#8a6a6c', '#9a7872', '#7b5f66', '#a88478', '#8f7074']
WARM = ['#e59a5c', '#d8854b', '#eeb075', '#cf7743']


def lay(p, pts, stops, box, ew=.3):
    p.poly(pts, p.shade(*box, stops))
    if ew:
        ink(p, pts, ew)


def words(f, i, text, y=300, size=150, **k):
    f.big(i, text, y, size, INK, **k)


def share(f, i, k):
    return k * (f.q[i][1] - f.q[i][0])


# --- rock, trees -----------------------------------------------------------------------
def blocks(p, x0, x1, y0, y1, seed, tones, size=(3.2, 6.4), ew=.16, tall=1.9, lean=.9):
    """Jointed volcanic rock: upright blocks with a lit edge."""
    r = np.random.default_rng(seed)
    p.box(x0 - 1, y0 - 1, x1 + 1, y1 + 1, mix_hex(tones[2], '#1c1416', .55))
    x = x0 - 1
    while x < x1 + 1:
        w, y = r.uniform(*size), y1 + 2 * r.random()
        while y > y0 - 1:
            h = r.uniform(size[0] * 1.1, size[1] * tall)
            j = (r.random(8) - .5) * lean
            q = [(x + .1 + j[0], y - h + j[1]), (x + w - .1 + j[2], y - h + j[3]), (x + w - .1 + j[4], y + j[5]), (x + .1 + j[6], y + j[7])]
            c = tones[int(r.integers(len(tones)))]
            p.poly(q, p.shade(x, y, x + w, y - h, [(0, mix_hex(c, '#fff2dc', .26)), (.45, c), (1, mix_hex(c, '#2a1a20', .34))]))
            p.line([q[3], q[2]], '#fff0d4', ew * .8, .55)
            ink(p, q, ew)
            if r.random() < .45:
                u = r.random()
                p.line([(x + w * u, y - h * .15), (x + w * (u + .1), y - h * .5), (x + w * (u - .05), y - h * .8)], '#3a2428', ew * .6, .6)
            y -= h
        x += w


def spruce(p, x, y, h, tone, dark, seed=1):
    r = np.random.default_rng(seed)
    p.line([(x, y), (x, y + h * .3)], dark, h * .03)
    for k in range(12):
        v, w = y + h * (.10 + .072 * k), h * .24 * (1 - k / 12.5) * (.85 + .3 * r.random())
        q = [(x - w, v - h * .03), (x - w * .5, v + h * .01), (x, v + h * .16), (x + w * .5, v + h * .01), (x + w, v - h * .035), (x + w * .35, v - h * .01), (x, v - h * .03), (x - w * .4, v - h * .01)]
        p.poly(q, mix_hex(tone, dark, .1 + .5 * (k % 2)), edge=dark, ew=h * .006)


def birch(p, x, y, h, tone, dark, seed=1, trunk='#f3ead6'):
    r = np.random.default_rng(seed)
    way = curve([(x, y), (x + h * .03 * (r.random() - .5), y + h * .5), (x + h * .07 * (r.random() - .5), y + h * .95)], 8, False)
    p.line(way, dark, h * .038)
    p.line(way, trunk, h * .024)
    for v in np.arange(.06, .6, .06):
        p.line([(x - h * .01, y + h * v), (x + h * .006, y + h * v)], dark, h * .007)
    for a, b, c in r.random((46, 3)):
        an, d = a * 6.28, b ** .5
        px, py = x + h * .22 * d * math.cos(an), y + h * (.70 + .28 * d * math.sin(an))
        p.disc(px, py, h * (.035 + .035 * c), mix_hex(tone, ('#fff0b8', dark)[int(c * 5) % 2], .1 + .3 * c), .94, squash=.8)


@functools.lru_cache(None)
def woods():
    """The autumn forest behind the falls, three rows deep in the mist."""
    def paint(p):
        r = np.random.default_rng(4)
        for row, (y, h, fade, n) in enumerate(((27, 42, .66, 15), (25, 34, .42, 12), (22, 26, .16, 11))):
            for k in range(n):
                x = -62 + 124 * (k + .2 + .6 * r.random()) / n
                if row == 2 and abs(x - 3) < 26:
                    continue
                hh, dark = h * (.75 + .5 * r.random()), mix_hex('#4a4136', MIST, fade)
                if r.random() < (.5, .42, .5)[row]:
                    spruce(p, x, y, hh, mix_hex('#6f8367', MIST, fade), dark, k + row * 20)
                else:
                    birch(p, x, y, hh * .86, mix_hex((GOLD_, '#d98a34', '#e6bf58')[k % 3], MIST, fade), dark, k + row * 20, mix_hex('#f6eedc', MIST, fade))
    return Art(-62, 18, 62, 80, 12, paint, grain=.03)


@functools.lru_cache(None)
def cliff():
    """The closed rock: wall, nose in the middle, bench with the hole, right buttress."""
    def paint(p):
        with p.clip([(-46, 24), (-36, 27), (-22, 21.5), (-7, 21.5), (-7, 2), (-46, 2)]):
            blocks(p, -46, -6, 0, 28, 3, ROCK)
            p.poly([(-46, 28), (-7, 28), (-7, 2), (-46, 2)], p.shade(0, 28, 0, 2, [(0, '#fff2dc', 0.), (1, '#2a1a20', .35)]))
        with p.clip([(5, 21.5), (27, 21.5), (27, -25), (5, -25)]):
            blocks(p, 5, 27, -26, 22, 5, [mix_hex(c, '#33232a', .32) for c in ROCK])
        right = [(25, -26), (24, -8), (26, 8), (25, 22), (29, 28), (38, 27), (46, 30), (46, -26)]
        with p.clip(right):
            blocks(p, 23, 46, -27, 31, 6, ROCK)
        ink(p, right, .5, close=False)
        bench = [(-46, 9.5), (-30, 9), (-14, 9.4), (0, 8.6), (2, 3), (-46, 3)]
        lay(p, bench, [(0, '#8f7074'), (1, '#c9a595')], (0, 9.5, 0, 3), .3)
        r = np.random.default_rng(9)
        for a, b, c in r.random((26, 3)):
            x, y = -45 + 46 * a, 3.4 + 5 * b
            p.line([(x, y), (x + 3 + 4 * c, y + .2)], '#5a4248', .16, .7)
        front = [(-46, 3), (-30, 3.3), (-24, 2.6), (-14, 2.0), (-5, 2.7), (2, 3.2), (4, -10), (3, -26), (-46, -26)]
        with p.clip(front):
            blocks(p, -46, 4, -27, 4, 8, [mix_hex(c, '#fff0dc', .10) for c in ROCK])
        ink(p, front, .42)
        nose = [(-8, 30.5), (-3, 33), (3, 32.5), (7, 29), (8, 20), (6.4, 9), (7.6, -4), (5.6, -16), (7, -26), (-1, -26), (-.4, -8), (-5, 3.6), (-7.4, 12), (-8.6, 22)]
        with p.clip(nose):
            blocks(p, -9, 9, -27, 34, 12, [mix_hex(c, '#fff0dc', .16) for c in ROCK], (2.6, 5))
            p.poly(nose, p.shade(-9, 0, 9, 0, [(0, '#fff2dc', .18), (.6, '#fff2dc', 0.), (1, '#2a1a20', .34)]))
        ink(p, nose, .6)
        for x, h, s in ((-3.6, 15, 3), (1.6, 19, 4), (4.6, 11, 5)):
            spruce(p, x, 31.5, h, '#64795c', '#2e352c', s)
        for a, b in r.random((60, 2)):                                       # moss and grass on the edges
            x = -46 + 92 * a
            y = 27.4 if x > 30 else 31.6 if -8 < x < 6 else None
            if y:
                p.line([(x, y), (x + b - .5, y + 1.2 + b)], '#9a8a3c', .22)
    return Art(-46, -26, 46, 52, 15, paint, grain=.05)


# --- water -----------------------------------------------------------------------------
def fall(p, x0, x1, y0, y1, t, seed=1, n=44, spread=.08, speed=1.0):
    """Falling river water, tea-colored from the bogs, white where it tears."""
    w = x1 - x0
    edge = lambda s, v: (x0 if s < 0 else x1) + s * spread * w * v + .3 * math.sin(v * 9 + t * 5 + s * 2)
    vs = np.linspace(0, 1, 16)
    q = [(edge(-1, v), mix(y0, y1, v)) for v in vs] + [(edge(1, v), mix(y0, y1, v)) for v in vs[::-1]]
    p.poly(q, p.shade(0, y0, 0, y1, [(0, '#6fa3ba'), (.18, '#cfe3e6'), (.6, '#e6f1ee'), (1, FOAM)]))
    r = np.random.default_rng(seed)
    with p.clip(q):
        for a, b, c, d in r.random((n, 4)):
            v = (b + t * speed * (.6 + .5 * c)) % 1
            x, y, l = mix(x0, x1, a), mix(y0, y1, v), (y0 - y1) * (.10 + .16 * d)
            x += (a - .5) * 2 * spread * w * v
            p.line([(x, y), (x + .1, y - l)], (FOAM, '#5b93ad', '#ffffff', '#8fbccb')[int(c * 4)], w * (.012 + .03 * d), .8)
    for s in (-1, 1):
        side = [(edge(s, v), mix(y0, y1, v)) for v in vs]
        p.line(side, INK, .3, .8)


def flat(p, pts, t, seed=1, n=40, tone=(AMBER, BROWN), squash=.1, drift=6., foam=.6):
    """The surface of the river between given edges, with ripples that run."""
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    p.poly(pts, p.shade(0, y1, 0, y0, [(0, mix_hex(tone[0], '#eef6ee', .45)), (.5, tone[0]), (1, tone[1])]))
    r = np.random.default_rng(seed)
    with p.clip(pts):
        for a, b, c, d in r.random((n, 4)):
            u = (a + t * drift / (x1 - x0) * (.5 + c)) % 1
            x, y, l = mix(x0 - 4, x1 + 4, u), mix(y0, y1, b), (2 + 5 * d) * (1.4 - .9 * b)
            p.line(curve([(x - l, y), (x, y + .35 * squash * 10 * (c - .3)), (x + l, y)], 5, False), FOAM if c < foam else '#2c566e', .14 + .22 * (1 - b), .35 + .5 * d)


def boil(p, x, y, r, t, k=0., a=1.):
    """Water that wells up from below: the clue. k: how green."""
    tone = mix_hex(FOAM, CLUE, k)
    for n in range(4):
        u = (t * .55 + n / 4) % 1
        p.disc(x, y, r * (.15 + .9 * u), None, a * (1 - u) ** .7, edge=tone, ew=r * .10, squash=.34)
    rnd = np.random.default_rng(6)
    for b, c, d in rnd.random((16, 3)):
        u = (b + t * (.5 + .5 * d)) % 1
        q = r * (.1 + .75 * u)
        p.disc(x + q * math.cos(c * 6.28), y + .34 * q * math.sin(c * 6.28) + r * .12 * math.sin(u * 3.1), r * (.05 + .06 * d), tone, a * (1 - u * .6), edge=mix_hex(INK, CLUE, k * .3), ew=r * .012)


CHAMBER = [(-23.6, 4), (-24.6, -2), (-25.4, -9), (-21, -15), (-13, -17.4), (-6, -14), (-3.2, -7), (-3.8, 0), (-4.4, 4)]
WAY = [(-9, -14), (-4, -19), (-3, -24), (-7, -29), (-8, -33)]
CRACK = [(-23.7, 4.6), (-28.6, 1), (-26, -2), (-32, -9), (-27, -11), (-29, -18), (-20, -18.6), (-16, -24.4), (-11, -19), (-2, -18), (-3.4, -11), (1.6, -8), (-1.4, -2), (1.2, 2), (-4.3, 4.6), (-8, 2.7), (-14, 1.9), (-20, 2.7)]


def churn(p, t, pts, cx, cy, rx, ry, seed=3, n=60):
    """What the hole does: water that turns and never rests."""
    p.poly(pts, p.shade(0, cy + ry, 0, cy - ry, [(0, '#cfe3e6'), (.35, '#4f8aa6'), (1, '#17323f')]))
    r = np.random.default_rng(seed)
    with p.clip(pts):
        for a, b, c, d in r.random((n, 4)):
            rad, st = .15 + .95 * b, a * 6.28 - t * (2.6 + 2 * (1 - b))
            way = [(cx + rx * rad * math.cos(st + s), cy + ry * rad * math.sin(st + s)) for s in np.linspace(0, .5 + .7 * c, 9)]
            p.line(way, FOAM if d < .55 else '#2c566e', rx * (.012 + .03 * d), .75)
        for a, b, c in r.random((40, 3)):                                     # bubbles that are dragged down
            u = (b + t * .5 * (.5 + c)) % 1
            p.disc(cx + rx * (a * 1.9 - .95), cy + ry * (1 - 1.5 * u), rx * (.012 + .02 * c), FOAM, .9 * (1 - u))


def inside(p, t, green=0., way=0.):
    """The rock sawn open below the hole. The shapes are a guess; way: how far the exit is drawn."""
    blocks(p, -36, 8, -40, 10, 21, WARM, (4, 8), .14)
    room = curve(CHAMBER, 8, False)
    if way > 0:
        q = curve(WAY, 10, False)
        q = q[:max(2, int(len(q) * way))]
        for w, c in ((4.4, INK), (3.3, mix_hex('#3f7590', CLUE, green))):
            p.line(q, c, w)
        for n in range(9):
            u = (n / 9 + t * .5) % 1
            x, y = q[int(u * (len(q) - 1))]
            p.disc(x + .7 * math.sin(n * 2.1), y + .5 * math.sin(n), .42, FOAM, .9)
    churn(p, t, room, -14.5, -6.5, 10.5, 10.5)
    p.line(room, INK, .8)
    p.line(room, CHALK, .22)


def front(f, green=0., way=0., crack=CRACK, lit=1.):
    """The whole place in the mist."""
    t = f.t
    f.sky([(-30, '#ead9b4'), (10, '#f6edd8'), (40, '#faf4e4'), (75, '#e9dcbc')])
    with f.world() as p:
        p.lamp(4, 44, 46, '#fffdf2', .9)
    f.art(woods())
    fog(f, '#faf3e2', .62, .0, .5, seed=3)
    with f.world() as p:                                                       # the river above, coming towards us
        flat(p, [(-23, 21), (28, 21), (21, 25.6), (9, 28), (-6, 28), (-18, 25.6)], t, 2, 46, ('#7badc0', '#4a829c'), drift=3)
    f.art(cliff())
    with f.world() as p:
        p.disc(-14, 5.6, 9.9, '#0d1c24', edge=INK, ew=.5, squash=.36)
        p.disc(-14, 5.0, 8.6, '#24485c', squash=.30)
        fall(p, -20.8, -7.6, 21.6, 4.6, t, 3, 54, .0, 1.5)
        fall(p, 9.4, 23.4, 21.6, -24.5, t, 4, 70, .05, .8)
        p.line(curve([(-21, 21.4), (-14, 22.0), (-7, 21.4)], 6, False), '#fff6e2', .5, .9)
        p.line(curve([(8.6, 21.4), (16, 22.0), (24.4, 21.4)], 6, False), '#fff6e2', .5, .9)
        for n in range(11):                                                    # foam in the hole
            x = -20.9 + n * 1.38
            p.disc(x, 4.3 + .5 * math.sin(t * 7 + n * 2), 1.1 + .3 * math.sin(t * 5 + n), FOAM, .95, squash=.8)
        rim = curve([(-23.9, 5.2), (-20, 2.9), (-14, 2.1), (-8, 2.9), (-4.1, 5.2)], 8, False)
        p.poly(rim + [(-3.4, 1.2), (-24.6, 1.2)], '#b08c80')
        p.line(rim, INK, .5)
        p.line([(x, y - .35) for x, y in rim], '#fff0d4', .25, .8)
    f.puffs(16, -22, 16, 11, 16, 5, '#fff8e8', .38, .28, seed=5)
    if lit > 0:
        with beam(f, crack, glow=.2, warm='#ffdf9c'):
            with f.world() as p:
                inside(p, t, green, way)
    with f.world() as p:                                                       # the pool and the river that goes on
        shore_ = [(-50, -24)] + [(x, -24 + .5 * math.sin(x * .5 + t * 1.5)) for x in np.linspace(-46, 46, 40)] + [(50, -24), (50, -80), (-50, -80)]
        flat(p, shore_, t, 7, 90, ('#5b93ad', '#2f5a72'), drift=7)
        for n in range(13):
            x = 7 + n * 1.5
            p.disc(x, -24.6 + .6 * math.sin(t * 6 + n * 1.7), 1.6 + .4 * math.sin(t * 4 + n), FOAM, .95, squash=.7)
    if green:
        clue(f, -8, -28.6, 7, green)
    with f.world() as p:
        boil(p, -8, -28.6, 7.5, t, green)
        for q in ([(-50, -33), (-41, -31), (-34, -35), (-30, -41), (-36, -49), (-50, -50)], [(50, -36), (41, -34), (35, -39), (33, -46), (40, -53), (50, -54)],
                  [(-12, -60), (-4, -56), (6, -57), (12, -62), (8, -70), (-10, -70)]):
            s = curve(q, 7)
            lay(p, s, [(0, '#bfa094'), (.5, '#85686a'), (1, '#4a363c')], (0, q[1][1], 0, q[1][1] - 16), .55)
    fog(f, '#fbf4e4', .5, .70, 1., seed=6, drift=22)


# --- the single pictures ------------------------------------------------------------------
def leaf(p, x, y, s, tone, turn):
    with p.at(x, y, turn, s):
        p.line([(-1.5, 0), (0, 0)], '#5a3a20', .1)
        p.poly(curve([(-.8, 0), (-.2, .62), (.5, .42), (1.2, 0), (.5, -.42), (-.2, -.62)], 5), tone, edge='#5a3a20', ew=.1)
        p.line([(-.7, 0), (1, 0)], '#5a3a20', .06)


@functools.lru_cache(None)
def slab():
    """The rock around the hole, straight from above, 26 by 46 ft."""
    def paint(p):
        blocks(p, -14, 14, -24, 24, 31, [mix_hex(c, '#fff0dc', .18) for c in ROCK], (2.6, 5.4), .12, 1.3, 1.4)
        r = np.random.default_rng(3)
        for a, b, c in r.random((70, 3)):
            leaf(p, -14 + 28 * a, -24 + 48 * b, .5 + .5 * c, ('#d9a23e', '#c8642c', '#e9c05c')[int(c * 3)], 360 * (a * 7 % 1))
    return Art(-14, -24, 14, 24, 40, paint, grain=.05)


def ball(p, x, y, r, tone='#ff9a3c'):
    p.disc(x, y, r, p.shade(x - r, y + r, x + r, y - r, [(0, '#fff4e0'), (.35, tone), (1, mix_hex(tone, '#5a2410', .5))]), edge=INK, ew=r * .16)


def tracker(p, x, y, s, turn, on):
    with p.at(x, y, turn, s):
        p.line([(.55, .7), (.55, 1.9)], INK, .22)
        p.box(-.9, -.9, .9, .9, '#f4c93a', edge=INK, ew=.18, r=.25)
        p.box(-.6, -.1, .6, .6, '#3d5350', edge=INK, ew=.1)
        p.disc(0, -.5, .24, '#ff4a34' if on else '#7a2a20', edge=INK, ew=.07)


def scene_throw(f, i):
    """Straight down into the hole."""
    t = f.t
    f.view(0, 1.2, 46 + 2.5 * cl(f.since(1) / 4))
    f.art(slab())
    hole = [(x * (1 + .06 * math.sin(7 * k)), y * (1 + .05 * math.cos(5 * k))) for k, (x, y) in enumerate(disc(0, 0, 9.1, 46))]
    jag = []
    for k, (x, y) in enumerate(disc(0, 0, 1, 26)):
        q = 10.9 if k % 2 else 8.9
        q += .9 * math.sin(k * 2.7)
        jag.append((x * q, y * q))
    with beam(f, jag, glow=.2, warm='#ffdf9c'):
        with f.world() as p:
            blocks(p, -13, 13, -13, 13, 41, WARM, (2.4, 4.6), .1, 1.3, 1.2)
            for k in range(9):                                                 # the shaft goes down and down
                u = 1 - k / 9.5
                q = [(x * u + .6 * (1 - u) * math.sin(k), y * u - .5 * (1 - u)) for x, y in hole]
                p.poly(q, mix_hex('#5b93ad', '#0d1c24', k / 8), edge=INK, ew=.16)
                p.line(q[4:20], '#ffd796', .12, .5 * u)
            r = np.random.default_rng(5)
            for a, b, c, d in r.random((90, 4)):                                # foam that spirals in
                rad = (b - t * (.22 + .2 * c)) % 1
                st = a * 6.28 + t * 1.5 + 2.6 * (1 - rad)
                way = [(8.6 * rad * (1 - .12 * s) * math.cos(st - s), 8.6 * rad * (1 - .12 * s) * math.sin(st - s)) for s in np.linspace(0, .5 + .5 * d, 8)]
                p.line(way, FOAM if c < .7 else '#2c566e', .06 + .2 * rad, .85 * min(1, 5 * rad))
    with f.world() as p:                                                       # the river comes over the edge at the top
        q = [(-5.6, 24), (5.2, 24), (4.6, 11), (4.9, 7.0), (2.6, 4.4), (0, 5.2), (-2.4, 4.0), (-5.0, 7.2), (-4.8, 11)]
        p.poly(curve(q[2:], 6, False) + q[:2], p.shade(0, 20, 0, 4, [(0, '#5b93ad'), (.6, '#b4d3da'), (1, FOAM)]))
        r = np.random.default_rng(8)
        for a, b, c in r.random((40, 3)):
            u = (b + t * (.9 + .5 * c)) % 1
            p.line([(-4.4 + 8.8 * a, 22 - 16 * u), (-4.3 + 8.6 * a, 19.6 - 16 * u)], FOAM, .08 + .18 * c, .85)
        half = share(f, 1, .5)
        for n in range(15):                                                    # the balls, and then the trackers
            u = cl((f.since(1, -.35) - .15 * n) / 1.9)
            if not 0 < u < 1:
                continue
            a = n * 1.9 + u * 7
            d = 8.2 * (1 - u) ** 1.3 + .2
            ball(p, d * math.cos(a), d * math.sin(a) + (1 - u) * 1.5, .95 * (1 - .8 * u), ('#ff9a3c', '#fff4e4')[n % 2])
        for n in range(3):
            u = cl((f.since(1, half) - .32 * n) / 1.9)
            if 0 < u < 1:
                a = 2.2 * n + 1 + u * 5
                d = 7.4 * (1 - u) ** 1.2 + .1
                tracker(p, d * math.cos(a), d * math.sin(a), 1.5 * (1 - .8 * u), 200 * u, f.t * 5 % 1 < .5)
    paper(f)
    words(f, 1, 'ALL GONE', 300, 190, delay=share(f, 1, .76))


def scene_map(f, i):
    """The tall story, on a map: simplified, north is up."""
    t = f.t
    k = .16 + .84 * f.k(2, .25, 1.6)
    f.view(0, 0, 100)
    land = [(-7, -12), (-7, 12), (7, 12), (7, 2.2)] + curve([(7, 2.2), (4.6, .4), (3.4, -.9), (1.2, -2.0), (-.8, -3.9), (-3.2, -5.2), (-5, -7.6), (-7, -8.6)], 8, False)
    with f.world() as p:
        p.box(-7, -12, 7, 12, p.shade(-5, 0, 7, -10, [(0, '#c5d3c9'), (1, '#8faea8')]))
        for n in range(16):
            y = -11.6 + n * .75
            p.line([(x, y + .07 * math.sin(x * 3 + t * 1.4 + n)) for x in np.linspace(-6, 7, 50)], '#eef3e6', .035, .8)
        lay(p, land, [(0, '#ead29a'), (1, '#d3ae66')], (0, 10, 0, -8), .16)
        with p.clip(land):
            r = np.random.default_rng(7)
            for a, b, c in r.random((150, 3)):
                x, y = -6.6 + 13.2 * a, 8.6 - 16 * b
                if abs(x - .5 - .1 * y) < 1.0:
                    continue
                if c < .5:
                    spruce(p, x, y, .62 + .3 * c, '#7f9272', '#4d5340', int(a * 99))
                else:
                    birch(p, x, y, .62, ('#dca53c', '#d98a34')[int(c * 9) % 2], '#6a5434', int(a * 99))
            p.line(curve([(-7, 5.6), (-4.4, 5.2), (-2.4, 5.9), (.4, 5.2), (3, 4.9), (5, 4.1), (7, 3.9)], 8, False), INK, .1, dash=[.34, .22])
        river = curve([(-1.9, 4.2), (-.6, 3.0), (-.2, 1.4), (.9, .2), (.9, -1.0), (1.3, -2.0)], 8, False)
        p.line(river, INK, .34)
        p.line(river, '#5b93ad', .2)
    a, b = (.9, .1), (-.9, 9.4)
    top = mix(a[1], b[1], k)
    jag = []
    for s in (-1, 1):
        side = []
        for n in range(15):
            v = n / 14
            y = mix(a[1] - 1.0, top + .9, v)
            w = (1.35 + .5 * math.sin(n * 2.3 + s)) * (1.35 if n % 2 else .85) * min(1, .35 + 3 * v, .25 + 3.4 * (1 - v)) * (.45 + .55 * k)
            side.append((mix(a[0], b[0], cl((y - a[1]) / (b[1] - a[1]))) + s * w, y))
        jag += side if s < 0 else side[::-1]
    with beam(f, jag, glow=.25, warm='#ffdf9c'):
        with f.world() as p:
            blocks(p, -6, 6, -4, 12, 51, WARM, (.8, 1.5), .05, 1.5, .3)
            way = curve([(.9, .1), (.3, 1.8), (.7, 3.4), (-.4, 5.0), (.0, 6.6), (-.9, 8.0), (-.8, 11)], 10, False)
            p.line(way, INK, 1.02)
            p.line(way, AMBER, .8)
            for n in range(16):
                u = (n / 16 + t * .25) % 1
                q = way[int(u * (len(way) - 3)):][:3]
                p.line([(x + .22 * math.sin(n * 2), y) for x, y in q], FOAM, .07, .9)
    with f.world() as p:
        p.disc(.9, .1, .46, '#0d1c24', edge=INK, ew=.12)
        p.disc(.9, .1, .46, None, edge=CHALK, ew=.05)
    paper(f)
    if not f.clean:
        f.s.text('CANADA', 540, 330, 190, INK, outline=.08)
        f.s.text('MINNESOTA', 268, 1010, 62, INK, outline=.16)
        f.s.text('LAKE SUPERIOR', 800, 1300, 54, INK, outline=.16)


def hammer(p, x, y, turn, s=1.):
    with p.at(x, y, turn, s):
        lay(p, [(-.22, 0), (.22, 0), (.3, -6.2), (-.3, -6.2)], [(0, '#e0a860'), (1, '#8a5228')], (-.3, 0, .3, 0), .12)
        p.box(-.34, -6.3, .34, -3.9, '#2f4a4c', edge=INK, ew=.12, r=.2)
        lay(p, [(-2.3, .18), (-.5, .62), (.5, .62), (1.3, .6), (1.3, -.4), (.5, -.34), (-.5, -.3)], [(0, '#e9ecea'), (1, '#76848a')], (0, .6, 0, -.4), .12)


def scene_lava(f, i):
    """A hand's breadth of the rock: solid, right through."""
    t = f.t
    f.view(0, 0, 74 + 5 * cl(f.since(3) / 4))
    f.art(slab(), 0, 2, scale=1.25)
    with f.world() as p:
        p.box(-8, -14, 8, 14, '#5a4248', .28)
    hit = f.since(3, .55)
    k = .35 + .65 * f.k(3, .5, .5)
    jag = [(x * (1 if y else 1), y) for x, y in [(-.6, 7.6), (-3.2, 4.9), (-2.1, 3.9), (-5.2, 1.0), (-3.9, .1), (-5.6, -3.0), (-2.6, -3.6), (-2.2, -6.4), (1.0, -5.0), (3.4, -6.0), (3.0, -3.1), (5.6, -2.0), (4.2, .4), (5.4, 2.9), (2.5, 3.5), (2.3, 6.2)]]
    jag = [(x * k, y * k + .6) for x, y in jag]
    with beam(f, jag, glow=.22, warm='#ffdf9c'):
        with f.world() as p:
            p.box(-9, -12, 9, 12, p.shade(-6, 8, 6, -8, [(0, '#f6b98e'), (1, '#c96f4c')]))
            r = np.random.default_rng(12)
            for a, b, c, d in r.random((420, 4)):                               # crystals, packed tight
                x, y, s, an = -6.4 + 12.8 * a, -7.5 + 15 * b, .08 + .26 * c ** 2, d * 3
                q = [(x + s * math.cos(an + v) * (1 if n % 2 else 1.5), y + s * math.sin(an + v)) for n, v in enumerate((0, 1.5, 3.1, 4.7))]
                p.poly(q, ('#fff3e2', '#8f4f45', '#e58a66', '#fbd9bd', '#5f3a3c')[int(d * 5)], .92, edge='#8a4436', ew=.025)
            for n in range(9):                                                 # flow bands of the old lava
                p.line(curve([(-7, 5.8 - n * 1.5), (-3, 6.3 - n * 1.5), (1, 5.5 - n * 1.5), (7, 6.2 - n * 1.5)], 8, False), '#a24f3c', .07, .5)
    swing = 46 * (1 - cl(hit / .12 + 1)) if hit < 0 else 0
    back = 24 * math.exp(-max(0, hit) * 3.2) * abs(math.sin(hit * 7)) if hit > 0 else 0
    with f.world() as p:
        hammer(p, 2.35, 1.5, -34 - swing - back, 1.12)
    f.burst(.4, 1.5, f.q[3][0] + .55, 26, 9, '#f6b98e', .12, 1.1, 3, 16)
    paper(f)
    words(f, 3, 'SOLID', 300, 230, delay=.6)


def wader(p, x, y, h=5.8, vest='#f08a32', face=1, arm=None, clip_=False):
    """Seen from behind: cap, orange vest, rubber waders."""
    with p.at(x, y, 0, h / 5.8, sx=h / 5.8 * face):
        for s in (-1, 1):
            lay(p, [(s * .5 - .34, 0), (s * .5 + .34, 0), (s * .44 + .36, 2.7), (s * .44 - .36, 2.7)], [(0, '#6f7a5c'), (1, '#454d3a')], (-.8, 0, .8, 0), .09)
        q = curve([(-.5, 4.75), (-1.02, 4.4), (-1.0, 3.2), (-.9, 2.4), (.9, 2.4), (1.0, 3.2), (1.02, 4.4), (.5, 4.75)], 6)
        lay(p, q, [(0, mix_hex(vest, '#ffffff', .2)), (1, mix_hex(vest, '#5a2410', .3))], (-1, 4.6, 1, 2.4), .12)
        for s in (-1, 1):
            p.line([(s * .5, 4.6), (s * .55, 2.5)], '#fff3c4', .16)
        p.line([(-.95, 3.1), (.95, 3.1)], '#fff3c4', .16)
        for s, way in ((-1, [(-.85, 4.3), (-1.25, 3.5), (-.9, 2.9)]), (1, arm or [(.85, 4.3), (1.25, 3.5), (.9, 2.9)])):
            p.line(curve(way, 6, False), INK, .52)
            p.line(curve(way, 6, False), '#4f6f78', .36)
            p.disc(*way[-1], .2, '#d9a37c', edge=INK, ew=.06)
        p.box(-.2, 4.6, .2, 5.0, '#c98f68', edge=INK, ew=.06)
        p.disc(0, 5.26, .42, '#6a4a34', edge=INK, ew=.1, squash=1.1)
        p.poly(curve([(-.46, 5.3), (-.42, 5.74), (0, 5.9), (.42, 5.74), (.46, 5.3), (0, 5.24)], 6), '#39565c', edge=INK, ew=.1)


def scene_gauge(f, i):
    """Standing in the cold river with a rod and a little wheel that counts."""
    t = f.t
    f.view(0, 1.6, 64 + 2 * cl(f.since(4) / 3))
    f.sky([(-12, '#ead9b4'), (2, '#f8efd9'), (20, '#f4e8cc')])
    f.art(woods(), 4, -4.0, scale=.36)
    fog(f, '#faf3e2', .6, .0, .6, seed=3)
    with f.world() as p:
        lay(p, curve([(-12, 1.6), (-8, 2.9), (-4, 2.1), (0, 2.6), (5, 2.0), (9, 2.8), (12, 2.0)], 6, False) + [(12, .5), (-12, .5)], [(0, '#d9b25c'), (1, '#8a6a3a')], (0, 3, 0, .5), .1)
        flat(p, [(-12, 1.3), (12, 1.3), (12, -14), (-12, -14)], t, 5, 90, ('#6b9fb6', '#2c566e'), drift=4)
        p.line([(-12, 3.5), (12, 3.2)], INK, .13)                               # the measuring tape across the river
        p.line([(-12, 3.5), (12, 3.2)], '#ffd94a', .08)
        for n in range(24):
            p.line([(-12 + n, 3.5 - n * .0125), (-12 + n, 3.28 - n * .0125)], INK, .035)
        wader(p, 5.3, -1.7, 5.4, '#f0a032', -1)
    turn = f.t * 320
    rod = -1.05
    jag = [(-5.6, -.6), (-4.6, -1.5), (-6.4, -2.6), (-4.9, -3.6), (-6.0, -5.4), (-2.6, -5.2), (-1.0, -6.6), (1.0, -5.3), (4.2, -5.9), (3.4, -4.0), (5.3, -2.9), (3.6, -1.7), (4.6, -.6)]
    with f.world() as p:
        wader(p, -3.5, -1.6, 7.0, '#f08a32', 1, arm=[(.85, 4.3), (1.5, 3.9), (2.02, 3.75)])
        q = [(x, -.6 + .1 * math.sin(x * 2 + t * 3)) for x in np.linspace(-12, 12, 70)]
        flat(p, q + [(12, -14), (-12, -14)], t, 6, 70, ('#5b93ad', '#2c566e'), drift=5)
        p.line(q, FOAM, .1, .9)
    with beam(f, jag, glow=.2, warm='#ffe6ac'):
        with f.world() as p:
            p.box(-9, -9, 9, 1.3, p.shade(0, 1, 0, -6, [(0, '#b9dcdc'), (1, '#5a9bb0')]))
            r = np.random.default_rng(4)
            for a, b, c in r.random((60, 3)):
                u = (a + t * (.25 + .2 * c)) % 1
                p.line([(-6 + 12 * u, 1 - 6 * b), (-5 + 12 * u, 1 - 6 * b + .05)], FOAM, .05 + .05 * c, .6)
            for n in range(14):
                x = -5.6 + n * .85
                p.disc(x, -5.7 - .3 * (n % 3), .75 + .2 * (n % 2), ROCK[n % 5], edge=INK, ew=.09, squash=.7)
            with p.at(2.9 + .3 * math.sin(t * 2), -4.1 + .2 * math.sin(t * 3), 4 * math.sin(t * 9)):      # a trout looks on
                lay(p, curve([(-1.2, 0), (-.4, .4), (.7, .25), (1.1, 0), (.7, -.25), (-.4, -.35)], 7), [(0, '#9aa06a'), (1, '#e9c9a0')], (0, .4, 0, -.3), .07)
                p.poly([(-1.1, 0), (-1.7, .42), (-1.5, 0), (-1.7, -.42)], '#8a8a56', edge=INK, ew=.06)
                p.disc(.75, .06, .07, INK)
            for x in (-4.15, -2.95):                                            # his boots
                p.line([(x, -.5), (x, -5.0)], INK, .92)
                p.line([(x, -.5), (x, -5.0)], '#5f6a4c', .7)
                p.poly(curve([(x - .46, -4.8), (x + .9, -4.9), (x + .95, -5.4), (x - .46, -5.4)], 5), '#3a4230', edge=INK, ew=.1)
    with f.world() as p:
        p.line([(rod, 5.6), (rod, -5.1)], INK, .22)
        p.line([(rod, 5.6), (rod, -5.1)], '#dfe6e4', .12)
        for n in range(20):
            p.line([(rod - .07, 5.4 - n * .5), (rod + .07, 5.4 - n * .5)], RUST, .07)
        p.disc(rod, 5.7, .2, RUST, edge=INK, ew=.07)
        for n in range(6):                                                     # the cup wheel
            a = math.radians(turn + n * 60)
            x, y = rod + 1.75 * math.cos(a), -2.9 + .5 * math.sin(a)
            p.line([(rod, -2.9), (x, y)], INK, .14)
            p.disc(x, y, .5, ('#ffd94a', '#e7b52c')[n % 2], edge=INK, ew=.11)
            p.disc(x + .1, y, .26, '#8a6214')
        p.disc(rod, -2.9, .3, '#dfe6e4', edge=INK, ew=.1)
    paper(f)
    words(f, 4, '2016', 300, 230, delay=.1)


def cubes(p, x, y, s, n, t, tone=AMBER, a=1., total=125):
    """A block of river water, five by five by five cubic feet. n of them are there; the rest are only outlines."""
    ux, uy = s * .866, s * .5
    at = lambda i, j, k: (x + (i - j) * ux, y - (i + j) * uy + k * s)
    top, left, right = mix_hex(tone, '#fff6dc', .62), mix_hex(tone, '#fff0cc', .18), mix_hex(tone, '#12303f', .28)
    for m in range(total):
        k, rest = divmod(m, 25)
        j, i = divmod(rest, 5)
        X, Y = at(i, j, k)
        faces = ([(X, Y + s), (X + ux, Y - uy + s), (X, Y - 2 * uy + s), (X - ux, Y - uy + s)], [(X - ux, Y - uy + s), (X, Y - 2 * uy + s), (X, Y - 2 * uy), (X - ux, Y - uy)],
                 [(X + ux, Y - uy + s), (X, Y - 2 * uy + s), (X, Y - 2 * uy), (X + ux, Y - uy)])
        if m < n:
            if k == 4 or i == 4 or j == 4 or m + 25 >= n:
                for q, c in zip(faces, (top, left, right)):
                    p.poly(q, c, a, edge=INK, ew=s * .05)
                w = .12 * s * math.sin(t * 3 + i + j)
                p.line([(X - ux * .45, Y + s - uy + w * .5), (X + ux * .1, Y + s - uy * .6 + w * .3)], '#ffffff', s * .05, .7 * a)
        elif k == 4:
            for q in faces:
                p.poly(q, None, a, edge=RUST, ew=s * .05)


def scene_above(f, i):
    """What passes in one second, as blocks."""
    t = f.t
    f.view(0, 2.2, 74)
    f.sky([(-10, '#d9b070'), (-1, '#eed9ac'), (5, '#faf2de'), (16, '#efe0bd')])
    f.art(woods(), 1, -5.4, scale=.36)
    fog(f, '#faf3e2', .55, .0, .55, seed=3)
    with f.world() as p:
        flat(p, [(-9, 1.0), (9, 1.0), (9, -12), (-9, -12)], t, 5, 80, ('#6b9fb6', '#34657e'), drift=4)
    n = int(123 * eo(f.since(5, .35) / 1.9))
    jag = [(-2.6, 8.2), (-5.0, 6.4), (-4.1, 5.0), (-6.3, 2.9), (-5.0, 1.4), (-6.4, -1.4), (-3.8, -2.0), (-2.6, -4.2), (.2, -3.2), (2.9, -4.3), (3.9, -2.0), (6.4, -1.2), (5.1, 1.4), (6.2, 3.2), (4.2, 4.8), (5.0, 6.6), (2.4, 8.4), (.2, 7.5)]
    table = curve([(-7.6, -1.9), (-5.6, .2), (0, 1.0), (5.6, .1), (7.4, -2.0), (4.4, -4.5), (-.4, -5.3), (-5.2, -4.4)], 8)
    def rock(p, c):
        p.poly([(x, y - .9) for x, y in table], mix_hex(c, '#1c1416', .5), edge=INK, ew=.16)
        p.poly(table, p.shade(0, 1, 0, -5, [(0, mix_hex(c, '#fff0dc', .35)), (1, c)]), edge=INK, ew=.14)
    with f.world() as p:
        rock(p, '#8f7074')
    with beam(f, jag, glow=.2, warm='#ffe6ac'):
        with f.world() as p:
            p.box(-9, -9, 9, 12, p.shade(0, 9, 0, -5, [(0, '#fbe3b2'), (1, '#e9a55c')]))
            for m in range(11):
                u = (m / 11 + t * .9) % 1
                p.line([(-8 + 16 * u, 7.4 - m * 1.0), (-7 + 16 * u, 7.4 - m * 1.0)], '#fff6dc', .1, .6)
            rock(p, '#d8854b')
            cubes(p, 0, .1 + 1.15 * .5 * 4.2, 1.06, max(1, n), t)
            wader(p, -4.75, -2.3, 5.7 * 1.06, '#f08a32')
    paper(f)
    if not f.clean:
        f.s.text(str(max(1, n)), 540, 330, 250, INK, outline=.07)


def scene_below(f, i):
    """The same block, twice."""
    t = f.t
    f.view(0, 0, 74)
    f.sky([(-10, '#cf9a55'), (-3, '#e5c48c'), (4, '#f6ead0'), (14, '#efe0bd')])
    with f.world() as p:
        flat(p, [(-9, -3.0), (9, -3.0), (9, -14), (-9, -14)], t, 8, 80, ('#5b93ad', '#2f5a72'), drift=6)
    n = int(121 * eo(f.since(6, .25) / 1.1))
    for m, (y, count, jag) in enumerate(((4.25, 123, [(-3.9, 7.6), (-4.9, 5.0), (-3.9, 3.9), (-4.7, 1.2), (-2.3, 1.5), (-.4, .7), (2.4, 1.5), (4.6, 1.0), (4.0, 3.6), (5.0, 5.2), (3.7, 7.7), (1.0, 7.2)]),
                                         (-3.1, n, [(-3.9, .5), (-4.8, -2.2), (-3.9, -3.3), (-4.9, -6.0), (-2.2, -5.8), (.2, -6.7), (2.5, -5.7), (4.8, -6.2), (4.0, -3.6), (5.0, -2.0), (3.9, .3), (.9, 0.0)]))):
        with beam(f, jag, glow=.16, warm='#ffe6ac'):
            with f.world() as p:
                p.box(-9, -12, 9, 12, '#f6cf94' if m == 0 else '#eebb78')
                cubes(p, 0, y + .62, .66, max(1, count), t + m)
    paper(f)
    if not f.clean:
        f.s.text('123', 210, 560, 150, INK, outline=.09)
        f.s.text('ABOVE', 210, 626, 54, INK, outline=.14)
        f.s.text(str(max(1, n)), 875, 1100, 150, INK, outline=.09)
        f.s.text('BELOW', 875, 1166, 54, INK, outline=.14)


@functools.lru_cache(None)
def crowns():
    """The forest from the air, with an opening for the river."""
    def paint(p):
        p.box(-46, -80, 46, 80, '#a98a4a')
        r = np.random.default_rng(15)
        spots = sorted(((a, b, c, d) for a, b, c, d in r.random((900, 4))), key=lambda q: -q[1])
        for a, b, c, d in spots:
            x, y = -46 + 92 * a, -80 + 160 * b
            s = 2.4 + 2.6 * c
            if d < .36:
                tone = ('#6f8367', '#5d7159', '#7f9272')[int(c * 3)]
                for m in range(3):
                    q = [(x + s * (1 - .3 * m) * (1 if n % 2 else .55) * math.cos(n * math.pi / 8 + m), y + s * (1 - .3 * m) * (1 if n % 2 else .55) * math.sin(n * math.pi / 8 + m)) for n in range(16)]
                    p.poly(q, mix_hex(tone, '#fff0c8', .16 * m), edge='#2e352c', ew=.14)
            else:
                tone = (GOLD_, '#d98a34', '#e6bf58', '#c8642c')[int(c * 4)]
                p.disc(x + .5, y - .6, s, '#5a4020', .45)
                p.disc(x, y, s, p.shade(x - s, y + s, x + s, y - s, [(0, mix_hex(tone, '#fff6d0', .5)), (1, mix_hex(tone, '#5a3010', .3))]), edge='#5a3a18', ew=.14)
    return Art(-46, -80, 46, 80, 11, paint, grain=.05)


def rivers(p, arms, t):
    """The river from the air. arms: (way, width, streaks). Banks first, then edges, then water, so that the arms join."""
    ways = [(curve(way, 12, False), w, n) for way, w, n in arms]
    for wide, tone in ((1.34, '#6a5044'), (1.08, INK), (1., '#5b93ad')):
        for q, w, _ in ways:
            p.line(q, tone, w * wide if wide != 1.08 else w + .9)
    r = np.random.default_rng(4)
    for q, w, n in ways:
        for a, b, c in r.random((n, 3)):
            k = min(len(q) - 5, int(((b + t * (.10 + .08 * c)) % 1) * (len(q) - 5)))
            p.line([(x + w * .8 * (a - .5), y) for x, y in q[k:k + 4]], FOAM, w * .05 * (.5 + c), .8)


def scene_same(f, i):
    """From the air: two halves, one river."""
    t = f.t
    k = f.k(7, .1, 2.6)
    f.view(-3.4, mix(5, -1, k), mix(18.5, 16.6, k))
    f.art(crowns())
    with f.world() as p:
        bare = curve([(-22, 16), (-14, 23), (2, 25), (18, 22), (25, 10), (23, -8), (14, -22), (0, -27), (-14, -23), (-23, -8)], 8)
        lay(p, bare, [(0, '#b89a8e'), (1, '#846a6c')], (-20, 20, 20, -20), .6)
        r = np.random.default_rng(6)
        for a, b, c in r.random((60, 3)):
            x, y = -19 + 40 * a, -23 + 44 * b
            p.line([(x, y), (x + 3 * (c - .5), y - 2 - 3 * c)], '#5a4248', .25, .7)
        rivers(p, [([(6, 90), (-6, 60), (4, 40), (2, 27)], 15, 40), ([(2, 27), (10, 18), (14, 6), (12, -4)], 9, 24), ([(2, 27), (-6, 20), (-10, 13), (-11, 8)], 9, 20),
                   ([(12, -11), (5, -22), (2, -34), (12, -52), (0, -90)], 15, 50)], t)
        fall_ = curve([(7.4, -1.6), (12, -1.2), (16.6, -1.6), (17.6, -8), (16, -9.6), (14, -8.6), (12, -9.9), (10, -8.6), (8, -9.7), (6.4, -8)], 5)
        p.poly(fall_, FOAM, edge=INK, ew=.4)
        for n in range(11):
            u = (n * .37 + t * 1.3) % 1
            p.line([(7.9 + .85 * n, -2.2 - 4 * u), (7.9 + .85 * n, -3.8 - 4 * u)], '#8fbccb', .35, .9)
        p.disc(-11, 6, 6.2, '#0d1c24', edge=INK, ew=.7)
        for n in range(3):
            p.disc(-11, 6, 5.6 - n * 1.5, mix_hex('#5b93ad', '#0d1c24', .3 + .3 * n), edge=FOAM, ew=.2)
    jag = [(-17, 10), (-20, 3), (-15.5, 1), (-17.5, -7), (-10, -7.4), (-9.6, -15), (-3, -13), (1.6, -20), (5.6, -13), (3.4, -9), (-1.6, -7.6), (-.6, -2), (-5, 0), (-3.4, 7), (-8, 12.6)]
    with beam(f, jag, glow=.25, warm='#ffdf9c'):
        with f.world() as p:
            blocks(p, -24, 12, -24, 16, 61, WARM, (3, 6), .2, 1.3, 1.2)
            p.disc(-11, 6, 6.2, '#0d1c24', edge=INK, ew=.7)
            for n in range(3):
                p.disc(-11, 6, 5.6 - n * 1.5, mix_hex('#5b93ad', '#0d1c24', .3 + .3 * n), edge=FOAM, ew=.2)
            go = f.k(7, share(f, 7, .5), .9)
            q = curve([(-11, 3), (-12, -3), (-6, -8), (-2, -13), (2, -17)], 10, False)
            q = q[:max(2, int(len(q) * go))]
            if go > 0:
                p.line(q, INK, 3.0, dash=[2.6, 2.4], round_=False)
                p.line(q, '#fff6e2', 1.7, dash=[2.6, 2.4], round_=False)
    fog(f, '#fbf4e4', .55, .0, .28, seed=3)
    fog(f, '#fbf4e4', .5, .75, 1., seed=6)
    paper(f)
    words(f, 7, 'THE SAME RIVER', 290, 150, until=7, delay=.5)


def scene_return(f, i):
    """Half under water, at the foot of the falls."""
    t = f.t
    green = f.k(8, .35, .6)
    f.view(0, 0, 54 + 2 * cl(f.since(8) / 3))
    f.sky([(0, '#f3e4c2'), (8, '#faf2de'), (22, '#eadcb8')])
    with f.world() as p:
        blocks(p, -12, 12, 2, 22, 71, [mix_hex(c, '#33232a', .18) for c in ROCK], (2, 4), .12)
        fall(p, 3.2, 9.6, 20, 5.2, t, 4, 60, .03, 1.1)
    f.puffs(6.4, 5.4, 12, 4, 7, 2.0, '#fff8e8', .5, .4, seed=5)
    with f.world() as p:                                                       # the lower half: the pool, cut open
        surface = [(x, 4.6 + .22 * math.sin(x * .9 + t * 2.2) + .1 * math.sin(x * 2.3 - t * 3)) for x in np.linspace(-12, 12, 60)]
        p.poly(surface + [(12, -20), (-12, -20)], p.shade(0, 5, 0, -14, [(0, '#7fb0c0'), (.45, '#3f7a94'), (1, '#1f4256')]))
        for n in range(6):                                                     # shafts of light
            x = -9 + n * 3.6 + .6 * math.sin(t + n)
            p.poly([(x, 4.6), (x + 1.4, 4.6), (x - 1.8, -12), (x - 4.0, -12)], '#ffe6ac', .10)
        r = np.random.default_rng(3)
        for a, b, c in r.random((60, 3)):                                       # foam driven under by the falls
            u = (b + t * (.5 + .4 * c)) % 1
            p.disc(6.4 + (a - .5) * (5 + 4 * u), 4.4 - 5.4 * u, .10 + .22 * c, FOAM, .9 * (1 - u))
        bed = curve([(-12, -9.0), (-7, -10.2), (-2, -9.6), (3, -10.6), (8, -9.8), (12, -10.8)], 6, False)
        lay(p, bed + [(12, -20), (-12, -20)], [(0, '#8f7074'), (1, '#4a363c')], (0, -9, 0, -16), .2)
        for n in range(15):
            p.disc(-11.5 + n * 1.65, -10.2 - .5 * (n % 3), 1.0 + .4 * (n % 2), ROCK[n % 5], edge=INK, ew=.14, squash=.66)
        wall = [(-12, 9), (-6.6, 8.2), (-4.6, 5.4), (-5.2, 2.0), (-3.6, -1.2), (-4.4, -4.4), (-3.2, -7.4), (-4.2, -11), (-12, -11)]
        with p.clip(wall):
            blocks(p, -13, -2, -12, 10, 74, ROCK, (1.8, 3.6), .12)
        ink(p, wall, .36)
    jag = [(-11, 4.4), (-7.6, 3.0), (-6.4, 4.6), (-3.2, 2.0), (-.4, 3.4), (1.0, .4), (3.6, -.6), (1.6, -3.2), (2.6, -6.4), (-1.2, -6.0), (-3.6, -8.8), (-5.8, -6.6), (-10.4, -7.0), (-8.6, -3.6), (-11.4, -1.0), (-9.4, 1.0)]
    with beam(f, jag, glow=.22, warm='#ffdf9c'):
        with f.world() as p:
            p.box(-12, -12, 12, 12, p.shade(0, 5, 0, -9, [(0, '#a9d3d8'), (1, '#5a9bb0')]))
            with p.clip([(-12, 9), (-6.6, 8.2), (-4.6, 5.4), (-5.2, 2.0), (-3.6, -1.2), (-4.4, -4.4), (-3.2, -7.4), (-4.2, -11), (-12, -11)]):
                blocks(p, -13, -2, -12, 10, 75, WARM, (1.8, 3.6), .1)
            pipe = curve([(-13, 3.6), (-10, 1.4), (-8.4, -1.4), (-6.2, -2.4), (-3.9, -2.2)], 9, False)
            p.line(pipe, INK, 3.0, round_=False)
            p.line(pipe, mix_hex('#3f7590', CLUE, green), 2.4, round_=False)
            for n in range(12):
                u = (n / 12 + t * .55) % 1
                x, y = pipe[int(u * (len(pipe) - 1))]
                p.disc(x, y + .7 * math.sin(n * 2.4), .2, FOAM, .95)
    if green:
        clue(f, -1.4, -.6, 3.4, green)
    with f.world() as p:
        r = np.random.default_rng(9)
        for a, b, c, d in r.random((90, 4)):                                    # it wells up to the surface
            u = (b + t * (.34 + .3 * c)) % 1
            x = -3.9 + 3.6 * u ** .7 + (a - .5) * (1.6 + 4.2 * u) + .3 * math.sin(t * 4 + d * 9)
            y = -2.3 + 6.7 * u ** 1.5 + (d - .5) * 1.5 * (1 - u)
            p.disc(x, y, .12 + .30 * c, mix_hex(FOAM, CLUE, green), .96, edge=mix_hex('#3f7590', INK, green), ew=.05)
        boil(p, -.5, 5.0, 3.2, t, green)
    paper(f)
    words(f, 8, 'IT COMES BACK', 300, 160, delay=.5)


def scene_churn(f, i):
    """Inside, where the balls went."""
    t = f.t
    f.view(0, 0, 66 + 3 * cl(f.since(9) / 4))
    with f.world() as p:
        blocks(p, -9, 9, -15, 15, 81, ROCK, (2, 4), .12)
    jag = [(-5.2, 9.4), (-7.6, 6.2), (-5.8, 5.0), (-7.9, 1.4), (-6.2, .2), (-7.8, -3.6), (-4.6, -4.6), (-3.6, -7.0), (-.4, -5.6), (2.6, -7.2), (4.2, -4.8), (7.4, -4.2), (6.0, -.8), (7.9, 1.6), (6.0, 4.2), (7.2, 7.0), (4.4, 9.2)]
    with beam(f, jag, glow=.18, warm='#ffdf9c'):
        with f.world() as p:
            blocks(p, -9, 9, -15, 15, 82, WARM, (2, 4), .1)
            room = curve([(-4.2, 12), (-4.8, 7), (-6.1, 3), (-5.6, -1.6), (-3.2, -4.6), (0, -5.3), (3.3, -4.5), (5.7, -1.4), (6.0, 3), (4.7, 7), (4.2, 12)], 8, False)
            churn(p, t * 1.2, room, 0, 1.0, 5.4, 5.6, 5, 80)
            with p.clip(room):
                fall(p, -1.9, 1.9, 13, 3.2, t, 6, 40, .1, 2.0)
                for n, (rad, tone) in enumerate(((3.9, '#ff9a3c'), (2.6, '#fff4e4'), (4.6, '#ff9a3c'), (3.2, '#fff4e4'), (1.6, '#ff9a3c'), (4.2, '#fff4e4'))):
                    a = -t * (3.1 - .3 * rad) + n * 1.05
                    x, y = rad * 1.05 * math.cos(a), .8 + rad * 1.0 * math.sin(a)
                    if f.since(9) < share(f, 9, .5) + .22 * n:
                        ball(p, x, y, .62, tone)
                    else:                                                      # and then only pieces
                        for m in range(4):
                            b = m * 1.6 + t * 6
                            g = .35 + .6 * cl(f.since(9) - share(f, 9, .5) - .22 * n)
                            u, v = x + g * math.cos(b), y + g * math.sin(b)
                            p.poly([(u + .36 * math.cos(b + c), v + .36 * math.sin(b + c)) for c in (0, .9, 1.9, 2.6)], tone, edge=INK, ew=.07)
                for n in range(3):                                             # a log, in two
                    a = -t * 2.0 + n * 2.1
                    with p.at(3.4 * math.cos(a), .4 + 3.6 * math.sin(a), math.degrees(a) + 70):
                        p.poly([(-1.3, -.3), (1.0, -.3), (1.35, 0), (1.0, .32), (-1.3, .3), (-1.0, .1), (-1.45, -.05)], '#8a5a34', edge=INK, ew=.1)
                        p.line([(-.9, .05), (.8, 0)], '#d9a670', .07)
            p.line(room, INK, .3)
            p.line(room, CHALK, .09)
    paper(f)
    words(f, 9, 'TORN APART', 290, 170, delay=share(f, 9, .55))


def jug(p, x, y, s=1.):
    with p.at(x, y, 0, s):
        q = curve([(-1.5, 0), (-1.55, 2.4), (-.7, 3.3), (-.5, 4.0), (.5, 4.0), (.7, 3.3), (1.55, 2.4), (1.5, 0)], 5)
        lay(p, q, [(0, '#ffb07a'), (.5, '#f0642c'), (1, '#a83214')], (-1.5, 0, 1.6, 0), .16)
        p.box(-.62, 3.9, .62, 4.7, '#f3ead6', edge=INK, ew=.14, r=.12)
        p.box(-1.05, .7, 1.05, 2.1, '#fff6e2', edge=INK, ew=.1)
        p.line([(-1.2, 2.5), (-1.2, .6)], '#ffe3c8', .14, .9)


def scene_dye(f, i):
    """Everything was ready on the edge."""
    t = f.t
    f.view(0, 0, 92 + 3 * cl(f.since(10) / 3))
    with f.world() as p:
        blocks(p, -7, 7, -12, 12, 91, [mix_hex(c, '#fff0dc', .2) for c in ROCK], (1.8, 3.6), .1)
        hole = [(x, y + 4.6) for x, y in disc(0, 0, 4.9, 40, .5)]
        p.poly(hole, '#0d1c24', edge=INK, ew=.3)
    with beam(f, [(-5.3, 5.0), (-3.6, 6.9), (-1.4, 6.5), (.2, 7.6), (2.6, 6.6), (4.4, 7.0), (5.4, 4.4), (4.2, 3.2), (2.6, 1.7), (0, 2.1), (-2.4, 1.4), (-4.2, 2.8)], glow=.2, warm='#ffdf9c'):
        with f.world() as p:
            p.box(-7, 0, 7, 9, '#5b93ad')
            for k in range(6):
                u = 1 - k / 6.4
                p.poly([(x * u, (y - 4.6) * u + 4.5 - .1 * k) for x, y in hole], mix_hex('#4f8aa6', '#0d1c24', k / 5.5), edge=INK, ew=.1)
            r = np.random.default_rng(5)
            for a, b, c in r.random((40, 3)):
                rad, st = (b - t * .3) % 1, a * 6.28 + t * 1.6
                p.line([(4.7 * rad * math.cos(st - s), 4.5 + 2.3 * rad * math.sin(st - s)) for s in np.linspace(0, .6, 6)], FOAM, .05 + .1 * rad, .85)
    with f.world() as p:
        p.poly(curve([(-5.6, -3.6), (5.6, -3.6), (6.4, -4.6), (-6.2, -4.6)], 5), '#3a2428', .35)
        for x, s in ((-2.9, .92), (.1, 1.06), (3.1, .92)):
            jug(p, x, -4.0, s)
        on = f.k(10, share(f, 10, .62), .2)
        if on:                                                                 # a strip of tape across all three
            with p.at(0, -1.9, -7):
                p.box(-7, -.62, 7, .62, '#fff6e2', edge=INK, ew=.14)
                for x in np.arange(-7, 7, 1.5):
                    p.poly([(x, -.62), (x + .6, -.62), (x + 1.1, .62), (x + .5, .62)], RUST)
    paper(f)
    words(f, 10, 'CALLED OFF', 300, 170, delay=share(f, 10, .62), until=10)


def draw(f):
    i = f.i
    if i == 0:
        f.view(-.5, -2.4, 14.6 + .3 * cl(f.since(0) / 3))
        front(f)
        paper(f)
        words(f, 0, 'IT VANISHES', 290, 170, delay=-.4)
    elif i == 10 and f.since(10) > share(f, 10, .62) + .9:
        f.view(-.5, -2.4, 14.6)
        front(f, green=1 - .6 * ss((f.t - f.scene.total + .45) / .4), way=1.)
        paper(f)
    else:
        {1: scene_throw, 2: scene_map, 3: scene_lava, 4: scene_gauge, 5: scene_above, 6: scene_below, 7: scene_same, 8: scene_return, 9: scene_churn, 10: scene_dye}[i](f, i)


def cover(f):
    f.view(-7, -3, 17.6, 1010)
    front(f, green=.35)
    paper(f)
    f.s.text('HALF A RIVER', 540, 330, 170, INK, outline=.08, fit=960)


def sound(m):
    m.score('office', energy=.5, quiet=[(m.at(6) + .9, m.at(7))])
    m.fx(m.rush(m.seconds, 240, 2600), 0, .34)                                  # the falls, all the way through
    m.fx(m.rumble(3.2, 70), 0, .5, -.4)                                          # the hole: the deep note of the clue
    for k in range(5):
        m.fx(m.knock(90 + 14 * (k % 3)), .05 + .17 * k, .26, -.4)
    for k in range(9):                                                          # balls
        m.fx(m.tick(1250 + 140 * (k % 4)), m.at(1) + .1 + .15 * k, .5, (k % 3 - 1) * .5)
    for k in range(3):
        m.fx(m.ping(88, .5), m.at(1) + .55 * (m.q[1][1] - m.q[1][0]) + .32 * k, .22)
    m.fx(m.whoosh(1.5, 160, 1500), m.at(2) + .15, .5)
    m.fx(m.crack(), m.at(3) + .53, .75)
    m.fx(m.clank(620), m.at(3) + .55, .4)
    m.fx(m.clank(560), m.at(3) + 1.0, .2)
    for k in range(13):
        m.fx(m.tick(2100), m.at(4) + .15 + .19 * k, .28, -.2)
    for k in range(14):
        m.fx(m.knock(150 + 12 * k), m.at(5) + .35 + .1 * k, .32, (k % 3 - 1) * .4)
    for k in range(9):
        m.fx(m.knock(150 + 16 * k), m.at(6) + .25 + .09 * k, .32, (k % 3 - 1) * .4)
    m.fx(m.boom(1.8, 46), m.at(7) - .05, .6)
    m.fx(m.whoosh(1.2, 200, 2400), m.at(7) + 1.2, .35)
    m.fx(m.rush(2.4, 120, 800), m.at(8) + .1, .7, -.3)
    for k in range(8):
        m.fx(m.tick(520 + 90 * (k % 4)), m.at(8) + .4 + .21 * k, .4, -.2)
    m.fx(m.rumble(3.2, 80), m.at(9) - .05, 1.)
    for k in range(6):
        m.fx(m.crack(), m.at(9) + .5 * (m.q[9][1] - m.q[9][0]) + .22 * k, .16, (k % 3 - 1) * .5)
    m.fx(m.clank(330), m.at(10) + .2, .25)
    m.fx(m.whoosh(.5, 400, 3200), m.at(10) + .6 * (m.q[10][1] - m.q[10][0]), .5)
    m.fx(m.rumble(1.4, 70), m.at(10) + .9 * (m.q[10][1] - m.q[10][0]), .5, -.4)
