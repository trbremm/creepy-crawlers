"""Transient protection and confidence on learned sensorimotor contacts."""
import numpy as np
from .rare import Learner
from .sleep import Contacts

MODES = ("old", "protect", "discount", "uniform", "local", "shift")


class Tagged(Contacts):
    def __init__(self, board, mode):
        super().__init__(board)
        if mode not in MODES:
            raise ValueError(mode)
        self.mode = mode
        self.response = board["exception"]
        self.ttl = np.zeros(0, dtype=int)
        self.reading = False
        self.shield = self.ttl.copy()

    def update(self, history, motor, push):
        j = self.locate(history, motor)
        if len(self.ttl) < len(self.address):
            self.ttl = np.append(self.ttl, 0)
            self.shield = np.append(self.shield, 0)
        # Compare the incident projection with the contact before writing.
        residual = self.axis @ -push - self.rest[0, j]
        if np.sqrt(np.mean(residual**2)) > self.response["threshold"]:
            self.ttl[j] = self.response["lifetime"]
            index = (j+1) % len(self.ttl) if self.mode == "shift" else j
            self.shield[index] = self.ttl[j]
        super().update(history, motor, push)

    def effective(self):
        if self.mode in ("old", "discount"):
            return self.credit
        return np.where(self.shield[:, None] > 0, .09, self.credit)

    def maintain(self, heat, mode):
        actual = self.credit
        self.credit = self.effective()
        try:
            super().maintain(heat, mode)
        finally:
            self.credit = actual
        self.ttl = np.maximum(0, self.ttl-1)
        self.shield = np.maximum(0, self.shield-1)

    def prune(self):
        actual = self.credit
        self.credit = self.effective()
        keep = np.ones(len(actual), dtype=bool)
        k = int(len(actual)*self.cfg["trim"])
        keep[np.argsort(self.credit.mean(1), kind="stable")[:k]] = False
        super().prune()
        self.credit = actual[keep]
        self.ttl = self.ttl[keep]
        self.shield = self.shield[keep]

    def expense(self):
        return super().expense() + self.response["tag_heat"]*np.count_nonzero(self.ttl)

    def key(self, history, action):
        weights = super().key(history, action)
        if self.reading and self.mode not in ("old", "protect"):
            # Confidence affects motor prediction only. Keep address matching,
            # writing and the rehearsal query identical across readouts.
            mask = self.ttl > 0
            if self.mode in ("local", "shift"):
                weights[mask] **= 1+self.response["sharpness"]
            weights[mask] *= self.response["confidence"]
        return weights


class Student(Learner):
    def __init__(self, board, seed, mode):
        super().__init__(board, seed, "adaptive")
        self.tissue = Tagged(board, mode)

    def intend(self, *args, **kwargs):
        self.tissue.reading = True
        try:
            return super().intend(*args, **kwargs)
        finally:
            self.tissue.reading = False
