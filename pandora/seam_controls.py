"""Frozen, re-exposure, structural transplant, address and free-rolling probes."""
from .seam_births import *
from sphero.roam import encode
from .births import brain


def probe(i):
    board=seams.grow(seams.write())
    original=seams.rings.grow(seams.rings.write())
    v=velocity(i)
    reverse=[-x for x in v]
    signs=lambda s:s['seams']['sign']
    gap=lambda a,b:distance(a[2],b[2])
    with worker() as run:
        state=run(board,birth(board,i),inputs(0,20))['state']
        def pair(**options):
            return [expose(run,board,state,w,**options) for w in (v,reverse)]
        full=pair()
        frozen=pair(freeze=True)
        with brain() as old:
            for j,w in enumerate((v,reverse)):
                baseline=old(dict(board=original,saved=birth(board,i),
                    samples=inputs(0,20)+inputs(20,40,w)+inputs(60,200)),10)
                assert baseline['rows'][20:]==frozen[j]['rows']
        cuts={}
        for name,results in [('full',full),('fixed',frozen),('no_ring_read',pair(rings=True)),
                             ('no_familiarity',pair(memory=True)),('no_either',pair(memory=True,rings=True))]:
            a,b=results
            cuts[name]=dict(degrees=gap(measure(a['rows'][-1]),measure(b['rows'][-1])),
                            flips=[r['state']['seams']['count'] for r in results])
        assert cuts['no_either']['degrees']==0
        # A split in the middle of exposure must survive a fresh worker.
        first=run(board,state,inputs(20,22,v))
        with worker() as restart:
            last=restart(board,first['state'],inputs(42,18,v)+inputs(60,200))
        assert first['rows']+last['rows']==full[0]['rows'] and last['state']==full[0]['state']
        signs0=[1]*len(board['bonds'])
        repeated={}
        for key,order in [('ABA',[v,reverse,v]),('BAB',[reverse,v,reverse]),('AAA',[v,v,v])]:
            s=state
            history=[]
            for j,w in enumerate(order):
                begin=20+j*240
                prev=signs(s)
                res=run(board,s,inputs(begin,40,w)+inputs(begin+40,200))
                s=res['state']
                history.append(dict(retained=signs(s).count(-1),total_flips=s['seams']['count'],
                    restored=sum(a<b for a,b in zip(prev,signs(s))),new=sum(a>b for a,b in zip(prev,signs(s))),
                    transplant=transplant(run,board,signs(s)),output=measure(res['rows'][-1])))
            repeated[key]=history
        brief=[]
        for n in (1,5,10,20,40):
            s=run(board,state,inputs(20,n,v)+inputs(20+n,240-n))['state']
            brief.append(dict(ticks=n,reversed=signs(s).count(-1),transplant=transplant(run,board,signs(s))))
        late=[r['state'] for r in full]
        swapped=[]
        for j,s in enumerate(late):
            other=signs(late[1-j])
            data=[]
            for polarity in (signs(s),other,signs0):
                resume=dict(s,seams=dict(s['seams'],sign=polarity))
                r=run(board,resume,inputs(260,30),freeze=True)
                data.append(measure(r['rows'][-1]))
            swapped.append(data)
        return dict(axis=45*i,cuts=cuts,repeat=repeated,brief=brief,swap=swapped,restart=True),late


def roll(job,freeze=False,*,genome=seams,runtime=worker):
    i,states,folder=job
    board=genome.grow(genome.write())
    trace=[]
    with runtime() as left,runtime() as right,subprocess.Popen(
            ['node','--permission','--allow-fs-read=pandora/birth_twin.mjs',
             '--allow-fs-read=docs/sphero/twin.mjs','pandora/birth_twin.mjs'],cwd=ROOT,
             stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as sim:
        def body(**req):
            print(json.dumps(req),file=sim.stdin,flush=True)
            return json.loads(sim.stdout.readline())
        obs=body(reset=2)
        for t in range(150):
            cmds=[]
            counts=[]
            for j,run in enumerate((left,right)):
                sample=dict(t=26+t/10,light=0,velocity=obs[j]['velocity'],ports={})
                result=run(board if t==0 else None,states[j] if t==0 else None,[sample],freeze=freeze)
                cmds.append(encode(result['rows'][0],0)[2])
                counts.append(result['state']['seams']['count'])
            obs=body(commands=cmds)
            trace.append(dict(cmds=cmds,positions=[o['position'] for o in obs],flips=counts))
        sim.stdin.close()
    assert sim.returncode==0
    name=f'twin-{45*i}' if isinstance(i,int) else i
    save(folder/f'{name}.json',trace)
    gaps=[1000*math.dist(*r['positions']) for r in trace]
    return dict(peak_mm=max(gaps),end_mm=gaps[-1],additional_flips=[x-s['seams']['count'] for x,s in zip(trace[-1]['flips'],states)])


def spontaneous(folder):
    p=Path(folder)
    board=seams.grow(seams.write())
    with worker() as run:
        states=[run(board,birth(board,i),inputs(0,20))['state'] for i in (0,999)]
    # Shift the time origin only, keeping a 100 ms interval to the first free frame.
    for s in states:s['time']=25.9
    report={}
    for name,frozen in [('free',False),('fixed',True)]:
        report[name]=roll((name,states,p),freeze=frozen)
        trace=load(p/f'{name}.json')
        report[name]['distinct_commands']=sum(x['cmds'][0]!=x['cmds'][1] for x in trace)
        report[name]['first_change_s']=next(((i+1)/10 for i,x in enumerate(trace) if x['flips'][0]),None)
    report['between_mm']=[1000*math.dist(a['positions'][0],b['positions'][0]) for a,b in
                          zip(load(p/'free.json'),load(p/'fixed.json'))]
    save(p/'spontaneous.json',report)
    print(report['free'],report['fixed'],report['between_mm'][-1])


def controls(folder):
    folder=Path(folder)
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(probe,range(4)))
        save(folder/'interventions.json',[x[0] for x in results])
        twins=list(pool.map(roll,[(i,x[1],folder) for i,x in enumerate(results)]))
    save(folder/'rolling.json',twins)
    spontaneous(folder)
    print(twins)

if __name__=='__main__':controls(sys.argv[1])

