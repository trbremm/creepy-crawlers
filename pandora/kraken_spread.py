"""Independent Kraken timing control. Run python -B -m pandora.kraken_spread."""
from pathlib import Path
import tempfile
import json
import shutil
import hashlib
from concurrent.futures import ThreadPoolExecutor
from .kraken_routes import run, ROOT

SOURCE = ROOT/'kraken/results/routes-v1'
ARMS = ('majority', 'reversePair', 'extendFirst', 'extendSecond')


def read(folder, arm, seed):
    return json.loads((folder/f'{arm}{seed}.json').read_bytes())


def study(seed):
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        shutil.copyfile(SOURCE/'genome.json', folder/'genome.json')
        result = {}
        for arm in ARMS:
            run(folder, arm, seed)
            result[arm] = read(folder, arm, seed)
        assert result['majority'] == read(SOURCE, 'majority', seed)
    out = []
    for arm, rows in result.items():
        assert len(rows)==16
        scores = [sum(t*t for t in r['pattern']) for r in rows]
        centre = sum(scores)/len(rows)
        reference = result['extendFirst' if arm.startswith('extend') else 'majority']
        for r, ref, score in zip(rows, reference, scores, strict=True):
            assert (r['bits'],r['world'],r['target']) == (ref['bits'],ref['world'],ref['target'])
            assert r['before']==ref['before']
            assert len(r['pattern'])==6 and sum(r['pattern'])==(177 if arm.startswith('extend') else 72)
            if arm.startswith('extend'):
                assert all((a-b)%35==0 for a,b in zip(r['pattern'],ref['pattern']))
            assert score!=centre
            out.append(dict(seed=seed,arm=arm,spread=score,centre=centre,
                            rival=r['world']*(1 if score>centre else -1),
                            pose=hashlib.sha256(json.dumps(r['before']).encode()).hexdigest(),
                            **{k:v for k,v in r.items() if k!='before'}))
    return out


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        rows = sum(pool.map(study,range(3)),[])
    scores = {}
    for arm in ARMS:
        group = [r for r in rows if r['arm']==arm]
        scores[arm] = dict(n=len(group),first=sum(r['first']==r['target'] for r in group),
            held=sum(r['first']==r['target'] and r['held']>=25 for r in group),
            rival=sum(r['rival']==r['target'] for r in group))
    print(json.dumps(scores))
    path=ROOT/'log/2026-12-18/2148-kraken-spread.json'
    path.write_text(json.dumps(dict(scores=scores,rows=rows),indent=2)+'\n')
