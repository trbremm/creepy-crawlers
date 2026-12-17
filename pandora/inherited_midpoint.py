"""Replay the two exploratory midpoint cases, changing only diagnostic waves."""
from pathlib import Path
import json
import torch
from .inherited_skill import anatomy, Unary, field, inputs, CHILDREN, develop, readout
from .inherited_skill_report import calls, pair


def replay():
    root = Path(__file__).resolve().parents[1]/'pandora/results/growth'
    loc = json.loads((root/'inherited-location.json').read_text())
    ctrl = json.loads((root/'inherited-control.json').read_text())
    K, F, _, _ = anatomy()
    c = Unary(F)
    result = {}
    for family, schedule, noise, probe, reference in [
            (1, 8101, 4152, 91270, loc['4052']),
            (11, 16203, 7803, 92370, ctrl['4052-7803-neutral'])]:
        h = field(c, K, F, 4052, loc['cards'])
        develop(h, CHILDREN, list(inputs(schedule, 8, False)), noise,
                location=True, probe=probe, stop=4)
        assert readout(h, True, probe).reshape(16, 10, 4, 2).tolist() == reference['ages']['168']['rms']
        rows = []
        for seed in range(94000, 94008):
            rms = readout(h, True, seed).reshape(16, 10, 4, 2)
            a, _ = calls(rms)
            rows.append(dict(probe=seed, rms=rms[family].tolist(),
                             matching=[bool(pair(a,j,i)[family])
                                       for i,j in [(0,1),(0,3),(2,1),(5,6)]]))
        result[family] = rows
    return result


if __name__ == '__main__':
    torch.set_num_threads(1)
    with torch.no_grad():
        print(json.dumps(replay(), allow_nan=False))
