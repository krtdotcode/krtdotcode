"""SVG canvas with exact monospace text layout.

Every plate is drawn on a Canvas: shapes, rich-text paragraphs (wrapped with real glyph advances),
embedded images and nested vector logos. Text positions are computed here, never by the browser:
each <tspan> gets an absolute x, so the result is identical in every renderer.
"""
import re
from dataclasses import dataclass, replace

from . import fonts


def num(v):
    """Compact number formatting for SVG attributes."""
    r = round(v, 2)
    if r == int(r):
        return str(int(r))
    return f"{r:.2f}".rstrip("0").rstrip(".")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


@dataclass(frozen=True)
class St:
    """Text style. `color` is a theme token (ink, muted, accent...) or a literal colour."""
    face: str = "jb"
    size: float = 13
    color: str = "ink"
    ls: float = 0.0          # letter-spacing in px

    def __call__(self, **kw):
        return replace(self, **kw)


def width(s, st):
    return sum(fonts.advance(st.face, ch) for ch in s) * st.size + st.ls * len(s)


def baseline(st, lh):
    """Baseline offset inside a CSS-style line box of height `lh` (same model the mockup used)."""
    f = fonts.face(st.face)
    return (lh - (f.asc + f.desc) * st.size) / 2 + f.asc * st.size


@dataclass
class Box:
    """Inline non-text item inside a paragraph (e.g. a logo mark). draw(x, top, base) -> None."""
    w: float
    draw: object


