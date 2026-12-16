"""Exact restart and matched-input comparisons. No hardware."""
import sys,math,json
from .roam import rows,read_state,load,worker,reconnect,Path,save,verify,write_state
from sphero.roam import encode
from mendel import rings


def action(x):
    speed,angle,_=encode(x,0)
    return [speed,angle if speed else None]


def report(folder):
    verify(folder)
    board=load(folder/'board.json')
    parent=read_state(folder/'origin.json',board)
    results=[]
    for session in sorted(folder.glob('session-*')):
        start=reconnect(parent['state'])
        for path in sorted(session.glob('window-*.jsonl')):
            trace=rows(path)
            if trace[0].get('genome'):board=rings.grow(trace[0]['genome'])
            assert trace[0]['parent']==parent['checksum']
            frames=[x for x in trace if x['event']=='frame']
            if not frames:continue
            samples=[x['sample'] for x in frames]
            base=dict(board=board,samples=samples)
            replay,fresh,erase,dark=worker([dict(base,saved=start),base,
                dict(base,saved=dict(start,familiar=[0]*len(start['familiar']))),
                dict(base,saved=start,cut=dict(eye=True))])
            assert replay['rows']==[x['intent'] for x in frames]
            active=[i for i,x in enumerate(frames) if x['mode']=='open']
            def commands(result):
                return [action(result['rows'][i]) for i in active]
            actual=commands(replay)
            assert actual==[[frames[i]['motor'],frames[i]['angle'] if frames[i]['motor'] else None] for i in active]
            def compare(result):
                alt=commands(result)
                return dict(changed=sum(a!=b for a,b in zip(actual,alt)),first=alt[:1],
                            stops=[(samples[active[j]]['t'],a,b) for j,(a,b) in enumerate(zip(actual,alt)) if not a[0] or not b[0]],
                            last=alt[-1:],
                            wait_flip=sum(bool(a[0])!=bool(b[0]) for a,b in zip(actual,alt)))
            end=path.with_suffix('.json')
            complete=end.exists()
            if complete:
                child=read_state(end,board)
                assert child['state']==replay['state'] and child['parent']==parent['checksum']
                parent=child
                start=child['state']
            else:
                recovery=path.with_suffix('.partial.json')
                if not recovery.exists():write_state(recovery,board,replay['state'],parent['checksum'])
                assert read_state(recovery,board)['state']==replay['state']
            light=[s['light'] for s in samples]
            results.append(dict(path=str(path),complete=complete,frames=len(samples),active=len(active),
                end_s=samples[-1]['t'],travel_m=frames[-1].get('travel_m'),
                net_cm=100*math.hypot(*samples[-1]['position']) if 'position' in samples[-1] else None,
                delta_cm=100*math.dist(samples[0]['position'],samples[-1]['position']) if 'position' in samples[-1] else None,
                light=[min(light),max(light)],familiar=[x['intent']['familiar'] for x in (frames[0],frames[-1])],
                actual=actual,fresh=compare(fresh),erase=compare(erase),no_eye=compare(dark)))
    save(folder/'report.json',results)
    return results

if __name__=='__main__':print(json.dumps(report(Path(sys.argv[1]))))

