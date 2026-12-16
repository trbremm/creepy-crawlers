"""Independent aggregation of refit trials, including unselected sensor noise."""
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
from .compare import compare


def summary(rows):
    for before, after in ((0, 1), (1, 0), (1, 1), (0, 0)):
        group = [r for r in rows if (r['during'], r['after']) == (before, after)]
        assert len(group) == len({r['seed'] for r in group}) == 3
        for arm in ('frozen', 'refit'):
            assert all(len(r[arm]['errors']) == 8 for r in group)
            assert all(abs(mean(r[arm]['errors']) - r[arm]['trial']) < 1e-10 for r in group)
        gains = [mean(r['frozen']['errors']) - mean(r['refit']['errors']) for r in group]
        print(before, after, [round(x, 5) for x in gains],
              [sum(r[a]['eligible'] for r in group) for a in ('frozen', 'refit')], flush=True)


if __name__ == '__main__':
    summary(json.loads(Path(__file__).with_name('results.json').read_text()))
    with TemporaryDirectory() as tmp:
        rows = [compare(Path(tmp)/str(a)/str(b)/str(seed), seed, a, b)
                for a, b in ((0, 1), (1, 0), (1, 1), (0, 0)) for seed in (4901, 4902, 4903)]
    summary(rows)
