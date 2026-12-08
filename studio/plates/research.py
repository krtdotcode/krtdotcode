"""Plate 3 — 03 · research: the Kumpirma thesis, its abstract and the six-stage pipeline."""
from content import RESEARCH as R
from kit import assets, pixel
from kit.svg import St, num, rich, width

from .common import Pane

UC = "university-of-cabuyao/uc-header-{t}.png"
KM = "kumpirma/kumpirma-mark-{t}.svg"
IX = St("dm", 11, "faint")
NB = St("jb7", 12, "ink")
EM = St("dm", 11, "muted")
ARROW = 24


def render(cv, vp, ctx):
    theme = ctx["theme"]
    compact = vp == "compact"
    pane = Pane(cv, vp, 12)
    x, w, y = pane.x, pane.w, pane.y

    # affiliation row: university header + programme
    uh = {"desktop": 56, "medium": 48, "compact": 40}[vp]
    r1, r2 = St("dm", 11, "ink"), St("dm", 11, "faint")
    if compact:
        assets.png(cv, x, y, UC.format(t=theme), uh)
        y += uh + 10
        cv.text(x, y, R["program"].upper(), r1, 19.8)
        cv.text(x, y + 19.8, R["kind"].upper(), r2, 19.8)
        y += 2 * 19.8
    else:
        assets.png(cv, x, y, UC.format(t=theme), uh)
        ty = y + (uh - 2 * 19.8) / 2
        cv.text(x + w, ty, R["program"].upper(), r1, 19.8, anchor="end")
        cv.text(x + w, ty + 19.8, R["kind"].upper(), r2, 19.8, anchor="end")
        y += uh
    y += 20
    cv.hline(x, y, w, "line", dash=True)
    y += 1 + 22

    # title row
    assets.svg(cv, x, y + 2, KM.format(t=theme), w=46, h=46)
    hs = 15 if compact else 17
    h2 = St("jb7", hs, "ink")
    tx, tw = x + 62, w - 62
    ty = y + cv.para(tx, y, tw, [(R["lead"], h2(color="accent")), (" " + R["title"], h2)], hs * 1.45)
    ty += 9
    cv.text(tx, ty, R["role"].upper(), St("dm", 11, "accent"), 11)
    y = max(y + 48, ty + 11) + 16

    size = 12.5 if compact else 13
    y += cv.para(x, y, w, rich(R["abstract"], St("jb", size, "muted"), St("jb5", size, "ink")), size * 1.75)
    y += 22

    y = {"desktop": pipe_row, "medium": pipe_grid, "compact": pipe_list}[vp](cv, x, y, w)

    y += 20
    tst = St("dm", 11, "faint")
    nb = [n.upper().replace(" ", "\u00a0") for n in R["team"]]     # never break inside a name
    team = [("TEAM — ", tst), (nb[0], tst(color="muted"))]
    for name in nb[1:]:
        team.append((" · " + name, tst))
    y += cv.para(x, y, w, team, 18.7)
    return pane.close(y, "03", "research", "undergraduate thesis") + 12


# ---------- pipeline layouts ----------
def node_box(cv, x, y, w, h, on):
    if on:
        cv.rect(x + 3, y + 3, w, h, "accent_dim")
    cv.frame(x, y, w, h, "accent" if on else "line", fill="panel")


def node_column(cv, x, y, w, k, draw=True):
    """Stacked node content (index, glyph, name, verb). Returns content height."""
    glyph, name, verb = R["pipeline"][k]
    on = k == R["active"]
    cy = y + 1 + 12
    if draw:
        cv.text(x + 11, cy, f"{k + 1:02d}", IX, 11)
    cy += 11 + 12
    if draw:
        pixel.icon(cv, x + 11, cy, glyph, 32, "accent" if on else "ink")
    cy += 32 + 12
    lines = cv.wrap([(name, NB)], w - 22)
    if draw:
        for i, ln in enumerate(lines):
            cv.line(x + 11, cy + i * 15.6, ln, 15.6)
    cy += len(lines) * 15.6 + 6
    if draw:
        cv.text(x + 11, cy, verb.upper(), EM(color="accent" if on else "muted"), 11)
    return cy + 11 + 11 + 1 - y


