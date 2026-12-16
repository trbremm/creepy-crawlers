"""Rebuild the derived inventory and probe every entry on identical load schedules."""
from collections import Counter
import json
import numpy as np
import torch
from volumes.shelves import ROOT, inventory
from .replay import check
from . import HERE, VERSION, Part


def drive(p, bypass=False):
    w = p.weights(bypass)
    return w.get("state", w)[p.key].numpy()


def probe(p):
    m = p.material
    x = .8+.2*np.cos(np.arange(len(p.xyz))*2*np.pi/len(p.xyz))
    quiet = x*0
    base = drive(p, True)
    assert np.array_equal(drive(p), base)
    m.advance(x, .02)
    assert not m.rest.any() and np.any(drive(p) != base)
    m.advance(quiet, 1)
    brief = abs(m.bend).max()
    m.advance(x, .4)
    state = json.loads(json.dumps(p.save()))
    m.advance(quiet, 1)
    retained = drive(p)-base
    assert np.all(m.rest > 0) and np.max(abs(retained)) > 0
    assert np.array_equal(base, drive(p, True))
    output = check(p)
    p.restore(state)
    m.advance(quiet, 1)
    assert np.array_equal(retained, drive(p)-base)
    m.advance(-x, .8)
    m.advance(quiet, 1)
    assert np.all(m.rest < 0) and np.max(abs(drive(p)-base)) > 0
    assert brief < 1e-5
    return dict(**output, brief=float(brief), retained=float(abs(retained).max()),
                reversed=float(m.rest.mean()))


def main():
    torch.set_num_threads(1)
    rows, evidence = {}, {}
    for r in inventory()["parts"]:
        meta = json.loads((ROOT/r["metadata"]).read_bytes())
        p = Part(r)
        name = r["id"]
        rows[name] = dict(weights=r["weights"], metadata=r["metadata"], sha256=p.identity[2],
                          shelf=r["shelf"], job=r["job"], source_status=r["status"],
                          superseded=meta.get("superseded"), geometry=p.geometry,
                          drive=p.key, sites=len(p.xyz))
        evidence[name] = probe(p)
    for k in ("geometry", "drive", "source_status"):
        print(k, Counter(r[k] for r in rows.values()))
    print("superseded", sum(bool(r["superseded"]) for r in rows.values()))
    for k in ("brief","retained","reversed"):
        print(k, np.percentile([v[k] for v in evidence.values()], [0,50,100]))
    for filename, data in [("index", dict(version=VERSION, status="experimental", parts=rows)),
                           ("probes", evidence)]:
        (HERE/(filename+".json")).write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
