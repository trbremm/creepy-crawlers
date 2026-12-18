"""Experimental associative field and a delayed binary Chorus port. No world generator."""
import numpy as np
from .chorus_arrow import layered


def develop(episodes):
    # Hebbian contact on coactivation. No function labels or program indices.
    n = episodes.shape[1]
    tissue = np.zeros((n, n, n, n), bool)
    x = np.arange(n)
    for y in episodes:
        tissue[x[:, None], y[:, None], x, y] = True
    return tissue


class Field:
    def __init__(self, tissue):
        self.links = tissue
        self.n = len(tissue)
        self.lock = None
        self.live = np.ones((self.n, self.n), bool)

    def focus(self, allowed=None):
        strength = self.live.sum(1)
        if not strength.all():
            return None
        if allowed is not None:
            strength[~allowed] = 0
        return int(strength.argmax()) if strength.max() > 1 else None

    def observe(self, x, y):
        self.live &= self.links[x, y]
        self.live[x] &= np.arange(self.n) == y

    def read(self):
        return np.where(self.live.sum(1) == 1, self.live.argmax(1), -1)

    def tick(self, sender=None, pulse=None):
        # Shared wiring: bisect the strongest active row. No timing side channel.
        x = self.focus() if self.lock is None else self.lock
        if x is None:
            return False
        self.lock = x
        group = self.live[x]
        upper = group.cumsum() > group.sum() // 2
        if sender is not None:
            pulse = bool((sender.live[x] & upper).any())
        group &= upper == pulse
        if group.sum() == 1:
            self.observe(x, group.argmax())
            self.lock = None
        return pulse

    def emit(self, width=12):
        if not (self.live.sum(1) == 1).all():
            raise ValueError("unresolved field")
        echo = Field(self.links)
        return np.array([echo.tick(sender=self) for _ in range(width)], bool)

    def receive(self, bits):
        for pulse in bits:
            self.tick(pulse=pulse)
        return self


class Wire:
    """One sign per tick. Learn a delayed tap from independent random noise."""
    def __init__(self, board, delay=5):
        self.board = board
        self.delay = delay
        idx, w, layer, mask = layered(board, 4, "arrow")
        self.pick = layer > 0
        self.w = np.zeros((len(idx), len(idx)))
        self.w[np.arange(len(idx))[:, None], idx] = w
        self.cut = self.w * (layer[:, None] == layer)
        self.inp = board["inp"] * mask
        self.inp /= self.inp[mask > 0].std()
        self.seed = board["card"]["seed"]
        rng = np.random.default_rng([self.seed, 278])
        bits = rng.integers(2, size=(256, 40)).astype(bool)
        states = self.flow(bits, 0)[:, 10:].reshape(-1, self.pick.sum())
        target = (2.*bits[:, 10-delay:40-delay]-1).ravel()
        z = np.column_stack((states, np.ones(len(target))))
        a = z.T @ z
        self.tap = np.linalg.solve(a + np.eye(len(a))*1e-4*np.trace(a)/len(a), z.T @ target)

    def flow(self, bits, trial, cut=False, restart=False):
        rng = np.random.default_rng([self.seed, 279, trial])
        x = np.zeros((len(bits), len(self.w)))
        weights = self.cut if cut else self.w
        trace = []
        for t, bit in enumerate(bits.T):
            if restart and t == bits.shape[1]//2:
                import json
                state = json.dumps(rng.bit_generator.state)
                x = np.frombuffer(x.tobytes(), dtype=x.dtype).reshape(x.shape)
                rng = np.random.default_rng()
                rng.bit_generator.state = json.loads(state)
            noise = self.board["card"]["noise"] * rng.standard_normal(x.shape)
            drive = self.board["bias"] + .6*(2.*bit[:, None]-1)*self.inp + noise
            x = np.tanh(1.5*(x @ weights.T) + drive)
            trace.append(x[:, self.pick])
        return np.stack(trace, 1)

    def send(self, packet, trial, **kwargs):
        rng = np.random.default_rng([self.seed, 280, trial])
        flank = rng.integers(2, size=(len(packet), 16+self.delay)).astype(bool)
        bits = np.column_stack((flank[:, :16], packet, flank[:, 16:]))
        received = self.flow(bits, trial, **kwargs)[:, 16+self.delay:]
        return received @ self.tap[:-1] + self.tap[-1] > 0

