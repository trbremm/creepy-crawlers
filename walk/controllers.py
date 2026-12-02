"""Controllers for Walker2d-v5, all as flat parameter vectors (numpy only, for evolution strategies).
Common input: the scaled observation s (19 numbers, see sense()) and an optional command (target speed).

  cpg     CPG volume: K oscillators per joint (6 joints -> N = 6K units), each a phase rotating at a learned frequency.
          Units are coupled only along the body graph (hip-knee-foot within a leg, hip-hip across legs) at the same scale,
          and to the other scales of the same joint, with learned strengths and phase offsets.
          Feedback is local: a unit sees its own joint's angle and velocity, its own leg's foot contact, and the torso
          (height, pitch, pitch rate, forward speed) [+ command]. Feedback shifts the unit's phase rate and sets its amplitude.
          Action = tanh(linear map of all oscillator states (r cos phi, r sin phi) + bias). No direct sensor -> action path.
  cpgr    cpg plus a local reflex: each joint's torque also gets a linear function of that joint's own local feedback (the same
          7 signals its oscillators see), added before the tanh. 42 more parameters. Tests whether cpg fails for lack of a
          direct sensor -> action path.
  reflex  the reflex alone, no oscillators (42 weights + 6 biases): the control for cpgr.
  cpgfix  the same network with frequencies, coupling and feedback frozen at their random initial values; only the output map is trained.
  mlp     observation -> tanh hidden layer -> tanh action (the standard baseline), hidden size chosen to match cpg's parameter count.
  hyb     MLP + oscillator volume: an MLP (hidden 8) that sees the sensors and the oscillator states of a cpg core; see Hybrid.
  mlpbig  MLP with hidden 25: the equal-size control for hyb.
  sine    open-loop: each joint is a sum of H harmonics of one learned base frequency (amplitude, phase) plus an offset. No feedback.

Each class: n (number of trained parameters), init(rng) -> theta, reset(theta, rng), act(s, cmd) -> action in [-1, 1]^6."""
import numpy as np
DT = 0.008                      # Walker2d-v5 control step (s)
JOINTS = ['thigh_r', 'leg_r', 'foot_r', 'thigh_l', 'leg_l', 'foot_l']
NS = 19                         # scaled observation size


def sense(obs, contact):
    """Walker2d-v5 observation (17) + 2 foot-contact flags -> s (19):
    0 torso height - 1.25, 1 torso pitch, 2-7 joint angles, 8 forward speed / 3, 9 vertical speed / 3, 10 pitch rate / 5,
    11-16 joint velocities / 10, 17 right foot contact, 18 left foot contact."""
    s = np.empty(NS)
    s[0] = obs[0] - 1.25; s[1:8] = obs[1:8]; s[8:10] = obs[8:10] / 3; s[10] = obs[10] / 5; s[11:17] = obs[11:17] / 10; s[17:19] = contact
    return s


class MLP:
    def __init__(self, hidden=16, cmd=False):
        self.h, self.ni = hidden, NS + int(cmd); self.cmd = cmd
        self.shapes = [(hidden, self.ni), (hidden,), (6, hidden), (6,)]; self.n = sum(int(np.prod(s)) for s in self.shapes)

    def init(self, rng):
        W1 = rng.standard_normal((self.h, self.ni)) / np.sqrt(self.ni); W2 = rng.standard_normal((6, self.h)) * 0.1 / np.sqrt(self.h)
        return np.concatenate([W1.ravel(), np.zeros(self.h), W2.ravel(), np.zeros(6)])

    def reset(self, theta, rng=None):
        i = 0; P = []
        for s in self.shapes: k = int(np.prod(s)); P.append(theta[i:i + k].reshape(s)); i += k
        self.W1, self.b1, self.W2, self.b2 = P

    def act(self, s, cmd=0.0):
        x = np.append(s, cmd) if self.cmd else s
        return np.tanh(self.W2 @ np.tanh(self.W1 @ x + self.b1) + self.b2)


