"""Competing arrival and continuation sheets in front of the learned dock port."""
import numpy as np
from .foresight import Bridge


class Look(Bridge):
    def cue(self, needs):
        history = self.stationary.copy()
        # Two analogue body receptors on one pair of the inherited contacts.
        history[0] = np.asarray(needs) * .15
        return history

    def choose(self, needs, cut=None):
        t = self.tissue
        drive = t.axis @ needs
        cue = self.cue(needs[::-1] if cut == "swap" else needs)
        pressure = []
        for port in self.motors:
            even, odd = np.einsum("i,kij->kj", t.key(cue, port), t.rest)
            relief, familiar = even + odd, even - odd
            if cut == "empty":
                relief.fill(0)
                familiar.fill(0)
            # At a fresh contact, the whole load might be relieved.
            # Familiarity replaces this initial excitation with experienced relief.
            pressure.append((drive - familiar + relief) * drive)
        activity = self.rng.normal(0, .35, (2, len(drive)))
        for _ in range(6):
            spread = activity @ self.links.T
            activity = np.tanh(pressure + .55 * spread - .4 * spread[::-1])
        signal = activity.mean(axis=1) @ self.motors
        return dict(field=activity.mean(axis=1).tolist(), depth=int(signal[0] > 0))

    def observe(self, needs, depth, final):
        self.tissue.write(self.cue(needs), [self.motors[depth]], [[needs - final, needs]])
