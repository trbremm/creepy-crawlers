"""Optional contract checks. Only pinned Git objects, no downloads or durable service."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile
from .bridge import measure

DREAM = '55d692d1404d06adfa3bf531945a3c91e1447d46'
SCAV = '2d5da7dab093dd3eb901e3c7cce830cdeaccff14'
HERE = Path(__file__).parent


def run():
    data = json.loads((HERE/'evidence.json').read_text())
    hypotheses, queries = exchange(data['dreamwalker'], data['scavenger']['columns'], json.loads((HERE/'community.json').read_text()))
    assert hypotheses == {'M':['1100','1101','1110','1111'], 'K':['1010','1011']}
    assert queries == [[2,0,[2,3]]]
    return dict(dreamwalker=[DREAM,hypotheses],scavenger=[SCAV,queries],symbiont=measure())


def exchange(subjects, columns, tree):
    root = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip()
    mind = subprocess.check_output(['git','show',DREAM+':docs/dreamwalker/mind.js'],cwd=root)
    script = mind.decode('utf8') + '\nconst subjects=' + json.dumps(subjects) + """
console.log(JSON.stringify(Object.fromEntries(Object.entries(subjects).map(([k,v])=>[k,infer(v)]))))
"""
    hypotheses = json.loads(subprocess.check_output(['node','--input-type=module'],
                                                     input=script.encode(),timeout=10))
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/'port.zip'
        subprocess.run(['git','archive','--format=zip','-o',str(path),SCAV,'scavenger/*.py',
                        'basis/*.py','basis/extended.json','cambrian/inquiry.py','volumes/*.py'],cwd=root,check=True,timeout=60)
        with ZipFile(path) as files:
            files.extractall(d)
        # Query the detached compiled board, never the independent answer key.
        from .study import port
        ask = port(tree)
        from itertools import product
        rows = list(product([0,1],repeat=3))
        code = """from scavenger.grow import trial
import json,sys
columns=json.loads(input())
answers=json.loads(input())
def query(i):
    print(i,flush=True)
    return answers[i]
print(json.dumps(trial(columns, query, {}, teacher=True),default=list))
"""
        result = subprocess.run([sys.executable,'-B','-c',code],cwd=d,text=True,
            input=json.dumps(columns)+'\n'+json.dumps([ask(*r) for r in rows]),
            stdout=subprocess.PIPE,timeout=15,check=True)
        lines = result.stdout.splitlines()

        assert all(ask(*rows[int(i)])==event[1] for i,event in zip(lines[:-1],json.loads(lines[-1])))
    return hypotheses, json.loads(lines[-1])


if __name__ == '__main__':
    result = run()
    print(result)
    (HERE/'exchange.json').write_text(json.dumps(result,indent=2)+'\n')
