"""Font metrics and per-plate WOFF2 subsetting.

Both typefaces are monospaced, so layout is exact: every glyph advance comes straight from the font's
hmtx table. Each plate embeds only the glyphs it actually draws (typically 2-6 KB per face).
"""
import base64
import io
import os
from functools import lru_cache

from fontTools import subset
from fontTools.ttLib import TTFont

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")

# key -> (file, css family, weight, italic)
FACES = {
    "dm":  ("DepartureMono-Regular.woff2", "D", 400, False),   # pixel display face (labels, numbers)
    "jb":  ("JetBrainsMono-Regular.woff2", "J", 400, False),   # body text
    "jb5": ("JetBrainsMono-Medium.woff2",  "J", 500, False),
    "jb7": ("JetBrainsMono-Bold.woff2",    "J", 700, False),
    "jbi": ("JetBrainsMono-Italic.woff2",  "J", 400, True),
}
STACKS = {"D": "D,J,ui-monospace,monospace", "J": "J,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"}


class Face:
    def __init__(self, key):
        self.key = key
        self.file, self.family, self.weight, self.italic = FACES[key]
        self.font = TTFont(os.path.join(FONT_DIR, self.file))
        upm = self.font["head"].unitsPerEm
        self.cmap = self.font.getBestCmap()
        hmtx = self.font["hmtx"]
        self.adv = {cp: hmtx[g][0] / upm for cp, g in self.cmap.items()}
        hhea = self.font["hhea"]
        self.asc = hhea.ascent / upm
        self.desc = -hhea.descent / upm

    def has(self, ch):
        return ord(ch) in self.cmap


@lru_cache(maxsize=None)
def face(key):
    return Face(key)


def resolve(key, ch):
    """Face that will actually draw `ch` (CSS falls back D -> J for glyphs Departure Mono lacks)."""
    if face(key).has(ch):
        return key
    if key == "dm" and face("jb").has(ch):
        return "jb"
    raise ValueError(f"no glyph for {ch!r} (U+{ord(ch):04X}) in {key}")


def advance(key, ch):
    k = resolve(key, ch)
    return face(k).adv[ord(ch)]


@lru_cache(maxsize=None)
def _subset(key, chars):
    f = face(key)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = []          # no ligatures/contextual alternates: what we measure is what renders
    opts.hinting = False
    opts.desubroutinize = True
    opts.name_IDs = []
    opts.notdef_outline = True
    font = TTFont(os.path.join(FONT_DIR, f.file))
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=[ord(c) for c in chars])
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return buf.getvalue()


def font_face_css(used):
    """@font-face rules for the glyphs used in one SVG. `used` maps face key -> set of characters."""
    rules = []
    for key in FACES:
        chars = used.get(key)
        if not chars:
            continue
        f = face(key)
        data = base64.b64encode(_subset(key, "".join(sorted(chars)))).decode()
        style = "font-style:italic;" if f.italic else ""
        rules.append(f"@font-face{{font-family:{f.family};font-weight:{f.weight};{style}"
                     f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return "".join(rules)