def h_arrow(cv, x, my, on):
    c = cv.col("accent" if on else "faint")
    if on:
        cv.rect(x + 2, my - 1.5, 3, 3, "accent")
    cv.add(f'<path d="M{num(x + 6)} {num(my)}H{num(x + 16)}" stroke="{c}"/>'
           f'<path d="M{num(x + 15)} {num(my - 3.5)}L{num(x + 20)} {num(my)}L{num(x + 15)} {num(my + 3.5)}z" fill="{c}"/>')


def v_arrow(cv, cx, y0, y1, on):
    c = cv.col("accent" if on else "faint")
    if on:
        cv.rect(cx - 1.5, y0 + 1, 3, 3, "accent")
    cv.add(f'<path d="M{num(cx)} {num(y0 + 5)}V{num(y1 - 4)}" stroke="{c}"/>'
           f'<path d="M{num(cx - 3.5)} {num(y1 - 5)}L{num(cx)} {num(y1)}L{num(cx + 3.5)} {num(y1 - 5)}z" fill="{c}"/>')


def pipe_row(cv, x, y, w):
    n = len(R["pipeline"])
    nw = (w - (n - 1) * ARROW) / n
    h = max(node_column(cv, 0, 0, nw, k, draw=False) for k in range(n))
    for k in range(n):
        nx = x + k * (nw + ARROW)
        node_box(cv, nx, y, nw, h, k == R["active"])
        node_column(cv, nx, y, nw, k)
        if k < n - 1:
            h_arrow(cv, nx + nw, y + h / 2, k + 1 == R["active"])
    return y + h


def pipe_grid(cv, x, y, w, cols=3, gap_y=30):
    """Two rows of three; a snake connector carries the flow from the end of row one to the start of row two."""
    n = len(R["pipeline"])
    nw = (w - (cols - 1) * ARROW) / cols
    h = max(node_column(cv, 0, 0, nw, k, draw=False) for k in range(n))
    pos = []
    for k in range(n):
        r, c = divmod(k, cols)
        nx, ny = x + c * (nw + ARROW), y + r * (h + gap_y)
        pos.append((nx, ny))
        node_box(cv, nx, ny, nw, h, k == R["active"])
        node_column(cv, nx, ny, nw, k)
        if c < cols - 1 and k < n - 1:
            h_arrow(cv, nx + nw, ny + h / 2, k + 1 == R["active"])
    # connector: bottom of node 3 -> across -> into node 4
    (ax, ay), (bx, by) = pos[cols - 1], pos[cols]
    on = cols == R["active"]
    c = cv.col("accent" if on else "faint")
    sx, ex, my = ax + nw / 2, bx + nw / 2, ay + h + gap_y / 2
    if on:
        cv.rect(sx - 1.5, ay + h + 3, 3, 3, "accent")
    cv.add(f'<path d="M{num(sx)} {num(ay + h + 7)}V{num(my)}H{num(ex)}V{num(by - 5)}" fill="none" stroke="{c}"/>'
           f'<path d="M{num(ex - 3.5)} {num(by - 6)}L{num(ex)} {num(by - 1)}L{num(ex + 3.5)} {num(by - 6)}z" fill="{c}"/>')
    rows = (n + cols - 1) // cols
    return y + rows * h + (rows - 1) * gap_y


def pipe_list(cv, x, y, w):
    n = len(R["pipeline"])
    for k, (glyph, name, verb) in enumerate(R["pipeline"]):
        on = k == R["active"]
        h = 1 + 9 + 15.6 + 6 + 11 + 9 + 1
        node_box(cv, x, y, w, h, on)
        cv.text(x + 13, y + (h - 11) / 2, f"{k + 1:02d}", IX, 11)
        gx = x + 13 + width("00", IX) + 12
        pixel.icon(cv, gx, y + (h - 28) / 2, glyph, 28, "accent" if on else "ink")
        tx = gx + 28 + 12
        cv.text(tx, y + 10, name, NB, 15.6)
        cv.text(tx, y + 10 + 15.6 + 6, verb.upper(), EM(color="accent" if on else "muted"), 11)
        y += h
        if k < n - 1:
            v_arrow(cv, gx + 14, y, y + 22, k + 1 == R["active"])
            y += 22
    return y