class Sine:
    def __init__(self, H=2, cmd=False):
        self.H = H; self.cmd = cmd; self.n = 1 + 6 * (2 * H + 1) + (2 if cmd else 0)

    def init(self, rng):
        th = np.concatenate([[0.0], rng.standard_normal(6 * 2 * self.H) * 0.3, np.zeros(6)])
        return np.concatenate([th, np.zeros(2)]) if self.cmd else th

    def reset(self, theta, rng=None):
        H = self.H; self.f0 = 1.5 * np.exp(theta[0])                       # base frequency, Hz (1.5 Hz at theta = 0)
        self.A = theta[1:1 + 12 * H].reshape(6, H, 2); self.c = theta[1 + 12 * H:7 + 12 * H]
        self.g = theta[7 + 12 * H:] if self.cmd else np.zeros(2); self.ph = 0.0

    def act(self, s, cmd=0.0):
        self.ph += 2 * np.pi * self.f0 * np.exp(self.g[0] * cmd) * DT      # the command can only change the frequency and a gain
        k = np.arange(1, self.H + 1) * self.ph
        return np.tanh((1 + self.g[1] * cmd) * (self.A[:, :, 0] @ np.cos(k) + self.A[:, :, 1] @ np.sin(k)) + self.c)


class CPG:
    """See the module docstring. K scales; scale k starts at base frequency F0 * 2**k Hz."""
    F0 = 1.0

    def __init__(self, K=2, cmd=False, train='all', frozen_seed=0, reflex=False, osc=True):
        self.K, self.N, self.cmd, self.train = K, 6 * K, cmd, train; self.reflex, self.osc = reflex, osc
        # directed edges (to i, from j) on the body graph, per scale, + between scales of the same joint
        body = [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3)]; E = []
        for k in range(K):
            for a, b in body: E += [(6 * k + a, 6 * k + b), (6 * k + b, 6 * k + a)]
        for j in range(6):
            for k in range(K - 1): E += [(6 * k + j, 6 * (k + 1) + j), (6 * (k + 1) + j, 6 * k + j)]
        self.E = np.array(E); self.nE = len(E)
        # local feedback: per unit, indices into s (own angle, own velocity, own-leg contact, torso height, pitch, pitch rate, forward speed)
        self.nf = 7 + int(cmd)
        self.fidx = np.array([[2 + j, 11 + j, 17 + (j >= 3), 0, 1, 10, 8] for _ in range(K) for j in range(6)])
        N = self.N
        self.core_shapes = [('logw', (N,)), ('cw', (self.nE,)), ('cpsi', (self.nE,)), ('Fp', (N, self.nf)), ('Fr', (N, self.nf)), ('br', (N,))]
        self.out_shapes = [('A', (6, 2 * N)), ('c', (6,))]
        self.ncore = sum(int(np.prod(s)) for _, s in self.core_shapes); self.nout = sum(int(np.prod(s)) for _, s in self.out_shapes)
        self.n = self.nout + (self.ncore if train == 'all' else 0)
        if reflex: self.n += 6 * self.nf
        if not osc: self.n = 6 * self.nf + 6
        if train != 'all': self.core0 = self._core_init(np.random.default_rng(10_000 + frozen_seed))

    def _core_init(self, rng):
        N = self.N
        return np.concatenate([rng.standard_normal(N) * 0.2, rng.standard_normal(self.nE) * 0.5, rng.uniform(-np.pi, np.pi, self.nE),
                               rng.standard_normal(N * self.nf) * 0.5, rng.standard_normal(N * self.nf) * 0.5, np.zeros(N)])

    def init(self, rng):
        out = np.concatenate([rng.standard_normal(6 * 2 * self.N) * 0.1, np.zeros(6)])
        th = np.concatenate([self._core_init(rng), out]) if self.train == 'all' else out
        if not self.osc: return np.zeros(self.n)                      # reflex only: R (6, nf) then bias c
        return np.concatenate([th, np.zeros(6 * self.nf)]) if self.reflex else th   # the reflex starts at zero

    def reset(self, theta, rng=None):
        self.R = None
        if not self.osc:
            self.R = theta[:6 * self.nf].reshape(6, self.nf); self.c = theta[6 * self.nf:]; return
        if self.reflex: theta, self.R = theta[:-6 * self.nf], theta[-6 * self.nf:].reshape(6, self.nf)
        core, out = (theta[:self.ncore], theta[self.ncore:]) if self.train == 'all' else (self.core0, theta)
        i = 0
        for name, s in self.core_shapes: k = int(np.prod(s)); setattr(self, name, core[i:i + k].reshape(s)); i += k
        self.A = out[:6 * 2 * self.N].reshape(6, 2 * self.N); self.c = out[6 * 2 * self.N:]
        self.w0 = 2 * np.pi * self.F0 * np.repeat(2.0 ** np.arange(self.K), 6) * np.exp(self.logw)       # rad/s
        self.phi = np.zeros(self.N) if rng is None else rng.uniform(-0.1, 0.1, self.N)
        self.phi[3:6] += np.pi                                                                           # legs start in antiphase (scale 0)

    def act(self, s, cmd=0.0):
        f = s[self.fidx]
        if self.cmd: f = np.concatenate([f, np.full((self.N, 1), cmd)], 1)
        refl = 0.0 if self.R is None else (self.R * f[:6]).sum(1)            # rows 0-5 of f are the six joints' local signals
        if not self.osc: return np.tanh(refl + self.c)
        i, j = self.E[:, 0], self.E[:, 1]
        coup = np.zeros(self.N); np.add.at(coup, i, self.cw * np.sin(self.phi[j] - self.phi[i] - self.cpsi))
        rate = self.w0 * (1 + np.tanh((self.Fp * f).sum(1))) + 2 * np.pi * coup    # feedback can stop a unit or double its rate
        self.phi = self.phi + rate * DT
        r = 1 / (1 + np.exp(-(self.br + (self.Fr * f).sum(1)))) * 2               # amplitude in (0, 2), 1 at rest
        self.z = z = np.concatenate([r * np.cos(self.phi), r * np.sin(self.phi)])
        return np.tanh(self.A @ z + self.c + refl)


