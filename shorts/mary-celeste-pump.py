"""The ship that sailed on without a crew. Units are feet: waterline at y = 0, the bow to the right, the mainmast near x = -8.

Hull 103 long, 25.7 wide and 16.2 deep; two masts, square sails on the foremast only. Only the lower topsail, the jib and the fore-topmast staysail stand,
as the boarding party described it. The inside is simplified.
"""
import functools
import math

import numpy as np

from studio.beam import beam, clue, disc, fog as mist, ink, merged, paper, ribbon, tube
from studio.cut import CHALK, CLUE, INK, RUST, Art, cl, eo, mix, ss
from studio.mind import curve, mix_hex

ID = 'mary-celeste-pump'
TOPIC = 'The Mary Celeste'
KIND = 'sea'
OBJECT = 'a two-masted ship with one pump taken apart'
STATE = 'partly'
STORY = 'three explanations'
TITLE = 'The Mary Celeste Kept Sailing With Nobody Aboard'
ABOUT = ('In December 1872 the Mary Celeste was found under sail between the Azores and Portugal without the ten people who had left New York on her. Cargo, food and clothes were there; '
         'the boat was gone and one pump lay in pieces. The explanation in this video, a captain who could not tell how much water was in the ship, is a theory. '
         'Others suspect alcohol fumes. Nobody was ever found, and nothing is proved. The drawing of the inside is simplified.')
TAGS = ['Mary Celeste', 'Sea Mystery', 'Ship', 'History Mystery', 'Atlantic Ocean']
SOURCES = [
    ('1,701 barrels of alcohol, food and water for six months, belongings in the quarters, one of two pumps taken apart, three and a half feet of water, coal carried before, '
     'the hold too full to see the water, winds above 35 knots, an island six miles away, and the theory of Anne MacGregor and Phil Richardson', 'https://www.smithsonianmag.com/history/abandoned-ship-the-mary-celeste-174488104/'),
    ('103 feet long, 25.7 wide, 16.2 deep; water significant but not alarming for her size; no obvious sign of fire or violence; a sheathed sword under the bed; '
     'nearly 400 nautical miles from the last log position; no theory confirmed', 'https://en.wikipedia.org/wiki/Mary_Celeste'),
    ('Boat normally stowed over the main hatch, one pump partly taken apart, a sounding rod nearby, about 1,700 barrels; the case was never solved', 'https://www.rmg.co.uk/stories/maritime-history/mystery-mary-celeste'),
    ('Only the lower topsail, jib and fore-topmast staysail set; foresail and upper topsail blown away; last entry on the log slate at 8 a.m. on November 25', 'https://maryceleste.net/facts.htm'),
    ('Main staysail lying on the forward house, the other sails furled, six months of provisions, the sheathed sword under the captain\'s bed, the small organ opposite it', 'https://www.americanheritage.com/mystery-mary-celeste'),
]
LINES = [
    ('The ship was still *sailing.*|Nobody was on board.', None, .28),
    ('December *1872,* the Atlantic.|Her name: Mary Celeste.', 'December eighteen seventy-two, the Atlantic. Her name: Mary Celeste.', .26),
    ("Food for *six months.*|The crew's clothes. All still there.", None, .26),
    ('Only the *boat* was missing.', None, .30),
    ('*Pirates?*|Her 1,701 barrels of alcohol|were still in the hold.', 'Pirates? Her seventeen hundred and one barrels of alcohol were still in the hold.', .26),
    ("A *fight?*|The captain's sword lay in its sheath,|under his bed.", None, .26),
    ('*Sinking?*|Three and a half feet of water.|For her size, not alarming.', None, .54),
    ('But one pump|had been taken *apart.*', None, .28),
    ('She had carried *coal* before.|The dust may have choked it.', None, .26),
    ("And the hold was packed so full,|he couldn't *see* the water.", None, .26),
    ('After a night of *storm,*|there was an island. Six miles away.', None, .28),
    ('The best theory: he thought|she was *sinking,* and took the boat.', None, .30),
    ('Nobody has *proved* it.', None, .30),
    ("But she didn't sink.|She sailed on *alone,*|for nearly four hundred nautical miles.", None, .10),
]

FOG, SEA, DEEPSEA = '#dde5dc', '#7e9a93', '#4f6d68'
HULL, HULL2, STRIPE = '#33403d', '#1d2826', '#d8cba6'
OAK, OAK2, HOOP, TAN = '#c98a45', '#7c4a22', '#4a3a30', '#e0b878'
CANVAS, CANVAS2 = '#fbf3da', '#a9a68c'
IRON, IRON2 = '#7f8c8c', '#39444a'


def shaded(p, pts, box, *tones, ew=.2, a=1.):
    n = len(tones) - 1
    p.poly(pts, p.shade(*box, [(k / n, c, a) for k, c in enumerate(tones)]))
    if ew:
        ink(p, pts, ew)


def limb(p, way, widths, light, dark, w=.12, fine=30):
    q = merged(tube(curve(way, 6, False), widths), fine)
    xs, ys = [v[0] for v in q], [v[1] for v in q]
    p.poly(q, p.shade(min(xs), max(ys), max(xs), min(ys), [(0, light), (1, dark)]))
    ink(p, q, w)


def rope(p, way, w=.16, tone='#b99a62'):
    q = curve(way, 8, False)
    p.line(q, INK, w * 1.9)
    p.line(q, tone, w)


def lamp(p, x, y, t, s=1.):
    """A brass cabin lamp that hangs from (x, y) and swings with the ship."""
    with p.at(x, y, 9 * math.sin(t * 1.5), s):
        p.line([(0, 0), (0, -1.1)], INK, .08)
        p.poly([(-.5, -1.1), (.5, -1.1), (.34, -.8), (-.34, -.8)], '#d9a441', edge=INK, ew=.06)
        p.box(-.34, -2.0, .34, -1.1, '#fff0b8', edge=INK, ew=.06, r=.15)
        p.poly(curve([(0, -1.9), (.14, -1.66), (0, -1.3), (-.14, -1.66)], 5), '#ff9a2e')
        p.poly([(-.44, -2.0), (.44, -2.0), (.3, -2.4), (-.3, -2.4)], '#b07a2a', edge=INK, ew=.06)
        p.lamp(0, -1.6, 4.4, (1, .84, .46), .55)


# --- the ship from the side -------------------------------------------------------------
def rail(x):
    """Height of the bulwark: the long curve of the deck line."""
    return 8.6 + 3.4 * (x / 52) ** 2 + (1.0 * (x / 52) if x > 0 else 0)


def deck(x):
    return rail(x) - 3.1


KEEL = [(52.5, 10), (50.4, 3), (47, -5), (41, -10.2), (30, -11.4), (-38, -11.6), (-43, -10.8), (-45.6, -5), (-50.5, 1.5), (-54, 6)]
XS = np.linspace(-55, 53.5, 60)
OUTLINE = [(x, rail(x)) for x in XS] + curve(KEEL, 8, False)


@functools.lru_cache(None)
def skin():
    """Hull, deck houses, masts and standing rigging, closed."""
    def paint(p):
        for x, hi, w in ((26, 84, 1.5), (-8, 80, 1.5)):                       # masts, thinner towards the top
            for y0, y1, r in ((4, 48, w), (44, 68, w * .72), (64, hi, w * .45)):
                p.poly([(x - r / 2, y0), (x + r / 2, y0), (x + r * .42, y1), (x - r * .42, y1)], p.shade(x - r / 2, 0, x + r / 2, 0, [(0, '#b98a58'), (1, '#5d3f27')]), edge=INK, ew=.18)
            p.box(x - 2.2, 46.4, x + 2.2, 47.2, '#4a3526', edge=INK, ew=.14)
            for s in (-1, 1):                                                # shrouds with ratlines
                feet = [(x + s * (3.4 + 1.5 * n), rail(x) - .2) for n in range(3)]
                for q in feet:
                    p.line([q, (x + s * .3, 46.6)], INK, .16, .85)
                for v in np.arange(.06, .9, .045):
                    a, b = feet[0], feet[-1]
                    p.line([(mix(a[0], x + s * .3, v), mix(a[1], 46.6, v)), (mix(b[0], x + s * .3, v), mix(b[1], 46.6, v))], INK, .07, .7)
            p.line([(x - 9 if x > 0 else x - 16, rail(x)), (x, 67)], INK, .11, .7)
        stays = [((74, 17.6), (26, 82)), ((69, 16.6), (26, 67)), ((62, 15), (26, 66)), ((26, 47), (-8, 47)), ((20, 9), (-8, 46)), ((26, 66), (-8, 66)), ((-54, 11), (-8, 78))]
        for a, b in stays:
            p.line([a, b], INK, .13, .8)
        shaded(p, [(46, 11.6), (77, 19.2), (77, 18.4), (46, 9.6)], (46, 12, 60, 10), '#b98a58', '#5d3f27', ew=.2)       # bowsprit
        p.line([(76, 18.3), (52, 3.6)], INK, .14, .8)
        for y, w in ((44.6, 25), (51.4, 23), (60.5, 20.5), (71, 16)):           # yards on the foremast
            p.poly(ribbon([(26 - w * .52, y - 1.2), (26, y), (26 + w * .48, y + 1.2)], [.4, .95, .4]), '#7a5636', edge=INK, ew=.16)
        # the big fore-and-aft sail of the mainmast, rolled up on its boom
        p.poly(ribbon([(-9, 16.4), (-30, 17.2), (-55, 18.6)], [.7, .9, .6]), '#7a5636', edge=INK, ew=.16)
        roll = curve([(-9.4, 17.4), (-18, 19.6), (-32, 20.4), (-46, 20.2), (-51, 18.8), (-32, 17.4)], 8)
        shaded(p, roll, (0, 20.4, 0, 17), CANVAS, '#a9ab98', ew=.2)
        for x in np.arange(-48, -11, 3.4):
            p.line([(x, 17.4 - x * .012), (x + .5, 20.3)], '#7d6a45', .28)
        # hull
        shaded(p, OUTLINE, (0, 13, 0, -4), '#46554f', HULL, HULL2, ew=.5)
        with p.clip(OUTLINE):
            for k in range(16):
                p.line([(x, rail(x) - 1.35 * k) for x in XS], '#141d1b', .09, .8)
            r = np.random.default_rng(3)
            for x, k in zip(r.uniform(-52, 52, 70), r.integers(0, 15, 70)):
                p.line([(x, rail(x) - 1.35 * k), (x, rail(x) - 1.35 * k - 1.35)], '#141d1b', .1, .8)
            p.line([(x, rail(x) - 3.0) for x in XS], STRIPE, .62)
            p.line([(x, rail(x) - 3.42) for x in XS], INK, .14)
            for x in np.linspace(-46, 44, 13):                                 # rust and salt
                p.line([(x, rail(x) - 3.5), (x + .2, rail(x) - 5.4 - 2 * r.random())], '#8a9a90', .18, .35)
        p.line([(x, rail(x)) for x in XS], INK, .95)
        p.line([(x, rail(x) + .06) for x in XS], '#a9824f', .5)
        # houses on deck
        shaded(p, [(13, rail(13) - .4), (23.5, rail(23) - .4), (23.5, 14.4), (13, 14.2)], (0, 14.4, 0, 8), '#efe8d2', '#b8b39c', ew=.24)
        p.poly([(12.4, 14.1), (24.1, 14.3), (24.1, 15), (12.4, 14.8)], '#8a9a90', edge=INK, ew=.18)
        shaded(p, curve([(12.6, 14.8), (14.4, 17), (17.4, 16.4), (20, 17.4), (23.4, 15.2), (18, 14.6)], 8), (0, 17, 0, 14.6), CANVAS, '#b3b5a2', ew=.18)      # the sail left lying there
        shaded(p, [(-42, rail(-42) - .6), (-22, rail(-22) - .6), (-22, 11.9), (-42, 12.8)], (0, 13, 0, 9), '#efe8d2', '#b8b39c', ew=.24)
        for x in (-38, -33.5, -29):
            p.box(x, 11.2 - x * .012 - .9, x + 2, 11.7 - x * .012, '#6c7f7d', edge=INK, ew=.12)
        p.poly([(-42.6, 12.7), (-21.4, 11.8), (-21.4, 12.4), (-42.6, 13.3)], '#8a9a90', edge=INK, ew=.18)
        for x in (-24, -3, 9, 36, 43):                                          # loose lines over the side
            y = rail(x)
            q = curve([(x, y + .2), (x + .8, y - 2.4), (x - .2, y - 5.2), (x + .5, -1.6)], 8, False)
            p.line(q, INK, .34)
            p.line(q, '#c2a873', .17)
    return Art(-57, -12.6, 79, 85, 19, paint, grain=.04)


