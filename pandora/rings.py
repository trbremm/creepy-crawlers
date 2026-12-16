"""Offline T1 ring transplant, readout cut and exact restart."""
from tempfile import TemporaryDirectory
from mendel import rings
from .roam import ROOT,load,read_state,write_state,rows,worker,reconnect,save
from sphero.roam import encode,history
from pathlib import Path


def check():
    folder=ROOT/'frankenbolt-roam'
    old=load(folder/'board.json')
    gene=rings.write()
    board=rings.grow(gene)
    history(folder,board)
    parent=read_state(folder/'session-0007/window-01.json',old)
    header,*frames=rows(folder/'session-0008/window-01.jsonl')
    assert header['parent']==parent['checksum']
    samples=[r['sample'] for r in frames]
    def run(sequence,saved=None,cut=False):
        return worker([dict(board=board,saved=saved,samples=sequence,cut=dict(rings=cut))])[0]
    start=reconnect(parent['state'])
    full=run(samples,start)
    silent=run(samples,start,True)
    baseline=[r['intent'] for r in frames]
    assert [dict(x,memory=y['memory']) for x,y in zip(baseline,silent['rows'])]==silent['rows']
    front=run(samples[:500],start)
    with TemporaryDirectory() as tmp:
        p=Path(tmp)/'restart.json'
        write_state(p,board,front['state'],parent['checksum'])
        back=run(samples[500:],read_state(p,board)['state'])
        assert front['rows']+back['rows']==full['rows'] and back['state']==full['state']
    trials=[]
    for axis in (0,1):
        writes=[]
        for sign in (-1,1):
            seq=[dict(t=i*.1,light=20,velocity=[sign*.05 if j==axis and i<6 else 0 for j in (0,1)]) for i in range(106)]
            end=run(seq)
            output=end['rows'][-1]['memory']
            assert all(sign*v>.5 for v in output[6*axis:6*axis+6])
            assert all(v==0 for v in output[6*(1-axis):6*(1-axis)+6])
            # Hold all other activity and deformation fixed, transplant only the ring states.
            writes.append(dict(start,rings=end['state']['rings']))
        probe=[dict(t=i*.1,light=20,velocity=[0,0]) for i in range(20)]
        def actions(s,cut):
            return [encode(r,0)[:2] for r in run(probe,s,cut)['rows']]
        assert actions(writes[0],True)==actions(writes[1],True)
        diff=sum(a!=b for a,b in zip(*(actions(w,False) for w in writes)))
        assert diff>0
        trials.append(diff)
    def motors(result):
        return [encode(y,0)[:2] for x,y in zip(frames,result['rows']) if x['mode']=='open']
    a,b=motors(full),motors(silent)
    report=dict(genome=gene,frames=len(samples),restart=True,retained_s=10,transplant_changed_of_20=trials,
        changed=sum(x!=y for x,y in zip(a,b)),active=len(a),moving=sum(v>0 for v,h in a),
        sector=sum(v>0 and 300<=h<345 for v,h in a))
    save(folder/'rings.json',report)
    print(report)

if __name__=='__main__':check()

