"""Send finite program addresses through Chorus. Offline measurement only."""
import json
from pathlib import Path
import subprocess
import numpy as np
from mendel import chorus
from volumes.chorus_arrow import layered

ROOT = Path(__file__).resolve().parents[1]


def transport(board, arm, bits, seed):
    idx, w, layer, mask = layered(board, 1 if arm == "flat" else 4, arm)
    if arm == "cut":
        w[layer[idx] != layer[:, None]] = 0
    inp = board["inp"] * mask
    inp /= np.std(inp[mask > 0]) + 1e-12
    noise = np.random.default_rng(seed)
    x = np.zeros(len(idx))
    out = np.ones((len(bits), len(idx)+1), dtype=np.float32)
    for t, bit in enumerate(bits):
        z = board["bias"] + .6*bit*inp + board["card"]["noise"]*noise.standard_normal(len(idx))
        x = np.tanh(1.5*(w*x[idx]).sum(1) + z)
        out[t, :-1] = x
    return out


def measure(seed, arm, truth, decoded, channels, example):
    board = chorus.grow(chorus.write(points=600, seed=seed, arms=["fixed"]))
    rng = np.random.default_rng([seed, 277])
    train = rng.choice([-1., 1.], 9000)
    x = transport(board, arm, train, [seed, 1])[100:].astype(float)
    y = np.stack([np.roll(train, i)[100:] for i in range(19)], axis=1)
    a = x.T @ x
    beta = np.linalg.solve(a + 1e-4*np.trace(a)/len(a)*np.eye(len(a)), x.T @ y)
    ids = rng.permutation(len(truth))
    powers = 1 << np.arange(11)
    words = (ids[:, None] & powers) > 0
    # Continuous stream. Eight fresh distractors between consecutive words.
    stream = rng.choice([-1., 1.], (len(ids), 19))
    stream[:, :11] = 2.*words-1
    bits = np.r_[rng.choice([-1., 1.], 100), stream.ravel()]
    states = transport(board, arm, bits, [seed, 2])
    rows = []
    for gap in (0, 4, 8):
        read = states[110+gap::19] @ beta[:, gap:gap+11][:, ::-1] > 0
        received = read @ powers
        channels.setdefault((arm, gap), []).append(received[np.argsort(ids)])
        predicted = decoded[received]
        hits = predicted == truth[ids]
        # Shift a whole packet by one address in time, retaining its values.
        rows.append(dict(gap=gap, bits=int((read == words).sum()),
                         exact=int((ids == received).sum()), invalid=int((received >= len(ids)).sum()),
                         predictions=int(hits.sum()), complete=int(hits.all(1).sum()),
                         shifted=int((np.roll(received, 1) == ids).sum()),
                         example_received=int(received[ids == example][0])))
    return dict(seed=seed, arm=arm, rows=rows)


def project(channels, chance, shared):
    """Two possible listeners. Invalid addresses stop. No correction or recovery credit."""
    n = len(channels[0])
    idx = np.minimum(np.array(channels), n)
    exact = (idx == np.arange(n)).astype(float)
    faithful = alive = traffic = np.ones(n)
    for _ in range(16):
        def survive(prob):
            if shared:
                return (1-(1-chance*prob)**2).mean(0)
            return 1-(1-chance*prob.mean(0))**2
        alive = survive(np.r_[alive, 0][idx])
        faithful = survive(exact*faithful)
        traffic = 2*chance*np.r_[traffic, 0][idx].mean(0)
    assert np.all(faithful <= alive+1e-10)
    r = 2*chance*exact.mean(0)
    return dict(chance=chance, shared=shared, mean_first=float(r.mean()),
                expected_valid=float(traffic.mean()), expected_unbroken=float((r**16).mean()),
                any_valid=float(alive.mean()), any_unbroken=float(faithful.mean()))


def main():
    def node(*args):
        return json.loads(subprocess.check_output(["node", *args], cwd=ROOT))
    truth = np.array(node("oppenheimer/discovery_checks.cjs", "--bank"))[:, [5, 7, 9, 11]]
    decoded = np.array(node("-e", """
      const D=require('./docs/recursive-hive/discover.js');
      const n=D.infer([]).total;
      console.log(JSON.stringify(Array.from({length:2048},(_,id)=>{
        if(id>=n)return [-1,-1,-1,-1];
        const code=D.resume([0,id]).program;
        return [5,7,9,11].map(x=>D.run(code,x));
      })));
    """))
    assert np.array_equal(decoded[:len(truth)], truth)
    channels = {}
    example = json.loads((ROOT/"oppenheimer/results/garden/discovery.json").read_text(
        encoding="utf-8-sig"))["main"]["addresses"]["after"][1]
    measured = [measure(seed, arm, truth, decoded, channels, example) for seed in range(71, 74)
            for arm in ("arrow", "flat", "arrow_wide", "cut")]


    for shared in (False, True):
        assert project([[0,1]]*3, 1, shared)["any_unbroken"] == 1
        assert project([[1,0]]*3, 1, shared)["any_unbroken"] == 0
        assert project([[2,2]]*3, 1, shared)["any_valid"] == 0
    return dict(example=example, measured=measured, depth=16, projections=[
        dict(arm=arm, gap=gap, **project(data, chance, shared))
        for (arm,gap),data in channels.items() for chance in (.25,.5,.9)
        for shared in (False,True)])


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
