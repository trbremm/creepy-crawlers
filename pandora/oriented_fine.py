"""Matched higher-frequency founder."""
from pathlib import Path
from .oriented import GOAL,run


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,fine=True)


def verify(folder):
    return run(Path(folder),True,True)
