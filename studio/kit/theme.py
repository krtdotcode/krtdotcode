"""Design tokens: colours per theme, plate widths per viewport, and the shared type scale."""
from .svg import St

THEMES = {
    "light": {
        "canvas": "#FFFFFF", "panel": "#F6F8FA", "ink": "#14171B", "muted": "#57606A", "faint": "#8C959F",
        "line": "#D0D7DE", "soft": "#E4E8EC", "accent": "#0E7A43", "accent_ink": "#FFFFFF",
        "accent_dim": "#ABD0BD",   # accent at 35% over canvas
        "dot0": "#EBEEF1",
    },
    "dark": {
        "canvas": "#0D1117", "panel": "#11171E", "ink": "#E6EDF3", "muted": "#9AA3AD", "faint": "#6E7681",
        "line": "#30363D", "soft": "#1F262E", "accent": "#3DD68C", "accent_ink": "#0D1117",
        "accent_dim": "#1C503C",   # accent at 32% over canvas
        "dot0": "#161C23",
    },
}

# Plate widths. README images are shown at width=100%, so each plate scales with GitHub's content column;
# the <picture> media queries (see readme.py) pick the variant whose scale stays close to 1.
VIEWPORTS = {"desktop": 840, "medium": 600, "compact": 360}

PANE = {  # pane padding (top, sides, bottom) and title-label inset
    "desktop": dict(pt=32, px=24, pb=24, lab=18),
    "medium":  dict(pt=30, px=20, pb=22, lab=14),
    "compact": dict(pt=28, px=14, pb=18, lab=10),
}
INSET = 4          # pane outer edge from the plate edge (room for the 5px corner squares)
PLATE_PAD = 12     # plate padding above/below its pane

# type scale
LABEL = St("dm", 11, "faint", .55)          # uppercase pixel labels
BODY = St("jb", 13, "muted")
STRONG = St("jb5", 13, "ink")
