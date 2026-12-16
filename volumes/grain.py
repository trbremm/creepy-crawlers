"""Oriented predictive contacts. The two faces carry change and elapsed time."""
import numpy as np
from .foresight import Bridge
from .oriented import Tissue


class Grain(Bridge):
    def __init__(self, board, seed):
        super().__init__(board, seed)
        self.board = board
        self.layers = [self.tissue]
        self.decode = np.linalg.pinv(self.tissue.axis)
        self.previous = None

    def start(self):
        # The doorway resets the odometer and the short-lived pairing trace.
        self.distance = 0
        self.previous = None

    def contact(self, motor):
        h = self.stationary.copy()
        # Continuous quadrature odometry, independent of strip size and polarity.
        h[0] = .08*np.array([np.sin(self.distance), np.cos(self.distance)])
        h[1] = .08*np.array([np.sin(.41*self.distance), np.cos(.41*self.distance)])
        return h, motor

    def impulse(self, needs, polarity):
        # A local slope transducer, projected on the dock's two motor sheets.
        # Neither the upcoming seam nor the desired direction enters this port.
        axis = self.tissue.axis
        sensory = axis @ np.array([polarity, -polarity])
        load = sensory * (axis @ needs)
        pressure = np.stack([-load, load])
        active = self.rng.normal(0, .35, pressure.shape)
        for _ in range(6):
            spread = active @ self.links.T
            active = np.tanh(pressure + .55*spread - .4*spread[::-1])
        return active.mean(axis=1) @ self.motors

    def forecast(self, cue):
        # The highest surviving contact exposes its own learned time.
        # Lower contacts are left in place when a pair coalesces.
        key = self.tissue.key(*cue)
        for level in reversed(range(len(self.layers))):
            even, odd = np.einsum("i,kij->kj", key, self.layers[level].rest)
            clock, strength = self.decode @ (even - odd)
            if strength > .40:
                span = max(1, round(float(clock / strength)))
                change = self.decode @ (even + odd) / strength
                return level, span, change
        return 0, 1, None

    def launch(self, needs, polarity):
        request = self.impulse(needs, polarity)
        cue = self.contact(self.motors[int(request[0] > 0)])
        level, span, prediction = self.forecast(cue)
        self.pending = (cue, level, span, prediction, needs.copy())
        return dict(request=request.tolist(), level=level, span=span,
                    prediction=None if prediction is None else prediction.tolist())

    def imprint(self, level, cue, change, duration, weight=1.):
        if level == len(self.layers):
            self.layers.append(Tissue(self.board))
        self.layers[level].write(cue[0], [cue[1]], [[change, [duration, weight]]])

    def listen(self, needs, elapsed, mode):
        cue, level, span, predicted, before = self.pending
        change = before - needs
        self.distance += elapsed
        error = None if predicted is None else float(np.linalg.norm(change - predicted))
        event = dict(error=error, joined=0, erased=False)
        if predicted is None or elapsed != span or error > .026:
            self.previous = None
            if level == 0:
                self.imprint(0, cue, change, elapsed)
            elif mode != "keep":
                # Depress just the failed parent's contact by a zero load.
                self.imprint(level, cue, np.zeros(2), 0, 0.)
                event["erased"] = True
            return event

        # Only actual adjacent, confirmed forecasts with the same efference
        # can reinforce a parent. No measured future is used in the sum.
        pair = self.previous
        if mode != "single" and pair is not None and np.array_equal(pair[0][1], cue[1]):
            left, height, duration, first = pair
            self.imprint(max(height,level)+1, left, first + predicted, duration+span)
            self.previous = None
            event["joined"] = duration+span
        else:
            self.previous = cue, level, span, predicted
        return event
