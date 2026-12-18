"""Infer a periodic pen-down/pen-up cycle from aligned binary strips."""
from itertools import groupby
from . import ink

# Rows are adjacent samples across the pen. Columns follow the guide.
# Synthetic teaching strips chosen to reproduce the original card pens.
PRACTICE = {
    "divider": ("##....##....##",),
    "trail": ("###.....###.....###", "###.....###.....###"),
}


def fit(rows):
    if not rows or len(rows) > 8 or any(row != rows[0] for row in rows):
        raise ValueError("Need a uniform band of ink")
    line = rows[0]
    if not line.startswith("#") or set(line) - set("#."):
        raise ValueError("Start on ink and mark paper with dots")
    runs = [len(list(g)) for _, g in groupby(line)]
    # The final run may be clipped by the edge. Require two complete cycles.
    if len(runs) < 5 or any(n != runs[i%2] for i,n in enumerate(runs[:-1])) or runs[-1] > runs[(len(runs)-1)%2]:
        raise ValueError("Need two consistent cycles and the next mark")
    return len(rows), runs[0], runs[1]


def draw(guide, practice=None):
    kind, path = guide
    width, down, up = fit((PRACTICE if practice is None else practice)[kind])
    return ink.path(path, width, stroke=ink.RED if kind == "trail" else ink.INK,
                    extra=f'stroke-dasharray="{down} {up}"')
