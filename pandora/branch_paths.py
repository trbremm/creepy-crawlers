"""Capture four-inlet paths before the old clockless reader selection."""
from pathlib import Path
import sys
import json

from library.methods import clockless as c

PATHS = Path(__file__).with_suffix('.json')


def collect(root):
    import pandora
    pandora.__path__.insert(0, str(root.resolve() / "pandora"))
    sys.path.insert(0, str(root.resolve()))
    from pandora.river import train
    from volumes.river import pulse, DIRECTIONS
    rows = []
    for seed in range(189, 261):
        paths = []

        def observe(board, u, learn=False, source=(0, 0, 0)):
            path = pulse(board, u, learn, source)
            if not learn:
                paths.append(''.join(str(DIRECTIONS.index(tuple(y-x for x, y in zip(a, b))))
                                     for a, b in zip(path, path[1:])))
            return path

        row = c.sample(seed, train, observe, DIRECTIONS)
        assert len(paths) == 8*c.N
        if seed < 213:
            from library.methods.question_plane import TRANSFER
            assert json.loads(json.dumps(row)) == json.loads(TRANSFER.read_bytes())[seed-189]
        # Dictionary compression only. Keep the original stimulation order.
        keys = list(dict.fromkeys(paths))
        rows.append(dict(seed=seed, ports=row['origins'], walks=keys,
                         order=[keys.index(p) for p in paths]))
    PATHS.write_text('[\n'+',\n'.join(map(json.dumps, rows))+'\n]\n', encoding='utf8')


if __name__ == '__main__':
    collect(Path(sys.argv[1]))
