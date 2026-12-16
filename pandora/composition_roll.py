"""Rolling warmup for the composition school."""
from pathlib import Path
from .composition import GOAL,run


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,warm=True)


def verify(folder):
    return run(Path(folder),True,True)
