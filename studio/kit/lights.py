"""'City lights' motion for the contribution grid.

Every lit square is a window: ~40% stay steady, ~45% breathe slowly, ~15% flicker now and then.
Periods divide 12 s so the grid loops seamlessly; negative delays mean it is already 'live' at load.
Assignment is seeded by the cell's date, so a given day keeps its behaviour from one daily build to the next.
"""
import random

CSS = ("@keyframes twA{0%,100%{opacity:1}50%{opacity:.42}}@keyframes twB{0%,100%{opacity:1}50%{opacity:.68}}"
       "@keyframes fl{0%,86%,100%{opacity:1}87%{opacity:.12}88.5%{opacity:1}89.6%{opacity:.3}91%{opacity:1}}"
       ".twA,.twB{animation-iteration-count:infinite;animation-timing-function:ease-in-out}"
       ".twA{animation-name:twA}.twB{animation-name:twB}"
       ".fl{animation:fl 12s linear infinite}"
       "@media (prefers-reduced-motion:reduce){.twA,.twB,.fl{animation:none}}")


def assign(date, level):
    """Motion spec for one cell: None (steady) or (class, period s, delay s)."""
    if level == 0:
        return None
    rnd = random.Random(f"city-lights:{date}")
    r = rnd.random()
    if r < .40:
        return None
    if r < .85:
        per = rnd.choice([6, 12])
        return ("twA" if rnd.random() < .55 else "twB", per, round(rnd.random() * per, 2))
    return ("fl", 12, round(rnd.random() * 12, 2))
