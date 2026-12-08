"""The live pixel figure in the whoami pane: a 67x51 one-pixel line drawing (assets/avatar/figure.txt).

Bitmap legend:  # ink   o eye (upper row, closes on a blink)   e eye (lower row)
                P prompt '>'   _ prompt cursor   1 2 3 the '<' '/' '>' typed on the laptop

There is no intro: the loop is already running at load and repeats seamlessly every 9 s.
  - types '<' '/' '>' on the laptop, later backspaces them one by one
  - the '>_' prompt cursor blinks at 1 Hz (divides the loop, so it stays in phase)
  - irregular blinks (single + double), a look down at the laptop and a glance up at the prompt
Under prefers-reduced-motion it renders as a complete still figure.
"""
import os

from PIL import Image, ImageDraw

from . import theme as T
from .svg import num

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
with open(os.path.join(ASSETS, "avatar", "figure.txt"), encoding="utf-8") as _fh:
    ROWS = _fh.read().splitlines()
H, W = len(ROWS), len(ROWS[0])
REGION = {"#": "base", "o": "eo", "e": "ee", "P": "gt", "_": "cur", "1": "g1", "2": "g2", "3": "g3"}
PIX = [(i, j, REGION[c]) for j, row in enumerate(ROWS) for i, c in enumerate(row) if c in REGION]
ACCENT = {"gt", "cur", "g1", "g2", "g3"}

# ---- timeline (seconds within one 9 s loop) ----
P = 9.0
ON = {"g1": [(0.40, 6.00)], "g2": [(0.75, 5.80)], "g3": [(1.05, 5.60)],    # type in, backspace out
      "cur": [(k, k + 0.55) for k in range(9)]}
BLINK = [(2.60, 2.75), (6.90, 7.00), (7.12, 7.24)]
LOOK = [(4.00, 4.70, 0, 1), (8.10, 8.55, 1, 0)]                             # (from, to, dx, dy)


def _inside(t, iv):
    return any(a <= t < b for a, b in iv)


def _pct(t):
    return f"{t / P * 100:.3f}".rstrip("0").rstrip(".") + "%"


def _kf_visible(name, iv):
    pts = {0.0: _inside(0, iv)}
    for a, b in iv:
        pts[a] = True
        pts[b] = _inside(b, iv)
    body = "".join(f"{_pct(t)}{{opacity:{1 if v else 0}}}" for t, v in sorted(pts.items()) if t < P)
    return f"@keyframes k{name}{{{body}100%{{opacity:{1 if pts[0.0] else 0}}}}}"


def _kf_eye(name, blinks):
    """Eye keyframes: looks shift both rows by a pixel; blinks hide only the upper row."""
    pts = {0.0: (1, 0, 0)}
    for a, b in blinks:
        pts[a] = (0, 0, 0)
        pts.setdefault(b, (1, 0, 0))
    for a, b, dx, dy in LOOK:
        pts[a] = (1, dx, dy)
        pts[b] = (1, 0, 0)
    body = "".join(f"{_pct(t)}{{opacity:{o};transform:translate({dx}px,{dy}px)}}" for t, (o, dx, dy) in sorted(pts.items()))
    return f"@keyframes k{name}{{{body}100%{{opacity:1;transform:translate(0px,0px)}}}}"


CSS = ("".join(f".fk .{g}{{animation:k{g} 9s steps(1) infinite}}" for g in ("cur", "eo", "ee", "g1", "g2", "g3"))
       + _kf_visible("cur", ON["cur"]) + _kf_eye("eo", BLINK) + _kf_eye("ee", [])
       + _kf_visible("g1", ON["g1"]) + _kf_visible("g2", ON["g2"]) + _kf_visible("g3", ON["g3"])
       + "@media (prefers-reduced-motion:reduce){.fk *{animation:none!important}}")


def size(cell):
    return (W + 1) * cell, (H + 1) * cell


def draw(cv, x, y, cell):
    """Animated figure at (x, y); one bitmap cell = `cell` px. Returns the CSS it needs."""
    groups = {}
    for i, j, r in PIX:
        groups.setdefault(r, []).append(f"M{i} {j}h.86v.86h-.86z")
    ink, acc = cv.col("ink"), cv.col("accent")
    body = "".join(f'<path class="{g}" d="{"".join(groups[g])}" fill="{ink}"/>' for g in ("base", "eo", "ee"))
    body += "".join(f'<path class="{g}" d="{"".join(groups[g])}" fill="{acc}"/>' for g in ("gt", "cur", "g1", "g2", "g3"))
    w, h = size(cell)
    cv.add(f'<svg class="fk" x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" viewBox="-.5 -.5 {W + 1} {H + 1}" '
           f'shape-rendering="crispEdges">{body}</svg>')
    return CSS


def avatar_png(path, theme="light", grid=92, cell=10):
    """Still image of the figure for a profile picture, in a theme's colours: 920x920, integer-scaled, circle-safe."""
    t = T.THEMES[theme]
    rgb = lambda h: tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))
    bg, ink, acc = rgb(t["canvas"]), rgb(t["ink"]), rgb(t["accent"])
    im = Image.new("RGB", (grid * cell, grid * cell), bg)
    d = ImageDraw.Draw(im)
    ox, oy = (grid - W) // 2, (grid - H) // 2 + 1
    for i, j, r in PIX:
        X, Y = (i + ox) * cell, (j + oy) * cell
        d.rectangle((X, Y, X + cell - 1, Y + cell - 1), fill=acc if r in ACCENT else ink)
    im.save(path, optimize=True)
