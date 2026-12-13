"""One independent frozen clock. Call step once per incoming sensory tick."""
import json
from math import exp
from pathlib import Path


def logistic(x):
    return 1/(1+exp(-max(-30,min(30,x))))


class Clock:
    def __init__(self, weights):
        phase,self.bias,self.onset,self.memory=weights
        self.phase=logistic(phase)
        self.last=None
        self.history=0.
        self.value=None

    def step(self, want):
        change=abs(want-self.last) if self.last is not None else 0.
        self.history=.875*self.history+change
        self.phase+=logistic(self.bias+self.onset*change+self.memory*self.history)
        fire=self.phase>=1
        if fire:
            self.phase-=1
        fire=fire or self.last is None
        if fire:
            self.value=want
        self.last=want
        return self.value,fire


def load_pair(seed, mixed=False):
    tag='mixed' if mixed else 'clock'
    path=Path(__file__).with_name(f'{tag}{seed}.json')
    return tuple(Clock(row) for row in json.loads(path.read_text())['theta'])
