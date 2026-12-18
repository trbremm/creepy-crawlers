"""Replay the published assays in isolation. No changes to the saved evidence."""
from pathlib import Path
import gzip
import json
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'kraken/results'


def gate():
    def read(name, file='tests'):
        return json.loads((RESULTS/f'probe-{name}/{file}.json').read_bytes())
    for name in ('v1','v2','exam','block'):
        tests=read(name)
        assert len(tests)==6
        for d in tests:
            assert d['rank']==(52 if name=='v1' and d['seed']==11 else 64)
            if 'late' in d:
                p=d['late']
                assert p['better'][0]>.8*p['n'] and p['mean'][0]>p['mean'][1]
                if name=='block':
                    assert p['better'][0]>p['better'][3] and p['mean'][0]>p['mean'][3]
                    assert p['mean'][4]==0 and p['raw'][4]==p['base']
        scores=read(name,'scores')['rows']
        selected=[s['rmse'] for s in scores if s['phase']=='late' and s['ms']==20]
        assert len(selected)==6
        assert all(r['learned']<min(r['zero'],r['anon'],r['wrong'],r['sign']) for r in selected)
    mixed=read('timing')
    assert len(mixed)==6 and sum(d['recovered'] for d in mixed)>=.9*48
    for d in mixed:
        assert d['better'][0]>=.8*d['n'] and d['mean'][0]>max(d['mean'][1:])
    print('Stored prediction, timing and action gates passed',flush=True)


def replay(mode):
    source=RESULTS/f'probe-{mode}'
    with tempfile.TemporaryDirectory() as t:
        if mode=='timing':
            commands=[['-m','pandora.probe_timing',t]]
        else:
            commands=[['-m','pandora.self_probe',t,mode.lstrip('v')],['kraken/probe_report.py',t]]
        for args in commands:
            subprocess.run([sys.executable,*args],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
        def read(p):
            data=p.read_bytes()
            return json.loads(gzip.decompress(data) if p.suffix=='.gz' else data)
        paths=list(Path(t).iterdir())
        assert len(paths)==(7 if mode=='timing' else 8)
        for p in paths:
            assert read(p)==read(source/p.name),p.name
        print('Replayed',mode,len(paths),'numeric records',flush=True)


if __name__=='__main__':
    gate()
    for mode in sys.argv[1:]:
        assert mode in ('v1','v2','exam','block','timing')
        replay(mode)