class Hybrid:
    """MLP + oscillator volume. The oscillator core (frequencies, coupling, local feedback: exactly cpg's core) runs as in cpg;
    an MLP sees the 19 sensor values AND the 2N oscillator states and outputs the torques. The MLP can use the rhythm or ignore it.
    mute = True feeds zeros in place of the oscillator states (the ablation: how much does the trained controller rely on them?)."""
    def __init__(self, hidden=8, K=2, cmd=False):
        self.core = CPG(K, cmd); self.nz = 2 * self.core.N; self.mlp = MLP(hidden, cmd); self.cmd = cmd; self.mute = False
        self.mlp.ni += self.nz; self.mlp.shapes[0] = (hidden, self.mlp.ni); self.mlp.n = sum(int(np.prod(s)) for s in self.mlp.shapes)
        self.n = self.core.ncore + self.mlp.n

    def init(self, rng):
        return np.concatenate([self.core._core_init(rng), self.mlp.init(rng)])

    def reset(self, theta, rng=None):
        nc = self.core.ncore; self.core.reset(np.concatenate([theta[:nc], np.zeros(self.core.nout)]), rng); self.mlp.reset(theta[nc:])

    def act(self, s, cmd=0.0):
        self.core.act(s, cmd); z = np.zeros(self.nz) if self.mute else self.core.z
        x = np.concatenate([s, z, [cmd]]) if self.cmd else np.concatenate([s, z])
        m = self.mlp; return np.tanh(m.W2 @ np.tanh(m.W1 @ x + m.b1) + m.b2)


def make(kind, cmd=False, K=2, seed=0):
    if kind == 'cpg': return CPG(K, cmd)
    if kind == 'cpgr': return CPG(K, cmd, reflex=True)
    if kind == 'reflex': return CPG(K, cmd, osc=False)
    if kind == 'cpgfix': return CPG(K, cmd, train='out', frozen_seed=seed)
    if kind == 'sine': return Sine(2, cmd)
    if kind == 'hyb': return Hybrid(8, K, cmd)
    if kind == 'mlpbig': return MLP(25, cmd)           # the equal-size control for hyb (656 against 662 parameters)
    if kind == 'mlp':
        target = CPG(K, cmd).n; ni = NS + int(cmd); h = max(1, round((target - 6) / (ni + 7)))
        return MLP(h, cmd)
    raise ValueError(kind)


if __name__ == '__main__':
    for kind in ('cpg', 'cpgr', 'reflex', 'cpgfix', 'mlp', 'sine', 'hyb', 'mlpbig'):
        for cmd in (False, True):
            c = make(kind, cmd); th = c.init(np.random.default_rng(0)); c.reset(th, np.random.default_rng(0))
            a = [c.act(np.zeros(NS), 0.5) for _ in range(3)][-1]
            print(f'{kind:7s} cmd={cmd!s:5s} trained parameters {c.n:4d}', '| hidden' if kind == 'mlp' else '', getattr(c, 'h', ''), '| action', np.round(a, 2))
