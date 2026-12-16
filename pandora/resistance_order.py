"""Matched controls for the largest reversal, one exposed body copied before rewriting."""
from .resistance import *
from copy import deepcopy
import random


def run_order(p):
    board=resistance.grow(resistance.write())
    report=[]
    for i in [0,996]:
        with worker() as run:
            start=run(board,birth(board,i),inputs(0,20))['state']
            s=prior.expose(run,board,start,[-.05,0])['state']
            initial=prior.transplant(run,board,s['seams']['sign'])
            r=s['seams']['resistance']
            shuffled=r.copy()
            random.Random(12).shuffle(shuffled)
            for name,resistance_map in [('original',r),('reset',[.1]*107),('uniform',[statistics.mean(r)]*107),('shuffled',shuffled)]:
                source=deepcopy(s)
                source['seams']['resistance']=resistance_map
                for speed in [.0495,.05,.0505]:
                    after=run(board,source,inputs(260,40,[speed,0])+inputs(300,200))['state']
                    final=prior.transplant(run,board,after['seams']['sign'])
                    report.append(dict(seed_id=i,arm=name,speed=speed,initial=initial,final=final,
                                       gap=distance(initial[2],final[2])))
    save(p/'order.json',report)
    for x in report[:12]:print(x['arm'],x['speed'],round(x['gap'],2),x['initial'][1],x['final'][1])
    print('duplicates',all(x['gap']==y['gap'] for x,y in zip(report[:12],report[12:])))

if __name__=='__main__':run_order(Path(sys.argv[1]))

