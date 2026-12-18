"""Fresh diagnostic after the primary forecast failed. Run python -m pandora.curved_trace."""
import json
from pathlib import Path
import numpy as np
from .curved_time import dna, tissue, world, save, SEEDS

SAMPLES = [(i, i) for i in range(4)] + [(3, t) for t in (6, 9, 12)]


def samples(board, circuit, case, block=None):
    idx, w, level, inlet = circuit
    x, noise, target = case
    if block is None:
        states = list(tissue.propagate(board, circuit, x, noise))
    else:
        cut = w.copy()
        cut[(level[:, None] == 2) & (level[idx] == 1)] = 0.
        states = list(tissue.propagate(board, circuit, x, noise[:block]))
        states.extend(tissue.propagate(board, (idx, cut, level, inlet), x,
                                       noise[block:block+1], states[-1]))
        states.extend(tissue.propagate(board, circuit, x, noise[block+1:], states[-1]))
    return [states[t][:, level == s] for s, t in SAMPLES], np.column_stack((x>.5, target))


def probe(seed, arm):
    board = dna.grow(dna.write(seed))
    _, before, level, _ = tissue.circuit(board, 0)
    if arm != "ungrown":
        tissue.develop(board, arm == "adaptive")
    circuit = tissue.circuit(board, tissue.pressure(board) if arm == "adaptive" else 0)
    def counts(w):
        return [int(np.count_nonzero(w[level == s])) for s in range(4)]
    n = len(level)
    school, y = samples(board, circuit, world(44370, 32, n))
    heads = [tissue.fit(o, 2.*y-1) for o in school]
    result = dict(before=counts(before), after=counts(circuit[1]))
    case = world(93157, 16, n)
    for cut in (None, 2, 3):
        data, target = samples(board, circuit, case, cut)
        result[str(cut)] = [(tissue.predict(o, h) == target).sum(0).tolist()
                            for o, h in zip(data, heads, strict=True)]
    assert result["2"][3] == [128]*4
    assert result["3"][3] == result["None"][3]
    return result


def export():
    # A frozen connected board, without target bits or recorded predictions.
    seed = SEEDS[0]
    board = dna.grow(dna.write(seed))
    tissue.develop(board, True)
    idx, w, level, inlet = c = tissue.circuit(board, tissue.pressure(board))
    school, y = samples(board, c, world(44370, 32, len(level)))
    heads = []
    for o in school[3:5]:
        center, weights = tissue.fit(o, 2.*y-1)
        heads.append([center.tolist(), weights.tolist()])
    x, noise, _ = world(93157, 16, len(level))
    drive = board["inp"]*inlet / board["inp"][inlet > 0].std()
    data = dict(level=level.tolist(), idx=idx.tolist(), w=w.tolist(), drive=drive.tolist(),
                gain=board["rule"]["gain"], bias=board["bias"].tolist(), heads=heads,
                x=x.tolist(), noise=(noise[:7, ::16]*board["card"]["noise"]).round(10).tolist())
    Path("einstein/forecast/pupil.json").write_text(json.dumps(data, separators=(",", ":"),
                                                           allow_nan=False)+"\n")


if __name__ == "__main__":
    report = {arm: [probe(s, arm) for s in SEEDS] for arm in ("flat", "adaptive", "ungrown")}
    for arm, rows in report.items():
        print(arm, np.round(np.mean([r["None"] for r in rows], axis=0)/256, 3))
    save(Path("einstein/forecast/trace.json"), dict(samples=SAMPLES, rows=report))
    export()
