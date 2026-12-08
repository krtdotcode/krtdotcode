"""Keycap link buttons. Each is its own small SVG so it can sit inside a real <a> link in the README.

The README shows every key at width=25%, so four keys span exactly the pane width at any scale: each image is a
quarter of the plate width and the key face is inset so the outer faces line up with the pane borders.
Outside the key face the image is transparent (GitHub paints the page background behind images).
"""
from kit import assets
from kit import theme as T
from kit.svg import Canvas, St, num, width

SLOT_H = {"desktop": 52, "medium": 52, "compact": 64}
FACE_H = {"desktop": 36, "medium": 36, "compact": 50}
GAP = 8


def mail_icon(cv, x, y, s, color):
    cv.add(f'<svg x="{num(x)}" y="{num(y)}" width="{num(s)}" height="{num(s)}" viewBox="0 0 24 24" fill="none" '
           f'stroke="{cv.col(color)}" stroke-width="1.8">'
           f'<rect x="3" y="5" width="18" height="14"/><path d="M3.5 7.5 12 13l8.5-5.5"/></svg>')


def render(link, primary, vp, theme):
    W = T.VIEWPORTS[vp] // 4
    cv = Canvas(W, T.THEMES[theme], link["alt"])
    fx, fy = T.INSET, 2
    fw, fh = W - GAP, FACE_H[vp]
    if primary:
        face, edge, shadow, ink = "accent", "accent", "accent_dim", "accent_ink"
    else:
        face, edge, shadow, ink = "canvas", "ink", "line", "ink"
    cv.rect(fx + 3, fy + 3, fw, fh, shadow)
    cv.frame(fx, fy, fw, fh, edge, fill=face)
    st = St("dm", 11, ink, .66)
    label = link["label"].upper()
    if vp == "compact":
        # icon above the legend, arrow in the corner — like a keycap legend
        isz = 16
        ix = fx + (fw - isz) / 2
        draw_icon(cv, link["id"], ix, fy + 9, isz, ink)
        cv.text(fx + fw / 2 + .33, fy + 31, label, st(ls=.33), 11, anchor="middle")
        cv.text(fx + fw - 5, fy + 4, "↗", St("dm", 11, ink), 11, anchor="end")
    else:
        text = f"{label} ↗"
        tw = width(text, st)
        total = 14 + 9 + tw
        sx = fx + (fw - total) / 2
        draw_icon(cv, link["id"], sx, fy + (fh - 14) / 2, 14, ink)
        cv.text(sx + 23, fy + (fh - 11) / 2, text, st, 11)
    return cv.svg(SLOT_H[vp])


def draw_icon(cv, kind, x, y, s, color):
    if kind == "email":
        mail_icon(cv, x, y, s, color)
    else:
        assets.si(cv, x, y, kind, s, color)
