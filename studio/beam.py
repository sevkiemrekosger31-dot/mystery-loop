"""What makes a MysteryLoop picture: pale mist, a closed object, and one hard-edged pool of light that opens it.

    with beam(f, disc(x, y, r)):          # or slit(...), cone(...), any list of world points
        inside(f)                         # draw the whole inside; only the lit part stays
"""
from contextlib import contextmanager
import functools
import math

import cv2
import numpy as np

from .cut import CHALK, CLUE, H, INK, W, cloud_plate, col, ss


def disc(x, y, r, n=72, squash=1.):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * squash * math.sin(2 * math.pi * k / n)) for k in range(n)]


def slit(x0, y0, x1, y1, w):
    """A narrow band of light from one point to another, w units wide."""
    a = math.atan2(y1 - y0, x1 - x0)
    dx, dy = -math.sin(a) * w / 2, math.cos(a) * w / 2
    return [(x0 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1 - dx, y1 - dy), (x0 - dx, y0 - dy)]


def cone(x, y, turn, reach, spread, near=0.):
    """A lantern at (x, y) that shines towards `turn` degrees, `spread` degrees wide."""
    a, b = math.radians(turn - spread / 2), math.radians(turn + spread / 2)
    far = [(x + reach * math.cos(a + (b - a) * k / 24), y + reach * math.sin(a + (b - a) * k / 24)) for k in range(25)]
    return [(x + near * math.cos(b), y + near * math.sin(b)), (x + near * math.cos(a), y + near * math.sin(a))] + far


def mask(f, shape, soft=2.):
    """0..1 on the screen, 1 inside the shape."""
    pts = np.array([f.px(*p) for p in shape], np.float64)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(np.clip(pts, -9000, 9000) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m, (0, 0), soft) if soft > .3 else m


@contextmanager
def beam(f, shape, soft=1.6, warm='#ffe9b8', glow=.16, rim=True):
    """Everything drawn inside the block is seen only within the shape. Outside, the picture stays as it was."""
    f._bake()
    outside = f.img.copy()
    yield
    f._bake()
    m = mask(f, shape, soft)
    keep = cv2.merge([m] * 3)
    lit = cv2.addWeighted(f.img, 1., np.full_like(f.img, [int(c * 255) for c in col(warm)[2::-1]]), glow * .25, 0)
    halo = cv2.merge([cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8)), (0, 0), 9), (W, H))] * 3)      # the light spills a little
    outside = cv2.add(outside, cv2.multiply(halo, np.full_like(halo, [int(c * 255) for c in col(warm)[2::-1]]), scale=glow / 255))
    f.img = cv2.add(cv2.multiply(lit, keep, scale=1 / 255), cv2.multiply(outside, 255 - keep, scale=1 / 255))
    if rim:
        pts = [np.round(np.array([f.px(*p) for p in shape]) * 16).astype(np.int32)]
        cv2.polylines(f.img, pts, True, [int(c * 255) for c in INK[::-1]], 9, cv2.LINE_AA, 4)
        cv2.polylines(f.img, pts, True, [int(c * 255) for c in CHALK[::-1]], 3, cv2.LINE_AA, 4)


def mist(f, colour='#e6ebe4', a=.5, top=0., bottom=1., seed=3, drift=14., size=4):
    """A bank of fog between two heights of the screen (0 top, 1 bottom). Use three or four of them for depth."""
    f._bake()
    n = np.roll(cloud_plate(seed, size), int(f.t * drift * (1 if seed % 2 else -1)) % W, axis=1)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    band = np.clip((y - top) / .12, 0, 1) * np.clip((bottom - y) / .16, 0, 1)
    k = (np.clip(n * 1.5 - .2, 0, 1) * band * a * 255).astype(np.uint8)
    k = cv2.merge([k] * 3)
    f.img = cv2.add(cv2.multiply(f.img, 255 - k, scale=1 / 255), cv2.multiply(np.full_like(f.img, [int(c * 255) for c in col(colour)[2::-1]]), k, scale=1 / 255))


