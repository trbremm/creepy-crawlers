"""One unsupervised projection per history and two opposing contacts."""
import torch
from volumes.self_return import SelfReturn


def contact(history, initial):
    """Local estimate of the leading lagged covariance direction."""
    w = initial.clone()
    mean = torch.zeros_like(w)
    last = torch.zeros_like(w)
    prior = 0.
    for i, current in enumerate(history, 1):
        mean += (current-mean)/i
        x = current-mean
        post = x @ w
        w += .01*(x*prior + last*post - 2*post*prior*w)
        last, prior = x, post
    assert torch.isfinite(w).all()
    return mean, w


def grow(history):
    # Regularized slow feature. One shared covariance per school, not local STDP.
    x = history.double()
    center = x.mean(0)
    x = x - center
    gram = x.T @ x
    gram.diagonal().add_(1e-5*gram.trace()/len(gram))
    lower = torch.linalg.cholesky(gram)
    z = torch.linalg.solve_triangular(lower, x.T, upper=False)
    cross = z[:, 1:] @ z[:, :-1].T
    _, vec = torch.linalg.eigh(cross + cross.T)
    w = torch.linalg.solve_triangular(lower.T, vec[:, -1:], upper=True).flatten()
    w /= (x @ w).std()
    return center, w


def fork(board, seed, drive):
    # Identical sites get opposite currents. Only site zero has an input.
    n = len(drive)
    def fresh():
        r = SelfReturn(board, 2*n, seed, plastic=False)
        r.ports.zero_()
        r.ports[0, 0] = 1.
        return r
    r = fresh()
    raw = torch.zeros(2*n, 32)
    raw[:, 0] = .4*torch.cat((drive, -drive))
    for _ in range(16):
        r.step(raw)
    checkpoint = r.save()
    raw.zero_()

    def probe(tissue, cut):
        if cut:
            tissue.gain.zero_()
        result = {}
        for t in range(1, 49):
            if t in (16, 48):
                # Clone the exact pre-probe state. No probe on continuing path.
                twin = fresh()
                twin.restore(tissue.save())
                raw[:, 0] = .5
                twin.step(raw)
                raw.zero_()
            tissue.step(raw)
            if t in (16, 48):
                quiet = tissue.x[:, 0]
                delta = twin.x[:, 0]-quiet
                result[f"quiet{t}"] = quiet[:n]-quiet[n:]
                result[f"evoked{t}"] = delta[:n]-delta[n:]
        return result

    live = probe(r, False)
    restored = fresh()
    restored.restore(checkpoint)
    replay = probe(restored, False)
    assert all(torch.equal(live[k], replay[k]) for k in live)
    restored.restore(checkpoint)
    return live, probe(restored, True)
