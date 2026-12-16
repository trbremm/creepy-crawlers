"""Run the unchanged inspection assay with local regulation of transmission."""
from pathlib import Path
import sys
from .reinforcers import run, worker

GOAL = "Let's try it. Let Frankenbolt self-regulate his criticality and run the same experiment again. Why do I keep thinking of harmonics and moire"
STUDY = (GOAL,"Same stress flow strip with a feedback loop","regulation",
         "Measure gain convergence, sensitivity under load and inspection after reversal")


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False,study=STUDY)


def verify(folder):
    return run(Path(folder),True,study=STUDY)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2]=="tail",stress="regulation")
