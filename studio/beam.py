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
