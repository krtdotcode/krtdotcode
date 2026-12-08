"""Plate 6 — 06 · activity (stats + live 'city lights' contribution grid) and the closing footer."""
import datetime as dt

from content import PROFILE, QR_URL
from kit import lights, pixel
from kit.svg import St, baseline, num, width

from .common import Pane

NUMBER = St("dm", 33, "ink")
LABEL = St("dm", 11, "faint")
PITCH, SQ = 14, 11
OPACITY = [0, .3, .55, .8, 1]
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def render(cv, vp, ctx):
    data, theme = ctx["data"], ctx["theme"]
    compact = vp == "compact"
    pane = Pane(cv, vp, 12)
    x, w, y = pane.x, pane.w, pane.y

    # ---- stats ----
    stats = [(f"{data['total_all_time']:,}", "total contributions"),
             (f"{data['active_days']:,}", "active days · past\u00a0year"),
             (f"{data['public_repos']:,}", "public repos"),
             (str(data["since"]), "on github since")]
    cols = 2 if compact else 4
    sw = w / cols
    nst = NUMBER(size=22) if compact else NUMBER
    top = y
    row_h = []
    for r in range(0, len(stats), cols):
        h = 0
        for c, (n, label) in enumerate(stats[r:r + cols]):
            sx = x + c * sw + 16
            cy = y + 14
            cv.text(sx, cy, n, nst, nst.size)
            cy += nst.size + 9
            cy += cv.para(sx, cy, sw - 32, [(label.upper(), LABEL)], 15.4)
            h = max(h, cy + 13 - y)
        row_h.append(h)
        y += h
    cv.frame(x, top, w, y - top, "line")
    for c in range(1, cols):
        cv.vline(x + c * sw, top + 1, y - top - 2, "line", dash=True)
    ry = top
    for h in row_h[:-1]:
        ry += h
        cv.hline(x + 1, ry, w - 2, "line", dash=True)
    y += 20

    # ---- contribution grid ----
    css = grid(cv, vp, x, y, w, data, theme)
    y = css[1]
    bottom = pane.close(y, "06", "activity", "refreshed daily")

    # ---- footer ----
    y, fcss = footer(cv, vp, pane.x0, bottom + 30, cv.W - 2 * pane.x0, ctx)
    return y, css[0] + fcss