def canvas(p, t):
    """The three sails that still stand, and what is left of the others."""
    sway = lambda k, a=1.: a * math.sin(t * 2.3 + k)
    for a, b, c, k in (((71.5, 17.4), (28, 72), (32, 25), 0), ((63.6, 15.6), (27.4, 61), (29.5, 22), 1.4)):
        belly = [mix_(a, b, u) for u in np.linspace(.02, .97, 8)] + [b, (mix(b[0], c[0], .5) + 2.2 + .4 * sway(k), mix(b[1], c[1], .5)), c,
                                                                 (mix(c[0], a[0], .35), mix(c[1], a[1], .35) - 1.6 + .5 * sway(k + 1)), (mix(c[0], a[0], .7), mix(c[1], a[1], .7) - 1.2)]
        p.poly(belly, p.shade(a[0], 30, 28, 40, [(0, CANVAS), (1, CANVAS2)]), .97)
        ink(p, belly, .26)
        for v in (.25, .45, .65, .82):
            p.line([mix_(a, b, v), mix_(a, c, v)], '#8c9080', .1, .7)
    f_ = sway(2, .8)
    low = [(14.4, 50.2), (37, 52.4), (38.6 + f_, 46 + .4 * f_), (36.6, 45.9), (26, 43.4 + .5 * f_), (15, 43.6), (13.2 + .6 * f_, 46.6)]       # lower topsail
    p.poly(low, p.shade(14, 0, 38, 0, [(0, CANVAS), (.55, '#dcdbc8'), (1, CANVAS2)]), .98)
    ink(p, low, .28)
    for u in (.2, .4, .6, .8):
        p.line([(mix(14.4, 37, u), 50.2 + 2 * u), (mix(15, 36.6, u), 43.7 + 1.8 * u)], '#8c9080', .1, .7)
    r = np.random.default_rng(8)
    for y, x0, x1, n, deep in ((60, 16.5, 35.5, 9, 7.5), (44, 14, 38, 10, 9)):          # rags of the two that blew away
        for k in range(n):
            x, d = mix(x0, x1, (k + .5) / n), deep * (.25 + .75 * r.random() ** 1.5)
            w = (x1 - x0) / n * .55
            s = 1.3 * math.sin(t * 3.1 + k * 1.3) + 1.2
            q = [(x - w, y + (x - 26) * .1), (x + w, y + .1 + (x - 26) * .1), (x + w * .5 + s * .6, y - d * .6), (x + s * 1.4 + .3, y - d), (x - w * .4 + s * .5, y - d * .55)]
            p.poly(q, CANVAS if k % 2 else '#d3d3c0', .95, edge=INK, ew=.13)


def mix_(a, b, u):
    return mix(a[0], b[0], u), mix(a[1], b[1], u)


def wheel(p, x, y, r, turn, w=.16):
    for k in range(8):
        a = math.radians(turn) + k * math.pi / 4
        p.line([(x, y), (x + 1.28 * r * math.cos(a), y + 1.28 * r * math.sin(a))], INK, w * 2.2)
        p.line([(x, y), (x + 1.24 * r * math.cos(a), y + 1.24 * r * math.sin(a))], '#b9793c', w * 1.2)
    p.disc(x, y, r, None, edge=INK, ew=w * 3)
    p.disc(x, y, r, None, edge='#b9793c', ew=w * 1.8)
    p.disc(x, y, r * .24, '#d9a441', edge=INK, ew=w * .8)


def barrel(p, x, y, l=2.9, d=2.0, seed=0):
    """Lying on its side, seen from the side."""
    b = d / 2
    q = [(x - l / 2, y - b * .7), (x, y - b), (x + l / 2, y - b * .7), (x + l / 2, y + b * .7), (x, y + b), (x - l / 2, y + b * .7)]
    q = curve(q[:3], 4, False) + curve(q[3:], 4, False)
    tone = ('#d99a50', '#c98a45', '#b97836', '#cf8f55')[seed % 4]
    p.poly(q, p.shade(0, y + b, 0, y - b, [(0, '#f0c078'), (.35, tone), (1, OAK2)]), edge=INK, ew=.1)
    for u in (-.25, .05, .38):
        p.line([(x - l * .47, y + b * 1.6 * (u - .05)), (x, y + b * 2 * (u - .05)), (x + l * .47, y + b * 1.6 * (u - .05))], '#6b3f1c', .05, .8)
    for u in (-.42, -.24, .24, .42):
        h = b * (1 - .8 * u * u)
        p.line([(x + u * l, y - h), (x + u * l, y + h)], HOOP, .17)


def head(p, x, y, r, seed=0, mark=False):
    """A barrel from the end."""
    p.disc(x, y, r, HOOP, edge=INK, ew=r * .12)
    tone = ('#dca053', '#c98a45', '#d49458', '#bd7d3c')[seed % 4]
    p.disc(x, y, r * .87, tone, edge=INK, ew=r * .05)
    a = seed * .9
    for u in (-.55, -.2, .15, .5):
        w = math.sqrt(max(0, .74 - u * u)) * r
        p.line([(x + u * r * math.cos(a) - w * math.sin(a), y + u * r * math.sin(a) + w * math.cos(a)), (x + u * r * math.cos(a) + w * math.sin(a), y + u * r * math.sin(a) - w * math.cos(a))], '#6b3f1c', r * .045, .8)
    p.disc(x + r * .3 * math.cos(a), y + r * .3 * math.sin(a), r * .1, '#5a3418', edge=INK, ew=r * .03)
    p.line([(x + r * .7 * math.cos(v), y + r * .7 * math.sin(v)) for v in np.linspace(1.9, 2.9, 7)], '#ffdb9a', r * .06, .5)


@functools.lru_cache(None)
def hold():
    """The hull sawn open along its middle."""
    def paint(p):
        p.poly(OUTLINE, INK)
        room = [(x, deck(x) - .8) for x in np.linspace(-50, 49.4, 40)] + curve([(47.4, 3), (44, -5), (39, -8.8), (29.5, -9.9), (-37, -10.1), (-41.6, -9.2), (-43.8, -4), (-48.8, 2.2)], 8, False)
        p.poly(room, p.shade(0, 8, 0, -10, [(0, '#a8632c'), (1, '#5a301a')]))
        with p.clip(room):
            for x in np.arange(-50, 50, 2.6):                                 # ribs
                p.box(x, -12, x + .7, 12, '#7c4522', edge='#3a2112', ew=.08)
            k = 0
            for row in range(6):
                y = -8.5 + row * 2.72
                for x in np.arange(-20.6 + (row % 2) * 2.1, 38.6, 4.2):
                    if y < deck(x) - 2.2:
                        k += 1
                        barrel(p, x, y, 4.1, 2.8, seed=int(x * 7 + row * 5))
            for x in (-23.2, 41):
                p.box(x - .3, -12, x + .3, 12, INK)
                p.line([(x + .16, -10), (x + .16, 7)], CHALK, .07)
        ink(p, room, .1)
        p.line(room + room[:1], CHALK, .13)
        for x in np.arange(-48, 49, 3.6):                                      # deck beams
            p.box(x, deck(x) - .9, x + .8, deck(x) - .1, '#8a5630', edge=INK, ew=.08)
        q = [(x, deck(x)) for x in np.linspace(-52, 50.5, 50)]
        p.line(q, INK, .7)
        p.line([(x, y + .12) for x, y in q], '#d9b27a', .34)
        for x in (26, -8):
            p.box(x - .75, -10.2, x + .75, deck(x), p.shade(x - .7, 0, x + .7, 0, [(0, '#b98a58'), (1, '#5d3f27')]), edge=INK, ew=.14)
    return Art(-57, -12.6, 57, 14, 24, paint, grain=.04)


def pump(p, x, y, s=1., k=0., only=None):
    """One of two deck pumps, taken apart: the body on deck, plunger, handle and valve beside it. k: how green."""
    tone = lambda c: mix_hex('#%02x%02x%02x' % tuple(int(v * 255) for v in CLUE), c, 1 - k) if k else c
    with p.at(x, y, 0, s):
        p.box(-.62, 0, .62, 2.5, p.shade(-.6, 0, .6, 0, [(0, tone('#e9b765')), (1, tone('#9a5a28'))]), edge=INK, ew=.14)
        for v in (.35, 1.25, 2.2):
            p.box(-.72, v - .12, .72, v + .12, tone(IRON2), edge=INK, ew=.07)
        p.poly([(.6, 1.5), (1.35, 1.3), (1.35, 1.0), (.6, 1.1)], tone(IRON), edge=INK, ew=.09)
        p.disc(0, 2.5, .6, '#1a120c', edge=INK, ew=.1, squash=.3)
        for w, c in ((.36, INK), (.2, tone('#aeb9b8'))):                        # plunger, leaning on the body
            p.line([(-3.7, .4), (-.9, 2.1)], c, w)
        p.poly([(-4.2, -.05), (-3.6, -.05), (-3.3, .75), (-3.9, .9)], tone('#b8623a'), edge=INK, ew=.1)
        for w, c in ((.5, INK), (.3, tone('#c98a45'))):                         # handle
            p.line(curve([(1.7, .25), (3.0, .5), (4.6, .22)], 6, False), c, w)
        p.disc(2.4, .1, .32, tone('#d9a441'), edge=INK, ew=.1)


def ocean(p, y, x0, x1, t, tone, a=1., h=.7, k=.21, bottom=-90, seed=0., edge=True):
    xs = np.linspace(x0, x1, 70)
    top = [(x, y + h * math.sin(k * x + t * 1.1 + seed) + h * .5 * math.sin(k * 2.3 * x - t * 1.6 + seed * 2)) for x in xs]
    p.poly(top + [(x1, bottom), (x0, bottom)], tone, a)
    if edge:
        p.line(top, CHALK, h * .22, .75)


