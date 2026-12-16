"""Pandora route. No transports or models in the audit."""
from pathlib import Path
import json,subprocess
from mendel import curious
from .shadow import ROOT,save,digest

GOAL="Ok, I want to see frankenbolt running in the real world. Let's try to code a genome to force it to be curious but let the light sensing an organ without a goal, yet connected"
OP="pandora/curious.py"


def command(rings=False):
    if rings:
        return ['node','--permission','--allow-fs-read=pandora/rings.mjs','--allow-fs-read=volumes/curious.mjs',
                '--allow-fs-read=docs/frankenbolt/tissue.mjs','--allow-fs-read=docs/memory/engine.js','pandora/rings.mjs']
    return ['node','--permission','--allow-fs-read=pandora/curious.mjs','--allow-fs-read=volumes/curious.mjs',
            '--allow-fs-read=docs/frankenbolt/tissue.mjs','--allow-fs-read=docs/sphero','pandora/curious.mjs']


def worker(requests):
    use_rings=any('memory' in q.get('board',{}) for q in requests)
    p=subprocess.run(command(use_rings),cwd=ROOT,input=''.join(json.dumps(q,allow_nan=False)+'\n' for q in requests),
                     capture_output=True,text=True,timeout=20)
    if p.returncode:
        raise ValueError(p.stderr)
    results=[json.loads(line) for line in p.stdout.splitlines()]
    assert len(results)==len(requests) and not any(r['attempts'] for r in results)
    return results


def recordings():
    runs=[]
    for i in [1,2,3]:
        path=ROOT/f'sphero/results/t1-light-roll-{i}.jsonl'
        rows=[json.loads(x) for x in path.read_text().splitlines()]
        runs.append([dict(x['sample'],light=x['raw']['ambient_light']['ambient_light'])
                     for x in rows if x['event']=='sample'])
    return runs


def audit(board):
    runs=recordings()
    cuts=[{},dict(eye=True),dict(memory=True),dict(drive=True),dict(motor=True)]
    light=[[dict(t=t/10,velocity=[0,0],light=v if t else 49) for t in range(5)] for v in [99,24,49]]
    result=worker([dict(board=board,samples=r,cut=c) for r in runs for c in cuts]+
                  [dict(board=board,samples=r) for r in light]+
                  [dict(board=board,twin=True,cut=c) for c in cuts[:3]])
    for i in range(0,15,5):
        live,eye,memory,drive,motor=[r['rows'] for r in result[i:i+5]]
        assert live[0]==memory[0] and live[0]['speed']>0
        assert any(a['heading']!=b['heading'] for a,b in zip(live,eye))
        assert any(a['heading']!=b['heading'] for a,b in zip(live,memory))
        assert all(round(r['speed']*936)==0 for r in drive+motor)
    high,low,still=[r['rows'] for r in result[15:18]]
    assert high==low and high[-1]['heading']!=still[-1]['heading']
    assert result[18]['rows'][-1]['position']!=result[20]['rows'][-1]['position']
    mid=worker([dict(board=board,samples=runs[0][:25])])[0]
    resumed=worker([dict(board=board,saved=mid['state'],samples=runs[0][25:])])[0]
    assert mid['rows']+resumed['rows']==result[0]['rows'] and resumed['state']==result[0]['state']
    return result


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(exist_ok=False,parents=True)
    card=curious.write()
    board=curious.grow(card)
    save(p/'request.json',dict(operation=OP,request=request,host='T1',hardware=False))
    save(p/'genome.json',card)
    save(p/'board.json',board)
    save(p/'audit.json',audit(board))
    return verify(p)


def verify(folder):
    p=Path(folder)
    read=lambda s:json.loads((p/s).read_bytes())
    board=curious.grow(read('genome.json'))
    assert board==read('board.json') and read('request.json')['request']==GOAL
    assert audit(board)==read('audit.json')
    return dict(board=digest(board),restart=True,recordings=3,live=False)

