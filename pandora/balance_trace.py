"""Replay the unusual Yang 2011 fork. No live hardware."""
import io
import json
import math
from contextlib import redirect_stdout
from .braid_report import ROOT,records
from .embryo_balance import probe
from .symphony import motor


def measure(a,b,c,exchange):
    def codes(r):
        angle=0
        for s,cmd,h in r:
            code,angle,_=motor(cmd,200,0,angle,cap=255)
            yield [code,angle]
    for i,((x,u,h),(y,v,j),(z,_,_),p,q) in enumerate(zip(a,b,c,codes(a),codes(b))):
        yield dict(sample=i+1,t=x['t']-a[0][0]['t'],original=p,pushed=q,
                   pressure=math.dist(u['xy'],v['xy']),
                   gap=math.dist(x['velocity'],y['velocity']),
                   passive=math.dist(x['velocity'],z['velocity']),
                   swap=math.dist(x['velocity'],exchange[i][0]['velocity']),
                   yawGap=abs(math.remainder(x['attitude']['yaw']-y['attitude']['yaw'],360)),
                   position=math.dist(x['position'],y['position']))


if __name__=='__main__':
    rows=[]
    with redirect_stdout(io.StringIO()) as archive:
        probe(2011,lambda *branches:rows.extend(measure(*branches)))
    assert [json.loads(row) for row in archive.getvalue().splitlines()]==[
        row for row in records(ROOT/'stability-ii.jsonl') if row['seed']==2011]
    for row in rows:
        print(json.dumps(row))
