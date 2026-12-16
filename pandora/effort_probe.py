"""Isolate the accumulated effect inside a recorded slow spell, then release it."""
from .effort import prepare,rows,worker,reconnect,math,encode,gap,save,Path
import sys


def probe(p,i):
    folder=p/f'run-{i}'
    boards,parent=prepare(p)
    frames=rows(folder/'window-01.jsonl')[1:]
    seq=[r['sample'] for r in frames]
    spells=[]
    j=0
    for k,s in enumerate(seq):
        if math.hypot(*s['velocity'])>=.01 or not any(s['ports'].get('applied_roll',[])):
            j=k+1
        else:spells.append((k+1-j,j,k+1))
    n,j,k=max(spells)
    def diff(a,b):
        x,y=a['state'],b['state']
        aa,bb=[encode(r['rows'][-1],0)[:2] for r in (a,b)]
        return dict(commands=[aa,bb],gap=gap(aa[1],bb[1]) if aa[0]*bb[0] else None,
            sign_changes=sum(u!=v for u,v in zip(x['seams']['sign'],y['seams']['sign'])),
            bend_distance=math.dist(x['bend'],y['bend']))
    with worker('effort') as run:
        state=run(boards[i-1],reconnect(parent['state']),seq[:j])['state']
        samples=seq[j:k]
        pair=[run(b,state,samples) for b in boards[:2]]
        sustained,brief=pair[0],run(boards[0],state,samples[:1])
        brief=run(boards[1],brief['state'],samples[1:]) if n>1 else brief
        result=dict(start=seq[j]['t'],n=n,full=diff(*pair),one_frame=diff(brief,pair[1]))
        peak=max(range(n),key=lambda h:pair[1]['rows'][h]['deficit'])
        before=run(boards[1],state,samples[:peak])['state'] if peak else state
        pulse=run(boards[0],before,samples[peak:peak+1])
        if peak+1<n:pulse=run(boards[1],pulse['state'],samples[peak+1:])
        result['peak_only']=diff(pulse,pair[1])
        for secs in [2,10,30]:
            quiet=[dict(t=seq[k-1]['t']+.1*(h+1),light=seq[k-1]['light'],velocity=[0,0],ports={}) for h in range(10*secs)]
            left,right=[run(boards[1],a['state'],quiet) for a in pair]
            result[str(secs)]=diff(left,right)
        # Preserve every other variable and exchange only the slow polarity pattern.
        l,r=left['state'],right['state']
        swapped=dict(l,seams=dict(l['seams'],sign=r['seams']['sign']))
        test=[dict(s,t=s['t']+30) for s in quiet[:20]]
        result['frozen_sign_swap']=[encode(run(boards[1],x,test,freeze=True)['rows'][-1],0)[:2]
                                    for x in (l,swapped,r)]
    save(folder/'probe.json',result)
    print(i,result)


if __name__=='__main__':
    for i in sys.argv[2:]:probe(Path(sys.argv[1]),int(i))
