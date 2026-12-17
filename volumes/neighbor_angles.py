"""Two slow predictors. All training signals come from their own replay."""
import torch


def center(x):
    mu = x.mean(0)
    return mu, x.std(0).clamp_min(1e-8)


def subtract(posts, arm, perm):
    """Fit the single directed contact by covariance over presynaptic power."""
    a,b = posts.T
    source = a[perm] if arm == "shuffle" else a
    gain = (source @ b)/(source @ source).clamp_min(1e-12)
    if arm == "cut":
        gain = gain*0
    return torch.stack((a,b-gain*source),1), gain


def delta(x, target, weights, steps, cached=True):
    # Accumulate changes with weights held fixed over one replay.
    # Associativity permits evaluating x.T @ (target - x @ w) cheaply.
    n = len(x)
    if cached:
        cov = x.T @ x/n
        rhs = x.T @ target/n
    v = torch.zeros_like(weights)
    for _ in range(steps):
        change = rhs-cov @ weights if cached else x.T @ (target-x @ weights)/n
        v = .993*v + .015*(change-1e-5*weights)
        weights = weights+v
    return weights


def train(x, initial, arm, perm, rounds=16, steps=1536):
    weights = initial.clone()
    for _ in range(rounds):
        posts,gain = subtract(x @ weights,arm,perm)
        posts = posts/posts.std(0).clamp_min(1e-10)
        # Hebbian trace on adjacent examples, both directions, no wrap.
        target = torch.zeros_like(posts)
        target[1:] += .5*posts[:-1]
        target[:-1] += .5*posts[1:]
        weights = delta(x,target,weights,steps)
    _,gain = subtract(x @ weights,arm,perm)
    assert torch.isfinite(weights).all()
    return weights,gain


def regional(x):
    gram = x.T @ x
    gram.diagonal().add_(1e-5*len(x))
    lower = torch.linalg.cholesky(gram)
    z = torch.linalg.solve_triangular(lower,x.T,upper=False)
    cross = z[:,1:] @ z[:,:-1].T
    _,vec = torch.linalg.eigh(cross+cross.T)
    return torch.linalg.solve_triangular(lower.T,vec[:,[-1,-2]],upper=True)
