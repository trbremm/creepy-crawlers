"""Event-aligned angular interference. Each depth has its own deformable ring."""
import numpy as np
from .overlap import Ring


def paths(node, depth, history=()):
    actions = history + (node["action"],)*node.get("span", 1)
    if not depth:
        yield node["acceleration"], actions
    else:
        for child in node["children"]:
            yield from paths(child, depth-1, actions)


class Present(Ring):
    def __init__(self, board, state=None):
        super().__init__(board["overlap"])
        self.cfg = board["horizon"]
        self.lags = np.cumsum([1]+self.cfg["spans"]).tolist()
        self.weights = np.arange(1., len(self.lags)+1)**-self.cfg["exponent"]
        self.weights /= self.weights.sum()
        self.decay = np.array(self.cfg["decay"])[:, None]
        self.bend = np.zeros((len(self.lags), self.basis.shape[1]))
        self.rest = self.bend.copy()
        self.pending = {}
        if state:
            self.bend[:] = state["bend"]
            self.rest[:] = state["rest"]
            self.pending = state["pending"]

    def save(self):
        return dict(bend=self.bend.tolist(), rest=self.rest.tolist(), pending=self.pending.copy())

    def surface(self, vectors):
        z = np.array([complex(*v) for v in vectors])
        harmonics = abs(z)[:, None]*np.exp(1j*np.angle(z)[:, None]*self.orders)
        return np.real(harmonics @ self.basis)

    def match(self, root, depth, delivered):
        vectors, actions = zip(*paths(root, depth))
        error = np.mean(np.sum((np.array(actions)-delivered)**2, axis=2), axis=1)
        # Attenuate all branches on mismatch, including when none fit.
        confidence = 1/(1+error/self.drive**2)
        return np.mean(self.surface(vectors)*confidence[:, None], axis=0), float(min(error)**.5)

    def step(self, frame, signals, drive):
        self.drive = drive
        t = frame["t"]
        rows = {r["t"]:r for r in frame["history"]}
        matches = []
        for end, past in frame["returns"]:
            for d, lag in enumerate(self.lags):
                start, target = end-2*lag, end-lag
                key = str(start)
                if key not in self.pending:
                    continue
                future = self.pending[key]
                actual = self.surface([rows[target]["acceleration"]])[0]
                actions = [rows[i]["delivered"] for i in range(start, end)]
                f, df = self.match(future, d, actions[:lag])
                b, db = self.match(past, d, actions[lag:][::-1])
                # Local signed coincidence of the two residuals at the same site.
                load = np.tanh((f-actual)/self.scale)*np.tanh((b-actual)/self.scale)
                self.bend[d] = self.decay[d]*self.bend[d]+(1-self.decay[d])*load
                self.rest[d] += self.cfg["yield_rate"]*(self.bend[d]-self.rest[d])
                matches.append(dict(start=start, target=target, end=end, depth=d,
                                    action_rms=[df,db], rms=float(np.mean(load**2)**.5)))
                if d == len(self.lags)-1:
                    del self.pending[key]
        self.pending[str(t)] = frame["roots"][1]
        a, b = [self.route(r, s) for r,s in zip(frame["roots"],signals,strict=True)]
        carrier = np.real((a+b)/2 @ self.basis)

        def read(shape):
            field = self.scale*np.tanh(carrier*(1+self.cfg["gain"]*shape)/self.scale)
            z = 2*np.mean(field*self.basis[0].conj())
            return [float(z.real),float(z.imag)]

        shape = (self.bend+self.rest)/2
        pulse = read(self.weights @ shape)
        probes = dict(cut=read(0), noRest=read(self.weights @ self.bend/2),
                      restOnly=read(self.weights @ self.rest/2),
                      shifted=read(self.weights @ np.roll(shape,len(carrier)//4,axis=1)),
                      uniform=read(shape.mean(axis=0)), reversed=read(self.weights[::-1] @ shape),
                      restored=pulse)
        return dict(pulse=pulse, probes=probes, matches=matches,
                    rest_rms=np.sqrt(np.mean(self.rest**2,axis=1)).tolist())

