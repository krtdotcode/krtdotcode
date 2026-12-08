"""Plate 2 — 02 · experience: one logo tile per organisation, roles stacked on an accent rail."""
import itertools

from content import EXPERIENCE
from kit import assets
from kit.svg import Box, St, width

from .common import Pane

TILE = {"desktop": (136, 84), "medium": (136, 84), "compact": (120, 72)}
LOGO = {  # kind, source, height per viewport (sized by optical weight, not raw height)
    "devcon": ("png", "devcon/devcon-square-{t}.png", {"desktop": 40, "medium": 40, "compact": 34}),
    "laguna": ("png", "devcon-laguna/devcon-laguna-{t}.png", {"desktop": 25, "medium": 25, "compact": 22}),
    "kumpirma": ("svg", "kumpirma/kumpirma-mark-{t}-sm.svg", {"desktop": 46, "medium": 46, "compact": 40}),
}
MARK = {"devconplus": "devcon-plus/devcon-plus-mark-{t}.svg"}

CHIP = St("dm", 11, "ink")
NBSP = "\u00a0"
CHIP_H, CHIP_GAP = 24, 6


def chip_w(t):
    if t in assets.TECH:
        return 1 + 5 + assets.tech_icon_width(t) + 6 + width(t, CHIP) + 7 + 1
    return 1 + 7 + width(t, CHIP) + 7 + 1


def draw_chip(cv, x, y, t, theme):
    more = t == "and more"
    w = chip_w(t)
    cv.frame(x, y, w, CHIP_H, "line", fill="panel", dash=more)
    tx = x + 8
    if t in assets.TECH:
        iw = assets.tech_icon(cv, x + 6, y + CHIP_H / 2, t, theme)
        tx = x + 6 + iw + 6
    cv.text(tx, y + 6.5, t, CHIP(color="muted" if more else "ink"), 11)
    return w


def chip_rows(tags, avail):
    """Break chips into as few rows as greedy wrapping needs, then balance them (min widest row, earlier rows
    fuller) so a lone chip is never left on the last line."""
    ws = [chip_w(t) for t in tags]

    def row_w(a, b):
        return sum(ws[a:b]) + CHIP_GAP * (b - a - 1)

    k, cur = 1, 0.0
    for i, w in enumerate(ws):
        if i and cur + CHIP_GAP + w > avail:
            k, cur = k + 1, w
        else:
            cur = w if not i else cur + CHIP_GAP + w
    n = len(tags)
    if k == 1 and n >= 5:
        k = 2                                   # long single rows read as a run-on line; split them
    best = None
    for cuts in itertools.combinations(range(1, n), k - 1):
        b = (0,) + cuts + (n,)
        rows = [(b[j], b[j + 1]) for j in range(k)]
        widths = [row_w(a, c) for a, c in rows]
        if max(widths) > avail:
            continue
        key = (round(max(widths)), [-(c - a) for a, c in rows])
        if best is None or key < best[0]:
            best = (key, rows)
    if best is None:                            # a chip wider than the column: fall back to one per row
        return [[i] for i in range(n)]
    return [list(range(a, c)) for a, c in best[1]]


def chips(cv, vp, x, y, w, tags, label, theme):
    """Label column + chips that wrap under each other (hanging indent). Returns the bottom y."""
    lab = St("dm", 11, "accent")
    cx, avail = x, w
    if label:
        text = f"{label} →"
        if vp == "compact":
            cv.text(x, y, text, lab, 11)
            y += 11 + 8
        else:
            lw = width(text, lab)
            cv.text(x, y + 6.5, text, lab, 11)
            cx, avail = x + lw + 8, w - lw - 8
    for row in chip_rows(tags, avail):
        rx = cx
        for i in row:
            rx += draw_chip(cv, rx, y, tags[i], theme) + CHIP_GAP
        y += CHIP_H + CHIP_GAP
    return y - CHIP_GAP


def render(cv, vp, ctx):
    theme = ctx["theme"]
    pane = Pane(cv, vp, 12)
    tw, th = TILE[vp]
    compact = vp == "compact"
    size = 12.5 if compact else 13
    body = St("jb", size, "muted")
    y = pane.y
    n_roles = 0
    for k, org in enumerate(EXPERIENCE):
        first, last = k == 0, k == len(EXPERIENCE) - 1
        if not first:
            cv.hline(pane.x, y, pane.w, "line", dash=True)
            y += 1
        top = y + (4 if first else 20)
        # logo tile
        cv.frame(pane.x, top, tw, th, "line", fill="panel")
        kind, src, hs = LOGO[org["logo"]]
        lh_ = hs[vp]
        src = src.format(t=theme)
        if kind == "png":
            w0, h0 = assets.png_size(src)
            lw = lh_ * w0 / h0
            assets.png(cv, pane.x + (tw - lw) / 2, top + (th - lh_) / 2, src, lh_)
        else:
            lw = lh_ * assets.svg_aspect(src)
            assets.svg(cv, pane.x + (tw - lw) / 2, top + (th - lh_) / 2, src, h=lh_)
        if compact:
            bx, bw, by = pane.x, pane.w, top + th + 14
        else:
            bx, bw, by = pane.x + tw + 22, pane.w - tw - 22, top
        h3 = St("jb7", 15, "ink")
        roles = org["roles"]
        n_roles += len(roles)
        if len(roles) == 1:
            r = roles[0]
            at = r["at"].replace(" ", NBSP)          # keep "@ org" together when the title wraps
            by += cv.para(bx, by, bw, [(r["title"], h3), (f" @{NBSP}{at}", h3(face="jb", color="muted"))], 21)
            by = role_body(cv, vp, bx, by, bw, r, body, theme)
        else:
            by += cv.para(bx, by, bw, [(org["org"], h3)], 21) + 14
            for j, r in enumerate(roles):
                lastr = j == len(roles) - 1
                it = by
                cv.rect(bx, it + 6, 8, 8, "accent")
                h4 = St("jb7", 14, "ink")
                runs = [(r["title"], h4)]
                if r.get("at"):
                    mut = h4(face="jb", color="muted")
                    runs.append((f" @{NBSP}", mut))
                    if r.get("mark"):
                        runs.append(mark_box(cv, MARK[r["mark"]].format(t=theme)))
                    runs.append((r["at"].replace(" ", NBSP), mut))
                by += cv.para(bx + 20, by, bw - 20, runs, 20.3)
                by = role_body(cv, vp, bx + 20, by, bw - 20, r, body, theme)
                if not lastr:
                    by += 20
                    cv.rect(bx + 3, it + 19, 1, by - 3 - (it + 19), "line")
        y = max(top + th, by) + (2 if last else 20)
    return pane.close(y, "02", "experience", f"[{n_roles}] current") + 12


def role_body(cv, vp, x, y, w, r, body, theme):
    y += 6
    y += cv.para(x, y, w, [(r["desc"], body)], body.size * 1.7)
    if r.get("tags"):
        y = chips(cv, vp, x, y + 12, w, r["tags"], r.get("label"), theme)
    return y


def mark_box(cv, src):
    h = 15
    w = h * assets.svg_aspect(src)

    def draw(x, top, base):
        assets.svg(cv, x, base + 2 - h, src, w=w, h=h)

    return Box(w + 6, draw)