class Canvas:
    def __init__(self, w, theme, label=""):
        self.W = w
        self.T = theme
        self.label = label
        self.parts = []
        self.css = []
        self.classes = {}
        self.used = {}
        self.ids = 0

    # ---------- basics ----------
    def col(self, c):
        return self.T.get(c, c)

    def add(self, s):
        self.parts.append(s)

    def uid(self, p="u"):
        self.ids += 1
        return f"{p}{self.ids}"

    def mark(self):
        return len(self.parts)

    def under(self, m, fn):
        """Draw `fn` now but insert its output beneath everything drawn since mark `m`."""
        saved, self.parts = self.parts, []
        fn()
        drawn, self.parts = self.parts, saved
        self.parts[m:m] = drawn

    def rect(self, x, y, w, h, fill, op=None, extra=""):
        o = f' fill-opacity="{num(op)}"' if op is not None and op < 1 else ""
        self.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{self.col(fill)}"{o}{extra}/>')

    def hline(self, x, y, w, c="line", dash=False):
        """1px horizontal rule occupying rows [y, y+1)."""
        if dash:
            self.add(f'<path d="M{num(x)} {num(y + .5)}h{num(w)}" stroke="{self.col(c)}" stroke-dasharray="3 3"/>')
        else:
            self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c="line", dash=False):
        if dash:
            self.add(f'<path d="M{num(x + .5)} {num(y)}v{num(h)}" stroke="{self.col(c)}" stroke-dasharray="3 3"/>')
        else:
            self.rect(x, y, 1, h, c)

    def frame(self, x, y, w, h, c="line", fill=None, dash=False):
        """Rectangle with a 1px border drawn inside its box (CSS border-box)."""
        if fill:
            self.rect(x, y, w, h, fill)
        da = ' stroke-dasharray="3 3"' if dash else ""
        self.add(f'<rect x="{num(x + .5)}" y="{num(y + .5)}" width="{num(w - 1)}" height="{num(h - 1)}" '
                 f'fill="none" stroke="{self.col(c)}"{da}/>')

    def image(self, x, y, w, h, uri, extra=""):
        self.add(f'<image x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" href="{uri}"{extra}/>')

    # ---------- text ----------
    def klass(self, st):
        f = fonts.face(st.face)
        key = (st.face, st.size, self.col(st.color), st.ls)
        if key not in self.classes:
            name = f"t{len(self.classes)}"
            self.classes[key] = name
            it = "italic " if f.italic else ""
            ls = f";letter-spacing:{num(st.ls)}px" if st.ls else ""
            self.css.append(f".{name}{{font:{it}{f.weight} {num(st.size)}px {fonts.STACKS[f.family]};"
                            f"fill:{self.col(st.color)}{ls}}}")
        return self.classes[key]

    def _use(self, s, st):
        for ch in s:
            if ch != " ":
                self.used.setdefault(fonts.resolve(st.face, ch), set()).add(ch)
        self.used.setdefault(st.face, set()).add(" ")

    def line(self, x, top, segs, lh, base_st=None):
        """One line of styled segments [(text, St) | Box]. `top` is the line-box top. Returns width."""
        base_st = base_st or next(s[1] for s in segs if not isinstance(s, Box))
        b = top + baseline(base_st, lh)
        spans, cx = [], x
        for seg in segs:
            if isinstance(seg, Box):
                seg.draw(cx, top, b)
                cx += seg.w
                continue
            s, st = seg
            lead = len(s) - len(s.lstrip(" "))
            body = s.strip(" ")
            if body:
                self._use(body, st)
                bx = cx + width(" " * lead, st)
                spans.append(f'<tspan x="{num(bx)}" class="{self.klass(st)}">{esc(body)}</tspan>')
            cx += width(s, st)
        if spans:
            if len(spans) == 1:
                self.add(spans[0].replace("<tspan", f'<text y="{num(b)}"', 1).replace("</tspan>", "</text>"))
            else:
                self.add(f'<text y="{num(b)}">{"".join(spans)}</text>')
        return cx - x

    def text(self, x, top, s, st, lh=None, anchor="start"):
        lh = lh or st.size
        w = width(s, st)
        if anchor == "end":
            x -= w
        elif anchor == "middle":
            x -= w / 2
        self.line(x, top, [(s, st)], lh)
        return w

    # ---------- paragraphs ----------
    @staticmethod
    def wrap(runs, maxw):
        """Greedy word wrap of mixed runs. Returns lines as lists of (text, St) | Box."""
        words, cur, spaces = [], [], []
        for run in runs:
            if isinstance(run, Box):
                cur.append(run)
                continue
            s, st = run
            for tok in re.split(r"( +)", s):
                if not tok:
                    continue
                if tok.startswith(" "):
                    if cur:
                        words.append(cur)
                        spaces.append(st)
                        cur = []
                else:
                    cur.append((tok, st))
        if cur:
            words.append(cur)
            spaces.append(None)

        def ww(word):
            return sum(p.w if isinstance(p, Box) else width(p[0], p[1]) for p in word)

        lines, line, lw = [], [], 0.0
        for i, word in enumerate(words):
            w = ww(word)
            sp = spaces[i - 1] if i else None
            spw = width(" ", sp) if (line and sp) else 0
            if line and lw + spw + w > maxw + .01:
                lines.append(line)
                line, lw, spw = [], 0.0, 0
            if line and sp:
                line.append((" ", sp))
            line.extend(word)
            lw += spw + w
        if line:
            lines.append(line)
        # merge adjacent same-style text pieces
        out = []
        for ln in lines:
            m = []
            for p in ln:
                if m and not isinstance(p, Box) and not isinstance(m[-1], Box) and m[-1][1] == p[1]:
                    m[-1] = (m[-1][0] + p[0], p[1])
                else:
                    m.append(p)
            out.append(m)
        return out

    def para(self, x, top, maxw, runs, lh, base_st=None):
        """Wrapped paragraph; returns its height."""
        lines = self.wrap(runs, maxw)
        for i, ln in enumerate(lines):
            self.line(x, top + i * lh, ln, lh, base_st)
        return len(lines) * lh

    def measure(self, runs, maxw, lh):
        return len(self.wrap(runs, maxw)) * lh

    # ---------- output ----------
    def svg(self, h, extra_css=""):
        h = round(h)
        head = fonts.font_face_css(self.used) + "".join(self.css) + extra_css
        title = f"<title>{esc(self.label)}</title>" if self.label else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{h}" viewBox="0 0 {self.W} {h}" '
                f'role="img" aria-label="{esc(self.label)}">{title}<style>{head}</style>'
                f'{"".join(self.parts)}</svg>')


def rich(text, st, strong):
    """Tiny markup: *emphasis* switches to the `strong` style."""
    runs = []
    for i, part in enumerate(re.split(r"\*", text)):
        if part:
            runs.append((part, strong if i % 2 else st))
    return runs