def sail_by(f, x=-6., y=.6, r=20.5, green=0., roll=1.6, thick=1.):
    """The whole ship in fog, opened by one round pool of light."""
    t = f.t
    f.sky([(-60, '#9fb4aa'), (0, '#c3d1c7'), (26, '#eef1e4'), (62, '#b9cac1'), (92, '#9db3aa')])
    with f.world() as p:
        p.lamp(6, 26, 56, '#fffdf0', .75)
        ocean(p, 2.6, f.cx - 80, f.cx + 80, t * .6, '#c2d0c8', .8, .5, .14, seed=2, edge=False)
    mist(f, '#f1f4ec', .5, .1, .75, seed=3)
    a, up = roll * math.sin(t * .9 + .5), .5 * math.sin(t * 1.15)
    with f.world() as p:
        with p.at(0, up, a):
            canvas(p, t)
    f.art(skin(), 0, up, a, pivot=(0, 0))
    with f.world() as p:
        with p.at(0, up, a):
            wheel(p, -47.4, 14.4, 2.1, 26 * math.sin(t * .8) + 8 * t, .3)
            p.line([(-47.4, 11), (-47.4, 13)], INK, .7)
        p.poly([(-49, -.4), (54, -.4), (52, -13), (-47, -13)], DEEPSEA, .9)
        ocean(p, -.4, f.cx - 80, f.cx + 80, t, p.shade(0, 0, 0, -40, [(0, '#8fa9a0'), (.4, SEA), (1, '#5d7b75')]), 1., .7)
    with beam(f, disc(x, y, r), glow=.16, warm='#ffe2a8'):
        with f.world() as p:
            p.box(x - 40, -60, x + 40, 0, p.shade(0, 0, 0, -26, [(0, '#8dbab0'), (1, '#4c7f7b')]))
            ocean(p, 0, x - 40, x + 40, t, '#6fa29a', .5, .7)
        f.art(hold(), 0, up, a, pivot=(0, 0))
        with f.world() as p:
            with p.at(0, up, a):
                p.lamp(-4, 0, 22, (1, .82, .5), .34)
                wet = [(-43, -6.6)] + [(u, -6.6 + .22 * math.sin(u * .5 + t * 2)) for u in np.linspace(-42.5, 41, 50)] + [(39, -8.8), (29.5, -9.9), (-37, -10.1), (-41.6, -9.2)]
                p.poly(wet, '#5fa39b', .62)
                p.line(wet[1:51], '#e6fff4', .16, .9)
                xx = -14.5
                if green > 0:
                    p.lamp(xx, deck(xx) + 2, 11, CLUE, .5 * green)
                pump(p, xx, deck(xx) + .2, 2.1, green)
                p.box(-1, deck(0), 9.5, deck(0) + 1.5, '#8a9a90', edge=INK, ew=.2)
                for u in (0, 4.2, 8.4):
                    p.box(u, deck(0) + 1.5, u + .6, deck(0) + 2.6, '#a9824f', edge=INK, ew=.12)     # empty chocks: the boat stood here
    with f.world() as p:
        for m in range(26):                                                    # foam along the side
            u = -50 + m * 4.1
            if abs(u - x) > r - 1:
                p.line([(u, -.6 + .4 * math.sin(m * 2.1 + t * 2)), (u + 2.4, -.5 + .4 * math.sin(m * 2.1 + 1 + t * 2))], CHALK, .3, .8)
    with f.world() as p:                                                       # the swell between us and her
        ocean(p, -13.5, f.cx - 60, f.cx + 60, t * 1.2, '#6d8a83', .55, .9, .16, seed=3)
        ocean(p, -23, f.cx - 60, f.cx + 60, t * 1.3, '#557670', .6, 1.3, .12, seed=5)
    mist(f, '#eef2ea', .42 * thick, .0, .30, seed=5)
    mist(f, '#e6ece4', .6 * thick, .66, 1.0, seed=6, drift=26)


def words(f, i, text, y=300, size=150, tone=INK, **k):
    f.big(i, text, y, size, tone, **k)


# --- the closed side, near ---------------------------------------------------------------
@functools.lru_cache(None)
def planks():
    """Tarred planks from outside, 40 by 26 feet."""
    def paint(p):
        p.box(-20, -13, 20, 13, p.shade(0, 13, 0, -13, [(0, '#50605b'), (1, '#26312f')]))
        r = np.random.default_rng(5)
        for k, y in enumerate(np.arange(-13, 13, 1.05)):
            p.box(-20, y, 20, y + 1.05, '#5f716a' if k % 3 == 0 else '#1b2523', .16)
            p.line([(-20, y), (20, y)], '#131b19', .08)
            p.line([(-20, y + .1), (20, y + .1)], '#7d9088', .03, .6)
            for x in r.uniform(-20, 20, 3):
                p.line([(x, y), (x, y + 1.05)], '#131b19', .07)
                for d in (-.25, .25):
                    for u in (.28, .78):
                        p.disc(x + d, y + u, .07, '#131b19')
            for x in r.uniform(-20, 20, 16):
                p.line([(x, y + .2 + .7 * r.random()), (x + 1 + 2 * r.random(), y + .2 + .7 * r.random())], '#131b19', .025, .5)
    return Art(-20, -13, 20, 13, 60, paint, grain=.05)


def wall(p, x0, x1, y0, y1, light='#d98f4a', dark='#6b3a1e'):
    p.box(x0, y0, x1, y1, p.shade(0, y1, 0, y0, [(0, light), (1, dark)]))
    for y in np.arange(y0, y1, .82):
        p.line([(x0, y), (x1, y)], '#4a2614', .05, .8)


def scene_stern(f, i):
    """Her stern, from low on the water."""
    t = f.t
    f.view(0, 7.4, 34 + 1.2 * cl(f.since(1) / 4))
    up, a = .35 * math.sin(t * 1.2), 1.7 * math.sin(t * .8)
    f.sky([(-26, '#a9bdb4'), (0, '#cfdbd1'), (16, '#f2f4e8'), (40, '#cbd8d0')])
    with f.world() as p:
        p.lamp(0, 20, 26, '#fffdf0', .9)
        ocean(p, 1.2, -30, 30, t * .6, '#bccbc3', .8, .3, .5, seed=1, edge=False)
    mist(f, '#f1f4ec', .6, .2, .8, seed=3)
    low = [(-12.6, 12.4), (-12.9, 8), (-11.2, 3.4), (-7.4, .4), (-2.4, -2.4), (-.8, -9), (.8, -9), (2.4, -2.4), (7.4, .4), (11.2, 3.4), (12.9, 8), (12.6, 12.4)]
    body = curve(low, 8, False) + [(0, 13.2)]
    name = [(-11.9, 11.9), (-12.2, 8.2), (-10.6, 5.2), (0, 4.4), (10.6, 5.2), (12.2, 8.2), (11.9, 11.9), (0, 12.7)]
    with f.world() as p, p.at(0, up, a):
        for x, w in ((0, 1.2),):
            p.poly([(-w / 2, 12), (w / 2, 12), (w * .36, 44), (-w * .36, 44)], p.shade(-.6, 0, .6, 0, [(0, '#b98a58'), (1, '#5d3f27')]), edge=INK, ew=.14)
        for s in (-1, 1):
            for n in range(3):
                p.line([(s * (12.2 - n * .5), 12.6), (s * .4, 40)], INK, .13)
            for v in np.arange(.05, .8, .04):
                p.line([(s * mix(12.2, .4, v), mix(12.6, 40, v)), (s * mix(11.2, .4, v), mix(12.6, 40, v))], INK, .07)
        p.disc(0, 19.4, 1.25, CANVAS, edge=INK, ew=.18)                            # the furled sail, end on
        p.disc(0, 18.0, .5, '#7a5636', edge=INK, ew=.14)
        rope(p, [(-10.4, 12.6), (-11.4, 8), (-10.8, 3), (-11.6, -1)], .2)
        shaded(p, body, (0, 13, 0, -4), '#4f605a', HULL, HULL2, ew=.34)
        with p.clip(body):
            for k in range(13):
                p.line(curve([(-13, 11 - k), (0, 9.6 - k * 1.1), (13, 11 - k)], 8, False), '#141d1b', .07)
        shaded(p, curve(name, 1), (0, 12.6, 0, 4.4), '#5d6f68', '#33413d', ew=.26)
        p.poly(curve(name, 1), None, edge=STRIPE, ew=.16)
        p.box(-.5, -9, .5, 4.6, '#6b4a30', edge=INK, ew=.18)                      # rudder
        for y in (-1, 2.6):
            p.box(-.7, y - .2, .7, y + .2, IRON2, edge=INK, ew=.07)
        for s in (-1, 1):
            p.box(s * 7.4 - 1.1, 5.4, s * 7.4 + 1.1, 7.4, '#cfe0dc', edge=INK, ew=.2, r=.2)
            p.line([(s * 7.4, 5.4), (s * 7.4, 7.4)], INK, .12)
            p.line([(s * 7.4 - 1, 6.4), (s * 7.4 + 1, 6.4)], INK, .12)
        letter(p, 'MARY CELESTE', 0, 9.7, 2.0, STRIPE)
        p.line([(-12.8, 12.5), (0, 13.3), (12.8, 12.5)], INK, .66)
        p.line([(-12.8, 12.55), (0, 13.35), (12.8, 12.55)], '#b98a58', .36)
        for x in np.arange(-12, 12.1, 2):
            p.line([(x, 13 - abs(x) * .06), (x, 15 - abs(x) * .06)], INK, .3)
            p.line([(x, 13 - abs(x) * .06), (x, 15 - abs(x) * .06)], '#e8dfc6', .16)
        p.line([(-12.4, 14.6), (0, 15.3), (12.4, 14.6)], INK, .46)
        p.line([(-12.4, 14.6), (0, 15.3), (12.4, 14.6)], '#b98a58', .26)
        wheel(p, 0, 17.2, 1.75, 30 * math.sin(t * .8) + 9 * t, .17)
    x, y = mix(-2, 0, f.k(1, 0, 2)), 2.6
    with beam(f, disc(x, y, 5.9), glow=.16, warm='#ffe2a8'):
        with f.world() as p, p.at(0, up + 2.0, a):
            wall(p, -9, 9, -9, 8)
            p.box(-9, -4.6, 9, -3.8, '#8a5630', edge=INK, ew=.14)
            p.box(-9, 5.6, 9, 6.6, '#8a5630', edge=INK, ew=.14)
            p.box(-3.6, -1.4, 3.6, -.9, '#a8693a', edge=INK, ew=.12)                  # chart table
            for u in (-3, 3):
                p.box(u - .2, -3.8, u + .2, -1.4, '#7c4a22', edge=INK, ew=.1)
            p.poly([(-2.6, -.9), (2.2, -.9), (2.7, -.5), (-2.2, -.35)], '#f3ead0', edge=INK, ew=.08)
            p.poly(curve([(2.2, -.9), (3.1, -.7), (3.2, -.2), (2.7, -.5)], 5), '#d9ccaa', edge=INK, ew=.07)
            p.line([(-1.8, -.7), (-.4, -.55), (1.6, -.75)], RUST, .07)
            lamp(p, 0, 5.4, t, 1.15)
    with f.world() as p:
        ocean(p, -1.6, -30, 30, t, p.shade(0, 0, 0, -20, [(0, '#93aca3'), (.5, SEA), (1, '#5d7b75')]), .97, .5, .42)
        ocean(p, -4.6, -30, 30, t * 1.2, '#6d8a83', .55, .6, .33, seed=3)
    mist(f, '#eef2ea', .6, .68, 1., seed=6, drift=24)
    mist(f, '#eef2ea', .5, 0, .2, seed=5)


