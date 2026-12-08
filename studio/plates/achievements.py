"""Plate 4 — 04 · achievements: a date / placement-or-role / event ledger, grouped by kind, newest first."""
from content import ACHIEVEMENTS
from kit.svg import St, baseline

from .common import Pane

YEAR = St("dm", 11, "faint")
PLACE = St("dm", 16.5, "ink")
EVENT = St("jb5", 13, "ink")
ORG = St("dm", 11, "faint")
HEAD = St("dm", 11, "faint", .55)
CMT = St("jbi", 12, "faint")
COLS = {"desktop": (60, 200), "medium": (60, 170)}   # date column fits "SEP 2026"
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
LH = {"y": 11, "p": 16.5 * 1.1, "e": 13 * 1.45, "o": 11 * 1.4}


def render(cv, vp, ctx):
    pane = Pane(cv, vp, 12)
    x, w, y = pane.x, pane.w, pane.y
    compact = vp == "compact"
    rows = [r for _, g in ACHIEVEMENTS for r in g]
    if not compact:
        cy, cp = COLS[vp]
        px, ex = x + cy + 16, x + cy + 16 + cp + 16
        ew = x + w - ex
        for s, cx in (("date", x), ("placement / role", px), ("event", ex)):
            cv.text(cx, y, s.upper(), HEAD, 11)
        y += 11 + 10
        cv.hline(x, y, w, "line")
        y += 1
    for group, items in ACHIEVEMENTS:
        y += 16
        cv.text(x, y, f"# {group}", CMT, 12)
        y += 12 + 6
        for i, (date, place, kind, event, org) in enumerate(items):
            when = f"{MONTHS[int(date[5:7]) - 1]} {date[:4]}"
            if i:
                cv.hline(x, y, w, "soft", dash=True)
                y += 1
            pst = PLACE(color="accent" if kind == "hi" else "muted" if kind == "cp" else "ink")
            est = EVENT(color="muted" if kind == "cp" else "ink")
            y += 12
            if compact:
                cv.text(x, y, when, YEAR, LH["y"])
                y += LH["y"] + 6
                cv.text(x, y, place, pst, LH["p"])
                y += LH["p"] + 6
                y += cv.para(x, y, w, [(event, est)], LH["e"])
                y += 5 + cv.para(x, y + 5, w, [(org.upper(), ORG)], LH["o"])
            else:
                # baseline-align the three columns on their first line
                bs = {"y": baseline(YEAR, LH["y"]), "p": baseline(PLACE, LH["p"]), "e": baseline(EVENT, LH["e"])}
                B = max(bs.values())
                cv.text(x, y + B - bs["y"], when, YEAR, LH["y"])
                ph = cv.para(px, y + B - bs["p"], cy_place(vp), [(place, pst)], LH["p"])
                ey = y + B - bs["e"]
                ey += cv.para(ex, ey, ew, [(event, est)], LH["e"])
                ey += 5 + cv.para(ex, ey + 5, ew, [(org.upper(), ORG)], LH["o"])
                y = max(ey, y + B - bs["p"] + ph)
            y += 12
    n = len(rows)
    years = sorted(r[0][:4] for r in rows)
    return pane.close(y, "04", "achievements", f"[{n}] {years[0]} — {years[-1]}") + 12


def cy_place(vp):
    return COLS[vp][1]
