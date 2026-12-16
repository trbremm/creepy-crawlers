"""Check the quiet structural vector and the effect of ring-only transplants in rolling bodies."""
from .births import *
from .roam import ROOT
import subprocess


def controls(p):
    board=rings.grow(load(p/'request.json')['gene'])
    xyz=board['geometry']['xyz']
    vector=[sum((xyz[b][j]-xyz[a][j])/length for a,b,length in board['bonds']) for j in (0,1)]
    def heading(v):return (-math.degrees(math.atan2(v[1],v[0])))%360
    report=dict(bond_sum=vector,equal_bend_deg=heading(vector),axes=[])
    with brain() as call,subprocess.Popen(['node','--permission','--allow-fs-read=pandora/birth_twin.mjs',
            '--allow-fs-read=docs/sphero/twin.mjs','pandora/birth_twin.mjs'],cwd=ROOT,
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as sim:
        def body(**req):
            print(json.dumps(req),file=sim.stdin,flush=True)
            return json.loads(sim.stdout.readline())
        def ask(state,samples,**cut):
            return call(dict(board=board,saved=state,samples=samples,cut=cut),10)
        neutral=ask(None,inputs(0,20),rings=True)
        report['input_deg']=heading(neutral['rows'][-1]['input'])
        report['motor_deg']=measure(neutral['rows'][-1])[2]
        assert distance(report['input_deg'],heading(vector))<1e-8
        for i in range(4):
            axis=45*i
            v=[round(.05*math.cos(math.radians(axis)),14),round(-.05*math.sin(math.radians(axis)),14)]
            state=ask(birth(board,i),inputs(0,20))['state']
            pair=[inputs(20,40,[sign*x for x in v])+inputs(60,200) for sign in (1,-1)]
            late=[ask(state,s)['state'] for s in pair]
            sham=ask(state,inputs(20,240))['state']
            transplant=[dict(sham,rings=x['rings']) for x in late]
            cut={}
            for name,options in [('full',{}),('no_ring_read',dict(rings=True)),('no_familiarity',dict(memory=True)),('both_off',dict(rings=True,memory=True))]:
                a,b=[ask(state,s,**options)['rows'] for s in pair]
                cut[name]=[distance(measure(a[39+k])[2],measure(b[39+k])[2]) for k in TIMES]
            assert max(cut['both_off'])<1e-8
            # Include a same-state duplicate to catch nondeterministic drift.
            states=late+transplant+transplant+[late[0]]
            obs=body(reset=len(states))
            trace=[]
            for tick in range(150):
                cmds=[]
                for j,o in enumerate(obs):
                    sample=dict(t=26+tick/10,light=0,velocity=o['velocity'],ports={})
                    res=ask(states[j],[sample],rings=j in (4,5))
                    states[j]=res['state']
                    cmds.append(encode(res['rows'][0],0)[2])
                obs=body(commands=cmds)
                trace.append(dict(cmds=cmds,positions=[o['position'] for o in obs]))
            def compare(a,b):
                distances=[1000*math.dist(r['positions'][a],r['positions'][b]) for r in trace]
                return dict(peak_mm=max(distances),end_mm=distances[-1],different=sum(r['cmds'][a]!=r['cmds'][b] for r in trace))
            assert compare(4,5)['different']==compare(0,6)['different']==0
            report['axes'].append(dict(axis=axis,cut=cut,full=compare(0,1),rings_only=compare(2,3),
                                        rings_muted=compare(4,5),duplicate=compare(0,6)))
            save(p/f'twin-{axis}.json',trace)
        sim.stdin.close()
    assert sim.returncode==0
    save(p/'controls.json',report)
    print(report)

if __name__=='__main__':controls(Path(sys.argv[1]))

