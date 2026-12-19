"""Matched exam for #814. Run python -B -m pandora.quill_shift."""
import json
from pathlib import Path
from time import monotonic

from .quill_anticipation import FUTURES, WORKER, call, study, summary


def exam():
    path = Path(__file__).resolve().parents[1] / 'results/2026-12-18/1934-quill-results.json'
    archive = json.loads(path.read_bytes())
    original = study(archive['card'])
    assert original == archive['pupils'], 'original replay diverged'
    shifted = []
    matches = 0
    for pupil in original:
        tests = []
        for (seed, mask), old in zip(FUTURES, pupil['tests'], strict=True):
            new = call(WORKER, dict(card=archive['card'], mirror=pupil['mirror'],
                                    weights=pupil['weights'], seed=seed, mask=mask,
                                    practice=False, shift=12))
            assert new.keys() == old.keys()
            for arm in old:
                for a, b in zip(old[arm], new[arm], strict=True):
                    deadline = a['delay']
                    assert (a['ear'], a['rise']) == (b['ear'], b['rise'])
                    assert b['delay'] == deadline + 12
                    assert a['prefix'] == b['prefix'][:deadline]
                    assert a['release'][:deadline] == b['release'][:deadline]
                    assert a['before'] == b['atOriginal']
                    matches += 1
            tests.append(new)
        shifted.append(dict(tests=tests))
    print('matched prefixes', matches)
    for name, data in [('original', original), ('shifted', shifted)]:
        print(name, json.dumps(summary(data)))
        for arm in ('live', 'erase'):
            rises = [r for p in data for t in p['tests'] for r in t[arm] if r['rise']]
            print(arm, 'delay, departure, mm before change, meal',
                  [[r[k] for k in ('delay', 'departure', 'before', 'meal')] for r in rises])


if __name__ == '__main__':
    start = monotonic()
    exam()
    print('seconds', round(monotonic() - start, 2))
