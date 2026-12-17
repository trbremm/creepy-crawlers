"""Run by absolute filename with a trusted river checkout as the argument."""
from collections import Counter
import json
from pathlib import Path
import sys


def collect(root):
    import numpy as np
    sys.path.insert(0, str(root.resolve()))
    from pandora.river import train
    from pandora.tributaries import A, locations, write_pair
    from volumes.river import pulse

    for seed in (*range(121, 127), *range(131, 137)):
        def draws(channel, n=256):
            return np.random.default_rng([seed, channel]).random((n, 32)).tolist()

        base, paths = train(seed, 2)
        route = Counter(tuple(p[:25]) for p in paths[-128:] if len(p) > 24).most_common(1)[0][0]
        edges = [route[i:i+2] for i in (4, 20)]
        for pos, (source, _) in enumerate(locations(route, seed)):
            rb = draws(30+pos, 512)
            for history, stream in [('balanced', rb), ('reverse', rb[:32][::-1]+rb[32:])]:
                board = write_pair(base, source, draws(22, 512), stream)
                record = dict(seed=seed, position=pos, history=history)
                for key, channel in [('fit', 40), ('test', 140)]:
                    counts = []
                    for i, origin in enumerate((A, source)):
                        visits = Counter()
                        for u in draws(channel+i):
                            path = pulse(board, u, source=origin)
                            visits.update(zip(path, path[1:]))
                        counts.append([visits[e] for e in edges])
                    record[key] = counts
                yield record


if __name__ == '__main__':
    rows = list(collect(Path(sys.argv[1])))
    Path(__file__).with_suffix('.json').write_text(
        '[\n' + ',\n'.join(json.dumps(row) for row in rows) + '\n]\n', encoding='utf8')
