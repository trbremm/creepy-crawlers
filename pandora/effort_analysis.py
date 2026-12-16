"""Evaluate motion and re-run both brains on every observed stream."""
import sys
from .effort import Path,prepare,rows,worker,reconnect,read_state,math,encode,gap,load,save,ORDER


def measure(frames,threshold=.01):
    stalled=longest=powered=spell=distance=0
    angles=[]
    for r,n in zip(frames,frames[1:]):
        if r['mode']!='open':continue
        dt=n['sample']['t']-r['sample']['t']
        speed=math.hypot(*n['sample']['velocity'])
        distance+=dt*speed
        if r['motor']:
            powered+=dt
            angles.append(r['angle'])
        if r['motor'] and speed<threshold:
            stalled+=dt
            spell+=dt
            longest=max(longest,spell)
        else:spell=0
    return dict(powered=powered,slow=stalled,longest=longest,integrated=distance,
                mean_step=sum(gap(a,b) for a,b in zip(angles,angles[1:]))/max(1,len(angles)-1))


def evaluate(p,i):
    boards,parent=prepare(p)
    folder=p/f'run-{i}'
    head,*frames=rows(folder/'window-01.jsonl')
    assert parent['checksum']==head['parent'] and not any(r['off'] for r in frames)
    data=[r['sample'] for r in frames]
    with worker('effort') as run:
        active,prior=[run(b,reconnect(parent['state']),data) for b in boards[:2]]
    actual=active if ORDER[i-1] else prior
    assert actual['rows']==[r['intent'] for r in frames]
    assert actual['state']==read_state(folder/'window-01.json',boards[i-1])['state']
    assert all(encode(r['intent'],0)[0]==r['motor'] and
               (not r['motor'] or encode(r['intent'],0)[1]==r['angle']) for r in frames if r['mode']=='open')
    out=measure(frames)
    out['thresholds']={str(t):measure(frames,t)['longest'] for t in (.005,.02,.03)}
    out['last10']=measure([r for r in frames if r['sample']['t']>=data[-1]['t']-10])
    out['notifications']=sum(e['event']=='collision_detected' for r in frames for e in r['events'])
    out.update(active=ORDER[i-1],stop=load(folder/'stop.json'),power=head['power']['voltage'],
               frames=len(frames),flips=actual['rows'][-1]['flips']-parent['state']['seams']['count'])
    differences=[gap(encode(a,0)[1],encode(b,0)[1]) for a,b in zip(active['rows'],prior['rows'])
                 if encode(a,0)[0] and encode(b,0)[0]]
    out.update(over45=sum(x>45 for x in differences),paired=len(differences))
    save(folder/'assessment.json',out)
    print(i,out)


if __name__=='__main__':
    for i in sys.argv[2:]:evaluate(Path(sys.argv[1]),int(i))
