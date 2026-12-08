"""Shared plate furniture: the terminal pane (border, accent corner squares, title/meta labels on the border)."""
from kit import theme as T
from kit.svg import St, width

TITLE = St("dm", 11, "ink", .55)
META = St("dm", 11, "faint", .55)


class Pane:
    """Open a pane at `top`; draw its content inside (x, y, w); then close() it beneath the content."""

    def __init__(self, cv, vp, top):
        P = T.PANE[vp]
        self.cv, self.vp, self.top, self.P = cv, vp, top, P
        self.x0 = T.INSET
        self.ow = cv.W - 2 * T.INSET
        self.x = self.x0 + 1 + P["px"]
        self.y = top + 1 + P["pt"]
        self.w = self.ow - 2 - 2 * P["px"]
        self.m = cv.mark()

    def close(self, content_bottom, no, title, meta):
        cv, P, x0, ow, top = self.cv, self.P, self.x0, self.ow, self.top
        bottom = content_bottom + P["pb"] + 1
        h = bottom - top

        def frame():
            cv.rect(x0, top, ow, h, "canvas")
            cv.frame(x0, top, ow, h, "line")
            for cx, cy in ((x0 - 2, top - 2), (x0 + ow - 3, top - 2), (x0 - 2, bottom - 3), (x0 + ow - 3, bottom - 3)):
                cv.rect(cx, cy, 5, 5, "accent")

        cv.under(self.m, frame)
        # labels sit on the top border, on a canvas-coloured backing
        tt, mt = title.upper(), meta.upper()
        lx = x0 + 1 + P["lab"]
        tw = width(no, TITLE) + 8 + width(tt, TITLE)
        cv.rect(lx, top - 8, tw + 16, 18, "canvas")
        cv.text(lx + 8, top - 8, no, TITLE(color="accent"), 18)
        cv.text(lx + 8 + width(no, TITLE) + 8, top - 8, tt, TITLE, 18)
        mw = width(mt, META)
        rx = x0 + ow - 1 - P["lab"]
        cv.rect(rx - mw - 16, top - 8, mw + 16, 18, "canvas")
        cv.text(rx - 8 - mw, top - 8, mt, META, 18)
        return bottom


def shift(cv, m, dx, dy):
    """Translate everything drawn since mark `m`."""
    if dx or dy:
        inner = "".join(cv.parts[m:])
        cv.parts[m:] = [f'<g transform="translate({dx:g} {dy:g})">{inner}</g>']