def letter(p, text, x, y, size, tone='#f1e4c6', fit=None):
    p.c.save()
    p.c.translate(x, y)
    p.c.scale(1, -1)
    p.c.select_font_face('Alfa Slab One')
    p.c.set_font_size(size)
    e = p.c.text_extents(text)
    p.c.move_to(-e[4] / 2, size * .36)
    p.c.text_path(text)
    p.c.set_source_rgba(*p_col(INK))
    p.c.set_line_width(size * .12)
    p.c.stroke_preserve()
    p.c.set_source_rgba(*p_col(tone))
    p.c.fill()
    p.c.restore()


def p_col(c):
    from studio.cut import col
    return col(c)


def scene_stores(f, i):
    """Behind the planks: the pantry, then the pegs of the crew."""
    t = f.t
    go = f.k(2, .44 * (f.q[2][1] - f.q[2][0]), .8)
    cx = mix(-6.4, 6.4, go)
    f.view(cx, 0, 82)
    f.art(planks())
    s = math.sin(t * 1.5)
    with beam(f, disc(cx, 1.0, 5.9), glow=.14, warm='#ffe2a8'):
        with f.world() as p:
            wall(p, -14, 14, -7, 9)
            p.box(-14, -5.4, 14, -4.6, '#8a5630', edge=INK, ew=.1)
            p.box(-.35, -6, .35, 9, INK)
            p.line([(.2, -5), (.2, 8)], CHALK, .05)
            for y in (2.3, -.9):                                               # shelves
                p.box(-13, y - .22, -.5, y, '#8a5630', edge=INK, ew=.08)
            for n in range(6):
                x = -11.4 + n * 1.72
                p.poly(curve([(x - .7, 2.3), (x - .78, 3.4), (x - .3, 4.3), (x + .3, 4.3), (x + .78, 3.4), (x + .7, 2.3)], 6), ('#e8dcc0', '#d6c49c')[n % 2], edge=INK, ew=.1)
                p.line([(x - .3, 4.0), (x + .3, 4.0)], '#8a6a3a', .14)
                p.box(x - .55, -.9, x + .55, .9 - .3 * (n % 2), ('#a63a2c', '#cfa04a', '#5f8d8a')[n % 3], edge=INK, ew=.1, r=.1)
                p.box(x - .55, -.3, x + .55, .2, '#f3ead0')
            for n, x in enumerate((-10.8, -8.0, -5.2, -2.3)):
                head(p, x, -3.3, 1.28, n)
            for n, x in enumerate((-9.6, -7.2, -4.6)):                              # hams
                with p.at(x, 7.4, 6 * s):
                    p.line([(0, 0), (0, -1.0)], INK, .1)
                    q = curve([(0, -.9), (.42, -1.5), (.72, -2.5), (0, -3.2), (-.72, -2.5), (-.42, -1.5)], 7)
                    shaded(p, q, (-.6, -1, .6, -3), '#d97a4e', '#8a3a26', ew=.1)
                    p.line([(-.3, -2.4), (.3, -1.9)], '#5a2216', .06)
            p.box(1, 4.9, 13, 5.2, '#8a5630', edge=INK, ew=.08)
            for n, (x, tone, dark) in enumerate(((3.0, '#e8b23c', '#a87018'), (5.6, '#4f7a86', '#2b4a55'), (8.0, '#e8b23c', '#a87018'), (10.4, '#a8483a', '#632219'))):       # coats
                with p.at(x, 4.9, 4.5 * s + n % 2):
                    p.disc(0, -.1, .14, '#d9a441', edge=INK, ew=.05)
                    q = curve([(-.3, -.2), (-1.0, -.7), (-1.2, -2.2), (-1.15, -4.4), (1.15, -4.4), (1.2, -2.2), (1.0, -.7), (.3, -.2)], 6)
                    shaded(p, q, (-1, -.4, 1, -4.4), tone, dark, ew=.11)
                    p.line([(0, -.4), (0, -4.3)], dark, .07)
                    for v in (-1.2, -2.1, -3.0):
                        p.disc(.16, v, .09, '#f3ead0', edge=INK, ew=.03)
                    if n % 2 == 0:
                        p.poly(curve([(-1.0, .5), (-.5, 1.0), (.5, 1.0), (1.0, .5), (0, .2)], 6), tone, edge=INK, ew=.1)
            p.box(6.0, -4.6, 11.4, -2.4, p.shade(0, -2.4, 0, -4.6, [(0, '#4f7a86'), (1, '#2b4a55')]), edge=INK, ew=.14, r=.1)       # sea chest
            p.box(5.8, -2.6, 11.6, -2.1, '#5f8d99', edge=INK, ew=.12, r=.1)
            p.box(8.4, -3.2, 9.0, -2.4, '#d9a441', edge=INK, ew=.07)
            for u in (6.6, 10.8):
                p.disc(u, -3.5, .3, None, edge='#d8cba6', ew=.13)
            for n, x in enumerate((2.0, 3.4)):                                   # boots
                q = curve([(x - .5, -2.0), (x - .45, -3.6), (x - .5, -4.6), (x + 1.0, -4.6), (x + 1.0, -4.1), (x + .4, -3.6), (x + .4, -2.0)], 6)
                shaded(p, q, (x, -2, x, -4.6), '#5a4030', '#2a1c14', ew=.1)
            lamp(p, mix(-3.4, 1.6, go), 8.0, t, 1.0)
    paper(f)
    words(f, 2, '6 MONTHS OF FOOD' if go < .5 else 'ALL THEIR CLOTHES', 290, 140, INK, delay=.1)


def scene_hatch(f, i):
    """Straight down on the middle of the ship. The bow is up."""
    t = f.t
    f.view(0, 0, 38 + 1.5 * cl(f.since(3) / 2))
    f.sky([(-26, '#6d8a83'), (26, '#a9beb5')])
    with f.world() as p:
        for k in range(16):
            y = -25 + k * 3.4 + .4 * math.sin(t + k)
            p.line([(x, y + .4 * math.sin(x * .7 + t * 1.4 + k)) for x in np.linspace(-16, 16, 40)], '#c9d8d0', .14, .5)
        p.box(-12.9, -28, 12.9, 28, INK)
        p.box(-12.5, -28, 12.5, 28, '#a9824f')
        p.box(-11.7, -28, 11.7, 28, INK)
        p.box(-11.5, -28, 11.5, 28, p.shade(-11, 0, 11, 0, [(0, '#d6c7a2'), (1, '#a8966e')]))
        r = np.random.default_rng(2)
        for x in np.arange(-11.5, 11.5, .72):
            p.line([(x, -28), (x, 28)], '#5f5136', .07)
            for y in r.uniform(-26, 26, 3):
                p.line([(x, y), (x + .72, y)], '#5f5136', .07)
        for x, y, w in r.uniform(-1, 1, (26, 3)):                              # wet patches
            p.disc(x * 11, y * 24, .8 + .8 * abs(w), '#8b8a72', .22, squash=.5)
        def hatch(p):
            p.box(-5.4, -7.4, 5.4, 7.4, '#6b4a30', edge=INK, ew=.3, r=.3)
            p.box(-4.9, -6.9, 4.9, 6.9, p.shade(-5, 7, 5, -7, [(0, '#8a9a90'), (1, '#5d6d66')]), edge=INK, ew=.14)
            for y in (-4.4, 0, 4.4):
                p.box(-5.7, y - .3, 5.7, y + .3, '#a9824f', edge=INK, ew=.12)
            for x in (-2.5, 2.5):
                p.line([(x, -6.8), (x, 6.8)], '#4c5a54', .1)
        hatch(p)
        for y in (-4.6, 4.6):                                                   # the chocks of the boat, empty
            for s in (-1, 1):
                p.poly([(s * 1.4, y - .5), (s * 3.6, y - .5), (s * 3.6, y + .5), (s * 1.4, y + .5)], '#c98a45', edge=INK, ew=.16)
        for q in ([(-6.6, 5.4), (-4, 4.2), (-5, 2.4), (-2.4, 1.4), (-3.4, -.6)], [(6.8, -4.4), (4.6, -3.2), (6.0, -1.2), (3.8, .2)], [(-6.8, -5.2), (-9, -7), (-11.4, -6.4), (-14.6, -8.4)]):
            rope(p, q, .22, '#d8bf86')
        p.disc(0, -15.4, 1.3, '#b98a58', edge=INK, ew=.3)                        # mainmast
        p.disc(0, -15.4, .7, '#8a6238', edge=INK, ew=.1)
        with p.at(4.6, -17.6, 0, .9):
            pump(p, 0, 0, 1.)
        p.poly([(-5.2, 17), (5.2, 17), (5.2, 28), (-5.2, 28)], '#e3dcc4', edge=INK, ew=.3)        # forward house
        p.poly(curve([(-4.6, 18), (-2, 22), (1, 19), (4.6, 23), (3, 27), (-4, 26)], 8), CANVAS, edge=INK, ew=.22)
    k = f.k(3, .45, .5)
    with beam(f, disc(0, -.3, 11.2), glow=.2, warm='#fff0c0'):
        with f.world() as p:
            p.lamp(0, 0, 13, '#fff0c0', .35)
            boat = curve([(0, 9.6), (2.5, 5.4), (3.1, 0), (2.7, -6), (2.2, -8.6), (-2.2, -8.6), (-2.7, -6), (-3.1, 0), (-2.5, 5.4)], 10)
            n = max(3, int(len(boat) * k))
            p.poly(boat, CHALK, .16 * k)
            p.line((boat + boat[:1])[:n], INK, .5, .9, dash=[.9, .7])
            p.line((boat + boat[:1])[:n], CHALK, .3, 1., dash=[.9, .7])
    mist(f, '#eef2ea', .5, .72, 1., seed=6)
    mist(f, '#eef2ea', .5, 0, .16, seed=5)
    paper(f)
    words(f, 3, 'NO BOAT', 300, 180, delay=.6)


@functools.lru_cache(None)
def stack():
    """The cargo from the end: barrel on barrel."""
    def paint(p):
        p.box(-20, -13, 20, 13, '#3f2214')
        for row in range(14):
            for n in range(20):
                head(p, -19.6 + n * 2.08 + (row % 2) * 1.04, -12.4 + row * 1.82, 1.0, n * 3 + row * 7)
        for x in (-10.4, 0, 10.4):
            p.box(x - .3, -13, x + .3, 13, '#8a5630', edge=INK, ew=.12)
    return Art(-20, -13, 20, 13, 60, paint, grain=.04)


