"""Plate 1 — banner (pixel wordmark + status), dither strip, and the 01 · whoami pane with the live figure."""
from content import PROFILE
from kit import figure, pixel
from kit import theme as T
from kit.svg import St, rich, width

from .common import Pane, shift

WM_CELL = {"desktop": 10, "medium": 9, "compact": 7}
FIG_CELL = {"desktop": 4, "medium": 3, "compact": 4}
FIG_GAP = {"desktop": 34, "medium": 28}
DT_COL = {"desktop": 100, "medium": 84, "compact": 88}


def render(cv, vp, ctx):
    x0, pw = T.INSET, cv.W - 2 * T.INSET
    compact = vp == "compact"
    y = 8

    # ---- banner ----
    cell = WM_CELL[vp]
    _, wh = pixel.wordmark_size(PROFILE["wordmark"], cell)
    pixel.wordmark(cv, x0 - .2 * cell, y, PROFILE["wordmark"], cell)
    ms = St("dm", 11, "faint", .44)
    meta = [("■ online", ms(color="accent")), (PROFILE["where"], ms), (f"rev {ctx['now']:%Y.%m}", ms)]
    if compact:
        my = y + wh + 10
        for i, (s, st) in enumerate(meta):
            cv.text(x0, my + i * 17.6, s.upper(), st, 17.6)
        y = my + 3 * 17.6
    else:
        lh = 20.9
        for i, (s, st) in enumerate(meta):
            cv.text(x0 + pw, y + wh - (3 - i) * lh, s.upper(), st, lh, anchor="end")
        y += wh
    y += 14
    pixel.dither(cv, x0, y, pw, 12)
    y += 12 + (30 if compact else 34)

    # ---- 01 · whoami ----
    pane = Pane(cv, vp, y)
    cc = FIG_CELL[vp]
    cw, ch = figure.size(cc)
    if compact:
        fig_css = figure.draw(cv, pane.x + (pane.w - cw) / 2, pane.y, cc)
        ix, iw, iy = pane.x, pane.w, pane.y + ch + 22
    else:
        ix = pane.x + cw + FIG_GAP[vp]
        iw, iy = pane.w - cw - FIG_GAP[vp], pane.y
    m = cv.mark()
    ib = info(cv, vp, ix, iy, iw)
    if compact:
        row_bottom = ib
    else:
        ih, top = ib - iy, pane.y
        row_h = max(ih, ch)
        shift(cv, m, 0, (row_h - ih) / 2)
        fig_css = figure.draw(cv, pane.x, top + (row_h - ch) / 2, cc)
        row_bottom = top + row_h

    # about.txt
    y = row_bottom + 26
    cv.hline(pane.x, y, pane.w, "line", dash=True)
    y += 1 + 18
    size = 12.5 if compact else 13.5
    lh = size * 1.75
    cv.line(pane.x, y, [("$", St("jb7", size, "accent")), (" cat about.txt", St("jb", size, "ink"))], lh)
    y += lh + 6
    body = St("jb", size, "muted")
    y += cv.para(pane.x, y, min(740, pane.w), rich(PROFILE["about"], body, St("jb5", size, "ink")), lh)
    bottom = pane.close(y, "01", "whoami", f"~/{PROFILE['handle']}")
    return bottom + 4, fig_css


def info(cv, vp, x, y, w):
    """who line, rule, name, key/value facts and the palette strip. Returns the bottom y."""
    compact = vp == "compact"
    acc = St("jb7", 13, "accent")
    cv.line(x, y, [(PROFILE["user"], acc), ("@", St("jb", 13, "muted")), (PROFILE["handle"], acc)], 13)
    y += 13 + 10
    cv.hline(x, y + 6, w, "line")
    y += 13 + 14
    for size in (33, 27.5, 22):          # largest pixel size that fits on one line
        if width(PROFILE["name"], St("dm", size)) <= w and not (compact and size > 22):
            break
    cv.text(x, y, PROFILE["name"], St("dm", size, "ink"), size * 1.05)
    y += size * 1.05 + 16
    dtw = DT_COL[vp]
    gap = 12 if vp == "desktop" else 10
    dd_size = 13 if vp == "desktop" else 12.5 if vp == "medium" else 12
    dt, dd = St("dm", 11, "accent", .44), St("jb", dd_size, "ink")
    for k, (key, val) in enumerate(PROFILE["facts"]):
        cv.text(x, y, key.upper(), dt, 19)
        runs = [("■ ", dd(color="accent")), (val, dd)] if key == "status" else [(val, dd)]
        y += cv.para(x + dtw + gap, y, w - dtw - gap, runs, 19) + (6 if compact else 7)
    y += 18 - (6 if compact else 7)
    for k, (c, op) in enumerate((("ink", 1), ("muted", 1), ("faint", 1), ("line", 1),
                                  ("accent", 1), ("accent", .7), ("accent", .45), ("accent", .2))):
        cv.rect(x + k * 21, y, 16, 16, c, op)
    return y + 16