def grid(cv, vp, x, y, w, data, theme):
    days = [(dt.date.fromisoformat(d), lvl) for d, lvl, _ in data["days"]]
    off = (days[0][0].weekday() + 1) % 7                  # Sunday-first columns, like GitHub
    ncols = (len(days) + off + 6) // 7
    label_col = 0 if vp == "compact" else 28
    show = min(ncols, int((w - label_col + (PITCH - SQ)) // PITCH))
    first_col = ncols - show
    # stretch the pitch slightly so the grid spans the pane exactly (stays within ~5% of 14/11)
    pitch = min(PITCH * 1.06, (w - label_col + (PITCH - SQ)) / show)
    sq = pitch * SQ / PITCH
    gx, gy = x + label_col, y
    if label_col:
        for r, s in ((1, "MON"), (3, "WED"), (5, "FRI")):
            cv.text(x, gy + r * pitch, s, LABEL, sq)
    steady, glow, cells = [], [], []
    shown = []
    for i, (d, lvl) in enumerate(days):
        c, r = divmod(i + off, 7)
        if c < first_col:
            continue
        cx, cy = gx + (c - first_col) * pitch, gy + r * pitch
        shown.append(d)
        box = f'x="{num(cx)}" y="{num(cy)}" width="{num(sq)}" height="{num(sq)}"'
        if lvl == 0:
            steady.append(f'<rect {box}/>')
            continue
        op = OPACITY[lvl]
        spec = lights.assign(d.isoformat(), lvl)
        crisp = f'<rect {box} fill-opacity="{num(op)}"/>'
        soft = f'<rect {box} fill-opacity="{num(op * .85)}"/>'
        if spec:
            cls, per, delay = spec
            g = f'<g class="{cls}" style="animation-duration:{per}s;animation-delay:-{num(delay)}s">'
            cells.append(g + crisp + "</g>")
            glow.append(g + soft + "</g>")
        else:
            cells.append(crisp)
            glow.append(soft)
    gw, gh = show * pitch - (pitch - sq), 7 * pitch - (pitch - sq)
    cv.add(f'<g fill="{cv.col("dot0")}">{"".join(steady)}</g>')
    if theme == "dark":   # soft bloom behind lit windows (dark only)
        f = cv.uid("glw")
        cv.add(f'<filter id="{f}" filterUnits="userSpaceOnUse" x="{num(gx - 24)}" y="{num(gy - 24)}" '
               f'width="{num(gw + 48)}" height="{num(gh + 48)}"><feGaussianBlur stdDeviation="5.9"/></filter>'
               f'<g filter="url(#{f})" opacity=".55" fill="{cv.col("accent")}">{"".join(glow)}</g>')
    cv.add(f'<g fill="{cv.col("accent")}">{"".join(cells)}</g>')

    # month labels under the grid, at the first full week of each month
    my = gy + gh + 6
    last_m = None
    for c in range(first_col, ncols - 2):
        i = c * 7 - off
        if 0 <= i < len(days):
            d = days[i][0]
            if d.month != last_m and d.day <= 7:
                last_m = d.month
                cv.text(gx + (c - first_col) * pitch, my, MONTHS[d.month - 1], LABEL, 11)
    y = my + 11 + 12

    # legend
    rng = f"{shown[0]:%b %Y} — {shown[-1]:%b %Y}".upper()
    if vp == "compact":
        rng = f"last {show} weeks".upper()
    cv.text(x, y, rng, LABEL, 11)
    lw = width("LESS", LABEL)
    ex = x + w
    sx = ex - width("MORE", LABEL)
    cv.text(sx, y, "MORE", LABEL, 11)
    sx -= 6 + 5 * 10 + 4 * 4
    for k in range(5):
        if k == 0:
            cv.rect(sx + k * 14, y + .5, 10, 10, "dot0")
        else:
            cv.rect(sx + k * 14, y + .5, 10, 10, "accent", OPACITY[k])
    cv.text(sx - 6 - lw, y, "LESS", LABEL, 11)
    return lights.CSS, y + 11


def footer(cv, vp, x0, y, w, ctx):
    """Prompt line with a blinking cursor, colophon, LinkedIn QR (wide layouts) and the closing dither."""
    compact = vp == "compact"
    now = ctx["updated"]
    ps = 12 if compact else 14                          # the prompt must fit on one line
    acc = St("jb7", ps, "accent")
    ink = St("jb", ps, "ink")
    qs = 0 if compact else 72
    qr_w = 0 if compact else qs + 12 + width("LINKEDIN", LABEL) + 24
    date = now.strftime("%d %b %Y").replace(" ", "\u00a0")
    meta = f" {now:%Y} {PROFILE['name']} · rendered as svg · refreshed daily · last update {date}".upper()
    meta = [("©", St("jb", 11, "faint")), (meta, LABEL)]   # Departure Mono's © is an odd tall glyph
    meta_h = cv.measure(meta, w - qr_w, 19.8)
    text_h = ps + 12 + meta_h
    block = max(text_h, qs)
    ty = y + block - text_h
    pw = cv.line(x0, ty, [(f"{PROFILE['user']}@{PROFILE['handle']}", acc), (":", ink), ("~", acc),
                          ('$ echo "thanks for visiting"', ink)], ps)
    ch = round(ps * 17 / 14)
    cb = ty + baseline(ink, ps) + 3
    cv.add(f'<rect class="cur" x="{num(x0 + pw + 4)}" y="{num(cb - ch)}" width="{num(ps * 9 / 14)}" height="{ch}" '
           f'fill="{cv.col("accent")}"/>')
    css = (".cur{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
           "@media (prefers-reduced-motion:reduce){.cur{animation:none}}")
    cv.para(x0, ty + ps + 12, w - qr_w, meta, 19.8, LABEL)
    if qs:
        qx, qy = x0 + w - qs, y + block - qs
        pixel.qr(cv, qx, qy, qs, QR_URL, pad=6)
        lx = qx - 12
        cv.text(lx, qy + qs - 2 * 17.6, "SCAN →", St("dm", 11, "ink"), 17.6, anchor="end")
        cv.text(lx, qy + qs - 17.6, "LINKEDIN", LABEL, 17.6, anchor="end")
    y += block + 26
    pixel.dither(cv, x0, y, w, 12, invert=True)
    return y + 12 + 8, css
