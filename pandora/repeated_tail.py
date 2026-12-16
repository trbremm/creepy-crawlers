"""Long-tail comparison, taking advantage of the one-way joins."""
import json
import numpy as np
from mendel import octets
from volumes.octets import Chain
from pandora.repeated_tissue import HERE


def run(n):
    card = json.loads((HERE/f"genome-{n}.json").read_text())
    boards = octets.grow(card)
    tails = {}
    for frozen in (False,True):
        live, quiet = Chain(boards), Chain(boards)
        diffs = []
        for tick in range(400):
            pulse = [.6,0.] if tick<6 else [0.,0.]
            a = live.step(pulse, frozen=frozen)
            b = quiet.step([0.,0.], frozen=frozen)
            diffs.append(np.linalg.norm(np.subtract(a,b),axis=1))
        if frozen:
            assert all(np.array_equal(t.origin,t.xyz) for t in live.tissues)
        else:
            assert any(not np.array_equal(t.origin,t.xyz) for t in live.tissues)
        for t in live.tissues:
            np.testing.assert_array_equal(t.original,t.rest)
        for i in [1,4,8,16,32]:
            if i>len(boards):
                continue
            trace = np.array(diffs)[:,i-1]
            if not frozen and (HERE/f"trace-{i*8}.json").exists():
                ref = json.loads((HERE/f"trace-{i*8}.json").read_text())
                delta = np.linalg.norm(np.subtract(ref["live"],ref["silence"])[:,-1],axis=1)
                np.testing.assert_array_equal(trace[:len(delta)],delta)
            tails.setdefault(i,{})['frozen' if frozen else 'live'] = trace.tolist()
            print(i, frozen, trace[[2*i+4,2*i+49,2*i+99,2*i+199,399]],flush=True)
    (HERE/f"tails-{n}.json").write_text(json.dumps(tails,allow_nan=False))


if __name__ == "__main__":
    run(256)
