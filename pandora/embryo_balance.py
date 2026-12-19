"""One local derivative intervention after development. No bicycle dynamics."""
import copy
import json
import math
import statistics as st
from .embryogenesis_ii import MODULE,write,grow,worker,life,NAMES,summary


def probe(seed,trace=None):
    boards=[grow(write(True,True),seed+10000*i) for i in range(2)]
    states=[None,None]
    twins=[None,None]
    intervals=[[],[]]
    with worker(boards,MODULE) as call:
        rows,_=life(call,seed,424,states=states,tail=64,twins=twins,intervals=intervals,
                    traction=lambda t:1. if t<360 else .4)
        for i,s in enumerate(states):
            call(id=i,cache=s)
            tape=rows[i][-64:]
            def fork(d,up,kick=False,forced=None):
                call(id=i,reset=True,cached=True,cut=dict(rider=d,upOnly=up))
                floor,cmd=copy.deepcopy(twins[i])
                floor.traction=.4
                if kick:
                    angle=math.atan2(-floor.p[1],-floor.p[0])
                    floor.kick=(.24*math.cos(angle),.24*math.sin(angle))
                trial=[]
                for (sample,original,h),dt in zip(tape,intervals[i],strict=True):
                    hits=floor.hits
                    sensed=floor.advance(cmd,dt)
                    sensed['light']=sample['light']
                    cmd=call(id=i,sample=sensed) if forced is None else forced[len(trial)][1]
                    if not kick and ((d==0 and not up) or not trial):
                        assert cmd==original
                    trial.append((sensed,cmd,floor.hits-hits))
                return trial
            for mode,d,up in [('plain',0,False),('slope',1,False),
                              ('reverse',-1,False),('local',1,True)]:
                trial=fork(d,up)
                pushed=fork(d,up,True)
                drag=fork(d,up,True,trial)
                if trace is not None and mode=='slope' and i==1:
                    exchange=pushed.copy()
                    exchange[38]=trial[38]
                    trace(trial,pushed,drag,fork(d,up,True,exchange))
                def gap(other,index,k):
                    series=[math.dist(a[index][k],b[index][k]) for a,b in zip(trial,other)]
                    return [st.mean(series[j:j+8]) for j in range(0,64,8)]
                # The same unperturbed action sequence isolates passive recovery.
                vel=gap(pushed,0,'velocity')
                floorOnly=gap(drag,0,'velocity')
                motor=gap(pushed,1,'xy')
                r=summary(trial)
                dev=[c['deviation'] for sensor,c,h in trial]
                print(json.dumps(dict(body=NAMES[i],seed=seed,mode=mode,
                      velocityGap=vel,passiveGap=floorOnly,motorGap=motor,
                      pushedMoving=summary(pushed)['moving'],pushedHits=sum(bool(t[2]) for t in pushed),
                      deviation=st.mean(dev),late=st.mean(dev[-16:]),
                      moving=r['moving'],tiles=r['tiles'],slew=r['slew'],
                      contacts=r['contacts'])),flush=True)


if __name__=='__main__':
    for seed in (1871,1949,2011):
        probe(seed)
