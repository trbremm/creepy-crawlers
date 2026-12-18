"""Independent random pulse school. No relation labels reach the tap."""
import json
import numpy as np
from .relay_transfer import schools
from .relation_relay import sample, examine, Field, Wire, develop, chorus


class Slow(Wire):
    def __init__(self, board, span):
        self.span = span
        super().__init__(board)
        rng = np.random.default_rng([self.seed, 281])
        clean = rng.integers(2, size=(256, 12)).astype(bool)
        drive = np.repeat(clean, span, axis=1)
        # One random inversion or none per symbol, including adjacent symbols.
        errors = rng.integers(span+1, size=clean.shape)
        drive ^= (errors[:, :, None] == np.arange(span)).reshape(drive.shape)
        states = self.responses(drive, 4)
        z = np.column_stack((states.reshape(-1, self.pick.sum()), np.ones(clean.size)))
        a = z.T @ z
        self.tap = np.linalg.solve(a + np.eye(len(a))*1e-4*np.trace(a)/len(a),
                                   z.T @ (2.*clean.ravel()-1))

    def responses(self, bits, trial):
        rng = np.random.default_rng([self.seed, 282, trial])
        flank = rng.integers(2, size=(len(bits), 16+self.delay)).astype(bool)
        stream = np.column_stack((flank[:, :16], bits, flank[:, 16:]))
        return self.flow(stream, trial)[:, 15+self.span+self.delay::self.span]

    def send(self, packet, trial):
        return self.responses(packet, trial) @ self.tap[:-1] + self.tap[-1] > 0


def run(seed):
    train, truth = sample(seed)
    tissue = [develop(train[g]) for g in schools(train)]
    source = [examine(tissue[0], row.__getitem__)[0] for row in truth]
    results = []
    for span, cls in [(1, Wire), (3, Slow), (5, Slow)]:
        fields = source
        kept = np.ones(len(truth), bool)
        rows = []
        for hop in (1,2):
            s = seed+100*(hop-1)
            board = chorus.grow(chorus.write(points=600, seed=s, arms=["fixed"]))
            wire = cls(board) if span == 1 else cls(board, span)
            packet = np.array([f.emit() for f in fields])
            drive = np.repeat(packet, span, axis=1)
            # Cycle over tick positions and invert one sign after emission.
            index = np.arange(len(drive))
            drive[index, (index+hop) % drive.shape[1]] ^= True
            response = wire.send(drive, hop)
            fields = [Field(tissue[hop]).receive(p) for p in response]
            kept &= np.array([np.array_equal(f.read(), row) for f,row in zip(fields,truth)])
            rows.append(dict(hop=hop, errors=int((packet != response).sum()),
                             preserved=int(kept.sum())))
        results.append(dict(seed=seed, span=span, trials=len(truth), rows=rows))
    return results


if __name__ == "__main__":
    print(json.dumps([r for s in (74,75,76) for r in run(s)], indent=2))
