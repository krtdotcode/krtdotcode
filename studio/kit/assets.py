"""Brand logos and icons, embedded so every plate is a single self-contained SVG.

Raster logos are resampled to ~3x their display size (sharp on hi-dpi, small on the wire); vector logos are
nested as <svg> with their ids prefixed so several can live in one document.
"""
import base64
import io
import os
import re
from functools import lru_cache

from PIL import Image

from .svg import num

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
BRAND = os.path.join(ASSETS, "brand")


def _path(rel):
    return os.path.join(BRAND, *rel.split("/"))


@lru_cache(maxsize=None)
def png_size(rel):
    with Image.open(_path(rel)) as im:
        return im.size


@lru_cache(maxsize=None)
def png_uri(rel, height, scale=3):
    """PNG resampled to `height * scale` px tall (never upscaled) and palette-quantised, as a data URI."""
    with Image.open(_path(rel)) as im:
        im = im.convert("RGBA")
        th = min(im.height, round(height * scale))
        if th < im.height:
            im = im.resize((round(im.width * th / im.height), th), Image.LANCZOS)
        im = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def png(cv, x, y, rel, height):
    w0, h0 = png_size(rel)
    w = height * w0 / h0
    cv.image(x, y, w, height, png_uri(rel, height))
    return w


@lru_cache(maxsize=None)
def _svg_source(rel):
    with open(_path(rel), encoding="utf-8") as fh:
        s = fh.read()
    s = re.sub(r"<\?xml.*?\?>|<!--.*?-->", "", s, flags=re.S)
    # inline Illustrator-style class rules (.st0{fill:..}) as attributes so classes cannot collide
    rules = dict(re.findall(r"\.([\w-]+)\s*\{([^}]*)\}", s))
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S)
    s = re.sub(r'\sclass="([\w-]+)"', lambda m: f' style="{rules.get(m.group(1), "").strip()}"', s)
    s = re.sub(r"\s+", " ", s).strip()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    inner = re.sub(r"^<svg[^>]*>|</svg>$", "", s).strip()
    return vb, inner


def svg_aspect(rel):
    vb = [float(v) for v in _svg_source(rel)[0].replace(",", " ").split()]
    return vb[2] / vb[3]


def svg(cv, x, y, rel, w=None, h=None):
    """Nest a vector logo at (x, y). Give width or height; the other follows the aspect ratio."""
    vb, inner = _svg_source(rel)
    a = svg_aspect(rel)
    if w is None:
        w = h * a
    if h is None:
        h = w / a
    p = cv.uid("v")
    inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', inner)
    inner = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m.group(1)})", inner)
    inner = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', inner)
    cv.add(f'<svg x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" viewBox="{vb}">{inner}</svg>')
    return w, h


@lru_cache(maxsize=None)
def si_path(slug):
    """Path data of a Simple Icons glyph (24x24 grid)."""
    with open(os.path.join(ASSETS, "icons", f"{slug}.svg"), encoding="utf-8") as fh:
        return re.search(r'<path d="([^"]+)"', fh.read()).group(1)


def si(cv, x, y, slug, size, color, under=""):
    cv.add(f'<svg x="{num(x)}" y="{num(y)}" width="{num(size)}" height="{num(size)}" viewBox="0 0 24 24">'
           f'{under}<path d="{si_path(slug)}" fill="{cv.col(color)}"/></svg>')


# ---------- tech marks used in experience chips (14px icon box) ----------
TECH = {  # label -> (kind, source, colour)
    "Claude": ("si", "claude", "#D97757"),
    "Hermes Agent": ("png", "tech/hermes-agent-{theme}.png", None),
    "AWS": ("svg", "tech/aws-{theme}.svg", None),
    "Supabase": ("si", "supabase", "#3FCF8E"),
    "TypeScript": ("si", "typescript", "#3178C6"),
    "Vercel": ("si", "vercel", "ink"),
    "FastAPI": ("si", "fastapi", "#009688"),
    "Next.js": ("si", "nextdotjs", "ink"),
    "PostgreSQL": ("si", "postgresql", "#4169E1"),
    "PyTorch": ("si", "pytorch", "#EE4C2C"),
    "NumPy": ("si", "numpy", "#4D77CF"),
    "Solidity": ("si", "solidity", "ink"),
    "and more": ("more", None, "muted"),
}


def tech_icon_width(label):
    return 20 if TECH[label][0] == "svg" else 14


def tech_icon(cv, x, cy, label, theme):
    """Draw a chip icon vertically centred on `cy`. Returns its width."""
    kind, src, color = TECH[label]
    if kind == "si":
        under = '<rect x="1.5" y="1.5" width="21" height="21" fill="#FFFFFF"/>' if label == "TypeScript" else ""
        si(cv, x, cy - 7, src, 14, color, under)
        return 14
    if kind == "png":
        cv.image(x, cy - 7, 14, 14, png_uri(src.format(theme=theme), 14, 3))
        return 14
    if kind == "svg":
        svg(cv, x, cy - 6, src.format(theme=theme), w=20, h=12)
        return 20
    # 'and more': a pixel ellipsis on the same 14px box, muted so it never competes with real logos
    c = cv.col(color)
    cv.add(f'<path d="M{num(x + 1)} {num(cy - 1.3)}h2.6v2.6h-2.6zM{num(x + 5.7)} {num(cy - 1.3)}h2.6v2.6h-2.6z'
           f'M{num(x + 10.4)} {num(cy - 1.3)}h2.6v2.6h-2.6z" fill="{c}"/>')
    return 14
