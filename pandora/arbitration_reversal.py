"""A within-lifetime switch. No cue identifies when the view changes."""
import json
from pathlib import Path
import sys
from .seebug_look import fork, genome, run, panel, digest, summary
from .arbitration_live import grid


def reverse(root):
    body,_=fork()
    states=json.loads((root/'101-512.json').read_bytes())
    board=genome.grow(genome.write(body['gene'],101,.1,True))
    rows=[]
    for before in (0,1):
        for now in (0,1):
            lessons=sum((panel(101,b,bool(now),True) for b in (3500,3600)),[])
            trained=run(body,board,[dict(cases=lessons,saved=states[before],teach=True)])[0]
            cases=grid(101,bool(now))
            job=dict(cases=cases,saved=trained['state'])
            result=run(body,board,[job])[0]['rows']
            again=run(body,board,[dict(job,cases=cases[:4])])[0]['rows']
            assert again==result[:4]
            rows.append(dict(start_sham=before,end_sham=now,
                             checkpoint=digest(trained['state']),trace=digest(result),
                             **summary(result,cases)))
    return rows


if __name__=='__main__':
    print(json.dumps(reverse(Path(sys.argv[1])),indent=2))
