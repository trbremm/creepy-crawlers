"""Same two changing booths, same steady route, no dedicated reinforcement channels."""
from pathlib import Path
import sys
from .reinforcers import run, worker

GOAL = "Let's try it. Remove the dedicated reinforcers and let changes in stress directly modulate plasticity. Run the same experiment again."
STUDY = (GOAL,"Criticality flow","stress_flow",
         "Measure direct stress modulation and transmission below, at and above unit gain")


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False,study=STUDY)


def verify(folder):
    return run(Path(folder),True,study=STUDY)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2]=="tail",stress=True)