@functools.lru_cache(2)
def _grain(seed=8):
    r = np.random.default_rng(seed)
    n = cv2.GaussianBlur(r.normal(size=(H, W)).astype(np.float32), (0, 0), .9) * 1.6 + cv2.resize(r.normal(size=(H // 14, W // 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .55
    up, down = np.clip(n * 9, 0, 40).astype(np.uint8), np.clip(-n * 9, 0, 40).astype(np.uint8)
    return cv2.merge([up] * 3), cv2.merge([down] * 3)


def paper(f, k=.8):
    """Paper grain over the finished picture, before labels and captions."""
    f._bake()
    up, down = _grain()
    f.img = cv2.subtract(cv2.add(f.img, cv2.convertScaleAbs(up, alpha=k)), cv2.convertScaleAbs(down, alpha=k))


def clue(f, wx, wy, r, k):
    """The thing that does not fit turns green: a pulse of light behind it. k from 0 to 1. Draw the thing itself in CLUE."""
    if k <= 0:
        return
    x, y = f.px(wx, wy)
    beat = .75 + .25 * math.sin(f.t * 5.2)
    f.s.glow(x, y, r * f.z * (1 + .6 * (1 - ss(k))) * 2.1, CLUE, .55 * ss(k) * beat)


# --- the drawn line of this channel ----------------------------------------------
def ribbon(pts, w):
    """The outline of a band that follows the points; w is one width, a list of widths, or a function of the way along (0..1)."""
    q = np.asarray(pts, float)
    d = np.gradient(q, axis=0)
    d /= np.maximum(1e-9, np.hypot(d[:, 0], d[:, 1]))[:, None]
    u = np.linspace(0, 1, len(q))
    w = np.array([w(v) for v in u]) if callable(w) else np.interp(u, np.linspace(0, 1, len(w)), w) if hasattr(w, '__len__') else np.full(len(q), float(w))
    side = np.stack([-d[:, 1], d[:, 0]], 1) * w[:, None] / 2
    return [tuple(v) for v in q + side] + [tuple(v) for v in (q - side)[::-1]]


def ink(p, pts, w=.3, close=True, colour=INK, a=1., weight=(.7, -.7)):
    """A contour that is heavier on the side away from the light (`weight` points there) and thin towards it."""
    q = np.asarray(list(pts) + ([pts[0]] if close else []), float)
    d = np.diff(q, axis=0)
    turn = np.sign(np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1])) if close else 1.
    out = np.stack([d[:, 1], -d[:, 0]], 1) * turn / np.maximum(1e-9, np.hypot(d[:, 0], d[:, 1]))[:, None]
    k = np.clip(.62 + .55 * (out @ np.array(weight)), .28, 1.2)
    k = np.convolve(np.pad(k, 2, mode='wrap' if close else 'edge'), np.ones(5) / 5, 'valid') if len(k) > 5 else k
    c = p.c
    c.set_source_rgba(*col(colour, a))
    c.set_line_cap(1)
    for (x0, y0), (x1, y1), v in zip(q, q[1:], k):
        c.set_line_width(w * v)
        c.new_path()
        c.move_to(x0, y0)
        c.line_to(x1, y1)
        c.stroke()


def tube(pts, w):
    """The same band as a list of small convex pieces with round ends, for merged(): it never tears at a sharp bend."""
    q = np.asarray(pts, float)
    u = np.linspace(0, 1, len(q))
    w = np.array([w(v) for v in u]) if callable(w) else np.interp(u, np.linspace(0, 1, len(w)), w) if hasattr(w, '__len__') else np.full(len(q), float(w))
    out = [disc(x, y, r / 2, 20) for (x, y), r in zip(q, w)]
    for a, b, r, s in zip(q, q[1:], w, w[1:]):
        d = (b - a) / max(1e-9, np.hypot(*(b - a)))
        n = np.array([-d[1], d[0]])
        out.append([a + n * r / 2, b + n * s / 2, b - n * s / 2, a - n * r / 2])
    return out


def merged(shapes, fine=24):
    """One outline around shapes that overlap (a bent sleeve, a hand with its fingers), as a list of points."""
    q = np.concatenate([np.asarray(s, float) for s in shapes])
    x0, y0 = q.min(0) - .1
    size = np.ceil((q.max(0) - (x0, y0) + .1) * fine).astype(int) + 4
    m = np.zeros((size[1], size[0]), np.uint8)
    for s in shapes:
        cv2.fillPoly(m, [np.round((np.asarray(s, float) - (x0, y0)) * fine * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    found = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float)
    k = max(3, int(fine * .28) | 1)                      # take the pixel steps out again
    ring = np.pad(found, ((k // 2, k // 2), (0, 0)), mode='wrap')
    smooth = np.stack([np.convolve(ring[:, n], np.ones(k) / k, 'valid') for n in (0, 1)], 1)[::max(1, k // 3)]
    return [(x0 + u / fine, y0 + v / fine) for u, v in smooth]


@functools.lru_cache(8)
def _round_plate(seed, size):
    """The cloud plate with its left and right edge joined, so that drifting fog never shows a seam."""
    a = cloud_plate(seed, size)
    k = (np.sin(np.linspace(0, math.pi, W, dtype=np.float32)) ** 2)[None]
    return a * k + np.roll(a, W // 2, axis=1) * (1 - k)


def fog(f, colour='#e6ebe4', a=.5, top=0., bottom=1., seed=3, drift=14., size=4):
    """Like mist(), without the vertical edge where the drifting plate begins again."""
    f._bake()
    n = np.roll(_round_plate(seed, size), int(f.t * drift * (1 if seed % 2 else -1)) % W, axis=1)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    band = np.clip((y - top) / .12, 0, 1) * np.clip((bottom - y) / .16, 0, 1)
    k = cv2.merge([(np.clip(n * 1.5 - .2, 0, 1) * band * a * 255).astype(np.uint8)] * 3)
    f.img = cv2.add(cv2.multiply(f.img, 255 - k, scale=1 / 255), cv2.multiply(np.full_like(f.img, [int(c * 255) for c in col(colour)[2::-1]]), k, scale=1 / 255))
