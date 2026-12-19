"""Genesis R1 port audit. The environment never issues a movement command."""
import hashlib
import json
import math
from pathlib import Path
from .seebug_truth import initial, encounter, ROOT, targets, worker, dna
from .bug_consequence import first, world, check_restart, measure
from .retrofit import outcome_twins

HERE = Path(__file__).resolve().parents[1]
EDIT = [0,4,4]
ONSET = 48


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,allow_nan=False).encode()).hexdigest()


def fork():
    cases = json.loads((ROOT/'witness.json').read_bytes())['learn']['cases']
    warm,_ = encounter(initial('changed','learn'),'stable',0,8)
    states, logs = [], []
    for case in ('changed','deceptive'):
        s,events = encounter(warm,case,0,9)
        assert events == cases[case]['events']
        states.append(s)
        logs.append(events)
    assert states[0] == states[1] and outcome_twins(*logs)
    return states[0], sum(a['real']!=b['real'] for a,b in zip(*logs))


def summarize(row):
    return {k:digest([r[k] for r in row]) for k in ('eye','head','requested','delivered','reply')}


def audit():
    state,differences = fork()
    board=dna.grow(state['gene'])
    radius=json.loads((HERE/'walk/web/seebug_parts.json').read_bytes())['consts']['SEE']
    result=dict(genome=digest(board['gene']),state=digest(state),different=differences,
                founder=state['gene']['seed'],radius=radius,onset=ONSET)
    with worker(state) as call:
        def play(scene):
            return call(arena=scene)['trace']
        base=dict(stream=EDIT+[None]*(ONSET-len(EDIT)),cue='M',start=[0.]*8,
                  food=[],ticks=ONSET+12)
        zero=play(dict(base,ticks=1,arm='motorCut'))[0]['head']
        markers=[[zero[0]+(radius+.01)*math.cos(.32),zero[1]+sign*(radius+.01)*math.sin(.32)]
                 for sign in (-1,1)]
        scenes=[dict(base,food=[m]) for m in markers]
        tracks=[play(s) for s in scenes]
        locked=[play(dict(s,arm='motorCut')) for s in scenes]
        removed=play(base)
        assert all(t[0]==removed[0] for t in tracks)
        assert locked[0]==locked[1] and all(not any(r['eye']) for r in locked[0])
        assert all(not any(r['eye']) for r in removed)
        def delta(a,b):
            return {k:first(a,b,k) for k in ('eye','requested','delivered','head','reply','join')}
        result.update(markers=markers,first=delta(*tracks),blocked=delta(*locked),
                      cut=[delta(t,removed) for t in tracks],cut_hash=summarize(removed),
                      blocked_hash=summarize(locked[0]),restart=[])
        result['views']=[]
        for t,scene in zip(tracks,scenes):
            tick=next((i for i,z in enumerate(t) if any(z['eye'])),None)
            result['views'].append(dict(tick=tick,previous_pose=t[tick-1]['head'] if tick else None,
                    eye=t[tick]['eye'] if tick is not None else None,hash=summarize(t),
                    reply=t[ONSET]['reply'],pose=t[-1]['head']))
            pivot=1
            prefix=call(arena=dict(scene,ticks=pivot,checkpoint=True))
            with worker(state) as fresh:
                tail=fresh(arena=dict(scene,stream=scene['stream'][pivot:],resume=prefix['state'],
                                      ticks=scene['ticks']-pivot))
            assert prefix['trace']+tail['trace']==t
            result['restart'].append(digest(t))
        native=[play(dict(s,stream=EDIT)) for s in scenes]
        result['native']=dict(first=delta(*native),onset=len(EDIT),
                             replies=[t[len(EDIT)]['reply'] for t in native],
                             hashes=list(map(summarize,native)))
        assert result['first']['eye']==1 and result['first']['requested'] is not None
        assert all(delta(*pair)['reply'] is None for pair in (native,tracks,locked))
        assert all(result['views'][j]['tick']==1 for j in (0,1))
        assert len({tuple(t[1]['eye']) for t in tracks})==2
        # The same two physical traces used for the balanced informative/sham panel.
        # Each tuple is (hidden convention, nuisance, actual marker index).
        result['rows']={key:[[h,q,h if key=='useful' else q] for h in range(2) for q in range(2)]
                        for key in ('useful','sham')}
        result['targets']=[targets(EDIT,'M',bool(h))[0] for h in range(2)]
        result['K']=[]
        for n in (7,9):
            old=dict(world(29,n),cue='K')
            walk=play(old)
            want=targets(old['stream'],'K',True)[0]
            before=play(dict(old,cue=None,arm='original'))
            assert play(dict(old,cue=None))==before
            check=measure(walk,before,old,want)
            result['K'].append(dict(layout=[29,n],reply=walk[len(old['stream'])]['reply'],
                wanted=want,arrival=check['arrival'],hit=check['hit'],digest=digest(walk),
                replay=check_restart(state,call,old,walk),travel=math.dist(walk[0]['head'],walk[-1]['head'])))
    return result


if __name__=='__main__':
    print(json.dumps(audit(),sort_keys=True,allow_nan=False,indent=2))