def scene_barrels(f, i):
    t = f.t
    f.view(mix(-3, 3, cl(f.since(4) / 5)), mix(-1.5, 1.5, cl(f.since(4) / 5)), 62)
    f.art(planks(), scale=1.5)
    r = 5.0 + 3.2 * f.k(4, .3, 1.0)
    with beam(f, disc(f.cx, f.cy + .6, r), glow=.18, warm='#ffe2a8'):
        f.art(stack())
        with f.world() as p:
            p.lamp(f.cx - 2, f.cy + 4, 9, (1, .84, .5), .35)
            q = [(x, -7.2 + .18 * math.sin(x * 1.4 + t * 2.2)) for x in np.linspace(-20, 20, 60)]
            p.poly(q + [(20, -14), (-20, -14)], '#4f8f88', .5)
    paper(f)
    n = int(1701 * eo(cl((f.since(4) - .7) / 1.5)))
    if n and not f.clean:
        f.s.text(f'{n:,}', 540, 320, 210, INK, 1, outline=.07)


def scene_cabin(f, i):
    """The captain's cabin, from the floor."""
    t = f.t
    k = f.k(5, .9, 1.0)
    f.view(mix(1.4, 0, k), mix(3.6, 1.9, k), mix(84, 122, k))
    f.art(planks(), scale=1.2)
    with beam(f, disc(f.cx, f.cy + .55, mix(5.4, 4.05, k)), glow=.12, warm='#ffe2a8'):
        with f.world() as p:
            wall(p, -9, 9, -1, 11, '#cfa468', '#7c4f2c')
            p.box(-9, -2, 9, 0, '#8a5630', edge=INK, ew=.08)
            p.box(-9, -4, 9, -.35, '#6b3f20')
            for x in np.arange(-9, 9, 1.3):
                p.line([(x, 0), (x * 1.3, -4)], '#4a2614', .05)
            for x in (-5.0, 3.9):                                             # bed
                p.box(x, 0, x + .45, 4.6, '#8a4a26', edge=INK, ew=.1)
                p.disc(x + .22, 4.75, .3, '#a8602f', edge=INK, ew=.09)
            p.box(-5, 1.6, 4.3, 2.5, p.shade(0, 2.5, 0, 1.6, [(0, '#b8703a'), (1, '#7c4322')]), edge=INK, ew=.11)
            p.poly(curve([(-4.5, 2.5), (-4.5, 3.4), (0, 3.6), (3.8, 3.4), (3.9, 2.5)], 6), '#f3ead0', edge=INK, ew=.1)
            p.poly(curve([(-1.6, 3.55), (.6, 3.85), (3.7, 3.55), (3.95, 1.9), (1.4, 1.5), (-1.2, 1.9)], 7), p.shade(0, 3.8, 0, 1.6, [(0, '#4f8f98'), (1, '#2b5560')]), edge=INK, ew=.11)
            for u in (0, 1.4, 2.8):
                p.line([(u - .6, 3.6), (u - .3, 1.75)], '#a8d0d0', .1, .8)
            p.poly(curve([(-4.4, 3.3), (-4.2, 4.2), (-2.6, 4.2), (-2.3, 3.4)], 6), '#fffaf0', edge=INK, ew=.1)
            p.poly([(-4.6, 0), (3.9, 0), (3.6, 1.5), (-4.6, 1.5)], '#2f1a10', .55)      # the shadow below
            with p.at(-.2, .34, 3):                                             # the sword in its sheath
                p.line([(-2.4, -.22), (3.0, -.18)], '#150c08', .5, .5)
                p.poly(curve([(-1.2, -.17), (1, -.24), (3.1, -.02), (3.15, .1), (1, .1), (-1.2, .19)], 6), p.shade(0, .2, 0, -.2, [(0, '#8a3f30'), (1, '#4a1c16')]), edge=INK, ew=.07)
                for u in (-1.0, 1.0, 2.7):
                    p.box(u - .12, -.22, u + .12, .22, '#e8bd62', edge=INK, ew=.05)
                p.box(-1.42, -.42, -1.2, .42, '#e8bd62', edge=INK, ew=.06, r=.05)
                p.line([(-2.3, .02), (-1.4, .02)], INK, .34)
                p.line([(-2.3, .02), (-1.4, .02)], '#5f7f86', .22)
                p.disc(-2.42, .02, .2, '#e8bd62', edge=INK, ew=.06)
                p.line(curve([(-1.34, -.4), (-1.9, -.44), (-2.4, -.16)], 6, False), '#e8bd62', .09)
                p.lamp(.4, .1, 3.2, (1, .9, .6), .45 * k)
            p.box(5.6, 0, 9.4, 3.4, '#8a4a26', edge=INK, ew=.11)                      # the small organ
            p.box(5.4, 3.4, 9.4, 3.8, '#a8602f', edge=INK, ew=.1)
            for n in range(14):
                p.box(5.8 + n * .25, 3.0, 6.02 + n * .25, 3.3, '#fffaf0' if n % 5 not in (1, 3) else INK, edge=INK, ew=.03)
            p.disc(-2.6, 7.4, 1.0, '#d9a441', edge=INK, ew=.12)                       # port light in the fog
            p.disc(-2.6, 7.4, .74, '#e3ece4', edge=INK, ew=.08)
            lamp(p, 2.2, 10.2, t, 1.2)
    paper(f)
    words(f, 5, 'STILL SHEATHED', 280, 150, delay=1.5)


def scene_depth(f, i):
    """Straight across the ship: how much water was that really?"""
    t = f.t
    f.view(0, 1.0, 35.5 + 1.2 * cl(f.since(6) / 4))
    up = .25 * math.sin(t * 1.1)
    f.sky([(-20, '#8fa9a0'), (0, '#c9d7cd'), (14, '#f2f4e8'), (34, '#cbd8d0')])
    with f.world() as p:
        p.lamp(0, 16, 24, '#fffdf0', .9)
    mist(f, '#f1f4ec', .6, .1, .6, seed=3)
    shell = curve([(-12.9, 9.8), (-12.9, 3), (-11.8, -4), (-8.4, -9.2), (-3, -11), (0, -11.8), (3, -11), (8.4, -9.2), (11.8, -4), (12.9, 3), (12.9, 9.8)], 8, False)
    with f.world() as p, p.at(0, up):
        p.poly([(-.7, 6), (.7, 6), (.5, 40), (-.5, 40)], '#8a6238', edge=INK, ew=.16)
        for s in (-1, 1):
            for n in range(3):
                p.line([(s * (12.7 - n * .5), 9.8), (s * .5, 38)], INK, .12)
        p.poly(shell, p.shade(-12, 0, 12, 0, [(0, '#5a6b64'), (1, '#26312f')]), edge=INK, ew=.5)
        for k in range(17):
            y = 8.6 - k * 1.2
            p.line([(-13, y), (0, y - 1.0), (13, y)], '#141d1b', .07, .8)
    with f.world() as p:
        ocean(p, 0, -20, 20, t, p.shade(0, 0, 0, -20, [(0, '#93aca3'), (1, '#5d7b75')]), .96, .3, .5)
    fill = f.k(6, .75, 1.3)
    with beam(f, disc(0, -1.4, 14.0), glow=.12, warm='#ffe2a8'):
        with f.world() as p:
            p.box(-30, -30, 30, 0, p.shade(0, 0, 0, -18, [(0, '#8dbab0'), (1, '#4c7f7b')]))
            p.box(-30, 0, 30, 20, '#e6ebdf')
            with p.at(0, up):
                p.poly(shell, INK)
                room = [(x * .925, y * .925 + (.35 if y < 0 else 0)) for x, y in shell if y < 6.4]
                room = [(-11.9, 5.6)] + room + [(11.9, 5.6)]
                p.poly(room, p.shade(0, 6, 0, -10, [(0, '#a8632c'), (1, '#5a301a')]))
                with p.clip(room):
                    for row in range(9):
                        for n in range(14):
                            x, y = -13 + n * 2.06 + (row % 2) * 1.03, -9.3 + row * 1.8
                            if y < 4.6:
                                head(p, x, y, .99, n * 3 + row * 7)
                    deep = -10.4 + 3.5 * fill
                    q = [(x, deep + .12 * math.sin(x * 1.6 + t * 2.4)) for x in np.linspace(-12.5, 12.5, 40)]
                    p.poly(q + [(13, -13), (-13, -13)], '#4f9a92', .62)
                    p.line(q, '#e6fff4', .14)
                p.line(room + room[:1], CHALK, .13)
                p.box(-12.9, 5.6, 12.9, 6.5, INK)
                p.line([(-12.5, 6.3), (12.5, 6.3)], '#d9b27a', .26)
                p.poly([(-.6, -10.4), (.6, -10.4), (.6, 5.6), (-.6, 5.6)], '#b98a58', edge=INK, ew=.16)
                p.box(9.4, -10.4, 10.1, 5.4, '#fff6de', edge=INK, ew=.12)                # a rule, one mark a foot
                for n in range(17):
                    y = -10.4 + n * .96
                    p.line([(9.4, y), (9.4 + (.6 if n % 5 == 0 else .35), y)], INK, .1)
    mist(f, '#eef2ea', .4, .74, 1., seed=6)
    paper(f)
    half = .72 * (f.q[6][1] - f.q[6][0])
    if f.since(6) > half - .12:
        words(f, 6, 'NOT ALARMING', 290, 150, delay=half)
    else:
        words(f, 6, '3 1/2 FEET', 290, 180, delay=.85)


