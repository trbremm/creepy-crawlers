"""Run the original strip, then record a later unseen examination."""
from .dispute_train import ROOT as PRIOR, FRESH as OLD, recipe as parent
from .sleep_train import train, OUT
from .reinforcers import schedule
from mendel import sleep_split

ROOT = OUT/"competition"
FRESH = tuple((i,i%2) for i in range(1651,1659))
REPEAT = OLD[:4]


def recipe():
    return sleep_split.write(parent())


class Exam:
    @staticmethod
    def extra(seed):
        # Same booth assignment, different permutations. Drain the last
        # three pending outcomes with three additional unscored visits.
        shuffled = list(schedule(seed+20000))
        return shuffled[:72]+shuffled[144:219]

    @staticmethod
    def second(i):
        return i>=360


if __name__=="__main__":
    path = ROOT/"checkpoints"
    path.mkdir(exist_ok=True,parents=True)
    train(path,FRESH+REPEAT,recipe(),continuation=Exam)
