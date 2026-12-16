"""Check sign writing, history carried by resistance alone, and spontaneous motion."""
from .resistance import *
from .seam_controls import roll
from copy import deepcopy


def probe(i):
    board=resistance.grow(resistance.write())
    base=resistance.seams.grow(resistance.seams.write())
    v=prior.velocity(i)
    reverse=[-x for x in v]
    with worker() as run,prior.worker() as old:
        init=birth(board,i)
        state=run(board,init,inputs(0,20))['state']
        stimuli=inputs(20,40,v)+inputs(60,200)
        for w in (v,reverse):
            seq=inputs(0,20)+inputs(20,40,w)+inputs(60,200)
            fixed=run(board,init,seq,rigid=True)
            original=old(base,init,seq)
            del fixed['state']['seams']['resistance']
            assert fixed==original
        full=run(board,state,stimuli)
        first=run(board,state,stimuli[:25])
        with worker() as new:
            last=new(board,first['state'],stimuli[25:])
        assert first['rows']+last['rows']==full['rows'] and last['state']==full['state']
        ends=[full['state'],prior.expose(run,board,state,reverse)['state']]
        repeat={}
        for name,(s,w) in zip(('AB','BA'),zip(ends,(reverse,v))):
            after=run(board,s,inputs(260,40,w)+inputs(300,200))['state']
            a,b=[x['seams']['sign'] for x in (s,after)]
            repeat[name]=dict(restored=sum(x<y for x,y in zip(a,b)),new=sum(x>y for x,y in zip(a,b)),
                              degrees=distance(*[prior.transplant(run,board,sign)[2] for sign in (a,b)]))
        # Change only the 107 resistances. Compare the same mild probe in both copies.
        def transplant(end):
            m=deepcopy(state)
            m['seams']['resistance']=end['seams']['resistance']
            return m
        clones=list(map(transplant,ends))
        silent=[run(board,c,inputs(20,20))['rows'] for c in clones]
        assert silent[0]==silent[1]
        probes=[]
        for n in (1,5,10,40):
            results=[run(board,c,inputs(20,n,v)+inputs(20+n,240-n)) for c in clones]
            signs=[r['state']['seams']['sign'] for r in results]
            probes.append(dict(ticks=n,reversed=[s.count(-1) for s in signs],
                hamming=sum(x!=y for x,y in zip(*signs)),
                gap=distance(*[measure(r['rows'][-1])[2] for r in results])))
        return dict(axis=45*i,rigid=True,restart=True,repeat=repeat,transplants=probes)


def main(p):
    board=resistance.grow(resistance.write())
    with ThreadPoolExecutor(max_workers=3) as pool:
        controls=list(pool.map(probe,range(4)))
    save(p/'controls.json',controls)
    with worker() as run:
        quiet={}
        for key,cut in [('normal',{}),('no_ring',dict(rings=True))]:
            s=run(board,birth(board,0),inputs(0,260),**cut)['state']['seams']
            quiet[key]=[min(s['resistance']),max(s['resistance'])]
        states=[run(board,birth(board,i),inputs(0,20))['state'] for i in [0,999]]
    for s in states:s['time']=25.9
    free=roll(('free',states,p),genome=resistance,runtime=worker)
    trace=load(p/'free.json')
    free['different_commands']=sum(a['cmds'][0]!=a['cmds'][1] for a in trace)
    free['quiet_ranges']=quiet
    save(p/'free-summary.json',free)
    print(free)


if __name__=='__main__':main(Path(sys.argv[1]))