def scene_pump(f, i):
    """Very near: the wet deck and the pump in pieces."""
    t = f.t
    f.view(.1, .1, 158 + 7 * cl(f.since(7) / 2.6))
    with f.world() as p:
        p.box(-5, -7, 5, 7, p.shade(-4, 6, 4, -6, [(0, '#dccda6'), (1, '#a3916a')]))
        r = np.random.default_rng(4)
        for x in np.arange(-4.6, 5, .92):
            p.line([(x, -7), (x, 7)], '#4f4229', .075)
            p.line([(x + .06, -7), (x + .06, 7)], '#f3e8c8', .025, .7)
            for y in r.uniform(-7, 7, 9):
                p.line([(x + .2 + .5 * r.random(), y), (x + .2 + .5 * r.random(), y + 1.2)], '#7d6c48', .02, .7)
            for y in np.arange(-6, 7, 3):
                p.disc(x + .46, y + (x % 2), .055, '#6b5a3a')
    with beam(f, disc(-1.15, 1.45, 1.95), glow=.14, warm='#ffe2a8'):
        with f.world() as p:
            p.box(-5, -5, 5, 7, '#4a2814')
            for n in range(6):
                for m in range(6):
                    head(p, -4.4 + n * 1.3 + (m % 2) * .65, -1.6 + m * 1.12, .62, n * 3 + m * 5)
            p.box(-5, -5, 5, 7, '#241208', .42)
            for y in (.35, 2.7):
                p.box(-5, y - .2, 5, y + .2, '#a8693a', edge=INK, ew=.07)
            p.lamp(-1.15, 1.45, 2.6, (1, .85, .5), .4)
    with f.world() as p:
        p.c.save()
        def shadow(pts):
            p.poly([(x + .13, y - .15) for x, y in pts], '#3a2c18', .34)
        ring = disc(-1.15, 1.45, .98, 40)                                      # the open pump, straight down
        shadow(ring)
        p.disc(-1.15, 1.45, 1.0, p.shade(-2, 2.4, 0, .5, [(0, '#e9b765'), (1, '#8a4f22')]), edge=INK, ew=.09)
        p.disc(-1.15, 1.45, .86, None, edge=IRON2, ew=.12)
        for k in range(8):
            a = k * math.pi / 4 + .2
            p.disc(-1.15 + .86 * math.cos(a), 1.45 + .86 * math.sin(a), .08, '#c3cccb', edge=INK, ew=.025)
        p.disc(-1.15, 1.45, .62, '#0f0a07', edge=INK, ew=.08)
        p.line([(-1.6 + .45 * math.cos(v), 1.45 + .55 * math.sin(v)) for v in np.linspace(2.2, 4.0, 8)], '#7a5a34', .05)
        # plunger with its leather cup
        with p.at(1.15, 1.2, -62):
            q = [(-2.4, -.12), (1.5, -.12), (1.5, .12), (-2.4, .12)]
            shadow(q)
            p.poly(q, p.shade(0, .12, 0, -.12, [(0, '#dfe6e4'), (1, '#6f7c7c')]), edge=INK, ew=.06)
            q = curve([(1.3, -.52), (2.1, -.62), (2.2, 0), (2.1, .62), (1.3, .52)], 7)
            shaded(p, q, (0, .6, 0, -.6), '#cf7a48', '#7a3520', ew=.09)
            for u in (1.5, 1.75, 2.0):
                p.line([(u, -.52), (u, .52)], '#5a2414', .035)
            p.disc(-2.4, 0, .24, IRON, edge=INK, ew=.07)
            p.disc(-2.4, 0, .1, '#26312f')
        # handle
        q = ribbon(curve([(-2.9, -2.2), (-1.0, -1.72), (1.0, -2.0), (2.9, -1.6)], 8, False), [.26, .34, .3, .44])
        shadow(q)
        p.poly(q, p.shade(0, -1.5, 0, -2.3, [(0, '#e9b765'), (1, '#8a4f22')]))
        ink(p, q, .08)
        p.box(-1.3, -2.06, -.8, -1.5, IRON2, edge=INK, ew=.05)
        # valve, bolts, spanner
        shadow(disc(-2.55, -.75, .5))
        p.disc(-2.55, -.75, .5, '#d9a441', edge=INK, ew=.08)
        p.poly([(-2.95, -.68), (-2.15, -.68), (-2.15, -.4), (-2.95, -.4)], '#a87424', edge=INK, ew=.05)
        for x, y in ((.1, -.55), (.62, -.92), (-.5, -.86), (2.55, -.6), (-2.6, 3.1)):
            p.disc(x + .06, y - .07, .15, '#3a2c18', .4)
            p.poly([(x + .15 * math.cos(a), y + .15 * math.sin(a)) for a in np.arange(.3, 6.4, math.pi / 3)], IRON, edge=INK, ew=.05)
            p.disc(x, y, .06, '#dfe6e4')
        with p.at(1.6, -3.1, 14):
            q = curve([(-1.5, -.14), (1.0, -.14), (1.35, -.4), (1.75, -.32), (1.5, -.08), (1.5, .08), (1.75, .32), (1.35, .4), (1.0, .14), (-1.5, .14)], 3)
            shadow(q)
            shaded(p, q, (0, .3, 0, -.3), '#aebaba', '#4c585a', ew=.07)
        rope(p, [(3.6, 4.6), (2.3, 4.0), (2.7, 3.2), (1.4, 3.5), (1.0, 4.4), (2.2, 5.2), (3.6, 5.6)], .15, '#d8bf86')      # the sounding rod on its line
        with p.at(-1.6, 3.95, 12):
            q = [(-1.7, -.08), (2.6, -.08), (2.6, .08), (-1.7, .08)]
            shadow(q)
            p.poly(q, '#c3cccb', edge=INK, ew=.05)
            for u in np.arange(-1.5, 2.5, .33):
                p.line([(u, -.08), (u, .03)], INK, .025)
        for k in range(9):                                                      # drops
            x, y = r.uniform(-3, 3), r.uniform(-4, 4)
            p.disc(x, y, .06 + .05 * r.random(), '#e8f4ee', .8)
        p.c.restore()
    with f.world() as p:
        u = (t * .8) % 3.4 - 1                                                  # a film of water runs across the deck
        q = [(x, 6 - u * 5 + .5 * math.sin(x * 1.3 + t)) for x in np.linspace(-5, 5, 30)]
        p.poly(q + [(x, y + 1.6) for x, y in q[::-1]], '#d9ece4', .16)
        p.line(q, '#ffffff', .05, .4)
    paper(f)
    words(f, 7, 'IN PIECES', 290, 180, delay=1.0)


def scene_coal(f, i):
    """The foot of the pump, in the bottom of the ship."""
    t = f.t
    green = f.k(8, 2.1, .5)
    f.view(0, 0, 104 + 5 * cl(f.since(8) / 3))
    f.art(planks(), scale=.9)
    with beam(f, disc(0, .8, 4.75), glow=.12, warm='#ffe2a8'):
        with f.world() as p:
            wall(p, -7, 7, -6, 7, '#a8632c', '#4a2814')
            for n in range(7):
                for s in (-1, 1):
                    head(p, s * (2.55 + (n % 2) * .3), 5.6 - n * 1.32, .72, n * 5 + s)
                    head(p, s * (4.15 + (n % 2) * .3), 5.2 - n * 1.32, .72, n * 3 + s + 4)
            if green:
                p.lamp(0, 1, 4.4, CLUE, .5 * green)
            wet = [(x, -.9 + .08 * math.sin(x * 2 + t * 2.4)) for x in np.linspace(-7, 7, 50)]
            p.poly(wet + [(7, -7), (-7, -7)], '#4f9a92', .66)
            p.line(wet, '#e6fff4', .06)
            p.box(-7, -7, 7, -3.5, '#3a2010', edge=INK, ew=.12)
            r = np.random.default_rng(7)
            for x, s, v in r.uniform(0, 1, (90, 3)):                                # coal on the floor, heaped towards the pipe
                x = -5 + 10 * x
                h = 1.25 * math.exp(-(x / 1.5) ** 2)
                y, q = -3.5 + h * v, .10 + .24 * s
                p.poly([(x + q * math.cos(a) * (1 + .3 * math.sin(5 * a + x)), y + q * math.sin(a)) for a in np.arange(.2, 6.2, 1.05)], ('#1b1a1c', '#2b2a2e', '#111012')[int(s * 3)], edge='#4a4a52', ew=.03)
            tone = lambda c: mix_hex(c, '#%02x%02x%02x' % tuple(int(v * 255) for v in CLUE), green * .85)
            for s in (-1, 1):                                                     # walls of the pipe, sawn
                p.box(s * .95 - .2, -2.7, s * .95 + .2, 7, p.shade(s * .95 - .2, 0, s * .95 + .2, 0, [(0, tone('#e9b765')), (1, tone('#a8672e'))]), edge=INK, ew=.1)
            p.box(-.75, -2.7, .75, 7, p.shade(0, 5, 0, -2.7, [(0, '#6f8f88'), (.45, '#38504c'), (.7, '#17191a'), (1, '#0d0c0d')]))
            for n in range(6):                                                    # strainer
                p.disc(-.62 + n * .25, -2.66, .07, '#000000', edge=tone('#e9b765'), ew=.03)
            for x, y, v in r.uniform(0, 1, (120, 3)):                               # dust in the water of the pipe
                yy = -2.6 + 5.2 * ((y + t * .05 * (.4 + v)) % 1) ** 1.6
                p.disc(-.7 + 1.4 * x, yy, .03 + .06 * v, '#0b0a0b', .9)
            stuck = .10 * math.sin(t * 9) * (math.sin(t * 2.1) > 0)
            y = 1.9 + stuck
            p.box(-.09, y, .09, 7, '#c3cccb', edge=INK, ew=.05)
            p.box(-.72, y - .5, .72, y, '#b8623a', edge=INK, ew=.08)
            p.poly([(-.72, y), (.72, y), (.5, y + .3), (-.5, y + .3)], IRON, edge=INK, ew=.07)
        f.puffs(0, -2.6, 16, 1.6, 5.4, .5, '#161416', .42, .25, seed=4)
    paper(f)
    words(f, 8, 'COAL DUST', 290, 180, delay=.75)


def captain(p, x, y, h=5.7, lean=0., arm=None, face=1):
    """Seen from behind, a long coat and a cap."""
    with p.at(x, y, lean, h / 5.7, sx=h / 5.7 * face):
        for s in (-1, 1):
            p.box(s * .42 - .25, 0, s * .42 + .25, 1.6, '#2b3a3e', edge=INK, ew=.08)
            p.box(s * .42 - .3, -.02, s * .42 + .34, .3, '#1b1513', edge=INK, ew=.06, r=.1)
        q = curve([(-.5, 4.75), (-.98, 4.4), (-1.05, 2.9), (-1.0, 1.1), (1.0, 1.1), (1.05, 2.9), (.98, 4.4), (.5, 4.75)], 7)
        shaded(p, q, (-1, 4.7, 1, 1), '#5a7a80', '#2f474d', ew=.12)
        p.line([(0, 3.0), (0, 1.15)], '#1f3136', .06)
        for s, way in ((-1, [(-.8, 4.2), (-1.15, 3.2), (-1.0, 2.2)]), (1, arm or [(.8, 4.2), (1.15, 3.2), (1.0, 2.2)])):
            limb(p, way, [.56, .5, .4], '#5a7a80', '#2f474d', .09)
            p.disc(*way[-1], .19, '#e0a878', edge=INK, ew=.05)
        p.box(-.22, 4.6, .22, 5.0, '#c98f62', edge=INK, ew=.06)
        p.disc(0, 5.25, .42, '#5a3f2a', edge=INK, ew=.09, squash=1.1)
        p.poly(curve([(-.5, 5.35), (-.44, 5.75), (0, 5.88), (.44, 5.75), (.5, 5.35), (0, 5.28)], 6), '#26363b', edge=INK, ew=.09)


