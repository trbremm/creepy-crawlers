"""Cajal reads the archive without writing to the creature."""
from pathlib import Path
import math
import json
import sys


def side(r):
    return 'N' if (r['flow'][6]-r['flow'][1])*r['edible']>0 else 'O'


def audit(folder):
    for i in range(3):
        data = json.loads((folder/f'record{i}.json').read_bytes())
        live, cut, late, empty = data
        assert [r['mode'] for r in data] == ['live','cut','late','empty']
        assert cut['timeline'] == empty['timeline']
        def onset(r):
            return r['trace'][0]['events']
        assert onset(live) and not onset(empty)
        assert [e[:4] for e in onset(live)] == [e[:4] for e in onset(cut)]
        assert [[t+20, *e] for t,*e in onset(live)] == onset(late)
        for r in data:
            assert r['timeline'][0] == live['timeline'][0]
            assert r['trace'][0]['pose'] == live['trace'][0]['pose']
            assert r['startWeights'] == live['startWeights']
            assert len(r['timeline']) == 4
            mass = 0
            for n, trace in enumerate(r['trace'][:3]):
                assert r['timeline'][n]['result']=='-' and 'intake' not in r['timeline'][n]
                w = trace['weights'].copy()
                for t,arm,pred,err,credit in trace['events']:
                    assert err == -pred and pred>0
                    for j,v in enumerate(trace['phase'][arm]):
                        k = 32*arm+j
                        w[k] = min(2,max(-2,w[k]+v*credit))
                    mass += pred
                assert math.dist(w, trace['end']) < 1e-12
            diff = math.dist(r['startWeights'],r['trace'][2]['end'])
            assert (diff > 0) == (r['mode'] in ('live','late'))
            print(i, r['mode'], ''.join(map(side,r['timeline'])),
                  [row.get('hits') for row in r['timeline']], r['timeline'][-1]['result'],
                  round(mass,4), round(diff,4))
        probes=json.loads((folder/f'probe{i}.json').read_bytes())
        for test in probes:
            ref=cut if test['blockError'] else live
            for x,y in zip(test['timeline'][:4],ref['timeline']):
                for key in ('flow','touch','hits','at','retention'):
                    assert x.get(key)==y.get(key)
                if test['n']==3:
                    assert x['edible']==-y['edible']
            if test['n']==7:
                print(i,'cut' if test['blockError'] else 'live',
                      ''.join(map(side,test['timeline'])),test['timeline'][-1]['result'])
        ghost,blocked=json.loads((folder/f'ghost{i}.json').read_bytes())
        assert ghost['timeline'][0]==blocked['timeline'][0]
        for branch in [ghost,blocked]:
            assert all('touch' not in row for row in branch['timeline'][:7])
            print(i, 'ghost',branch['blockError'],''.join(map(side,branch['timeline'])),branch['timeline'][-1]['result'])
        assert ghost['pose'][0]==blocked['pose'][0]
        assert max(math.dist(x[3:],y[3:]) for x,y in zip(ghost['pose'][:7],blocked['pose'][:7]))>1
        events=onset(live)
        print('peak tick, lobe, prediction, error, credit', max(events,key=lambda e:e[2]))


    records=json.loads((folder/'restore2.json').read_bytes())
    for r in records:
        x,y,z=r['timeline']
        assert 'touch' in y and 'hits' not in y
        assert z['hits']==[1] and z['flow'][6]>z['flow'][1]
    levels=[r['timeline'][2]['retention'] for r in records]
    assert levels[:4]==levels[4:] and levels[0]!=levels[2]


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
