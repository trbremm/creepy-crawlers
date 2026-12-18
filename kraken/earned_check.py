"""Audit recorded reach forks and compare with all equally costly random schedules."""
import json
from pathlib import Path
import tempfile
from shutil import copyfile
import subprocess
from math import isclose


def read(path):
    return json.loads(path.read_bytes())


def check(folder):
    for name in ['exam', 'practice/exam', 'slow/exam', 'transfer', 'smooth']:
        per_shift = {}
        for i in range(3):
            rows = read(folder / f'{name}{i}.json')['rows']
            for offset in sorted({r['shift'] for r in rows}):
                for sham in [False, True]:
                    panel = [r for r in rows if r['shift'] == offset and r['sham'] == sham]
                    assert len(panel) == 32
                    actual = random = different = 0
                    for price in (.05, .65):
                        block = [r for r in panel if r['fee'] == price]
                        p = sum(r['ask'] for r in block) / 16
                        for j, r in enumerate(block):
                            assert j == r['bits']
                            assert r['loads'] == block[j ^ 4]['loads'] == block[j ^ 8]['loads']
                            assert r['ask'] == (r['loads'][1] > r['loads'][0])
                            different += r['paid'][0] != r['skip'][0]
                            for option, mass in [('paid', p), ('skip', 1-p)]:
                                first, hold, at, loss = r[option]
                                cost = price if option == 'paid' else 0
                                assert isclose(loss, cost + int(first != r['target'] or hold < 25))
                                random += mass * loss
                                if r['ask'] == (option == 'paid'):
                                    actual += loss
                    per_shift.setdefault((offset, sham), []).append(
                        [round(actual, 3), round(random, 3), different])
        print(name, per_shift)
    grid = []
    restored = []
    for i in range(3):
        grid.append([[l[-1][1] for l in m] for m in read(folder / f'cross{i}.json')])
        mapping = read(folder / f'pupil{i}.json')['map']
        assert mapping == [l[-1][1] for l in read(folder / f'school{(i+1)%3}.json')['history']]
        rows = read(folder / f'map{i}.json')
        restored.append([sum(t == a and h >= 25 for t,a,h,_ in rows[j:j+8]) for j in (0,8)])
    print('Modes by language and body', grid)
    print('Equal norm donor holds per body at 0 and 2', restored)
    # Restart both replay schools using the original weights and exact physical forks.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for i in range(3):
            for stem in ('pupil', 'exam', 'school'):
                name = f'{stem}{i}.json'
                copyfile(folder / name, root / name)
        for mode in ('practice', 'slow'):
            subprocess.run(['node', str(Path(__file__).with_name('earned_replay.mjs')), tmp, mode],
                           check=True)
            for i in range(3):
                path = Path(mode) / f'exam{i}.json'
                assert read(folder / path) == read(root / path)
    print('Both offline replays matched.')


if __name__ == '__main__':
    check(Path(__file__).parent / 'results' / 'earned-v1')
