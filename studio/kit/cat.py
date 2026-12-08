"""The live pixel cat (built from Kurt's own avatar bitmap, 67x51 cells).

There is no intro: the loop is already running at load and repeats seamlessly every 9 s.
  - types '<' '/' '>' on the laptop, a toe taps on each keystroke, later backspaces them one by one
  - the '>_' prompt cursor blinks at 1 Hz (divides the loop, so it stays in phase)
  - irregular blinks (single + double), a glance at the screen and a glance up at the prompt
Under prefers-reduced-motion it renders as a complete still cat.
"""
import json
import os

from PIL import Image, ImageDraw

from .svg import num

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
with open(os.path.join(ASSETS, "avatar", "avatar-bitmap.json"), encoding="utf-8") as _fh:
    BITMAP = json.load(_fh)
H, W = len(BITMAP), len(BITMAP[0])


def region(i, j):
    if j <= 5 and 56 <= i <= 61: return "gt"                                # prompt '>'
    if 5 <= j <= 6 and 62 <= i <= 66: return "cur"                          # prompt '_'
    if 21 <= j <= 23 and (20 <= i <= 29 or 36 <= i <= 45): return "pup"     # pupils
    if 43 <= j <= 47 and 27 <= i <= 30: return "g1"                         # '<'
    if 41 <= j <= 48 and 32 <= i <= 34: return "g2"                         # '/'
    if 43 <= j <= 47 and 35 <= i <= 38: return "g3"                         # '>'
    if (i, j) in ((29, 32), (30, 33)): return "tl"                          # left toes
    if (i, j) in ((36, 32), (35, 33)): return "tr"                          # right toes
    return "base"


PIX = [(i, j, region(i, j)) for j in range(H) for i in range(W) if BITMAP[j][i]]
ACCENT = {"gt", "cur", "g1", "g2", "g3"}

# ---- timeline (seconds within one 9 s loop) ----
P = 9.0
ON = {"g1": [(0.40, 6.00)], "g2": [(0.75, 5.80)], "g3": [(1.05, 5.60)],    # type in, backspace out
      "cur": [(k, k + 0.55) for k in range(9)]}
BLINK = [(2.60, 2.75), (6.90, 7.00), (7.12, 7.24)]
GLANCE = [(4.00, 4.70, -1), (8.10, 8.55, 1)]
TAP = {"tl": [(0.40, 0.52), (1.05, 1.17)],
       "tr": [(0.75, 0.87), (5.60, 5.70), (5.80, 5.90), (6.00, 6.10)]}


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
    return f"@keyframes c{name}{{{body}100%{{opacity:{1 if pts[0.0] else 0}}}}}"


def _kf_pupils():
    pts = {0.0: (1, 0)}
    for a, b in BLINK:
        pts[a] = (0, 0)
        pts.setdefault(b, (1, 0))
    for a, b, d in GLANCE:
        pts[a] = (1, d)
        pts[b] = (1, 0)
    body = "".join(f"{_pct(t)}{{opacity:{o};transform:translateX({d}px)}}" for t, (o, d) in sorted(pts.items()))
    return f"@keyframes cpup{{{body}100%{{opacity:1;transform:translateX(0px)}}}}"


def _up(iv):
    return [(0, iv[0][0])] + [(iv[k][1], iv[k + 1][0]) for k in range(len(iv) - 1)] + [(iv[-1][1], P)]


CSS = ("".join(f".ck .{g}{{animation:c{n} 9s steps(1) infinite}}" for g, n in
               (("cur", "cur"), ("pup", "pup"), ("g1", "g1"), ("g2", "g2"), ("g3", "g3"),
                ("tl", "tlu"), ("tld", "tld"), ("tr", "tru"), ("trd", "trd")))
       + _kf_visible("cur", ON["cur"]) + _kf_pupils()
       + _kf_visible("g1", ON["g1"]) + _kf_visible("g2", ON["g2"]) + _kf_visible("g3", ON["g3"])
       + _kf_visible("tlu", _up(TAP["tl"])) + _kf_visible("tld", TAP["tl"])
       + _kf_visible("tru", _up(TAP["tr"])) + _kf_visible("trd", TAP["tr"])
       + "@media (prefers-reduced-motion:reduce){.ck *{animation:none!important}.ck .tld,.ck .trd{opacity:0}}")


def size(cell):
    return (W + 1) * cell, (H + 1) * cell


def draw(cv, x, y, cell):
    """Animated cat at (x, y); one bitmap cell = `cell` px."""
    groups = {}
    for i, j, r in PIX:
        groups.setdefault(r, []).append(f"M{i} {j}h.86v.86h-.86z")
        if r in ("tl", "tr"):
            groups.setdefault(r + "d", []).append(f"M{i} {j + 1}h.86v.86h-.86z")
    ink, acc = cv.col("ink"), cv.col("accent")
    body = "".join(f'<path class="{g}" d="{"".join(groups[g])}" fill="{ink}"/>' for g in ("base", "pup", "tl", "tld", "tr", "trd"))
    body += "".join(f'<path class="{g}" d="{"".join(groups[g])}" fill="{acc}"/>' for g in ("gt", "cur", "g1", "g2", "g3"))
    w, h = size(cell)
    cv.add(f'<svg class="ck" x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" viewBox="-.5 -.5 {W + 1} {H + 1}" '
           f'shape-rendering="crispEdges">{body}</svg>')
    return CSS


def avatar_png(path, grid=92, cell=10, bg=(13, 17, 23), ink=(230, 237, 243), acc=(61, 214, 140)):
    """Still avatar for the GitHub profile picture: integer-scaled, circle-safe, accent on '>_' and '</>'."""
    im = Image.new("RGB", (grid * cell, grid * cell), bg)
    d = ImageDraw.Draw(im)
    ox, oy = (grid - W) // 2, (grid - H) // 2 + 1
    for i, j, r in PIX:
        X, Y = (i + ox) * cell, (j + oy) * cell
        d.rectangle((X, Y, X + cell - 1, Y + cell - 1), fill=acc if r in ACCENT else ink)
    im.save(path)
