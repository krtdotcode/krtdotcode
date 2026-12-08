"""Plate 5 — 05 · stack: the AI/ML toolkit as a grid of pixelized marks."""
from content import STACK, STACK_META
from kit import pixel
from kit.svg import St

from .common import Pane

NAME = St("jb7", 14, "ink")
ROLE = St("dm", 11, "faint")


def render(cv, vp, ctx):
    pane = Pane(cv, vp, 12)
    x, w, y = pane.x, pane.w, pane.y
    cols = 2 if vp == "compact" else 4
    pt, px, pb = (14, 12, 14) if vp == "compact" else (18, 16, 16)
    cw = w / cols
    rows = [STACK[i:i + cols] for i in range(0, len(STACK), cols)]
    top = y
    heights = []
    for r, row in enumerate(rows):
        h = 0
        for c, (icon, name, role) in enumerate(row):
            cx, cy = x + c * cw + px, y + pt
            pixel.icon(cv, cx, cy, icon, 36)
            cy += 36 + 16
            cy += cv.para(cx, cy, cw - 2 * px, [(name, NAME)], 16.8) + 7
            cy += cv.para(cx, cy, cw - 2 * px, [(role.upper(), ROLE)], 15.4)
            h = max(h, cy + pb - y)
        heights.append(h)
        y += h
    # grid lines: solid outer border, dashed inner rules
    cv.frame(x, top, w, y - top, "line")
    for c in range(1, cols):
        cv.vline(x + c * cw, top + 1, y - top - 2, "line", dash=True)
    ry = top
    for h in heights[:-1]:
        ry += h
        cv.hline(x + 1, ry, w - 2, "line", dash=True)
    return pane.close(y, "05", "stack", STACK_META) + 12
