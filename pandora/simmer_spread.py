"""Follow-up with lateral coupling between candidate addresses."""
from pathlib import Path
from .simmer_grids import GOAL,run


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,spread=True)


def verify(folder):
    return run(Path(folder),True,True)