def scene_packed(f, i):
    """On deck above a full hold: a lantern shows wood, nothing else."""
    t = f.t
    f.view(0, 2.0, 62 + 3 * cl(f.since(9) / 3))
    f.sky([(-14, '#7f988f'), (4, '#c9d7cd'), (18, '#eef1e4')])
    with f.world() as p:
        p.lamp(-3, 9, 14, '#fffdf0', .8)
        p.box(-10, 2, 10, 2.9, '#9fb1a7')
    mist(f, '#f1f4ec', .7, .0, .6, seed=3)
    f.art(planks(), 0, -10.5)
    with f.world() as p:
        p.box(-10, 1.9, 10, 2.5, '#d9b27a', edge=INK, ew=.14)
        for x in np.arange(-10, 10, 1.2):
            p.line([(x, 1.9), (x, 2.5)], '#7c5a30', .06)
        p.box(-3.4, 2.5, -2.9, 3.3, '#a9824f', edge=INK, ew=.12)
        p.box(3.0, 2.5, 3.5, 3.3, '#a9824f', edge=INK, ew=.12)
        for k in range(3):                                                      # the cover, thrown aside
            p.box(4.2 + k * .1, 2.5 + k * .32, 8 + k * .1, 2.8 + k * .32, '#8a9a90', edge=INK, ew=.1)
        captain(p, -4.3, 2.5, 5.9, -6, arm=[(.8, 4.2), (1.9, 3.6), (3.0, 3.5)])
    sway = .25 * math.sin(t * 1.7)
    lx, ly = -.85 + sway, 3.6 - 1.2 * f.k(9, .3, 1.1)
    with beam(f, disc(lx * .6, ly - 2.6, 3.7), glow=.22, warm='#ffdf9a'):
        with f.world() as p:
            p.box(-9, -9, 9, 2.5, '#4a2814')
            for x in np.arange(-8, 8, 2.2):
                p.box(x, -9, x + .5, 2.5, '#6b3a1e', edge='#2a160c', ew=.06)
            for row in range(7):
                for n in range(9):
                    head(p, -8 + n * 2.06 + (row % 2) * 1.03, .7 - row * 1.8, .99, n * 3 + row * 5)
            p.lamp(lx, ly - 1, 4.4, (1, .84, .46), .6)
            for x0, x1 in ((-10, -3.0), (3.1, 10)):
                p.box(x0, 1.9, x1, 2.5, INK)
                p.line([(x0, 2.4), (x1, 2.4)], CHALK, .05)
            p.box(-3.4, 2.5, -2.9, 3.3, INK)
            p.box(3.0, 2.5, 3.5, 3.3, INK)
    with f.world() as p:
        p.line([(-1.25, 6.0), (lx, ly + 1.0)], INK, .1)
        with p.at(lx, ly, 5 * math.sin(t * 1.7)):
            p.box(-.34, -.1, .34, .75, '#fff0b8', edge=INK, ew=.09, r=.08)
            p.poly(curve([(0, .02), (.15, .28), (0, .62), (-.15, .28)], 5), '#ff9a2e')
            p.poly([(-.42, .75), (.42, .75), (.16, 1.05), (-.16, 1.05)], '#d9a441', edge=INK, ew=.07)
            p.box(-.42, -.25, .42, -.08, '#d9a441', edge=INK, ew=.07)
            p.lamp(0, .3, 2.2, (1, .86, .5), .8)
    mist(f, '#eef2ea', .35, .8, 1., seed=6)
    paper(f)
    words(f, 9, 'HOW MUCH WATER?', 280, 140, delay=1.0)


def scene_island(f, i):
    """Through the captain's glass, after the storm."""
    t = f.t
    clear = f.k(10, .55 * (f.q[10][1] - f.q[10][0]) - .5, .9)
    f.view(0, 0, 54)
    f.sky([(-18, '#4c5a58'), (-3, '#6c7a75'), (8, '#8a958c'), (18, '#565f5e')])
    f.cloud([(-8, 12, 6), (-1, 14, 7), (7, 12, 6.5), (3, 9, 5), (-6, 8, 4.5), (10, 6, 5)], '#a9b3aa', '#5b6664', .8)
    with f.world() as p:
        for n in range(5):
            ocean(p, -3 - n * 2.6, -14, 14, t * (1.3 + .2 * n), ('#7d938c', '#6a817a', '#59706a', '#485f5a', '#3b514d')[n], 1., .55 + .16 * n, .6 - .06 * n, seed=n * 1.7)
        r = np.random.default_rng(3)
        for a, b, c in r.random((90, 3)):                                          # rain
            u = (b + t * (1.2 + c)) % 1
            x, y = -12 + 26 * a - 5 * u, 19 - 38 * u
            p.line([(x, y), (x + .28, y + 1.3)], '#dfe8e2', .05, .6 * (1 - .75 * clear))
    rr = mix(4.4, 8.3, f.k(10, .1, 1.4))
    bob = .35 * math.sin(t * 1.3)
    with beam(f, disc(0, .9, rr), glow=.05, warm='#fff6dc'):
        with f.world() as p:
            p.box(-11, -11, 11, 13, p.shade(0, 10, 0, -2, [(0, '#8fb3bd'), (.5, '#cfe0d8'), (1, '#fff3d4')]))
            p.lamp(4, 2, 9, '#fff6dc', .9)
            with p.at(0, bob):
                far = curve([(-9, -1.6), (-7.4, .4), (-5, 1.5), (-3.2, 1.3), (-1.2, 3.0), (.4, 3.9), (1.8, 3.1), (3.4, 2.3), (5.4, 1.6), (7.0, -.2), (9.4, -1.6)], 8)
                shaded(p, far, (-4, 4, 5, -2), '#8fae8c', '#5c7f78', ew=.16)
                p.poly(curve([(-1.2, 3.0), (.4, 3.9), (1.8, 3.1), (1.2, 1.0), (.2, -.2), (-.6, 1.2)], 7), '#a8c09a', .8)
                cliff = [(-8.6, -1.6), (-7.6, -.4), (-6.0, -.2), (-4.0, -.55), (-2, -.2), (.6, -.5), (3, -.1), (5.6, -.4), (7.6, -.5), (8.8, -1.6)]
                shaded(p, cliff, (0, 0, 0, -1.6), '#c9a878', '#7c6650', ew=.12)
                for x in np.arange(-7.8, 8, .8):
                    p.line([(x, -.6), (x + .2, -1.5)], '#6b5644', .06)
                for n, x in enumerate((-3.0, -2.2, -1.5, 2.6, 3.3)):                        # white houses
                    y = (.35, .6, .3, .4, .2)[n]
                    p.box(x, y, x + .5, y + .4, '#fffaf0', edge=INK, ew=.05)
                    p.poly([(x - .08, y + .4), (x + .58, y + .4), (x + .25, y + .66)], '#c8553f', edge=INK, ew=.04)
            for n in range(3):
                ocean(p, -1.6 - n * 2.2 + bob, -11, 11, t * 1.2, ('#7fb0a8', '#5f958f', '#477b77')[n], 1., .2 + .16 * n, .9 - .15 * n, seed=n * 2.)
        with f.world() as p:
            for w in (.5, .35, .2):
                p.disc(0, .9, rr, None, edge='#12201d', ew=w * 2, a=.22)
    with f.world() as p:
        p.disc(0, .9, rr + .32, None, edge=INK, ew=.9)
        p.disc(0, .9, rr + .36, None, edge='#d9a441', ew=.5)
        p.disc(0, .9, rr + .5, None, edge='#fff0c0', ew=.08)
    paper(f)
    words(f, 10, '6 MILES', 300, 190, delay=.55 * (f.q[10][1] - f.q[10][0]))


def scene_leave(f, i):
    """They leave her side. Only outlines."""
    t = f.t
    k = cl(f.since(11) / 4.6)
    f.view(mix(-1, 3, k), 8.6, mix(25.5, 23.5, k))
    f.sky([(-30, '#9fb4aa'), (0, '#cdd9cf'), (16, '#f2f4e8'), (50, '#cbd8d0')])
    with f.world() as p:
        p.lamp(12, 16, 26, '#fffdf0', .9)
        ocean(p, 2.2, -40, 40, t * .5, '#b9c9c0', .8, .3, .3, seed=1, edge=False)
    mist(f, '#f1f4ec', .6, .1, .7, seed=3)
    up = .4 * math.sin(t * 1.1)
    f.art(skin(), 4, 1 + up, .8 * math.sin(t * .9), pivot=(0, 0))
    green = f.k(11, .3, .5)
    dx = 4 - 14.5
    if green:
        clue(f, dx, deck(-14.5) + 3.4, 6, green)
    with beam(f, disc(dx, deck(-14.5) + 1.8 + up, 7.4), glow=.16, warm='#ffe2a8'):
        f.art(hold(), 4, 1 + up, .8 * math.sin(t * .9), pivot=(0, 0))
        with f.world() as p:
            p.box(dx - 9, deck(-14.5) + 1.3 + up, dx + 9, 30, '#eaf0e4')
            p.line([(dx - 9, rail(-23.5) + 1 + up), (dx + 9, rail(-5.5) + 1 + up)], '#a9824f', .4, .6)
            p.box(-4.9, deck(-8) + 1 + up, -3.2, 40, '#8a6238', edge=INK, ew=.16)
            pump(p, dx, deck(-14.5) + 1.3 + up, 1.35, green)
    with f.world() as p:
        ocean(p, -.6, -40, 40, t, p.shade(0, 0, 0, -26, [(0, '#93aca3'), (.5, SEA), (1, '#5d7b75')]), 1., .5, .33)
        x, y = mix(5, 12, k), -4.2 + .3 * math.sin(t * 1.7)
        with p.at(x, y, 2.2 * math.sin(t * 1.4)):
            for n, (u, h, c) in enumerate(((-6.0, 3.0, 0), (-4.4, 3.4, 1), (-2.7, 3.0, 2), (-1.1, 3.5, 0), (.7, 3.1, 1), (2.4, 3.4, 0), (4.2, 3.0, 2))):       # shapes under coats and hats
                tone = ('#5b7370', '#6c8380', '#4f6663')[c]
                p.poly(curve([(u - .95, 0), (u - .85, h * .62), (u - .3, h * .78), (u + .3, h * .78), (u + .85, h * .62), (u + .95, 0)], 6), tone, edge=INK, ew=.14)
                p.disc(u, h * .92, .44, tone, edge=INK, ew=.13)
                p.poly(curve([(u - .72, h * .98), (u - .3, h * 1.12), (u + .3, h * 1.12), (u + .72, h * .98), (u, h * .95)], 5), '#3b4f4d', edge=INK, ew=.1)
            hull = curve([(-8.6, 1.7), (-4, 1.1), (3, 1.1), (8.8, 2.1), (7.2, -.9), (3, -1.5), (-5, -1.5), (-8.0, -.7)], 8)
            shaded(p, hull, (0, 2, 0, -1.5), '#e8dfc6', '#8f9380', ew=.24)
            for v in (.5, -.1, -.7):
                p.line(curve([(-8.2, v + .5), (-3, v), (4, v), (8.2, v + .7)], 6, False), '#5f6b62', .09)
            p.line(curve([(-8.6, 1.7), (-4, 1.1), (3, 1.1), (8.8, 2.1)], 8, False), INK, .5)
            p.line(curve([(-8.6, 1.7), (-4, 1.1), (3, 1.1), (8.8, 2.1)], 8, False), '#a9824f', .28)
            for u, s in ((-3.4, -1), (1.6, 1)):
                a = .5 * math.sin(t * 2.4)
                p.line([(u, 1.4), (u + 4.4 * s * .8, -2.4 + a)], INK, .32)
                p.line([(u, 1.4), (u + 4.4 * s * .8, -2.4 + a)], '#c98a45', .18)
        ocean(p, -5.4, -40, 40, t * 1.2, '#6d8a83', .92, .5, .3, seed=3)
        ocean(p, -9.6, -40, 40, t * 1.2, '#5d7b75', .8, .6, .26, seed=5)
    mist(f, '#eef2ea', .75, .0, .3, seed=5)
    mist(f, '#eef2ea', .5, .55, .95, seed=6, drift=24)
    paper(f)
    words(f, 11, 'A THEORY', 300, 170, delay=.15)


