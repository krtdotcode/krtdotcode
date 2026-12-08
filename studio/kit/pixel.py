"""Pixel-art primitives: the krt.code wordmark, Bayer-dithered strips, pixel icons and the QR code."""
import json
import os
from functools import lru_cache

import segno

from .svg import num

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

# 5x7 lowercase glyphs: rows 0-1 are the ascender zone, rows 2-6 the x-height.
GLYPHS = {
    "k": ["X....", "X....", "X...X", "X..X.", "XXX..", "X..X.", "X...X"],
    "r": [".....", ".....", "X.XX.", "XX..X", "X....", "X....", "X...."],
    "t": ["....", ".X..", "XXXX", ".X..", ".X..", ".X..", "..XX"],
    ".": ["..", "..", "..", "..", "..", "XX", "XX"],
    "c": [".....", ".....", ".XXX.", "X...X", "X....", "X...X", ".XXX."],
    "o": [".....", ".....", ".XXX.", "X...X", "X...X", "X...X", ".XXX."],
    "d": ["....X", "....X", ".XXXX", "X...X", "X...X", "X...X", ".XXXX"],
    "e": [".....", ".....", ".XXX.", "X...X", "XXXXX", "X....", ".XXX."],
}


def _cells_path(cells, size=.9):
    s = num(size)
    return "".join(f"M{a} {b}h{s}v{s}h-{s}z" for a, b in cells)


def wordmark_size(text, cell):
    w = sum(len(GLYPHS[c][0]) + 1 for c in text) - 1
    return (w + 1.4) * cell, 8.4 * cell


def wordmark(cv, x, y, text, cell):
    """Pixel wordmark with a one-cell extruded shadow (accent_dim) under the ink face."""
    cells, cx = [], 0
    for ch in text:
        g = GLYPHS[ch]
        cells += [(cx + i, j) for j, row in enumerate(g) for i, c in enumerate(row) if c == "X"]
        cx += len(g[0]) + 1
    shadow = _cells_path([(a + 1, b + 1) for a, b in cells])
    face = _cells_path(cells)
    w, h = wordmark_size(text, cell)
    cv.add(f'<svg x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" viewBox="-.2 -.2 {num(w / cell)} 8.4">'
           f'<path d="{shadow}" fill="{cv.col("accent_dim")}"/><path d="{face}" fill="{cv.col("ink")}"/></svg>')
    return w, h


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(cv, x, y, w, h=12, invert=False, cw=4, ch=2):
    """Ordered-dither fade (dense -> empty, or reversed), drawn as 4x2 px cells."""
    cols, rows = int(w // cw), int(h // ch)
    d = []
    for j in range(rows):
        for i in range(cols):
            t = i / (cols - 1)
            t = 1 - t if invert else t
            if (1 - t) * 16 > BAYER[j % 4][i % 4] + .5:
                d.append(f"M{i * cw} {j * ch}h{num(cw * .8)}v{num(ch * .8)}h-{num(cw * .8)}z")
    cv.add(f'<path transform="translate({num(x)} {num(y)})" d="{"".join(d)}" fill="{cv.col("accent_dim")}"/>')


@lru_cache(maxsize=None)
def _icons():
    with open(os.path.join(ASSETS, "pixel-icons.json"), encoding="utf-8") as fh:
        return json.load(fh)


def icon(cv, x, y, name, size, color="ink"):
    """Pixelized icon (pre-rasterised by tools/pixelize.py) drawn as separate pixel boxes."""
    ic = _icons()[name]
    n = ic["n"]
    cells = [(i, j) for j, row in enumerate(ic["px"]) for i, v in enumerate(row) if v == "1"]
    cv.add(f'<svg x="{num(x)}" y="{num(y)}" width="{num(size)}" height="{num(size)}" viewBox="0 0 {n} {n}" '
           f'shape-rendering="crispEdges"><path d="{_cells_path(cells, .88)}" fill="{cv.col(color)}"/></svg>')


def qr(cv, x, y, size, data, pad=4):
    """QR code on a white tile (always dark-on-white so phones can scan it in either theme)."""
    m = [list(r) for r in segno.make(data, error="m").matrix]
    n = len(m)
    runs = []
    for j, row in enumerate(m):
        i = 0
        while i < n:
            if row[i]:
                k = i
                while k < n and row[k]:
                    k += 1
                runs.append(f"M{i} {j}h{k - i}v1h-{k - i}z")
                i = k
            else:
                i += 1
    cv.rect(x, y, size, size, "#FFFFFF")
    cv.frame(x, y, size, size, "line")
    inner = size - 2 * pad
    cv.add(f'<svg x="{num(x + pad)}" y="{num(y + pad)}" width="{num(inner)}" height="{num(inner)}" viewBox="0 0 {n} {n}" '
           f'shape-rendering="crispEdges"><path d="{"".join(runs)}" fill="#0D1117"/></svg>')
