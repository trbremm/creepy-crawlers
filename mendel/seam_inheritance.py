"""Experimental inheritance on the fixed, ordered T1 seam founder."""
from . import seams


def write(signs):
    return dict(format="t1-seam-inheritance-v1", founder=seams.write(), signs=list(signs))


def grow(gene):
    if (type(gene) is not dict or set(gene) != {"format", "founder", "signs"}
            or gene["format"] != "t1-seam-inheritance-v1"):
        raise ValueError("unsupported inheritance genome")
    board = seams.grow(gene["founder"])
    signs = gene["signs"]
    if (type(signs) is not list or len(signs) != len(board["bonds"])
            or any(type(s) is not int or s not in (-1, 1) for s in signs)):
        raise ValueError("expected one integer polarity per founder bond")
    board["polarity"]["initial"] = signs.copy()
    return board
