"""Two scalar ports. Fit onset from sensor change and salience from prior contact."""
import json
import sys
import numpy as np


def fit(seed):
    rng = np.random.default_rng(seed)
    n = 4096
    # Synthetic impulse superposed on a small 2D change in leveled acceleration.
    hit = rng.integers(2, size=n)
    v = rng.normal(0, .016, (n, 2))
    v[:, 0] += rng.choice([-1,1], n)*np.where(
        hit, rng.uniform(.16,.34,n), rng.uniform(0,.09,n))
    magnitude = np.linalg.norm(v, axis=1)
    x = np.column_stack((magnitude, np.ones(n)))
    w = np.zeros(2)
    for _ in range(20):
        p = 1/(1+np.exp(-x@w))
        h = x.T@((p*(1-p))[:,None]*x) + .001*np.eye(2)
        w -= np.linalg.solve(h,x.T@(p-hit)+.001*w)
    prior = rng.integers(2, size=n)
    # Taught sensitization, never an environmental reward.
    examples = np.where(prior,.90,.35)+rng.normal(0,.04,n)
    gain = np.linalg.lstsq(np.column_stack((prior,np.ones(n))),examples,rcond=None)[0]
    return dict(seed=seed,onset=w.round(8).tolist(),salience=gain.round(8).tolist())


if __name__ == '__main__':
    models = {k:fit(seed) for k,seed in enumerate([31,53,79],1)}
    with open(sys.argv[1],'x',encoding='utf8',newline='\n') as f:
        f.write('globalThis.KnockPorts = '+json.dumps(models,indent=2)+';\n')
