"""Compile the frozen forward strips and a startup test for the tentacle page."""
import json
from pathlib import Path
import numpy as np
from change_pair import ChangePair, tw


def export(tape):
    st = tape.fw
    k = tw.PT.K
    # End fields are overwritten on every step. Export only interior rows.
    rows, cols, weights = [0], [], []
    for row in st.W[k:-k]:
        ids = row.nonzero().flatten()
        cols.extend(ids.tolist())
        weights.extend(row[ids].tolist())
        rows.append(len(cols))
    return dict(n=tape.ns, offsets=rows, indices=cols, weights=weights,
                a=st.A[k:-k].tolist(), bias=st.base[k:-k].tolist(),
                read=st.rd[k:-k].tolist(), head=st.fw[:k, 0, 0].tolist(),
                tail=st.fw[-k:, 1, :].tolist())


if __name__ == "__main__":
    pair = ChangePair(1)
    samples = [0.]*12+[1.]*16+[0., -.4, -.9, .25]*8+list(np.random.default_rng(119).uniform(-1, 1, 64))
    data = dict(part='twoway_s2', alpha=tw.PT.ALPHA, full=tw.FULL,
                strips=[export(t) for t in pair.tapes],
                test=[[x, *pair.step([x])[0].tolist()] for x in samples])
    out = Path(__file__).resolve().parents[1]/'docs/tentacle/change-pair.json'
    out.write_text(json.dumps(data, separators=(',', ':'))+'\n')
    print(out.stat().st_size)
