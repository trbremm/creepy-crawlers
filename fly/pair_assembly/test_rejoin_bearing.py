"""Replay a fixed bearing lead, then test live only if the held-out replay passes.

Run: python fly/pair_assembly/test_rejoin_bearing.py RESULTS_JSON LIVE_PATHS_JSON
"""
import argparse
import json
import math
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory

from rejoin import HERE, isolated, save


def safe(row):
    m = row['metrics']
    return m['minimum'] >= 0.025 and m['zError'] <= 0.05 and m['tilt'] < math.radians(80)


def summarize(live):
    pairs = list(zip(live['method'], live['anticipated'], strict=True))
    if any(present['scene'] != lead['scene'] for present, lead in pairs):
        raise ValueError('Live arms ran unmatched scenes')

    def scores(subset):
        present, lead = zip(*subset)
        p = [row['metrics'] for row in present]
        a = [row['metrics'] for row in lead]
        return dict(
            scenes=len(p),
            presentMedian=median(m['rejoinTime'] for m in p),
            anticipatedMedian=median(m['rejoinTime'] for m in a),
            medianGain=median(x['rejoinTime'] - y['rejoinTime'] for x, y in zip(p, a)),
            timeouts=[sum(m['timeout'] for m in arm) for arm in (p, a)],
            shelfPasses=[sum(row['pass'] for row in arm) for arm in (present, lead)],
            safetyPasses=[sum(map(safe, arm)) for arm in (present, lead)],
            maxOvershoot=[max(m['overshoot'] for m in arm) for arm in (p, a)],
            minSeparation=[min(m['minimum'] for m in arm) for arm in (p, a)],
            worstOvershootIncrease=max(y['overshoot'] - x['overshoot'] for x, y in zip(p, a)),
            worstSeparationLoss=max(x['minimum'] - y['minimum'] for x, y in zip(p, a)),
            keptPasses=all(not x['pass'] or y['pass'] for x, y in subset),
            keptSafety=all(not safe(x) or safe(y) for x, y in subset),
            noNewTimeouts=all(x['timeout'] or not y['timeout'] for x, y in zip(p, a)),
        )

    overall = scores(pairs)
    overall['passed'] = (overall['medianGain'] >= 0.020 and overall['noNewTimeouts']
                         and overall['keptPasses'] and overall['keptSafety']
                         and overall['worstOvershootIncrease'] <= 0.005
                         and overall['worstSeparationLoss'] <= 0.005)
    return dict(overall=overall, byScene={
        kind: scores([pair for pair in pairs if pair[0]['scene']['kind'] == kind])
        for kind in ('Separated start', 'Lateral gust')
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results', type=Path)
    parser.add_argument('live_paths', type=Path)
    args = parser.parse_args()
    if (args.results.exists() or args.live_paths.exists()
            or args.results.resolve() == args.live_paths.resolve()):
        parser.error('provide two distinct new output paths')
    replay = subprocess.check_output(['node', HERE / 'rejoin_bearing_replay.cjs'], text=True)
    result = dict(replay=json.loads(replay), live=None)
    if result['replay']['summary']['passed']:
        with TemporaryDirectory(prefix='fly-rejoin-bearing-') as directory:
            runtime = Path(directory)
            subprocess.run([sys.executable, HERE / 'prepare.py', runtime], check=True)
            _, model = isolated()
            model_path = runtime / 'models.json'
            save(model_path, model)
            env = dict(os.environ, FLY_REJOIN_ADDER=str(runtime / 'adder.js'),
                       FLY_REJOIN_MODEL=str(model_path))
            parity = subprocess.check_output(['node', HERE / 'rejoin.cjs'], env=env, text=True)
            subprocess.run(['node', HERE / 'rejoin_bearing_live.cjs', runtime, args.live_paths],
                           env=env, check=True)
        result['parity'] = json.loads(parity)
        result['live'] = summarize(json.loads(args.live_paths.read_text(encoding='utf-8')))
    save(args.results, result)
    print(json.dumps(dict(replay=result['replay']['summary'], live=result['live']), indent=2))


if __name__ == '__main__':
    main()