def scene_slate(f, i):
    """The last thing they wrote."""
    t = f.t
    f.view(0, 0, 96)
    with f.world() as p:
        p.box(-7, -11, 7, 11, p.shade(-6, 8, 6, -8, [(0, '#a8764a'), (1, '#5a3820')]))
        for x in np.arange(-7, 7, 1.7):
            p.line([(x, -11), (x, 11)], '#3a2212', .08)
        with p.at(0, .9, -3 + 1.4 * math.sin(t * 1.2)):
            p.poly([(-4.7, -5.6), (4.9, -5.6), (4.9, 4.9), (-4.7, 4.9)], '#1b0f08', .35)
            shaded(p, [(-4.8, -5.4), (4.8, -5.4), (4.8, 5.2), (-4.8, 5.2)], (-4, 5, 4, -5), '#d9a35c', '#8a5228', ew=.2)
            shaded(p, [(-4.1, -4.7), (4.1, -4.7), (4.1, 4.5), (-4.1, 4.5)], (-4, 4, 4, -4), '#4a5a5c', '#2b383b', ew=.16)
            for y in np.arange(-3.6, 3.4, 1.15):
                p.line([(-3.9, y), (3.9, y)], '#7f9293', .035, .7)
            for text, y, size in (('NOV 25', 3.35, 1.02), ('8 A.M.', 1.95, .8), ('6 MILES SSW', .7, .8)):
                p.c.save()
                p.c.translate(-3.5, y)
                p.c.scale(1, -1)
                p.c.select_font_face('Patrick Hand')
                p.c.set_font_size(size * 1.25)
                p.c.set_source_rgba(.95, .94, .88, .92)
                p.c.move_to(0, size * .36)
                p.c.show_text(text)
                p.c.restore()
            for a, b, c in np.random.default_rng(3).random((14, 3)):                       # wiped chalk
                p.disc(-3.6 + 7.2 * a, -4.2 + 8 * b, .4 + .5 * c, '#dfe6e0', .05, squash=.4)
            p.line(curve([(4.2, 5.0), (5.4, 3.4), (4.9, .8), (5.6, -1.4)], 8, False), INK, .14)
            p.line(curve([(4.2, 5.0), (5.4, 3.4), (4.9, .8), (5.6, -1.4)], 8, False), '#d8bf86', .08)
            p.line([(5.6, -1.4), (5.2, -3.0)], INK, .3)
            p.line([(5.6, -1.4), (5.2, -3.0)], '#f1efe6', .19)
    with beam(f, disc(mix(-.6, .5, f.k(12, 0, 1.6)), -1.7, 2.75), glow=.55, warm='#fff0c0', rim=True):
        with f.world() as p:
            p.lamp(.2, -1.7, 3.6, '#fff0c0', .28)
    paper(f)
    words(f, 12, 'THE LAST ENTRY', 280, 150, delay=.05)


def scene_chart(f, i):
    """The way she went alone."""
    t = f.t
    k = f.k(13, .3, 2.0)
    f.view(mix(-3, 1.6, k), .5, 74)
    with f.world() as p:
        p.box(-12, -14, 12, 14, p.shade(-8, 12, 8, -12, [(0, '#f1e8cc'), (1, '#cbb98c')]))
        for x in np.arange(-12, 12.1, 2):
            p.line([(x, -14), (x, 14)], '#8a8a6c', .03, .7)
        for y in np.arange(-14, 14.1, 2):
            p.line([(-12, y), (12, y)], '#8a8a6c', .03, .7)
        for n in range(3):
            p.disc(3.2, -5.6, 2.1 - .5 * n, None, edge='#8a6a3a', ew=.05)
        for n in range(16):
            a = n * math.pi / 8
            p.line([(3.2, -5.6), (3.2 + 2.1 * math.cos(a), -5.6 + 2.1 * math.sin(a))], '#8a6a3a', .04)
        p.poly([(3.2, -3.3), (3.55, -5.6), (2.85, -5.6)], RUST, edge=INK, ew=.05)
        coast = curve([(7.4, 14), (7.0, 9), (7.5, 5.4), (6.6, 3.2), (7.3, .6), (6.9, -1.4), (8.2, -2.4), (9.6, -2.0), (12, -3), (13, 14)], 8)       # Portugal, far to the east
        shaded(p, coast, (6, 5, 12, 5), '#c9b06e', '#a88a4a', ew=.12)
        for x, y, r in ((-7.2, 2.6, .5), (-6.0, 3.1, .34), (-8.4, 3.4, .3), (-5.3, 1.5, .62), (-4.9, .1, .42)):
            q = curve([(x + r * (1 + .25 * math.sin(3 * a + x)) * math.cos(a), y + r * .6 * math.sin(a)) for a in np.linspace(0, 5.6, 9)], 5)
            shaded(p, q, (x - 1, y + 1, x + 1, y - 1), '#c9b06e', '#a88a4a', ew=.08)
        for q in ([(-12, -10), (-9, -10.6), (-7, -9.8), (-5, -10.4)],):
            p.line(curve(q, 6, False), '#8a8a6c', .05)
    a, b = (-4.4, .5), (2.7, 2.3)
    way = curve([a, (-2.6, 1.6), (-.6, 1.2), (1.0, 2.3), b], 14, False)
    n = max(2, int(len(way) * k))
    x, y = way[n - 1]
    with beam(f, disc(x, y + 1.2, 4.6), glow=.3, warm='#fff0c0'):
        with f.world() as p:
            p.box(-12, -14, 12, 14, '#8fc0b8', .42)
            p.lamp(x, y, 4, '#fff6dc', .4)
            for m in range(7):
                p.line([(v, y - 3 + m + .12 * math.sin(v * 3 + t * 2 + m)) for v in np.linspace(x - 4, x + 4, 30)], '#f3fff8', .04, .7)
    with f.world() as p:
        p.line(way[:n], INK, .2)
        p.line(way[:n], '#e2724a', .11, dash=[.26, .2])
        p.disc(*a, .17, RUST, edge=INK, ew=.06)
        with p.at(x, y + .15, 3 * math.sin(t * 2), .052):                                      # a small copy of her
            p.poly([(q[0], q[1]) for q in OUTLINE if q[1] > -1], HULL, edge=INK, ew=2)
            for m in (26, -8):
                p.line([(m, 8), (m, 74)], INK, 2.4)
            canvas(p, t)
    paper(f)


def draw(f):
    i = f.i
    if i == 0:
        f.view(3, 26.4, 10.1 + .2 * cl(f.since(0) / 3))
        sail_by(f, r=22)
        paper(f)
        words(f, 0, 'NOBODY ABOARD', 262, 140, delay=-.4)
    elif i == 1:
        scene_stern(f, i)
        paper(f)
        words(f, 1, '1872', 262, 210, delay=0)
    elif i == 13:
        half = .60 * (f.q[13][1] - f.q[13][0])
        if f.since(13) < half:
            scene_chart(f, i)
        else:
            f.view(3, 26.4, 10.1)
            sail_by(f, r=22, green=1 - ss((f.t - f.scene.total + .5) / .4) * .4)
            paper(f)
            words(f, 13, 'STILL SAILING', 262, 140, delay=half)
    else:
        {2: scene_stores, 3: scene_hatch, 4: scene_barrels, 5: scene_cabin, 6: scene_depth, 7: scene_pump, 8: scene_coal, 9: scene_packed, 10: scene_island,
         11: scene_leave, 12: scene_slate}[i](f, i)


def cover(f):
    f.view(0, 25.5, 12.4, 1010)
    sail_by(f, r=22, green=.45, thick=.6)
    paper(f)
    f.s.text('NOBODY ABOARD', 540, 300, 150, INK, outline=.08, fit=960)


def sound(m):
    m.score('tide', energy=.4, quiet=[(m.at(7) - .55, m.at(8))])
    m.fx(m.rush(m.seconds, 180, 900), 0, .30)                                   # the sea, all the way through
    m.fx(m.horn(2.4, 92), .15, .30, .4)
    m.fx(m.clank(260), .05, .5, -.3)                                             # the loose pump handle: the clue, before anybody explains it
    m.fx(m.clank(235), .85, .3, -.3)
    for k in range(int(m.seconds / 3.1)):                                         # her timbers
        m.fx(m.groan(1.5, 78 + 9 * (k % 3), 62), .9 + 3.1 * k, .16, (k % 3 - 1) * .5)
    m.fx(m.bell(2.0, 620), m.at(1) + .1, .35)
    m.fx(m.whoosh(.7, 200, 1600), m.at(2) - .1, .35)
    m.fx(m.knock(140), m.at(2) + .5, .4)
    m.fx(m.whoosh(.6, 200, 1600), m.at(2) + .44 * (m.q[2][1] - m.q[2][0]), .35)
    m.fx(m.crack(), m.at(3) + .5, .25)
    m.fx(m.whoosh(.9, 150, 1400), m.at(4) + .3, .4)
    for k in range(9):
        m.fx(m.knock(105 + 11 * (k % 4)), m.at(4) + .75 + .15 * k, .4, (k % 3 - 1) * .5)
    m.fx(m.knock(210), m.at(5) + 1.4, .5)
    m.fx(m.ping(81, 1.4), m.at(5) + 1.6, .25)
    m.fx(m.rush(2.2, 300, 1500), m.at(6) + .7, .5)
    m.fx(m.boom(2.2, 40), m.at(7) - .02, .8)
    for k, d in enumerate((.35, .95, 1.25)):
        m.fx(m.clank(260 - 30 * k), m.at(7) + d, .6, k * .4 - .4)
    for k in range(7):
        m.fx(m.knock(75 + 6 * k), m.at(8) + .3 + .28 * k, .45)
    m.fx(m.rush(2.4, 90, 420), m.at(8) + .2, .5)
    m.fx(m.bell(1.6, 988), m.at(8) + 2.1, .25)
    m.fx(m.groan(1.2, 160, 120), m.at(9) + .2, .3)
    m.fx(m.rush(2.8, 500, 3600), m.at(10) - .1, .55)
    m.fx(m.explosion(2.4), m.at(10) + .1, .18)
    m.fx(m.clank(900), m.at(10) + .75, .25)
    for k in range(4):
        m.fx(m.rush(.6, 500, 2400), m.at(11) + .6 + 1.0 * k, .35, .4)
    for k in range(5):
        m.fx(m.tick(2300), m.at(12) + .15 + .2 * k, .2)
    m.fx(m.whoosh(1.6, 150, 1500), m.at(13) + .2, .4)
    m.fx(m.horn(2.4, 92), m.at(13) + .62 * (m.q[13][1] - m.q[13][0]), .3, -.4)
