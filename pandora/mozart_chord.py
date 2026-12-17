"""Three independent local responses. Only the offline observer sees class labels."""
from itertools import product
import numpy as np
import torch

from mozart import phasors
from pandora.mozart import strip, warm, WINDOW


def sweep(common=False):
    """Sensory delays in ticks. Label +1 means equal adjacent steps modulo 16."""
    if common:
        return np.array([[0, 0, 0], [8, 8, 8]]), np.array([1, -1])
    rows = np.array([(a, (a+d) % 16, (a+2*d+8*q) % 16, 1-2*q)
                     for a, d, q in product(range(16), range(16), range(2))])
    return rows[:, :3], rows[:, 3]


@torch.no_grad()
def sender(seed):
    ring = strip(7, seed, 1.)
    h = warm(ring, 7)[:1]
    out = ring.arrows(h)
    tape = []
    for _ in range(WINDOW+15):
        tape.append(out[0, -1].clone())
        h, out = ring.step(h, out[:, -1:])
    return torch.stack(tape)


@torch.no_grad()
def responses(seed, tape, gain):
    """Four initial states by 16 delays plus a closed twin, one physical region."""
    ring = strip(7, seed, 1.)
    h = warm(ring, 7).repeat_interleave(17, 0)
    out = ring.arrows(h)
    delay = torch.arange(16)
    traces = np.empty((4, 17, 2*WINDOW))
    for t in range(2*WINDOW):
        field = out[:, -1].reshape(4, 17, 2).clone()
        if t < WINDOW:
            field[:, :16] += gain*tape[t+15-delay]
        h, out = ring.step(h, field.reshape(-1, 1, 2))
        traces[:, :, t] = out[:, 4, 0].reshape(4, 17).numpy()
    # No state crosses between receivers. Cache only completed local trajectories.
    delayed = phasors(traces[..., WINDOW+64:WINDOW+128], 1/16, blocks=1)
    return np.concatenate((phasors(traces, 1/16, blocks=8), delayed), axis=-1)


def examples(bank, starts, common=False, cut=False):
    delays, labels = sweep(common)
    choices = np.array(list(product(starts, repeat=3)))
    if cut:
        delays = np.full_like(delays, 16)
    x = np.stack([bank[i][choices[:, i, None], delays[None, :, i]]
                  for i in range(3)], axis=2)
    return x.reshape(-1, 3, x.shape[-1]), np.tile(labels, len(choices))


def features(x):
    a, b, c = x.transpose(1, 0, 2)
    return dict(A=a, B=b, C=c, AB=a*b.conj(), AC=a*c.conj(), BC=b*c.conj(),
                ABC=a*b.conj()**2*c)


def accuracy(train, y, test, z):
    # Nearest complex class mean. One independent calibration per block.
    pos, neg = (train[y == sign].mean(0) for sign in (1, -1))
    margin = abs(test-neg)**2 - abs(test-pos)**2
    if margin.ndim == 3:
        margin = margin.sum(-1)
    vote = np.where(abs(margin) < 1e-10, 0, np.sign(margin))
    return (.5 + .5*(vote*z[:, None]).mean(0)).tolist()


def evaluate(bank, common, seed):
    train, y = examples(bank, (0, 1), common)
    test, z = examples(bank, (2, 3), common)
    fit = features(train)
    obs = features(test)
    rows = {k: accuracy(fit[k], y, v, z) for k, v in obs.items()}
    frozen = fit["ABC"][:, 3:4]
    rows["frozen"] = accuracy(frozen, y, obs["ABC"], z)
    # Also let every subset read absolute phases and their interactions.
    for name in ("AB", "AC", "BC", "ABC"):
        keys = [k for k in fit if set(k) <= set(name)]
        p = np.stack([fit[k] for k in keys], -1)
        q = np.stack([obs[k] for k in keys], -1)
        rows[name+"_all"] = accuracy(p, y, q, z)
    if not common:
        rng = np.random.default_rng([seed, 608])
        for i, name in enumerate("ABC"):
            shuffled = test.copy()
            shuffled[:, i] = rng.permutation(test[:, i])
            mixed = features(shuffled)["ABC"]
            rows["shuffle_"+name] = accuracy(fit["ABC"], y, mixed, z)
            rows["frozen_shuffle_"+name] = accuracy(frozen, y, mixed, z)
        closed, _ = examples(bank, (2, 3), cut=True)
        rows["cut"] = accuracy(fit["ABC"], y, features(closed)["ABC"], z)
    return rows


def trial(seed, gain):
    tape = sender(seed)
    bank = [responses(seed+1000*i, tape, gain) for i in (1, 2, 3)]
    return dict(seed=seed, sweep=evaluate(bank, False, seed), common=evaluate(bank, True, seed))
